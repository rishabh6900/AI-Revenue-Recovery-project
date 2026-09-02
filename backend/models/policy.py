"""
Policy and Guardrail models for Ai Revenue Recovery.
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from pydantic import BaseModel, Field

from .event import CustomerTier
from .diagnosis import RootCauseCategory

class ChannelTier(str, Enum):
    TIER_0_SILENT_RETRY = "TIER_0_SILENT_RETRY"
    TIER_1_MESSAGE_LINK = "TIER_1_MESSAGE_LINK"
    TIER_2_VOICE_CALL = "TIER_2_VOICE_CALL"
    SUPPRESSED_NO_ACTION = "SUPPRESSED_NO_ACTION"

class ActionStrategy(str, Enum):
    SILENT_BACKEND_RETRY = "SILENT_BACKEND_RETRY"
    SALARY_CYCLE_RETRY = "SALARY_CYCLE_RETRY"
    INSTANT_1CLICK_LINK = "INSTANT_1CLICK_LINK"
    MANDATE_UPDATE_LINK = "MANDATE_UPDATE_LINK"
    DYNAMIC_MICRO_DISCOUNT = "DYNAMIC_MICRO_DISCOUNT"
    EMPATHETIC_VOICE_OUTREACH = "EMPATHETIC_VOICE_OUTREACH"
    VOICE_NEGOTIATION_PTP = "VOICE_NEGOTIATION_PTP"
    B2B_RECEIVABLES_CHASER = "B2B_RECEIVABLES_CHASER"
    HUMAN_ESCALATION = "HUMAN_ESCALATION"
    SUPPRESS_HALT = "SUPPRESS_HALT"

class PolicyRule(BaseModel):
    policy_id: str
    name: str
    trigger_category: str
    root_causes: List[RootCauseCategory]
    target_tiers: List[CustomerTier]
    min_amount: float = 0.0
    max_amount: Optional[float] = None
    primary_action: ActionStrategy
    channel_tier: ChannelTier
    cooldown_minutes: int = 45
    max_attempts: int = 2
    escalation_policy_id: Optional[str] = None
    stop_condition: str
    is_active: bool = True
    discount_allowed_pct: float = 0.0

class GuardrailCheckResult(BaseModel):
    passed: bool = True
    dnd_active: bool = False
    dnd_scheduled_for: Optional[datetime] = None
    fatigue_limit_hit: bool = False
    suppression_active: bool = False
    economic_viability_passed: bool = True
    halt_reason: Optional[str] = None
    applied_rules: List[str] = Field(default_factory=list)

class PolicyDecision(BaseModel):
    event_id: str
    matched_policy_id: str
    policy_name: str
    action_strategy: ActionStrategy
    channel_tier: ChannelTier
    guardrails: GuardrailCheckResult
    execution_delay_seconds: int = 0
    scheduled_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    discount_pct: float = 0.0
    recommended_template: Optional[str] = None
    explanation: str
    cost_estimate_inr: float = 0.0

class EscalationState(BaseModel):
    event_id: str
    current_attempt: int = 1
    max_attempts: int = 3
    channel_history: List[ChannelTier] = Field(default_factory=list)
    current_tier: ChannelTier = ChannelTier.TIER_0_SILENT_RETRY
    is_terminal: bool = False
    outcome: Optional[str] = None
