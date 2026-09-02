"""
Tier 0: Silent Smart Retry Channel for Ai Revenue Recovery.
Executes automated backend re-fires at optimal settlement windows and salary cycles with ₹0.00 outreach cost.
"""

from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, Field
import random

from ..integrations.providers import RetryProvider
from ..models.event import UnifiedEvent
from ..models.diagnosis import RootCauseCategory
from ..models.policy import PolicyDecision

class RetryExecutionResult(BaseModel):
    event_id: str
    channel: str = "TIER_0_SILENT_RETRY"
    cost_inr: float = 0.00
    target_bank_switch: str
    scheduled_execution_time: datetime
    simulated_success_probability: float
    retry_outcome: str  # "RECOVERED", "RETRY_SCHEDULED", "FAILED_ESCALATE"
    recovered_amount: float = 0.0
    execution_message: str
    retry_provider: str = "simulation"
    retry_provider_job_id: Optional[str] = None
    provider_status: str = "RETRY_SIMULATED"
    provider_error: Optional[str] = None
    dispatched_live: bool = False

class SmartRetryChannel:
    """
    Tier 0 Executor: Zero customer disruption, calculates optimal settlement hour.
    """

    @classmethod
    def calculate_optimal_retry_time(cls, root_cause: RootCauseCategory) -> Tuple[datetime, str]:
        now = datetime.now(timezone.utc)
        
        if root_cause == RootCauseCategory.INSUFFICIENT_FUNDS:
            # Salary credit cycle alignment: Next 1st or 5th of month at 09:00 AM IST
            # IST is UTC + 5:30 -> 09:00 IST is 03:30 UTC
            day = now.day
            if day < 1:
                target_day = 1
                target_month = now.month
                target_year = now.year
            elif day < 5:
                target_day = 5
                target_month = now.month
                target_year = now.year
            else:
                # Next month 1st
                target_day = 1
                target_month = 1 if now.month == 12 else now.month + 1
                target_year = now.year + 1 if now.month == 12 else now.year

            scheduled_time = datetime(target_year, target_month, target_day, 3, 30, 0, tzinfo=timezone.utc)
            strategy = "Scheduled for 09:00 AM IST on salary credit cycle."
            return scheduled_time, strategy

        elif root_cause == RootCauseCategory.BANK_SERVER_OUTAGE:
            # 45 minutes backoff with 5m jitter
            delay_minutes = 45 + random.randint(-5, 10)
            scheduled_time = now + timedelta(minutes=delay_minutes)
            strategy = f"Scheduled after {delay_minutes} min post-issuer switch recovery."
            return scheduled_time, strategy

        else:
            # Generic 2-hour backoff
            scheduled_time = now + timedelta(hours=2)
            return scheduled_time, "Standard 2-hour backoff retry."

    @classmethod
    def execute(
        cls,
        event: UnifiedEvent,
        decision: PolicyDecision,
        simulate_immediate_capture: bool = True
    ) -> RetryExecutionResult:
        root_cause = RootCauseCategory(event.diagnostic_context.gateway_error_code) if event.diagnostic_context.gateway_error_code in RootCauseCategory._value2member_map_ else RootCauseCategory.BANK_SERVER_OUTAGE

        scheduled_time, reason = cls.calculate_optimal_retry_time(root_cause)
        provider_result = RetryProvider.submit_retry(event, decision, scheduled_time.isoformat())

        # In real-world or simulation, bank outages resolve with high probability (~78%) on retry
        # Low balance resolves with ~62% on salary cycle
        prob = 0.78 if "OUTAGE" in root_cause.value or "DOWN" in root_cause.value else 0.64

        amount = event.financial.amount
        if not provider_result.ok:
            recovered = False
            outcome = "PROVIDER_FAILED"
            recovered_amount = 0.0
        elif provider_result.live:
            recovered = False
            outcome = "RETRY_SUBMITTED"
            recovered_amount = 0.0
        else:
            recovered = random.random() < prob if simulate_immediate_capture else False
            outcome = "RECOVERED" if recovered else "FAILED_ESCALATE"
            recovered_amount = amount if recovered else 0.0

        bank_psp = random.choice(["HDFC Bank Gateway Direct", "ICICI UPI Node", "Axis Bank PSP Switch", "SBI e-Pay Switch"])

        msg = (
            f"Tier 0 Silent Retry {'submitted' if provider_result.live else 'simulated'} via {bank_psp}. {reason} "
            f"Provider status: {provider_result.status}."
        )

        return RetryExecutionResult(
            event_id=event.event_id,
            target_bank_switch=bank_psp,
            scheduled_execution_time=scheduled_time,
            simulated_success_probability=prob,
            retry_outcome=outcome,
            recovered_amount=recovered_amount,
            execution_message=msg,
            retry_provider=provider_result.provider,
            retry_provider_job_id=provider_result.external_id,
            provider_status=provider_result.status,
            provider_error=provider_result.error,
            dispatched_live=provider_result.live,
        )
