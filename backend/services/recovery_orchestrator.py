"""
Master Recovery Orchestrator for Ai Revenue Recovery.
Executes the 5-Stage Autonomous Pipeline:
Orchestrates the entire lifecycle: Ingest -> Normalize -> Diagnose -> Guardrail Check -> Decide -> Execute -> Audit.
"""

from typing import Dict, Any, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field

from ..models.event import UnifiedEvent, EventSource
from ..models.diagnosis import DiagnosisResult, DiagnosticEngineType
from ..models.policy import PolicyDecision, ChannelTier, ActionStrategy
from ..models.audit import AuditLogEntry, AttributionTier
from ..engine.normalizer import EventNormalizer
from ..engine.rule_diagnoser import RuleDiagnoser
from ..engine.llm_diagnoser import LLMDiagnoser
from ..engine.policy_engine import PolicyEngine
from ..engine.guardrails import GuardrailEngine
from ..channels.retry_channel import SmartRetryChannel, RetryExecutionResult
from ..channels.message_channel import MessageChannel, MessageExecutionResult
from ..channels.voice_agent import VoiceAgentChannel, VoiceExecutionResult
from .audit_service import AuditService

class OrchestrationResult(BaseModel):
    event: UnifiedEvent
    diagnosis: DiagnosisResult
    decision: PolicyDecision
    execution_result: Optional[Dict[str, Any]] = None
    audit_entry: AuditLogEntry
    pipeline_duration_ms: float

