"""
Master Policy Decision Engine for Ai Revenue Recovery.
Evaluates normalized events against the Master Policy Matrix to select channels, action strategies, and timing.
"""

from typing import List, Dict, Optional, Any
from datetime import datetime, timezone, timedelta

from ..config import settings
from ..models.event import UnifiedEvent, CustomerTier
from ..models.diagnosis import DiagnosisResult, RootCauseCategory
from ..models.policy import (
    PolicyRule,
    PolicyDecision,
    ChannelTier,
    ActionStrategy,
    GuardrailCheckResult
)
from .guardrails import GuardrailEngine

DEFAULT_POLICIES: List[PolicyRule] = [
    PolicyRule(
        policy_id="POL-001",
        name="Transient Bank Outage Recovery",
        trigger_category="Failed Payment",
        root_causes=[RootCauseCategory.BANK_SERVER_OUTAGE],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR, CustomerTier.NEW],
        min_amount=0.0,
        primary_action=ActionStrategy.SILENT_BACKEND_RETRY,
        channel_tier=ChannelTier.TIER_0_SILENT_RETRY,
        cooldown_minutes=45,
        max_attempts=2,
        escalation_policy_id="POL-003",
        stop_condition="Customer succeeds OR Bank failure persists > 24h",
        discount_allowed_pct=0.0
    ),
    PolicyRule(
        policy_id="POL-002",
        name="Salary-Cycle Smart Retry",
        trigger_category="Failed Mandate / AutoPay",
        root_causes=[RootCauseCategory.INSUFFICIENT_FUNDS],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR],
        min_amount=100.0,
        primary_action=ActionStrategy.SALARY_CYCLE_RETRY,
        channel_tier=ChannelTier.TIER_0_SILENT_RETRY,
        cooldown_minutes=1440,  # Scheduled on salary cycle
        max_attempts=3,
        escalation_policy_id="POL-007",
        stop_condition="Customer updates payment method OR cancels mandate",
        discount_allowed_pct=0.0
    ),
    PolicyRule(
        policy_id="POL-003",
        name="Instant 1-Click Pay Link",
        trigger_category="Failed Payment",
        root_causes=[RootCauseCategory.AUTHENTICATION_FAILURE],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR, CustomerTier.NEW],
        min_amount=50.0,
        primary_action=ActionStrategy.INSTANT_1CLICK_LINK,
        channel_tier=ChannelTier.TIER_1_MESSAGE_LINK,
        cooldown_minutes=2,
        max_attempts=2,
        escalation_policy_id="POL-007",
        stop_condition="Payment captured OR session expires",
        discount_allowed_pct=0.0
    ),
    PolicyRule(
        policy_id="POL-004",
        name="Mandate Update Request",
        trigger_category="Failed Mandate",
        root_causes=[RootCauseCategory.PAYMENT_INSTRUMENT_EXPIRED],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR, CustomerTier.NEW],
        min_amount=0.0,
        primary_action=ActionStrategy.MANDATE_UPDATE_LINK,
        channel_tier=ChannelTier.TIER_1_MESSAGE_LINK,
        cooldown_minutes=10,
        max_attempts=2,
        escalation_policy_id="POL-008",
        stop_condition="Card updated OR customer opt-out",
        discount_allowed_pct=0.0
    ),
    PolicyRule(
        policy_id="POL-005",
        name="Dynamic Micro-Discount Link",
        trigger_category="Checkout Drop-off",
        root_causes=[RootCauseCategory.SHIPPING_STICKER_SHOCK, RootCauseCategory.COUPON_FAILURE, RootCauseCategory.UNKNOWN_DROPOFF],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR, CustomerTier.NEW],
        min_amount=500.0,
        primary_action=ActionStrategy.DYNAMIC_MICRO_DISCOUNT,
        channel_tier=ChannelTier.TIER_1_MESSAGE_LINK,
        cooldown_minutes=15,
        max_attempts=1,
        escalation_policy_id="POL-006",
        stop_condition="Cart converted OR 24-hour voucher window expires",
        discount_allowed_pct=10.0
    ),
    PolicyRule(
        policy_id="POL-006",
        name="Empathetic Hinglish Voice Outreach",
        trigger_category="Checkout Drop-off",
        root_causes=[RootCauseCategory.CART_ABANDONED_HIGH_VALUE],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR],
        min_amount=5000.0,
        primary_action=ActionStrategy.EMPATHETIC_VOICE_OUTREACH,
        channel_tier=ChannelTier.TIER_2_VOICE_CALL,
        cooldown_minutes=30,
        max_attempts=1,
        escalation_policy_id=None,
        stop_condition="Promise-to-Pay locked OR User indicates not interested",
        discount_allowed_pct=5.0
    ),
    PolicyRule(
        policy_id="POL-007",
        name="Interactive Voice Negotiation & PTP",
        trigger_category="Failed Mandate",
        root_causes=[RootCauseCategory.MANDATE_CHRONIC_FAILURE],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR],
        min_amount=2000.0,
        primary_action=ActionStrategy.VOICE_NEGOTIATION_PTP,
        channel_tier=ChannelTier.TIER_2_VOICE_CALL,
        cooldown_minutes=1440,
        max_attempts=2,
        escalation_policy_id=None,
        stop_condition="Full payment collected OR Dispute flagged",
        discount_allowed_pct=0.0
    ),
    PolicyRule(
        policy_id="POL-008",
        name="B2B Receivables Chaser & PTP",
        trigger_category="B2B Receivables",
        root_causes=[RootCauseCategory.INVOICE_OVERDUE_B2B],
        target_tiers=[CustomerTier.CORPORATE, CustomerTier.VIP],
        min_amount=5000.0,
        primary_action=ActionStrategy.B2B_RECEIVABLES_CHASER,
        channel_tier=ChannelTier.TIER_2_VOICE_CALL,
        cooldown_minutes=1440,
        max_attempts=3,
        escalation_policy_id=None,
        stop_condition="Payment remitted OR Credit hold applied",
        discount_allowed_pct=0.0
    ),
    PolicyRule(
        policy_id="POL-009",
        name="User Dispute & Cancellation Suppression",
        trigger_category="Dispute / Opt-Out",
        root_causes=[RootCauseCategory.USER_VOLUNTARY_CANCEL],
        target_tiers=[CustomerTier.VIP, CustomerTier.REGULAR, CustomerTier.NEW, CustomerTier.CORPORATE],
        min_amount=0.0,
        primary_action=ActionStrategy.SUPPRESS_HALT,
        channel_tier=ChannelTier.SUPPRESSED_NO_ACTION,
        cooldown_minutes=0,
        max_attempts=0,
        escalation_policy_id=None,
        stop_condition="Halt recovery permanently",
        discount_allowed_pct=0.0
    )
]

