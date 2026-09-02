"""
Tier 1: Intelligent Message & 1-Click Pay Link Dispatcher for Ai Revenue Recovery.
Generates provider-backed payment URLs and sends recovery messages through
WhatsApp Cloud API or Twilio SMS when live integrations are configured.
"""

from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field
import random

from ..config import settings
from ..integrations.providers import MessageProvider, PaymentLinkProvider, simulation_payment_link
from ..models.event import UnifiedEvent
from ..models.policy import PolicyDecision


class MessageExecutionResult(BaseModel):
    event_id: str
    channel: str = "TIER_1_MESSAGE_LINK"
    sub_channel: str = "WHATSAPP"  # WHATSAPP or SMS
    recipient_phone: str
    recipient_name: str
    cost_inr: float = 0.75
    dynamic_pay_url: str
    original_amount: float
    discount_pct: float = 0.0
    payable_amount: float
    recommended_payment_method: str = "UPI_1TAP"
    message_content: str
    delivery_status: str = "DELIVERED"
    conversion_outcome: str = "RECOVERED"  # RECOVERED, LINK_DISPATCHED, EXPIRED_ESCALATE, PROVIDER_FAILED
    recovered_amount: float = 0.0
    payment_provider: str = "simulation"
    payment_provider_status: str = "SIMULATED"
    payment_provider_link_id: Optional[str] = None
    message_provider: str = "simulation"
    message_provider_status: str = "DELIVERED"
    message_provider_message_id: Optional[str] = None
    provider_error: Optional[str] = None
    dispatched_live: bool = False
    dispatched_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MessageChannel:
    """
    Tier 1 Executor: Dynamic WhatsApp & SMS with tokenized 1-click links.
    """

    @classmethod
    def generate_tokenized_pay_link(cls, event_id: str, payable_amount: float) -> str:
        return simulation_payment_link(event_id, payable_amount)

    @classmethod
    def compose_message(
        cls,
        customer_name: str,
        item_description: str,
        payable_amount: float,
        discount_pct: float,
        pay_link: str,
        language: str = "hinglish"
    ) -> str:
        first_name = customer_name.split()[0] if customer_name else "Friend"

        if discount_pct > 0:
            if language == "hinglish":
                return (
                    f"Namaste {first_name}! Aapka cart for *{item_description}* complete nahi ho paya. "
                    f"Special *{discount_pct:.0f}% OFF* apply kar diya gaya hai.\n\n"
                    f"New Payable Amount: INR {payable_amount:,.2f}\n"
                    f"Complete your order in 1-tap UPI: {pay_link}\n\n"
                    f"Valid for next 30 minutes only."
                )
            return (
                f"Hello {first_name}, your checkout for *{item_description}* was interrupted. "
                f"We've applied an exclusive *{discount_pct:.0f}% discount* for you.\n\n"
                f"Final Amount: INR {payable_amount:,.2f}\n"
                f"Instant 1-Click Pay: {pay_link}\n"
                f"Offer valid for 30 minutes."
            )

        if language == "hinglish":
            return (
                f"Hi {first_name}! Bank switch timeout ki wajah se aapka payment fail ho gaya tha. "
                f"Aapka order reserve rakha gaya hai.\n\n"
                f"Amount: INR {payable_amount:,.2f}\n"
                f"Tap here to retry instantly via UPI/GPay: {pay_link}"
            )
        return (
            f"Hi {first_name}, your transaction of INR {payable_amount:,.2f} for *{item_description}* "
            f"had a temporary bank glitch. Your cart is reserved.\n\n"
            f"Complete securely with 1-tap UPI: {pay_link}"
        )

    @classmethod
    def execute(
        cls,
        event: UnifiedEvent,
        decision: PolicyDecision,
        sub_channel: str = "WHATSAPP",
        simulate_immediate_capture: bool = True
    ) -> MessageExecutionResult:
        effective_sub_channel = "SMS" if settings.MESSAGE_PROVIDER == "twilio" else sub_channel
        original_amount = event.financial.amount
        discount_pct = decision.discount_pct
        payable_amount = original_amount * (1.0 - (discount_pct / 100.0))

        payment_result = PaymentLinkProvider.create(event, payable_amount)
        pay_link = payment_result.url or cls.generate_tokenized_pay_link(event.event_id, payable_amount)

        lang = event.customer.preferred_language or "hinglish"
        msg_text = cls.compose_message(
            customer_name=event.customer.name,
            item_description=event.financial.item_description,
            payable_amount=payable_amount,
            discount_pct=discount_pct,
            pay_link=pay_link,
            language=lang
        )

        delivery_result = MessageProvider.send(
            to_phone=event.customer.phone,
            body=msg_text,
            pay_link=pay_link,
            sub_channel=effective_sub_channel,
        )

        cost = settings.COST_TIER_1_WHATSAPP if effective_sub_channel == "WHATSAPP" else settings.COST_TIER_1_SMS
        provider_error = payment_result.error or delivery_result.error
        live_attempted = payment_result.live or delivery_result.live

        if not payment_result.ok or not delivery_result.ok:
            outcome = "PROVIDER_FAILED"
            recovered_amount = 0.0
        elif live_attempted:
            outcome = "LINK_DISPATCHED"
            recovered_amount = 0.0
        else:
            prob = 0.72 if discount_pct > 0 else 0.61
            recovered = random.random() < prob if simulate_immediate_capture else False
            outcome = "RECOVERED" if recovered else "EXPIRED_ESCALATE"
            recovered_amount = payable_amount if recovered else 0.0

        return MessageExecutionResult(
            event_id=event.event_id,
            sub_channel=effective_sub_channel,
            recipient_phone=event.customer.phone,
            recipient_name=event.customer.name,
            cost_inr=cost,
            dynamic_pay_url=pay_link,
            original_amount=original_amount,
            discount_pct=discount_pct,
            payable_amount=payable_amount,
            recommended_payment_method="UPI_1TAP",
            message_content=msg_text,
            delivery_status=delivery_result.status,
            conversion_outcome=outcome,
            recovered_amount=recovered_amount,
            payment_provider=payment_result.provider,
            payment_provider_status=payment_result.status,
            payment_provider_link_id=payment_result.external_id,
            message_provider=delivery_result.provider,
            message_provider_status=delivery_result.status,
            message_provider_message_id=delivery_result.external_id,
            provider_error=provider_error,
            dispatched_live=live_attempted,
        )