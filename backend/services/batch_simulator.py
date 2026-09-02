"""
Batch Simulation Engine for Ai Revenue Recovery.
Generates 1,000+ realistic synthetic multi-trigger events (Payments, Carts, Mandates, B2B Invoices)
and benchmarks recovery yield, latency, and ROI.
"""

import random
import time
import uuid
from typing import List, Dict, Any
from datetime import datetime, timezone, timedelta

from ..models.event import (
    UnifiedEvent,
    EventSource,
    CustomerProfile,
    CustomerTier,
    FinancialPayload,
    DiagnosticContext
)
from ..models.audit import (
    BatchSimulationResult,
    AuditLogEntry,
    AttributionTier
)
from ..engine.rule_diagnoser import RuleDiagnoser
from ..engine.llm_diagnoser import LLMDiagnoser
from ..engine.policy_engine import PolicyEngine
from ..channels.retry_channel import SmartRetryChannel
from ..channels.message_channel import MessageChannel
from ..channels.voice_agent import VoiceAgentChannel
from .audit_service import AuditService

INDIAN_FIRST_NAMES = ["Aarav", "Aditi", "Rohan", "Pooja", "Vikram", "Sneha", "Karan", "Ananya", "Rahul", "Priya", "Nikhil", "Divya", "Suresh", "Meera", "Kabir", "Neha", "Amit", "Ritu"]
INDIAN_LAST_NAMES = ["Sharma", "Verma", "Patel", "Mehta", "Reddy", "Gupta", "Nair", "Iyer", "Singh", "Joshi", "Bose", "Choudhury", "Deshmukh", "Kulkarni"]
CORPORATE_NAMES = ["Zenith Technologies Pvt Ltd", "Nexus Logix India", "Apex Cloud Solutions", "Bharat Retail Works", "InfraCore Logistics", "Trident Media Labs"]

