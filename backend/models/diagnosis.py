"""
Diagnosis data models and root cause taxonomy for Ai Revenue Recovery.
"""

from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from pydantic import BaseModel, Field

class RootCauseCategory(str, Enum):
    BANK_SERVER_OUTAGE = "BANK_SERVER_OUTAGE"
    AUTHENTICATION_FAILURE = "AUTHENTICATION_FAILURE"
    INSUFFICIENT_FUNDS = "INSUFFICIENT_FUNDS"
    PAYMENT_INSTRUMENT_EXPIRED = "PAYMENT_INSTRUMENT_EXPIRED"
    SHIPPING_STICKER_SHOCK = "SHIPPING_STICKER_SHOCK"
    COUPON_FAILURE = "COUPON_FAILURE"
    CART_ABANDONED_HIGH_VALUE = "CART_ABANDONED_HIGH_VALUE"
    MANDATE_CHRONIC_FAILURE = "MANDATE_CHRONIC_FAILURE"
    INVOICE_OVERDUE_B2B = "INVOICE_OVERDUE_B2B"
    USER_VOLUNTARY_CANCEL = "USER_VOLUNTARY_CANCEL"
    UNKNOWN_DROPOFF = "UNKNOWN_DROPOFF"

class DiagnosticEngineType(str, Enum):
    DETERMINISTIC_RULES = "DETERMINISTIC_RULES"
    LLM_FALLBACK = "LLM_FALLBACK"
    HYBRID = "HYBRID"

class BehavioralAnalysis(BaseModel):
    price_elasticity_score: float = Field(default=0.5, ge=0.0, le=1.0)
    trust_deficit_score: float = Field(default=0.1, ge=0.0, le=1.0)
    ux_friction_score: float = Field(default=0.2, ge=0.0, le=1.0)
    recommended_incentive_pct: float = Field(default=0.0, ge=0.0, le=25.0)
    signals_detected: List[str] = Field(default_factory=list)

class DiagnosisResult(BaseModel):
    event_id: str
    engine_type: DiagnosticEngineType
    root_cause: RootCauseCategory
    sub_category: Optional[str] = None
    confidence: float = Field(default=0.9, ge=0.0, le=1.0)
    explanation: str
    latency_ms: float = 1.5
    behavioral_analysis: Optional[BehavioralAnalysis] = None
    recommended_strategy: str
    diagnosed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    raw_debug_info: Dict[str, Any] = Field(default_factory=dict)
