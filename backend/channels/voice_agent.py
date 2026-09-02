"""
Tier 2: Conversational Hinglish AI Voice Agent & Promise-to-Pay (PTP) Tracker.
Simulates natural Hindi-English code-switching, objection resolution, and PTP slot extraction for high-value carts and B2B receivables.
"""

from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, Field
import uuid
import random

from ..config import settings
from ..integrations.providers import VoiceProvider
from ..models.event import UnifiedEvent
from ..models.audit import VoiceCallSession, VoiceTurn
from ..models.policy import PolicyDecision

class VoiceExecutionResult(BaseModel):
    event_id: str
    channel: str = "TIER_2_VOICE_CALL"
    call_id: str
    cost_inr: float = 3.50
    session: VoiceCallSession
    ptp_locked: bool = True
    ptp_date: Optional[str] = None
    conversion_outcome: str = "PTP_LOCKED"
    recovered_amount: float = 0.0
    execution_message: str
    voice_provider: str = "simulation"
    voice_provider_call_id: Optional[str] = None
    provider_status: str = "CALL_SIMULATED"
    provider_error: Optional[str] = None
    dispatched_live: bool = False

# Curated dialogue scenarios for realistic live judge demo
SAMPLE_DIALOGUES = {
    "SALARY_DELAY": [
        VoiceTurn(
            speaker="agent",
            text="Namaste Aarav ji! Main Ai Revenue Recovery concierge team se Priya bol rahi hoon. Aapka Cloud Pro subscription renew hone mein payment issue aa gaya tha. Kya main aapki help kar sakti hoon?",
            translation_en="Hello Aarav! I am Priya from the Ai Revenue Recovery team. There was an issue renewing your Cloud Pro subscription. How may I assist you?",
            sentiment="POSITIVE",
            timestamp_offset_sec=0.0
        ),
        VoiceTurn(
            speaker="customer",
            text="Haan Priya ji, actually mera salary credit is Friday ko hone wala hai, toh tab tak balance thoda tight hai.",
            translation_en="Yes Priya, actually my salary will be credited this Friday, so balance is a bit tight until then.",
            sentiment="OBJECTION",
            intent="OBJECTION_SALARY",
            timestamp_offset_sec=4.5
        ),
        VoiceTurn(
            speaker="agent",
            text="Bilkul samajh sakti hoon Aarav ji! Main aapka subscription pause kar deti hoon bina kisi penalty ke. Kya hum Friday, 28 August subah 10 baje debit retry schedule kar dein?",
            translation_en="I completely understand Aarav! I will hold your subscription without any penalties. Shall we schedule the retry for Friday, August 28th at 10 AM?",
            sentiment="COOPERATIVE",
            intent="PROPOSE_PTP",
            timestamp_offset_sec=9.8
        ),
        VoiceTurn(
            speaker="customer",
            text="Haan perfect! Friday 10 AM ko kar lijiye. Main account mein funds ready rakhunga. Thank you!",
            translation_en="Yes perfect! Please do it Friday 10 AM. I will keep funds ready in the account. Thank you!",
            sentiment="POSITIVE",
            intent="CONFIRM_PTP",
            timestamp_offset_sec=16.2
        ),
        VoiceTurn(
            speaker="agent",
            text="Thank you Aarav ji! Maine Friday ka Promise-to-Pay lock kar diya hai. Confirmation SMS aapke number par bhej diya gaya hai. Have a wonderful day!",
            translation_en="Thank you Aarav! I have locked in Friday's Promise-to-Pay. A confirmation SMS has been sent to your number. Have a wonderful day!",
            sentiment="POSITIVE",
            intent="CLOSE_CALL",
            timestamp_offset_sec=21.0
        )
    ],
    "HIGH_VALUE_CART": [
        VoiceTurn(
            speaker="agent",
            text="Namaste Vikram ji! Ai Revenue Recovery premium assistance se Neha baat kar rahi hoon. Maine dekha aapka Apple MacBook order checkout mein interrupt ho gaya tha.",
            translation_en="Hello Vikram! This is Neha from Ai Revenue Recovery premium assistance. I noticed your Apple MacBook checkout was interrupted.",
            sentiment="POSITIVE",
            timestamp_offset_sec=0.0
        ),
        VoiceTurn(
            speaker="customer",
            text="Haan, actually mujhe delivery date confirm nahi ho rahi thi aur payment mein 3DS OTP nahi aaya.",
            translation_en="Yes, actually I was unsure about delivery date and the 3DS OTP did not arrive during payment.",
            sentiment="OBJECTION",
            intent="TECH_ISSUE",
            timestamp_offset_sec=4.8
        ),
        VoiceTurn(
            speaker="agent",
            text="Main aapke pincode par express 24-hour delivery guarantee karti hoon Vikram ji! Aur main aapke WhatsApp par instant 1-tap UPI link share kar rahi hoon with ₹1,000 instant discount.",
            translation_en="I guarantee express 24-hour delivery to your pincode Vikram! And I am sharing an instant 1-tap UPI link with a ₹1,000 discount to your WhatsApp.",
            sentiment="POSITIVE",
            intent="SOLVE_FRICTION",
            timestamp_offset_sec=10.5
        ),
        VoiceTurn(
            speaker="customer",
            text="Great! Link bhej dijiye, main abhi complete karta hoon.",
            translation_en="Great! Send the link, I will complete it right away.",
            sentiment="POSITIVE",
            intent="INSTANT_PAY_PROMISE",
            timestamp_offset_sec=17.0
        )
    ],
    "B2B_INVOICE": [
        VoiceTurn(
            speaker="agent",
            text="Good afternoon Mr. Mehta. Calling from Financial Accounts at Ai Revenue Recovery. Touching base regarding Invoice #INV-8821 for ₹1,25,000 which was due on the 15th.",
            translation_en="Good afternoon Mr. Mehta. Calling from Financial Accounts regarding Invoice #INV-8821 for ₹1,25,000 due on the 15th.",
            sentiment="NEUTRAL",
            timestamp_offset_sec=0.0
        ),
        VoiceTurn(
            speaker="customer",
            text="Hello. Yes, our audit cycle was delayed this month. The CFO has approved the release for next Tuesday.",
            translation_en="Hello. Yes, our audit cycle was delayed this month. The CFO has approved the release for next Tuesday.",
            sentiment="COOPERATIVE",
            intent="OBJECTION_AUDIT_CYCLE",
            timestamp_offset_sec=5.2
        ),
        VoiceTurn(
            speaker="agent",
            text="Understood Mr. Mehta. I have recorded a formal Promise-to-Pay for Tuesday the 25th and placed a temporary hold on finance charges. We appreciate your partnership.",
            translation_en="Understood Mr. Mehta. I have recorded a formal Promise-to-Pay for Tuesday the 25th and placed a hold on finance charges.",
            sentiment="POSITIVE",
            intent="CONFIRM_PTP",
            timestamp_offset_sec=11.0
        )
    ]
}

