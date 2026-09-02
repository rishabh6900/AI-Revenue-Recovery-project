"""
Event Normalizer Engine for Ai Revenue Recovery.
Normalizes heterogeneous inputs from 4 distinct revenue-loss triggers into a UnifiedEvent schema.
"""

from typing import Union, Dict, Any, Optional
from datetime import datetime, timezone
import uuid

from ..models.event import (
    UnifiedEvent,
    EventSource,
    CustomerProfile,
    CustomerTier,
    FinancialPayload,
    DiagnosticContext,
    RawPaymentGatewayPayload,
    RawCheckoutPayload,
    RawMandatePayload,
    RawInvoicePayload
)

class EventNormalizer:
    """
    Standardizes inputs from payment gateways, cart telemetry,
    recurring subscription mandate engines, and B2B accounting systems.
    """

    @staticmethod
    def normalize_payment_gateway(payload: Union[RawPaymentGatewayPayload, Dict[str, Any]]) -> UnifiedEvent:
        if isinstance(payload, dict):
            payload = RawPaymentGatewayPayload(**payload)

        # Handle amount (convert paisa/cents to INR if provided in paisa)
        amount = payload.amount
        if amount is None and payload.amount_in_paisa is not None:
            amount = payload.amount_in_paisa / 100.0
        elif amount is None:
            amount = 1999.0

        # Derive customer tier based on amount or explicit customer history
        tier = CustomerTier.VIP if amount >= 10000 else (CustomerTier.REGULAR if amount >= 1500 else CustomerTier.NEW)

        customer = CustomerProfile(
            customer_id=payload.customer_id or f"cust_{uuid.uuid4().hex[:6]}",
            name=payload.customer_name or "Online Customer",
            phone=payload.customer_phone or "+919876543210",
            email=payload.customer_email or "customer@example.in",
            tier=tier,
            risk_score=0.08 if tier == CustomerTier.VIP else 0.15,
            preferred_language="hinglish",
            prior_ltv=amount * 2.5
        )

        financial = FinancialPayload(
            amount=amount,
            currency=payload.currency,
            item_description=f"Payment via {payload.gateway.capitalize()}",
            payment_method=(payload.payment_method or "CARD").upper()
        )

        diagnostic_context = DiagnosticContext(
            gateway_error_code=payload.error_code or "ISSUER_DOWN",
            gateway_raw_message=payload.error_description or "Payment gateway processing error",
            http_status=payload.http_status or 500,
            checkout_duration_sec=90,
            last_ui_element="submit_payment_button"
        )

        return UnifiedEvent(
            event_id=f"evt_pay_{uuid.uuid4().hex[:8]}",
            source=EventSource.PAYMENT_GATEWAY,
            timestamp=payload.created_at or datetime.now(timezone.utc),
            customer=customer,
            financial=financial,
            diagnostic_context=diagnostic_context,
            metadata={"gateway": payload.gateway, "order_id": payload.order_id, "payment_id": payload.payment_id}
        )

    @staticmethod
    def normalize_checkout_abandonment(payload: Union[RawCheckoutPayload, Dict[str, Any]]) -> UnifiedEvent:
        if isinstance(payload, dict):
            payload = RawCheckoutPayload(**payload)

        amount = payload.cart_total
        tier = CustomerTier(payload.customer_tier) if payload.customer_tier in CustomerTier._value2member_map_ else (
            CustomerTier.VIP if amount >= 10000 else CustomerTier.REGULAR
        )

        customer = CustomerProfile(
            customer_id=payload.customer_id or f"cust_{uuid.uuid4().hex[:6]}",
            name=payload.customer_name or "Shopper",
            phone=payload.customer_phone or "+919811223344",
            email="shopper@example.in",
            tier=tier,
            risk_score=0.10,
            preferred_language=payload.preferred_language or "hinglish",
            prior_ltv=amount * 1.8
        )

        item_desc = "Shopping Cart Items"
        if payload.cart_items:
            first_item = payload.cart_items[0].get("name", "Product")
            count = len(payload.cart_items)
            item_desc = f"{first_item} + {count - 1} other items" if count > 1 else first_item

        financial = FinancialPayload(
            amount=amount,
            currency="INR",
            item_description=item_desc,
            payment_method="CHECKOUT_PENDING"
        )

        diagnostic_context = DiagnosticContext(
            gateway_error_code=None,
            gateway_raw_message="Abandoned checkout session detected",
            checkout_duration_sec=payload.time_spent_seconds,
            last_ui_element=payload.last_action,
            coupon_attempts=1 if payload.coupon_tried else 0,
            shipping_pincode=payload.shipping_pincode
        )

        return UnifiedEvent(
            event_id=f"evt_cart_{uuid.uuid4().hex[:8]}",
            source=EventSource.CHECKOUT_ABANDONMENT,
            timestamp=datetime.now(timezone.utc),
            customer=customer,
            financial=financial,
            diagnostic_context=diagnostic_context,
            metadata={
                "session_id": payload.session_id,
                "coupon_tried": payload.coupon_tried,
                "coupon_status": payload.coupon_status,
                "cart_items_count": len(payload.cart_items)
            }
        )

    @staticmethod
    def normalize_mandate_failure(payload: Union[RawMandatePayload, Dict[str, Any]]) -> UnifiedEvent:
        if isinstance(payload, dict):
            payload = RawMandatePayload(**payload)

        customer = CustomerProfile(
            customer_id=payload.customer_id,
            name=payload.customer_name,
            phone=payload.customer_phone,
            tier=CustomerTier.VIP if payload.amount >= 5000 else CustomerTier.REGULAR,
            preferred_language="hinglish"
        )

        financial = FinancialPayload(
            amount=payload.amount,
            currency="INR",
            item_description=f"Subscription: {payload.plan_name}",
            payment_method=payload.mandate_type
        )

        diagnostic_context = DiagnosticContext(
            gateway_error_code=payload.failure_code,
            gateway_raw_message=payload.failure_reason,
            mandate_retry_count=payload.consecutive_failures
        )

        return UnifiedEvent(
            event_id=f"evt_sub_{uuid.uuid4().hex[:8]}",
            source=EventSource.SUBSCRIPTION_MANDATE,
            timestamp=datetime.now(timezone.utc),
            customer=customer,
            financial=financial,
            diagnostic_context=diagnostic_context,
            metadata={
                "subscription_id": payload.subscription_id,
                "mandate_type": payload.mandate_type,
                "bank_ifsc": payload.bank_ifsc
            }
        )

    @staticmethod
    def normalize_b2b_invoice(payload: Union[RawInvoicePayload, Dict[str, Any]]) -> UnifiedEvent:
        if isinstance(payload, dict):
            payload = RawInvoicePayload(**payload)

        customer = CustomerProfile(
            customer_id=f"corp_{payload.corporate_client_name.lower().replace(' ', '_')}",
            name=payload.contact_person,
            phone=payload.contact_phone,
            email=payload.contact_email,
            tier=CustomerTier.CORPORATE,
            preferred_language="english"
        )

        financial = FinancialPayload(
            amount=payload.invoice_amount,
            currency="INR",
            item_description=f"Corporate Invoice #{payload.invoice_number}",
            payment_method="NEFT_RTGS",
            invoice_id=payload.invoice_number,
            due_date=payload.due_date,
            days_past_due=payload.days_past_due
        )

        diagnostic_context = DiagnosticContext(
            gateway_error_code="INVOICE_OVERDUE",
            gateway_raw_message=f"Invoice overdue by {payload.days_past_due} days. Terms: {payload.payment_terms}"
        )

        return UnifiedEvent(
            event_id=f"evt_inv_{uuid.uuid4().hex[:8]}",
            source=EventSource.B2B_INVOICE,
            timestamp=datetime.now(timezone.utc),
            customer=customer,
            financial=financial,
            diagnostic_context=diagnostic_context,
            metadata={
                "invoice_number": payload.invoice_number,
                "corporate_client": payload.corporate_client_name,
                "terms": payload.payment_terms
            }
        )

    @classmethod
    def auto_normalize(cls, raw_data: Dict[str, Any]) -> UnifiedEvent:
        """Automatically detects source and normalizes the payload."""
        if "invoice_number" in raw_data or raw_data.get("source") == EventSource.B2B_INVOICE:
            return cls.normalize_b2b_invoice(raw_data)
        elif "subscription_id" in raw_data or raw_data.get("source") == EventSource.SUBSCRIPTION_MANDATE:
            return cls.normalize_mandate_failure(raw_data)
        elif "cart_total" in raw_data or "cart_items" in raw_data or raw_data.get("source") == EventSource.CHECKOUT_ABANDONMENT:
            return cls.normalize_checkout_abandonment(raw_data)
        elif "gateway" in raw_data or "payment_id" in raw_data or "amount_in_paisa" in raw_data or raw_data.get("source") == EventSource.PAYMENT_GATEWAY:
            return cls.normalize_payment_gateway(raw_data)
        elif "event_id" in raw_data and "customer" in raw_data:
            # Already a UnifiedEvent format
            return UnifiedEvent(**raw_data)
        else:
            # Default fallback to payment gateway
            return cls.normalize_payment_gateway(raw_data)
