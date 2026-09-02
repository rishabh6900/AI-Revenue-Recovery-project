"""
Provider-backed integrations for payment links, messaging, voice, and retry handoff.

All network calls are disabled unless REVRECOVER_INTEGRATION_MODE is set to
"hybrid" or "live" and the matching provider credentials are configured.
"""

from __future__ import annotations

import html
import uuid
from enum import Enum
from typing import Any, Dict, Optional

import requests
from pydantic import BaseModel, Field

from ..config import settings
from ..models.event import UnifiedEvent
from ..models.policy import PolicyDecision


class IntegrationMode(str, Enum):
    SIMULATION = "simulation"
    HYBRID = "hybrid"
    LIVE = "live"


class ProviderCallResult(BaseModel):
    provider: str = "simulation"
    live: bool = False
    ok: bool = True
    status: str = "SIMULATED"
    external_id: Optional[str] = None
    url: Optional[str] = None
    error: Optional[str] = None
    raw_response: Dict[str, Any] = Field(default_factory=dict)


def current_mode() -> IntegrationMode:
    try:
        return IntegrationMode(settings.INTEGRATION_MODE)
    except ValueError:
        return IntegrationMode.SIMULATION


def can_call_live() -> bool:
    return current_mode() in {IntegrationMode.HYBRID, IntegrationMode.LIVE}


def live_failure(provider: str, error: str) -> ProviderCallResult:
    return ProviderCallResult(
        provider=provider,
        live=can_call_live(),
        ok=False,
        status="PROVIDER_FAILED",
        error=error,
    )


def simulation_payment_link(event_id: str, payable_amount: float) -> str:
    token = uuid.uuid4().hex[:10]
    return f"https://pay.rev-recover.ai/pay/{token}?eid={event_id}&amt={int(payable_amount)}"


def normalized_phone(phone: str) -> str:
    return "".join(ch for ch in phone if ch.isdigit())


class PaymentLinkProvider:
    """Creates hosted payment links through Razorpay or Stripe when configured."""

    @classmethod
    def create(cls, event: UnifiedEvent, payable_amount: float) -> ProviderCallResult:
        provider = settings.PAYMENT_LINK_PROVIDER
        if not can_call_live() or provider in {"", "simulation", "mock"}:
            return ProviderCallResult(url=simulation_payment_link(event.event_id, payable_amount))

        if provider == "razorpay":
            result = cls._create_razorpay_link(event, payable_amount)
        elif provider == "stripe":
            result = cls._create_stripe_link(event, payable_amount)
        else:
            result = live_failure(provider, f"Unsupported payment link provider '{provider}'.")

        if result.ok or current_mode() == IntegrationMode.LIVE:
            return result

        fallback_url = simulation_payment_link(event.event_id, payable_amount)
        return ProviderCallResult(
            provider=result.provider,
            live=True,
            ok=True,
            status="SIMULATED_AFTER_PROVIDER_FAILURE",
            external_id=result.external_id,
            url=fallback_url,
            error=result.error,
            raw_response={
                "provider_error": result.model_dump(mode="json"),
                "fallback_url": fallback_url,
            },
        )

    @staticmethod
    def _create_razorpay_link(event: UnifiedEvent, payable_amount: float) -> ProviderCallResult:
        if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
            return live_failure("razorpay", "Missing RAZORPAY_KEY_ID or RAZORPAY_KEY_SECRET.")

        payload = {
            "amount": int(round(payable_amount * 100)),
            "currency": event.financial.currency,
            "accept_partial": False,
            "reference_id": event.event_id,
            "description": event.financial.item_description,
            "customer": {
                "name": event.customer.name,
                "email": event.customer.email or "",
                "contact": normalized_phone(event.customer.phone),
            },
            "notify": {"sms": False, "email": False},
            "notes": {
                "event_id": event.event_id,
                "customer_id": event.customer.customer_id,
                "source": event.source.value,
            },
        }

        try:
            res = requests.post(
                "https://api.razorpay.com/v1/payment_links",
                auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET),
                json=payload,
                timeout=8.0,
            )
            data = res.json() if res.content else {}
            if not res.ok:
                return live_failure("razorpay", data.get("error", {}).get("description", res.text))
            return ProviderCallResult(
                provider="razorpay",
                live=True,
                ok=True,
                status=str(data.get("status", "created")).upper(),
                external_id=data.get("id"),
                url=data.get("short_url") or data.get("url"),
                raw_response=data,
            )
        except Exception as exc:
            return live_failure("razorpay", str(exc))

    @staticmethod
    def _create_stripe_link(event: UnifiedEvent, payable_amount: float) -> ProviderCallResult:
        if not settings.STRIPE_SECRET_KEY:
            return live_failure("stripe", "Missing STRIPE_SECRET_KEY.")

        data = {
            "line_items[0][price_data][currency]": event.financial.currency.lower(),
            "line_items[0][price_data][unit_amount]": str(int(round(payable_amount * 100))),
            "line_items[0][price_data][product_data][name]": event.financial.item_description,
            "line_items[0][quantity]": "1",
            "metadata[event_id]": event.event_id,
            "metadata[customer_id]": event.customer.customer_id,
            "after_completion[type]": "hosted_confirmation",
        }

        try:
            res = requests.post(
                "https://api.stripe.com/v1/payment_links",
                auth=(settings.STRIPE_SECRET_KEY, ""),
                data=data,
                timeout=8.0,
            )
            payload = res.json() if res.content else {}
            if not res.ok:
                err = payload.get("error", {})
                return live_failure("stripe", err.get("message", res.text))
            return ProviderCallResult(
                provider="stripe",
                live=True,
                ok=True,
                status="CREATED",
                external_id=payload.get("id"),
                url=payload.get("url"),
                raw_response=payload,
            )
        except Exception as exc:
            return live_failure("stripe", str(exc))


