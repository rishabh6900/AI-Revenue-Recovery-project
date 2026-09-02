"""
Payment provider webhook router for closing the recovery attribution loop.
Receives verified webhook callbacks from Razorpay and Stripe when recovery
payment links are paid, and cryptographically records attribution in the audit ledger.
"""

import hashlib
import hmac
import json
import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Request

from ..config import settings
from ..services.audit_service import AuditService

logger = logging.getLogger("revrecover.webhooks")
router = APIRouter(prefix="/webhooks", tags=["Payment Provider Webhooks"])


def _verify_hmac_signature(raw_body: bytes, signature: str, secret: str) -> bool:
    """Verifies HMAC-SHA256 signature for Razorpay webhooks."""
    if not secret:
        return True
    expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, (signature or "").strip())


def _verify_stripe_signature(raw_body: bytes, signature_header: str, secret: str) -> bool:
    """
    Verifies Stripe signature header (t=timestamp, v1=signature).
    Strips whitespace around key-value pairs for standards compliance.
    """
    if not secret:
        return True
    parts: Dict[str, List[str]] = {}
    for item in (signature_header or "").split(","):
        if "=" in item:
            key, value = item.split("=", 1)
            parts.setdefault(key.strip(), []).append(value.strip())

    timestamp = (parts.get("t") or [""])[0]
    signatures = parts.get("v1") or []
    if not timestamp or not signatures:
        return False

    signed_payload = f"{timestamp}.".encode("utf-8") + raw_body
    expected = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(expected, candidate) for candidate in signatures)


def _amount_from_smallest_unit(value: Optional[Any]) -> float:
    """Converts smallest currency unit (paise/cents) to decimal."""
    try:
        return round(float(value or 0) / 100.0, 2)
    except (TypeError, ValueError):
        return 0.0


@router.post("/razorpay", response_model=Dict[str, Any])
async def razorpay_webhook(request: Request):
    """
    Endpoint for Razorpay Payment Link and Payment Capture webhooks.
    Validates X-Razorpay-Signature when RAZORPAY_WEBHOOK_SECRET is set.
    """
    raw_body = await request.body()
    if settings.RAZORPAY_WEBHOOK_SECRET:
        signature = request.headers.get("X-Razorpay-Signature", "")
        if not _verify_hmac_signature(raw_body, signature, settings.RAZORPAY_WEBHOOK_SECRET):
            logger.warning("Rejected Razorpay webhook with invalid signature.")
            raise HTTPException(status_code=401, detail="Invalid Razorpay webhook signature.")

    try:
        payload = json.loads(raw_body.decode("utf-8") or "{}")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON in webhook payload.")

    event_name = payload.get("event", "")
    entity = payload.get("payload", {})
    payment_link = entity.get("payment_link", {}).get("entity", {})
    payment = entity.get("payment", {}).get("entity", {})
    order = entity.get("order", {}).get("entity", {})

    event_id = (
        payment_link.get("reference_id")
        or payment_link.get("notes", {}).get("event_id")
        or payment.get("notes", {}).get("event_id")
        or order.get("notes", {}).get("event_id")
        or order.get("receipt")
    )
    provider_payment_id = payment.get("id") or payment_link.get("id") or order.get("id") or ""
    amount_recovered = _amount_from_smallest_unit(
        payment.get("amount")
        or payment_link.get("amount_paid")
        or payment_link.get("amount")
        or order.get("amount_paid")
    )

    if event_name not in {"payment_link.paid", "payment.captured", "order.paid"}:
        return {"status": "IGNORED", "event": event_name}
    if not event_id:
        raise HTTPException(status_code=400, detail="Razorpay webhook missing event reference_id.")

    entry = AuditService.record_provider_recovery(
        event_id=event_id,
        amount_recovered=amount_recovered,
        provider="razorpay",
        provider_payment_id=provider_payment_id,
    )
    logger.info("Recorded Razorpay recovery: event_id=%s amount=%s entry=%s", event_id, amount_recovered, entry.entry_id)
    return {
        "status": "RECORDED",
        "event_id": event_id,
        "amount_recovered": amount_recovered,
        "provider": "razorpay",
        "provider_payment_id": provider_payment_id,
        "audit_entry_id": entry.entry_id,
    }


@router.post("/stripe", response_model=Dict[str, Any])
async def stripe_webhook(request: Request):
    """
    Endpoint for Stripe Checkout Session and Payment Intent webhooks.
    Validates Stripe-Signature when STRIPE_WEBHOOK_SECRET is set.
    """
    raw_body = await request.body()
    if settings.STRIPE_WEBHOOK_SECRET:
        signature = request.headers.get("Stripe-Signature", "")
        if not _verify_stripe_signature(raw_body, signature, settings.STRIPE_WEBHOOK_SECRET):
            logger.warning("Rejected Stripe webhook with invalid signature.")
            raise HTTPException(status_code=401, detail="Invalid Stripe webhook signature.")

    try:
        payload = json.loads(raw_body.decode("utf-8") or "{}")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON in webhook payload.")

    event_type = payload.get("type", "")
    obj = payload.get("data", {}).get("object", {})

    if event_type not in {"checkout.session.completed", "payment_intent.succeeded", "charge.succeeded"}:
        return {"status": "IGNORED", "event": event_type}

    metadata = obj.get("metadata") or {}
    event_id = metadata.get("event_id") or obj.get("client_reference_id")
    provider_payment_id = obj.get("payment_intent") or obj.get("id") or ""
    amount_recovered = _amount_from_smallest_unit(
        obj.get("amount_total") or obj.get("amount_received") or obj.get("amount")
    )

    if not event_id:
        raise HTTPException(status_code=400, detail="Stripe webhook missing metadata.event_id.")

    entry = AuditService.record_provider_recovery(
        event_id=event_id,
        amount_recovered=amount_recovered,
        provider="stripe",
        provider_payment_id=provider_payment_id,
    )
    logger.info("Recorded Stripe recovery: event_id=%s amount=%s entry=%s", event_id, amount_recovered, entry.entry_id)
    return {
        "status": "RECORDED",
        "event_id": event_id,
        "amount_recovered": amount_recovered,
        "provider": "stripe",
        "provider_payment_id": provider_payment_id,
        "audit_entry_id": entry.entry_id,
    }