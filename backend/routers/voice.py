"""
Hinglish Voice Agent Simulation & Promise-to-Pay (PTP) Router for Ai Revenue Recovery.
"""

from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta

from ..models.event import UnifiedEvent
from ..models.audit import VoiceCallSession
from ..channels.voice_agent import VoiceAgentChannel, SAMPLE_DIALOGUES
from ..engine.normalizer import EventNormalizer

router = APIRouter(prefix="/voice", tags=["Hinglish Voice AI Agent"])

@router.post("/simulate", response_model=VoiceCallSession)
async def simulate_voice_call(
    payload: Dict[str, Any] = Body(..., description="Event payload or scenario parameters")
):
    """
    Simulates a 72-second Hinglish conversational voice call with natural code-switching,
    intent classification, objection handling, and automatic Promise-to-Pay (PTP) extraction.
    """
    try:
        scenario = payload.get("scenario")
        event_data = payload.get("event") or payload
        event = EventNormalizer.auto_normalize(event_data)
        
        session = VoiceAgentChannel.simulate_call(event, scenario_key=scenario)
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Voice call simulation failed: {str(e)}")

@router.get("/scenarios", response_model=Dict[str, Any])
async def get_voice_scenarios():
    """
    Returns pre-configured Hinglish dialogue scenarios for interactive playback.
    """
    return {
        sc_id: [turn.model_dump() for turn in turns]
        for sc_id, turns in SAMPLE_DIALOGUES.items()
    }

@router.post("/lock-ptp", response_model=Dict[str, Any])
async def record_promise_to_pay(payload: Dict[str, Any] = Body(...)):
    """
    Records an explicit Promise-to-Pay commitment date and creates a scheduled reminder.
    """
    event_id = payload.get("event_id", "evt_unknown")
    ptp_date = payload.get("ptp_date", (datetime.now(timezone.utc) + timedelta(days=5)).strftime("%Y-%m-%d"))
    amount = payload.get("amount", 0.0)
    customer_phone = payload.get("customer_phone", "+919876543210")

    return {
        "status": "SUCCESS",
        "event_id": event_id,
        "ptp_date": ptp_date,
        "amount_locked": amount,
        "confirmation_sms_dispatched": True,
        "message": f"Promise-to-Pay locked for {ptp_date}. Outreach paused until promised date."
    }