class MessageProvider:
    """Dispatches recovery messages through Meta WhatsApp Cloud API or Twilio SMS."""

    @classmethod
    def send(cls, to_phone: str, body: str, pay_link: str, sub_channel: str = "WHATSAPP") -> ProviderCallResult:
        provider = settings.MESSAGE_PROVIDER
        if not can_call_live() or provider in {"", "simulation", "mock"}:
            return ProviderCallResult(provider="simulation", status="DELIVERED")

        if provider == "whatsapp":
            result = cls._send_whatsapp(to_phone, body, pay_link)
        elif provider == "twilio":
            result = cls._send_twilio_sms(to_phone, body)
        else:
            result = live_failure(provider, f"Unsupported message provider '{provider}'.")

        if result.ok or current_mode() == IntegrationMode.LIVE:
            return result
        return ProviderCallResult(
            provider=result.provider,
            live=True,
            ok=True,
            status="SIMULATED_AFTER_PROVIDER_FAILURE",
            error=result.error,
            raw_response={"provider_error": result.model_dump(mode="json")},
        )

    @staticmethod
    def _send_whatsapp(to_phone: str, body: str, pay_link: str) -> ProviderCallResult:
        if not settings.WHATSAPP_ACCESS_TOKEN or not settings.WHATSAPP_PHONE_NUMBER_ID:
            return live_failure("whatsapp", "Missing WHATSAPP_ACCESS_TOKEN or WHATSAPP_PHONE_NUMBER_ID.")

        endpoint = (
            f"https://graph.facebook.com/{settings.WHATSAPP_GRAPH_VERSION}/"
            f"{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
        )
        headers = {
            "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        }

        if settings.WHATSAPP_TEMPLATE_NAME:
            payload = {
                "messaging_product": "whatsapp",
                "to": normalized_phone(to_phone),
                "type": "template",
                "template": {
                    "name": settings.WHATSAPP_TEMPLATE_NAME,
                    "language": {"code": settings.WHATSAPP_TEMPLATE_LANGUAGE},
                    "components": [
                        {
                            "type": "body",
                            "parameters": [
                                {"type": "text", "text": body[:900]},
                                {"type": "text", "text": pay_link},
                            ],
                        }
                    ],
                },
            }
        else:
            payload = {
                "messaging_product": "whatsapp",
                "to": normalized_phone(to_phone),
                "type": "text",
                "text": {"preview_url": True, "body": body},
            }

        try:
            res = requests.post(endpoint, headers=headers, json=payload, timeout=8.0)
            data = res.json() if res.content else {}
            if not res.ok:
                err = data.get("error", {})
                return live_failure("whatsapp", err.get("message", res.text))
            message = (data.get("messages") or [{}])[0]
            return ProviderCallResult(
                provider="whatsapp",
                live=True,
                ok=True,
                status="SENT",
                external_id=message.get("id"),
                raw_response=data,
            )
        except Exception as exc:
            return live_failure("whatsapp", str(exc))

    @staticmethod
    def _send_twilio_sms(to_phone: str, body: str) -> ProviderCallResult:
        if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
            return live_failure("twilio_sms", "Missing TWILIO_ACCOUNT_SID or TWILIO_AUTH_TOKEN.")
        if not settings.TWILIO_FROM_NUMBER and not settings.TWILIO_MESSAGING_SERVICE_SID:
            return live_failure("twilio_sms", "Missing TWILIO_FROM_NUMBER or TWILIO_MESSAGING_SERVICE_SID.")

        url = f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Messages.json"
        data = {"To": to_phone, "Body": body}
        if settings.TWILIO_MESSAGING_SERVICE_SID:
            data["MessagingServiceSid"] = settings.TWILIO_MESSAGING_SERVICE_SID
        else:
            data["From"] = settings.TWILIO_FROM_NUMBER

        try:
            res = requests.post(
                url,
                auth=(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN),
                data=data,
                timeout=8.0,
            )
            payload = res.json() if res.content else {}
            if not res.ok:
                return live_failure("twilio_sms", payload.get("message", res.text))
            return ProviderCallResult(
                provider="twilio_sms",
                live=True,
                ok=True,
                status=str(payload.get("status") or "queued").upper(),
                external_id=payload.get("sid"),
                raw_response=payload,
            )
        except Exception as exc:
            return live_failure("twilio_sms", str(exc))


class VoiceProvider:
    """Starts outbound voice calls through Twilio when configured."""

    @classmethod
    def place_call(cls, to_phone: str, opening_text: str) -> ProviderCallResult:
        provider = settings.VOICE_PROVIDER
        if not can_call_live() or provider in {"", "simulation", "mock"}:
            return ProviderCallResult(provider="simulation", status="CALL_SIMULATED")

        if provider != "twilio":
            result = live_failure(provider, f"Unsupported voice provider '{provider}'.")
        else:
            result = cls._place_twilio_call(to_phone, opening_text)

        if result.ok or current_mode() == IntegrationMode.LIVE:
            return result
        return ProviderCallResult(
            provider=result.provider,
            live=True,
            ok=True,
            status="SIMULATED_AFTER_PROVIDER_FAILURE",
            error=result.error,
            raw_response={"provider_error": result.model_dump(mode="json")},
        )

    @staticmethod
    def _place_twilio_call(to_phone: str, opening_text: str) -> ProviderCallResult:
        from_number = settings.TWILIO_VOICE_FROM_NUMBER or settings.TWILIO_FROM_NUMBER
        if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
            return live_failure("twilio_voice", "Missing TWILIO_ACCOUNT_SID or TWILIO_AUTH_TOKEN.")
        if not from_number:
            return live_failure("twilio_voice", "Missing TWILIO_VOICE_FROM_NUMBER or TWILIO_FROM_NUMBER.")

        twiml = (
            '<Response><Say voice="alice">'
            f"{html.escape(opening_text[:1200])}"
            "</Say></Response>"
        )
        data = {"To": to_phone, "From": from_number, "Twiml": twiml}
        if settings.TWILIO_VOICE_STATUS_CALLBACK_URL:
            data["StatusCallback"] = settings.TWILIO_VOICE_STATUS_CALLBACK_URL

        try:
            res = requests.post(
                f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Calls.json",
                auth=(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN),
                data=data,
                timeout=8.0,
            )
            payload = res.json() if res.content else {}
            if not res.ok:
                return live_failure("twilio_voice", payload.get("message", res.text))
            return ProviderCallResult(
                provider="twilio_voice",
                live=True,
                ok=True,
                status=str(payload.get("status") or "queued").upper(),
                external_id=payload.get("sid"),
                raw_response=payload,
            )
        except Exception as exc:
            return live_failure("twilio_voice", str(exc))


class RetryProvider:
    """Hands Tier 0 retry work to a merchant-owned payment retry endpoint."""

    @classmethod
    def submit_retry(cls, event: UnifiedEvent, decision: PolicyDecision, scheduled_at: str) -> ProviderCallResult:
        if not can_call_live() or not settings.RETRY_WEBHOOK_URL:
            return ProviderCallResult(provider="simulation", status="RETRY_SIMULATED")

        headers = {"Content-Type": "application/json"}
        if settings.RETRY_WEBHOOK_API_KEY:
            headers["X-API-Key"] = settings.RETRY_WEBHOOK_API_KEY

        payload = {
            "event": event.model_dump(mode="json"),
            "decision": decision.model_dump(mode="json"),
            "scheduled_at": scheduled_at,
        }

        try:
            res = requests.post(settings.RETRY_WEBHOOK_URL, json=payload, headers=headers, timeout=8.0)
            data = res.json() if res.headers.get("content-type", "").startswith("application/json") else {}
            if not res.ok:
                return live_failure("retry_webhook", data.get("detail", res.text))
            return ProviderCallResult(
                provider="retry_webhook",
                live=True,
                ok=True,
                status="SUBMITTED",
                external_id=str(data.get("retry_id") or data.get("id") or ""),
                raw_response=data,
            )
        except Exception as exc:
            return live_failure("retry_webhook", str(exc))