class PolicyEngine:
    """
    Evaluator for the Master Policy Matrix.
    """
    _policies: Dict[str, PolicyRule] = {p.policy_id: p.model_copy() for p in DEFAULT_POLICIES}

    @classmethod
    def get_all_policies(cls) -> List[PolicyRule]:
        return list(cls._policies.values())

    @classmethod
    def get_policy(cls, policy_id: str) -> Optional[PolicyRule]:
        return cls._policies.get(policy_id)

    @classmethod
    def update_policy(cls, policy_id: str, updates: Dict[str, Any]) -> Optional[PolicyRule]:
        if policy_id in cls._policies:
            current = cls._policies[policy_id].model_dump()
            current.update(updates)
            cls._policies[policy_id] = PolicyRule(**current)
            return cls._policies[policy_id]
        return None

    @classmethod
    def reset_policies(cls):
        cls._policies = {p.policy_id: p.model_copy() for p in DEFAULT_POLICIES}

    @classmethod
    def evaluate_policy(
        cls,
        event: UnifiedEvent,
        diagnosis: DiagnosisResult
    ) -> PolicyDecision:
        root_cause = diagnosis.root_cause
        amount = event.financial.amount
        tier = event.customer.tier

        # Find matching policy
        matched_rule: Optional[PolicyRule] = None

        # Direct match by root cause
        for rule in cls._policies.values():
            if not rule.is_active:
                continue
            if root_cause in rule.root_causes:
                # Check segment/tier and amount conditions
                if tier in rule.target_tiers and amount >= rule.min_amount:
                    matched_rule = rule
                    break

        # Fallback rule if no exact match
        if not matched_rule:
            if amount >= 5000:
                matched_rule = cls._policies.get("POL-006") or cls._policies["POL-005"]
            else:
                matched_rule = cls._policies["POL-005"]

        # Calculate channel cost
        channel_cost = 0.0
        if matched_rule.channel_tier == ChannelTier.TIER_1_MESSAGE_LINK:
            channel_cost = settings.COST_TIER_1_WHATSAPP
        elif matched_rule.channel_tier == ChannelTier.TIER_2_VOICE_CALL:
            channel_cost = settings.COST_TIER_2_DEFAULT_CALL

        # Check guardrails
        guardrail_result = GuardrailEngine.check_guardrails(
            event=event,
            proposed_channel=matched_rule.channel_tier,
            channel_cost_inr=channel_cost
        )

        # Calculate discount
        discount_pct = 0.0
        if diagnosis.behavioral_analysis and matched_rule.discount_allowed_pct > 0:
            discount_pct = min(diagnosis.behavioral_analysis.recommended_incentive_pct, matched_rule.discount_allowed_pct)

        # Calculate scheduled execution time
        delay_sec = matched_rule.cooldown_minutes * 60
        scheduled_at = datetime.now(timezone.utc) + timedelta(seconds=delay_sec)
        
        if guardrail_result.dnd_active and guardrail_result.dnd_scheduled_for:
            scheduled_at = guardrail_result.dnd_scheduled_for

        explanation = (
            f"Matched {matched_rule.name} ({matched_rule.policy_id}) based on root cause '{root_cause.value}'. "
            f"Action: {matched_rule.primary_action.value} via {matched_rule.channel_tier.value}."
        )
        if not guardrail_result.passed:
            explanation += f" HALTED by guardrails: {guardrail_result.halt_reason}"

        return PolicyDecision(
            event_id=event.event_id,
            matched_policy_id=matched_rule.policy_id,
            policy_name=matched_rule.name,
            action_strategy=matched_rule.primary_action if guardrail_result.passed else ActionStrategy.SUPPRESS_HALT,
            channel_tier=matched_rule.channel_tier if guardrail_result.passed else ChannelTier.SUPPRESSED_NO_ACTION,
            guardrails=guardrail_result,
            execution_delay_seconds=delay_sec,
            scheduled_at=scheduled_at,
            discount_pct=discount_pct,
            recommended_template=f"template_{matched_rule.policy_id.lower()}",
            explanation=explanation,
            cost_estimate_inr=channel_cost if guardrail_result.passed else 0.0
        )