class VoiceAgentChannel:
    """
    Tier 2 Executor: Hinglish Conversational Voice Agent.
    """

    @classmethod
    def simulate_call(
        cls,
        event: UnifiedEvent,
        scenario_key: Optional[str] = None
    ) -> VoiceCallSession:
        amount = event.financial.amount
        name = event.customer.name
        phone = event.customer.phone
        
        # Select scenario
        if scenario_key and scenario_key in SAMPLE_DIALOGUES:
            turns = SAMPLE_DIALOGUES[scenario_key]
        elif event.financial.invoice_id or amount > 50000:
            turns = SAMPLE_DIALOGUES["B2B_INVOICE"]
        elif amount > 10000:
            turns = SAMPLE_DIALOGUES["HIGH_VALUE_CART"]
        else:
            turns = SAMPLE_DIALOGUES["SALARY_DELAY"]

        # Calculate PTP date (5 days from today)
        ptp_target = (datetime.now(timezone.utc) + timedelta(days=5)).strftime("%Y-%m-%d (Friday, 10:00 AM IST)")
        
        return VoiceCallSession(
            call_id=f"call_{uuid.uuid4().hex[:8]}",
            event_id=event.event_id,
            customer_name=name,
            phone=phone,
            ticket_size=amount,
            status="COMPLETED",
            duration_seconds=72,
            dialogue_turns=turns,
            ptp_date=ptp_target,
            ptp_amount=amount,
            outcome="PTP_LOCKED",
            sentiment_score=0.88,
            audio_url="/api/voice/audio/sample_hinglish_ptp.mp3",
            recorded_at=datetime.now(timezone.utc)
        )

    @classmethod
    def execute(
        cls,
        event: UnifiedEvent,
        decision: PolicyDecision,
        simulate_immediate_capture: bool = True
    ) -> VoiceExecutionResult:
        session = cls.simulate_call(event)
        cost = settings.COST_TIER_2_DEFAULT_CALL
        opening_text = session.dialogue_turns[0].text if session.dialogue_turns else "Hello, this is RevRecover calling about your payment."
        provider_result = VoiceProvider.place_call(event.customer.phone, opening_text)

        if not provider_result.ok:
            outcome = "PROVIDER_FAILED"
            recovered = False
            recovered_amount = 0.0
            ptp_date = None
        elif provider_result.live:
            outcome = "CALL_INITIATED"
            recovered = False
            recovered_amount = 0.0
            ptp_date = None
        else:
            # Voice has highest conversion on high tickets: ~80% PTP locked / recovered
            prob = 0.82
            recovered = random.random() < prob if simulate_immediate_capture else False
            outcome = "PTP_LOCKED" if recovered else "REFUSAL"
            recovered_amount = event.financial.amount if recovered else 0.0
            ptp_date = session.ptp_date if recovered else None

        msg = (
            f"Voice AI Agent {'initiated' if provider_result.live else 'simulated'} 72s Hinglish call with {event.customer.name}. "
            f"Provider status: {provider_result.status}."
        )

        return VoiceExecutionResult(
            event_id=event.event_id,
            call_id=provider_result.external_id or session.call_id,
            cost_inr=cost,
            session=session,
            ptp_locked=recovered,
            ptp_date=ptp_date,
            conversion_outcome=outcome,
            recovered_amount=recovered_amount,
            execution_message=msg,
            voice_provider=provider_result.provider,
            voice_provider_call_id=provider_result.external_id,
            provider_status=provider_result.status,
            provider_error=provider_result.error,
            dispatched_live=provider_result.live,
        )
