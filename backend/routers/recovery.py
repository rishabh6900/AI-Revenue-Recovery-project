"""
Recovery Pipeline Orchestration Router for Ai Revenue Recovery.
"""

from fastapi import APIRouter, HTTPException, Body, Query
from typing import Dict, Any, Optional

from ..config import settings
from ..engine.normalizer import EventNormalizer
from ..engine.rule_diagnoser import RuleDiagnoser
from ..engine.llm_diagnoser import LLMDiagnoser
from ..engine.policy_engine import PolicyEngine
from ..services.recovery_orchestrator import RecoveryOrchestrator, OrchestrationResult

router = APIRouter(prefix="/recovery", tags=["Recovery Pipeline"])


@router.post("/run", response_model=OrchestrationResult)
async def run_recovery_pipeline(
    payload: Dict[str, Any] = Body(...),
    simulate_outcome: Optional[bool] = Query(
        None,
        description="Whether to simulate customer conversion outcome. Defaults to REVRECOVER_SIMULATE_OUTCOMES_DEFAULT.",
    ),
):
    """
    Executes the full end-to-end 5-stage recovery pipeline:
    1. Normalizes raw payload into UnifiedEvent
    2. Diagnoses root cause via Rule Diagnoser (<2ms) or LLM Reasoner
    3. Evaluates Master Policy Matrix & checks TRAI DND / Fatigue guardrails
    4. Executes Tier 0/1/2 channel strategy
    5. Records cryptographic audit ledger entry and updates metrics
    """
    try:
        effective_simulation = settings.SIMULATE_OUTCOMES_DEFAULT if simulate_outcome is None else simulate_outcome
        return await RecoveryOrchestrator.process_event(payload, simulate_outcome=effective_simulation)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")


@router.post("/preview", response_model=Dict[str, Any])
async def preview_diagnosis_and_decision(payload: Dict[str, Any] = Body(...)):
    """
    Dry-run preview: Ingests, diagnoses, and evaluates policy without executing outreach or modifying audit ledger.
    """
    try:
        event = EventNormalizer.auto_normalize(payload)
        diagnosis = RuleDiagnoser.diagnose(event) or await LLMDiagnoser.diagnose_async(event)
        decision = PolicyEngine.evaluate_policy(event, diagnosis)

        return {
            "event": event,
            "diagnosis": diagnosis,
            "decision": decision,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Preview failed: {str(e)}")
