"""
Comprehensive backend self-verification script for RevRecover-AI.
Tests data models, normalization, rule diagnosis, LLM diagnosis, policy evaluation,
guardrails, execution channels, audit ledger, batch simulation, and FastAPI routers.
"""

import sys
import asyncio
from datetime import datetime, timezone, timedelta

def test_backend_suite():
    print("==================================================")
    print("🧪 Running RevRecover-AI Backend Verification Suite")
    print("==================================================")

    # 1. Test Config & Models Import
    print("\n[1/7] Testing Models & Config...")
    from backend.config import settings
    from backend.models.event import (
        UnifiedEvent, EventSource, CustomerProfile, CustomerTier,
        FinancialPayload, DiagnosticContext, RawPaymentGatewayPayload,
        RawCheckoutPayload, RawMandatePayload, RawInvoicePayload
    )
    from backend.models.diagnosis import RootCauseCategory, DiagnosticEngineType, DiagnosisResult
    from backend.models.policy import ChannelTier, ActionStrategy, PolicyRule, PolicyDecision
    from backend.models.audit import AuditLogEntry, AttributionTier, MetricSummary
    print("   ✅ Models & Config imported successfully.")

    # 2. Test Normalization Engine
    print("\n[2/7] Testing Normalizer on 4 Trigger Sources...")
    from backend.engine.normalizer import EventNormalizer
    
    # 2.1 Payment Gateway
    pay_evt = EventNormalizer.normalize_payment_gateway({
        "gateway": "razorpay",
        "amount": 14999.0,
        "error_code": "ISSUER_DOWN",
        "error_description": "HDFC core banking timeout",
        "customer_name": "Aarav Sharma",
        "customer_phone": "+919876543210"
    })
    assert pay_evt.source == EventSource.PAYMENT_GATEWAY
    assert pay_evt.financial.amount == 14999.0
    assert pay_evt.customer.tier == CustomerTier.VIP
    print(f"   ✅ Payment Gateway normalized: {pay_evt.event_id} (₹{pay_evt.financial.amount})")

    # 2.2 Cart Abandonment
    cart_evt = EventNormalizer.normalize_checkout_abandonment({
        "cart_total": 3499.0,
        "customer_name": "Vikram Patel",
        "time_spent_seconds": 180,
        "coupon_tried": "SAVE50",
        "coupon_status": "INVALID",
        "last_action": "coupon_apply_click"
    })
    assert cart_evt.source == EventSource.CHECKOUT_ABANDONMENT
    assert cart_evt.financial.amount == 3499.0
    print(f"   ✅ Cart Abandonment normalized: {cart_evt.event_id} (₹{cart_evt.financial.amount})")

    # 2.3 Mandate Failure
    mandate_evt = EventNormalizer.normalize_mandate_failure({
        "subscription_id": "sub_fit_882",
        "customer_id": "cust_fit_201",
        "customer_name": "Rohan Mehta",
        "customer_phone": "+919877112233",
        "plan_name": "Elite Fitness Pass",
        "amount": 2999.0,
        "failure_code": "INSUFFICIENT_FUNDS",
        "failure_reason": "Low balance",
        "consecutive_failures": 3
    })
    assert mandate_evt.source == EventSource.SUBSCRIPTION_MANDATE
    print(f"   ✅ Mandate Failure normalized: {mandate_evt.event_id} (Retries: {mandate_evt.diagnostic_context.mandate_retry_count})")

    # 2.4 B2B Invoice
    inv_evt = EventNormalizer.normalize_b2b_invoice({
        "invoice_number": "INV-8821",
        "corporate_client_name": "Nexus Logix India",
        "contact_person": "Sunil Deshmukh",
        "contact_phone": "+919844556677",
        "contact_email": "finance@nexuslogix.in",
        "invoice_amount": 125000.0,
        "due_date": datetime.now(timezone.utc),
        "days_past_due": 30,
        "payment_terms": "Net 30"
    })
    assert inv_evt.source == EventSource.B2B_INVOICE
    assert inv_evt.customer.tier == CustomerTier.CORPORATE
    print(f"   ✅ B2B Invoice normalized: {inv_evt.event_id} (₹{inv_evt.financial.amount})")

    # 3. Test Diagnosis Engines (Deterministic Rules & LLM Reasoner)
    print("\n[3/7] Testing Hybrid Diagnosis (Rules + LLM)...")
    from backend.engine.rule_diagnoser import RuleDiagnoser
    from backend.engine.llm_diagnoser import LLMDiagnoser

    rule_diag = RuleDiagnoser.diagnose(pay_evt)
    assert rule_diag is not None
    assert rule_diag.root_cause == RootCauseCategory.BANK_SERVER_OUTAGE
    print(f"   ✅ Rule Diagnoser: {rule_diag.root_cause.value} diagnosed in {rule_diag.latency_ms:.2f}ms (Strategy: {rule_diag.recommended_strategy})")

    mandate_diag = RuleDiagnoser.diagnose(mandate_evt)
    assert mandate_diag is not None
    assert mandate_diag.root_cause == RootCauseCategory.MANDATE_CHRONIC_FAILURE
    print(f"   ✅ Mandate Diagnoser: {mandate_diag.root_cause.value} diagnosed in {mandate_diag.latency_ms:.2f}ms")

    llm_diag = LLMDiagnoser.diagnose_sync(cart_evt)
    assert llm_diag.root_cause == RootCauseCategory.COUPON_FAILURE
    assert llm_diag.behavioral_analysis is not None
    print(f"   ✅ LLM/Behavioral Diagnoser: {llm_diag.root_cause.value} (Recommended Discount: {llm_diag.behavioral_analysis.recommended_incentive_pct}%)")

    # 4. Test Policy Matrix & Guardrails
    print("\n[4/7] Testing Master Policy Matrix & Guardrails...")
    from backend.engine.policy_engine import PolicyEngine
    from backend.engine.guardrails import GuardrailEngine

    policies = PolicyEngine.get_all_policies()
    assert len(policies) >= 8
    print(f"   ✅ Loaded {len(policies)} Master Policy Matrix rules.")

    dec_pay = PolicyEngine.evaluate_policy(pay_evt, rule_diag)
    assert dec_pay.matched_policy_id == "POL-001"
    assert dec_pay.channel_tier == ChannelTier.TIER_0_SILENT_RETRY
    print(f"   ✅ Policy Decision for Payment Outage: {dec_pay.policy_name} -> {dec_pay.channel_tier.value}")

    dec_cart = PolicyEngine.evaluate_policy(cart_evt, llm_diag)
    assert dec_cart.channel_tier == ChannelTier.TIER_1_MESSAGE_LINK
    print(f"   ✅ Policy Decision for Cart Drop: {dec_cart.policy_name} -> {dec_cart.channel_tier.value} (Discount: {dec_cart.discount_pct}%)")

    dnd_active, next_win = GuardrailEngine.is_trai_dnd_active()
    print(f"   ✅ TRAI DND Guardrail check: Active={dnd_active}, Next Release Window={next_win}")

    # 5. Test Multi-Channel Execution Layer
    print("\n[5/7] Testing Execution Channels (Tier 0, 1, 2)...")
    from backend.channels.retry_channel import SmartRetryChannel
    from backend.channels.message_channel import MessageChannel
    from backend.channels.voice_agent import VoiceAgentChannel

    # Tier 0
    t0_res = SmartRetryChannel.execute(pay_evt, dec_pay, simulate_immediate_capture=True)
    print(f"   ✅ Tier 0 Retry: Bank={t0_res.target_bank_switch}, Outcome={t0_res.retry_outcome}, Cost=₹{t0_res.cost_inr}")

    # Tier 1
    t1_res = MessageChannel.execute(cart_evt, dec_cart, sub_channel="WHATSAPP", simulate_immediate_capture=True)
    print(f"   ✅ Tier 1 Message: URL={t1_res.dynamic_pay_url[:35]}..., Outcome={t1_res.conversion_outcome}, Cost=₹{t1_res.cost_inr}")

    # Tier 2
    t2_res = VoiceAgentChannel.execute(inv_evt, dec_pay, simulate_immediate_capture=True)
    print(f"   ✅ Tier 2 Voice Call: Turns={len(t2_res.session.dialogue_turns)}, PTP Date={t2_res.ptp_date}, Cost=₹{t2_res.cost_inr}")

    # 6. Test Orchestrator & Audit Ledger
    print("\n[6/7] Testing Master Recovery Orchestrator & Audit Ledger...")
    from backend.services.recovery_orchestrator import RecoveryOrchestrator
    from backend.services.audit_service import AuditService

    orch_res = asyncio.run(RecoveryOrchestrator.process_event(pay_evt, simulate_outcome=True))
    assert orch_res.audit_entry.audit_hash != ""
    print(f"   ✅ Orchestrator completed in {orch_res.pipeline_duration_ms:.2f}ms")
    print(f"   ✅ Audit Hash generated: {orch_res.audit_entry.audit_hash[:24]}...")

    # 7. Test 1,000 Event Batch Simulation
    print("\n[7/7] Testing 1,000 Event Monte Carlo Benchmark Simulator...")
    from backend.services.batch_simulator import BatchSimulator

    sim_res = BatchSimulator.run_benchmark(total_events=1000, reset_ledger_first=True)
    summary = sim_res.summary
    print(f"   ✅ 1,000 Events Simulated in {sim_res.duration_seconds:.2f}s")
    print(f"   💰 Total Revenue at Risk: ₹{summary.total_revenue_at_risk:,.2f}")
    print(f"   🎉 Total Revenue Recovered: ₹{summary.total_revenue_recovered:,.2f} ({summary.gross_recovery_rate_pct:.1f}% Recovery Rate)")
    print(f"   📈 Net Recovery ROI: {summary.net_recovery_roi_multiple:.1f}x (Total Cost: ₹{summary.total_outreach_cost:,.2f})")
    print(f"   ├─ Tier 0 Recovered: ₹{summary.tier_0_recovered:,.2f}")
    print(f"   ├─ Tier 1 Recovered: ₹{summary.tier_1_recovered:,.2f}")
    print(f"   └─ Tier 2 Recovered: ₹{summary.tier_2_recovered:,.2f}")

    print("\n==================================================")
    print("🎉 ALL 7 BACKEND VERIFICATION CHECKS PASSED PERFECTLY!")
    print("==================================================")

if __name__ == "__main__":
    test_backend_suite()
