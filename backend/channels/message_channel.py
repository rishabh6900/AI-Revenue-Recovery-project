"""
Tier 1: Intelligent Message & 1-Click Pay Link Dispatcher for RevRecover-AI.
Generates tokenized payment URLs, smart payment method fallbacks (Card -> UPI 1-Tap), and dynamic micro-discounts.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, Field
import uuid
import random

from ..config import settings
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
    conversion_outcome: str = "RECOVERED"  # "RECOVERED", "LINK_OPENED", "EXPIRED_ESCALATE"
    recovered_amount: float = 0.0
    dispatched_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MessageChannel:
    """
    Tier 1 Executor: Dynamic WhatsApp & SMS with tokenized 1-click links.
    """

    @classmethod
    def generate_tokenized_pay_link(cls, event_id: str, payable_amount: float) -> str:
        token = uuid.uuid4().hex[:10]
        return f"https://pay.rev-recover.ai/pay/{token}?eid={event_id}&amt={int(payable_amount)}"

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
                    f"Namaste {first_name}! 👋 Aapka cart for *{item_description}* complete nahi ho paya. "
                    f"Special *{discount_pct:.0f}% OFF* apply kar diya gaya hai! 🎉\n\n"
                    f"💳 New Payable Amount: *₹{payable_amount:,.2f}*\n"
                    f"👉 Complete your order in 1-tap UPI: {pay_link}\n\n"
                    f"⏳ *Valid for next 30 minutes only!*"
                )
            else:
                return (
                    f"Hello {first_name}, your checkout for *{item_description}* was interrupted. "
                    f"We've applied an exclusive *{discount_pct:.0f}% discount* for you!\n\n"
                    f"💳 Final Amount: *₹{payable_amount:,.2f}*\n"
                    f"👉 Instant 1-Click Pay: {pay_link}\n"
                    f"⏳ Offer valid for 30 minutes."
                )
        else:
            if language == "hinglish":
                return (
                    f"Hi {first_name}! ⚠️ Bank switch timeout ki wajah se aapka payment fail ho gaya tha. "
                    f"Aapka order reserve rakha gaya hai.\n\n"
                    f"💰 Amount: *₹{payable_amount:,.2f}*\n"
                    f"👉 Tap here to retry instantly via UPI/GPay (no re-entering card): {pay_link}"
                )
            else:
                return (
                    f"Hi {first_name}, your transaction of *₹{payable_amount:,.2f}* for *{item_description}* had a temporary bank glitch. "
                    f"Your cart is reserved.\n\n"
                    f"👉 Complete securely with 1-tap UPI: {pay_link}"
                )

    @classmethod
    def execute(
        cls,
        event: UnifiedEvent,
        decision: PolicyDecision,
        sub_channel: str = "WHATSAPP",
        simulate_immediate_capture: bool = True
    ) -> MessageExecutionResult:
        original_amount = event.financial.amount
        discount_pct = decision.discount_pct
        payable_amount = original_amount * (1.0 - (discount_pct / 100.0))
        
        pay_link = cls.generate_tokenized_pay_link(event.event_id, payable_amount)
        cost = settings.COST_TIER_1_WHATSAPP if sub_channel == "WHATSAPP" else settings.COST_TIER_1_SMS
        
        lang = event.customer.preferred_language or "hinglish"
        msg_text = cls.compose_message(
            customer_name=event.customer.name,
            item_description=event.financial.item_description,
            payable_amount=payable_amount,
            discount_pct=discount_pct,
            pay_link=pay_link,
            language=lang
        )

        # Simulation conversion rate: WhatsApp 1-click links convert at ~68% with discounts
        prob = 0.72 if discount_pct > 0 else 0.61
        recovered = False
        if simulate_immediate_capture:
            recovered = random.random() < prob

        outcome = "RECOVERED" if recovered else "EXPIRED_ESCALATE"
        recovered_amount = payable_amount if recovered else 0.0

        return MessageExecutionResult(
            event_id=event.event_id,
            sub_channel=sub_channel,
            recipient_phone=event.customer.phone,
            recipient_name=event.customer.name,
            cost_inr=cost,
            dynamic_pay_url=pay_link,
            original_amount=original_amount,
            discount_pct=discount_pct,
            payable_amount=payable_amount,
            recommended_payment_method="UPI_1TAP",
            message_content=msg_text,
            delivery_status="DELIVERED",
            conversion_outcome=outcome,
            recovered_amount=recovered_amount
        )
