"""
Audit log, attribution, analytics metrics, and voice session models for Ai Revenue Recovery.
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from pydantic import BaseModel, Field
import uuid

class AttributionTier(str, Enum):
    DIRECT_LINK = "DIRECT_LINK"
    DIRECT_VOICE = "DIRECT_VOICE"
    ASSISTED_RETRY = "ASSISTED_RETRY"
    PTP_SETTLED = "PTP_SETTLED"
    UNRECOVERED = "UNRECOVERED"
    SUPPRESSED = "SUPPRESSED"

class VoiceTurn(BaseModel):
    speaker: str  # "agent" or "customer"
    text: str
    translation_en: Optional[str] = None
    sentiment: str = "NEUTRAL"  # POSITIVE, NEUTRAL, OBJECTION, FRUSTRATED, COOPERATIVE
    intent: Optional[str] = None  # OBJECTION_SALARY, OBJECTION_PRICE, CONFIRM_PTP, TECH_ISSUE
    timestamp_offset_sec: float = 0.0

class VoiceCallSession(BaseModel):
    call_id: str = Field(default_factory=lambda: f"call_{uuid.uuid4().hex[:8]}")
    event_id: str
    customer_name: str
    phone: str
    ticket_size: float
    status: str = "COMPLETED"  # IN_PROGRESS, COMPLETED, NO_ANSWER, PTP_LOCKED
    duration_seconds: int = 75
    dialogue_turns: List[VoiceTurn] = Field(default_factory=list)
    ptp_date: Optional[str] = None
    ptp_amount: Optional[float] = None
    outcome: str = "PTP_LOCKED"  # PTP_LOCKED, INSTANT_PAY, REFUSAL, UNREACHABLE
    sentiment_score: float = 0.85
    audio_url: Optional[str] = None
    recorded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AuditLogEntry(BaseModel):
    entry_id: str = Field(default_factory=lambda: f"aud_{uuid.uuid4().hex[:8]}")
    event_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    event_source: str
    customer_id: str
    customer_name: str
    amount_at_risk: float
    amount_recovered: float = 0.0
    root_cause: str
    matched_policy_id: str
    channel_used: str
    cost_inr: float = 0.0
    status: str = "RECOVERED"  # RECOVERED, ESCALATED, IN_PROGRESS, SUPPRESSED, ABORTED
    attribution_tier: AttributionTier = AttributionTier.DIRECT_LINK
    ptp_date: Optional[str] = None
    audit_hash: str = ""
    execution_log: List[str] = Field(default_factory=list)

class MetricSummary(BaseModel):
    total_events_ingested: int = 0
    total_revenue_at_risk: float = 0.0
    total_revenue_recovered: float = 0.0
    gross_recovery_rate_pct: float = 0.0
    total_outreach_cost: float = 0.0
    net_recovery_roi_multiple: float = 0.0
    tier_0_recovered: float = 0.0
    tier_1_recovered: float = 0.0
    tier_2_recovered: float = 0.0
    mttr_minutes: float = 14.5
    active_ptp_count: int = 0
    suppressed_events_count: int = 0
    channel_breakdown: Dict[str, Dict[str, float]] = Field(default_factory=dict)
    root_cause_breakdown: Dict[str, int] = Field(default_factory=dict)

class BatchSimulationResult(BaseModel):
    simulation_id: str = Field(default_factory=lambda: f"sim_{uuid.uuid4().hex[:8]}")
    total_events_simulated: int = 1000
    summary: MetricSummary
    distribution_by_trigger: Dict[str, int] = Field(default_factory=dict)
    distribution_by_channel: Dict[str, int] = Field(default_factory=dict)
    events_sample: List[AuditLogEntry] = Field(default_factory=list)
    completed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    duration_seconds: float = 1.85