class BatchSimulator:
    """
    Monte Carlo synthetic benchmark generator for 1,000+ recovery events.
    """

    @classmethod
    def generate_synthetic_events(cls, total_count: int = 1000) -> List[UnifiedEvent]:
        events: List[UnifiedEvent] = []

        # Proportions: 45% Payments, 30% Carts, 15% Mandates, 10% Invoices
        count_payments = int(total_count * 0.45)
        count_carts = int(total_count * 0.30)
        count_mandates = int(total_count * 0.15)
        count_invoices = total_count - (count_payments + count_carts + count_mandates)

        # 1. Failed Payments
        payment_errors = [
            ("ISSUER_DOWN", "HDFC bank gateway switch timeout", 0.78, "CARD"),
            ("PSP_TIMEOUT", "NPCI UPI switch response timeout", 0.82, "UPI"),
            ("3DS_TIMEOUT", "Customer failed 3DS OTP challenge before expiry", 0.70, "CARD"),
            ("INSUFFICIENT_FUNDS", "Declined due to low account balance", 0.65, "DEBIT_CARD"),
            ("EXPIRED_CARD", "Card instrument is expired", 0.60, "CARD")
        ]
        for _ in range(count_payments):
            err_code, raw_msg, _, method = random.choice(payment_errors)
            amount = round(random.choice([1499.0, 2499.0, 4999.0, 8999.0, 14999.0, 24999.0]), 2)
            fname = random.choice(INDIAN_FIRST_NAMES)
            lname = random.choice(INDIAN_LAST_NAMES)
            tier = CustomerTier.VIP if amount >= 10000 else (CustomerTier.REGULAR if amount >= 2500 else CustomerTier.NEW)

            events.append(UnifiedEvent(
                event_id=f"evt_pay_{uuid.uuid4().hex[:8]}",
                source=EventSource.PAYMENT_GATEWAY,
                timestamp=datetime.now(timezone.utc) - timedelta(minutes=random.randint(5, 720)),
                customer=CustomerProfile(
                    customer_id=f"cust_{uuid.uuid4().hex[:6]}",
                    name=f"{fname} {lname}",
                    phone=f"+91{random.randint(9000000000, 9999999999)}",
                    tier=tier,
                    preferred_language="hinglish"
                ),
                financial=FinancialPayload(
                    amount=amount,
                    currency="INR",
                    item_description=f"Online Payment ({method})",
                    payment_method=method
                ),
                diagnostic_context=DiagnosticContext(
                    gateway_error_code=err_code,
                    gateway_raw_message=raw_msg,
                    http_status=500 if "DOWN" in err_code or "TIMEOUT" in err_code else 400
                )
            ))

        # 2. Checkout Abandonment
        cart_scenarios = [
            ("shipping_step", 140, "SHIPPING_STICKER_SHOCK", None, 0),
            ("coupon_input", 210, "COUPON_FAILURE", "INVALID", 2),
            ("payment_selection", 320, "CART_ABANDONED_HIGH_VALUE", None, 0),
            ("quick_bounce", 15, "UNKNOWN_DROPOFF", None, 0)
        ]
        for _ in range(count_carts):
            action, dwell, _, coup_stat, coup_tries = random.choice(cart_scenarios)
            amount = round(random.choice([899.0, 1999.0, 3499.0, 6999.0, 12999.0, 28999.0]), 2)
            fname = random.choice(INDIAN_FIRST_NAMES)
            lname = random.choice(INDIAN_LAST_NAMES)
            tier = CustomerTier.VIP if amount >= 10000 else CustomerTier.REGULAR

            events.append(UnifiedEvent(
                event_id=f"evt_cart_{uuid.uuid4().hex[:8]}",
                source=EventSource.CHECKOUT_ABANDONMENT,
                timestamp=datetime.now(timezone.utc) - timedelta(minutes=random.randint(5, 720)),
                customer=CustomerProfile(
                    customer_id=f"cust_{uuid.uuid4().hex[:6]}",
                    name=f"{fname} {lname}",
                    phone=f"+91{random.randint(9000000000, 9999999999)}",
                    tier=tier,
                    preferred_language="hinglish"
                ),
                financial=FinancialPayload(
                    amount=amount,
                    currency="INR",
                    item_description="Shopping Cart Basket",
                    payment_method="CHECKOUT_PENDING"
                ),
                diagnostic_context=DiagnosticContext(
                    checkout_duration_sec=dwell,
                    last_ui_element=action,
                    coupon_attempts=coup_tries
                ),
                metadata={"coupon_status": coup_stat}
            ))

        # 3. Mandates / Subscriptions
        mandate_errors = [
            ("INSUFFICIENT_FUNDS", "Account balance low on mandate debit", 1),
            ("INSUFFICIENT_FUNDS", "Account balance low on mandate debit", 2),
            ("MANDATE_CONSECUTIVE_FAIL_3", "Consecutive debit failed 3 times", 3),
            ("MANDATE_EXPIRED", "UPI AutoPay mandate period expired", 1)
        ]
        for _ in range(count_mandates):
            err_code, raw_msg, retries = random.choice(mandate_errors)
            amount = round(random.choice([999.0, 2499.0, 4999.0, 9999.0]), 2)
            fname = random.choice(INDIAN_FIRST_NAMES)
            lname = random.choice(INDIAN_LAST_NAMES)

            events.append(UnifiedEvent(
                event_id=f"evt_sub_{uuid.uuid4().hex[:8]}",
                source=EventSource.SUBSCRIPTION_MANDATE,
                timestamp=datetime.now(timezone.utc) - timedelta(minutes=random.randint(5, 720)),
                customer=CustomerProfile(
                    customer_id=f"cust_{uuid.uuid4().hex[:6]}",
                    name=f"{fname} {lname}",
                    phone=f"+91{random.randint(9000000000, 9999999999)}",
                    tier=CustomerTier.REGULAR if amount < 5000 else CustomerTier.VIP,
                    preferred_language="hinglish"
                ),
                financial=FinancialPayload(
                    amount=amount,
                    currency="INR",
                    item_description="SaaS Pro Plan Recurring Renewal",
                    payment_method="UPI_AUTOPAY"
                ),
                diagnostic_context=DiagnosticContext(
                    gateway_error_code=err_code,
                    gateway_raw_message=raw_msg,
                    mandate_retry_count=retries
                )
            ))

        # 4. B2B Overdue Invoices
        for _ in range(count_invoices):
            corp = random.choice(CORPORATE_NAMES)
            contact = f"{random.choice(INDIAN_FIRST_NAMES)} {random.choice(INDIAN_LAST_NAMES)}"
            dpd = random.choice([15, 30, 45, 60])
            amount = round(random.choice([35000.0, 75000.0, 125000.0, 250000.0, 500000.0]), 2)

            events.append(UnifiedEvent(
                event_id=f"evt_inv_{uuid.uuid4().hex[:8]}",
                source=EventSource.B2B_INVOICE,
                timestamp=datetime.now(timezone.utc) - timedelta(days=dpd),
                customer=CustomerProfile(
                    customer_id=f"corp_{uuid.uuid4().hex[:6]}",
                    name=f"{contact} ({corp})",
                    phone=f"+91{random.randint(9000000000, 9999999999)}",
                    tier=CustomerTier.CORPORATE,
                    preferred_language="english"
                ),
                financial=FinancialPayload(
                    amount=amount,
                    currency="INR",
                    item_description=f"Enterprise Services Invoice",
                    payment_method="NEFT_RTGS",
                    invoice_id=f"INV-{random.randint(1000, 9999)}",
                    days_past_due=dpd
                ),
                diagnostic_context=DiagnosticContext(
                    gateway_error_code="INVOICE_OVERDUE",
                    gateway_raw_message=f"Receivable past due by {dpd} days"
                )
            ))

        random.shuffle(events)
        return events

    @classmethod
    def run_benchmark(cls, total_events: int = 1000, reset_ledger_first: bool = True) -> BatchSimulationResult:
        start_time = time.perf_counter()
        
        if reset_ledger_first:
            AuditService.reset_ledger()

        events = cls.generate_synthetic_events(total_events)
        dist_trigger = {}
        dist_channel = {}
        entries_sample: List[AuditLogEntry] = []

        for evt in events:
            dist_trigger[evt.source.value] = dist_trigger.get(evt.source.value, 0) + 1

            # 1. Diagnose
            diag = RuleDiagnoser.diagnose(evt)
            if not diag:
                diag = LLMDiagnoser.diagnose_sync(evt)

            # 2. Decide Policy
            decision = PolicyEngine.evaluate_policy(evt, diag)
            ch = decision.channel_tier.value
            dist_channel[ch] = dist_channel.get(ch, 0) + 1

            # 3. Execute Simulated Channel
            recovered_amount = 0.0
            cost = 0.0
            status = "RECOVERED"
            attribution = AttributionTier.UNRECOVERED
            ptp_date = None

            if "TIER_0" in ch:
                res = SmartRetryChannel.execute(evt, decision, simulate_immediate_capture=True)
                cost = res.cost_inr
                recovered_amount = res.recovered_amount
                status = res.retry_outcome
                attribution = AttributionTier.ASSISTED_RETRY if recovered_amount > 0 else AttributionTier.UNRECOVERED

            elif "TIER_1" in ch:
                res = MessageChannel.execute(evt, decision, simulate_immediate_capture=True)
                cost = res.cost_inr
                recovered_amount = res.recovered_amount
                status = res.conversion_outcome
                attribution = AttributionTier.DIRECT_LINK if recovered_amount > 0 else AttributionTier.UNRECOVERED

            elif "TIER_2" in ch:
                res = VoiceAgentChannel.execute(evt, decision, simulate_immediate_capture=True)
                cost = res.cost_inr
                recovered_amount = res.recovered_amount
                status = res.conversion_outcome
                attribution = AttributionTier.DIRECT_VOICE if recovered_amount > 0 else AttributionTier.UNRECOVERED
                ptp_date = res.ptp_date

            else:
                status = "SUPPRESSED"
                attribution = AttributionTier.SUPPRESSED

            # 4. Audit
            entry = AuditLogEntry(
                event_id=evt.event_id,
                timestamp=evt.timestamp,
                event_source=evt.source.value,
                customer_id=evt.customer.customer_id,
                customer_name=evt.customer.name,
                amount_at_risk=evt.financial.amount,
                amount_recovered=recovered_amount,
                root_cause=diag.root_cause.value,
                matched_policy_id=decision.matched_policy_id,
                channel_used=ch,
                cost_inr=cost,
                status=status,
                attribution_tier=attribution,
                ptp_date=ptp_date,
                execution_log=[
                    f"Ingested from {evt.source.value}",
                    f"Diagnosed {diag.root_cause.value} ({diag.engine_type.value})",
                    f"Action: {decision.action_strategy.value} via {ch}",
                    f"Outcome: {status} (Recovered: ₹{recovered_amount:,.2f})"
                ]
            )
            saved = AuditService.record_entry(entry)
            
            if len(entries_sample) < 25:
                entries_sample.append(saved)

        duration = round(time.perf_counter() - start_time, 2)
        summary = AuditService.get_metrics_summary()

        return BatchSimulationResult(
            simulation_id=f"sim_{uuid.uuid4().hex[:8]}",
            total_events_simulated=total_events,
            summary=summary,
            distribution_by_trigger=dist_trigger,
            distribution_by_channel=dist_channel,
            events_sample=entries_sample,
            duration_seconds=duration
        )