class RecoveryOrchestrator:
    """
    Unified Pipeline Manager executing the autonomous 5-stage recovery loop.
    """

    @classmethod
    async def process_event(
        cls,
        raw_or_normalized_event: Any,
        simulate_outcome: bool = False
    ) -> OrchestrationResult:
        import time
        start_time = time.perf_counter()
        execution_logs = []

        # Stage 1: Ingestion & Normalization
        if isinstance(raw_or_normalized_event, UnifiedEvent):
            event = raw_or_normalized_event
        elif isinstance(raw_or_normalized_event, dict):
            event = EventNormalizer.auto_normalize(raw_or_normalized_event)
        else:
            event = EventNormalizer.auto_normalize(raw_or_normalized_event.model_dump())

        execution_logs.append(f"[INGEST] Event {event.event_id} normalized from source {event.source.value}. Amount: ₹{event.financial.amount:,.2f}")

        # Stage 2: Hybrid Diagnosis
        diagnosis = RuleDiagnoser.diagnose(event)
        if diagnosis:
            execution_logs.append(f"[DIAGNOSE - RULES] Fast pattern match '{diagnosis.root_cause.value}' in {diagnosis.latency_ms:.2f}ms")
        else:
            # Fallback to LLM / Behavioral Reasoner
            diagnosis = await LLMDiagnoser.diagnose_async(event)
            execution_logs.append(f"[DIAGNOSE - LLM] Behavioral reasoner diagnosed '{diagnosis.root_cause.value}' (Confidence: {diagnosis.confidence:.0%})")

        # Stage 3: Policy Decision & Guardrail Validation
        decision = PolicyEngine.evaluate_policy(event, diagnosis)
        execution_logs.append(f"[DECIDE] Matched {decision.policy_name} ({decision.matched_policy_id}) -> Channel: {decision.channel_tier.value}")
        
        if decision.guardrails.dnd_active:
            execution_logs.append(f"[GUARDRAIL] TRAI DND Active! Outreach queued for release at {decision.guardrails.dnd_scheduled_for.strftime('%H:%M:%S UTC')}")
        if not decision.guardrails.passed:
            execution_logs.append(f"[GUARDRAIL HALT] {decision.guardrails.halt_reason}")

        # Stage 4: Tiered Multi-Channel Execution
        exec_dict = None
        recovered_amount = 0.0
        channel_cost = 0.0
        status = "IN_PROGRESS"
        attribution_tier = AttributionTier.UNRECOVERED
        ptp_date = None

        if not decision.guardrails.passed or decision.channel_tier == ChannelTier.SUPPRESSED_NO_ACTION:
            status = "SUPPRESSED"
            attribution_tier = AttributionTier.SUPPRESSED
            execution_logs.append("[EXECUTE] Outreach suppressed per active guardrail/opt-out rule.")
            exec_dict = {"status": "SUPPRESSED", "reason": decision.guardrails.halt_reason}

        elif decision.guardrails.dnd_active and decision.channel_tier in {ChannelTier.TIER_1_MESSAGE_LINK, ChannelTier.TIER_2_VOICE_CALL}:
            status = "QUEUED_DND"
            attribution_tier = AttributionTier.UNRECOVERED
            exec_dict = {
                "status": "QUEUED_DND",
                "scheduled_at": decision.scheduled_at.isoformat(),
                "reason": decision.guardrails.halt_reason,
                "channel": decision.channel_tier.value,
                "dispatched_live": False,
            }
            execution_logs.append(
                f"[EXECUTE QUEUED] Customer-facing outreach held until {decision.scheduled_at.isoformat()} for TRAI DND compliance."
            )

        elif decision.channel_tier == ChannelTier.TIER_0_SILENT_RETRY:
            res: RetryExecutionResult = SmartRetryChannel.execute(event, decision, simulate_immediate_capture=simulate_outcome)
            exec_dict = res.model_dump()
            channel_cost = res.cost_inr
            recovered_amount = res.recovered_amount
            status = res.retry_outcome
            attribution_tier = AttributionTier.ASSISTED_RETRY if recovered_amount > 0 else AttributionTier.UNRECOVERED
            execution_logs.append(f"[EXECUTE - TIER 0] {res.execution_message}")

        elif decision.channel_tier == ChannelTier.TIER_1_MESSAGE_LINK:
            res: MessageExecutionResult = MessageChannel.execute(event, decision, simulate_immediate_capture=simulate_outcome)
            exec_dict = res.model_dump()
            channel_cost = res.cost_inr
            recovered_amount = res.recovered_amount
            status = res.conversion_outcome
            attribution_tier = AttributionTier.DIRECT_LINK if recovered_amount > 0 else AttributionTier.UNRECOVERED
            GuardrailEngine.record_touch(event.customer.customer_id, decision.channel_tier.value)
            execution_logs.append(f"[EXECUTE - TIER 1] 1-Click Pay link sent via {res.sub_channel}. Status: {res.conversion_outcome}")

        elif decision.channel_tier == ChannelTier.TIER_2_VOICE_CALL:
            res: VoiceExecutionResult = VoiceAgentChannel.execute(event, decision, simulate_immediate_capture=simulate_outcome)
            exec_dict = res.model_dump()
            channel_cost = res.cost_inr
            recovered_amount = res.recovered_amount
            status = res.conversion_outcome
            attribution_tier = AttributionTier.DIRECT_VOICE if recovered_amount > 0 else AttributionTier.UNRECOVERED
            ptp_date = res.ptp_date
            GuardrailEngine.record_touch(event.customer.customer_id, decision.channel_tier.value)
            execution_logs.append(f"[EXECUTE - TIER 2] Voice call simulated. PTP Date: {ptp_date or 'N/A'}")

        # Stage 5: Immutable Audit Recording
        audit_entry = AuditLogEntry(
            event_id=event.event_id,
            timestamp=datetime.now(timezone.utc),
            event_source=event.source.value,
            customer_id=event.customer.customer_id,
            customer_name=event.customer.name,
            amount_at_risk=event.financial.amount,
            amount_recovered=recovered_amount,
            root_cause=diagnosis.root_cause.value,
            matched_policy_id=decision.matched_policy_id,
            channel_used=decision.channel_tier.value,
            cost_inr=channel_cost,
            status=status,
            attribution_tier=attribution_tier,
            ptp_date=ptp_date,
            execution_log=execution_logs
        )
        
        saved_audit = AuditService.record_entry(audit_entry)
        execution_logs.append(f"[AUDIT] Entry recorded with SHA-256 hash: {saved_audit.audit_hash[:16]}...")

        duration = round((time.perf_counter() - start_time) * 1000, 2)

        return OrchestrationResult(
            event=event,
            diagnosis=diagnosis,
            decision=decision,
            execution_result=exec_dict,
            audit_entry=saved_audit,
            pipeline_duration_ms=duration
        )


