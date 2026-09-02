"""
Deterministic Rule Engine for Ai Revenue Recovery.
Processes known banking gateway codes, network errors, and mandate failure states in sub-2ms.
"""

import time
from typing import Optional, Tuple
from datetime import datetime, timezone

from ..models.event import UnifiedEvent, EventSource
from ..models.diagnosis import (
    DiagnosisResult,
    DiagnosticEngineType,
    RootCauseCategory
)

# Rule mapping dictionary: Substring -> (RootCauseCategory, SubCategory, RecommendedStrategy, Explanation)
RULE_MAP = {
    # 3DS & OTP Failures
    "3DS_TIMEOUT": (
        RootCauseCategory.AUTHENTICATION_FAILURE,
        "3DS_CHALLENGE_TIMEOUT",
        "INSTANT_1CLICK_LINK",
        "Customer did not complete 3D Secure / OTP verification before the bank session expired."
    ),
    "AUTHENTICATION_FAILURE": (
        RootCauseCategory.AUTHENTICATION_FAILURE,
        "OTP_FAILED",
        "INSTANT_1CLICK_LINK",
        "Bank authentication / OTP verification failed or was abandoned."
    ),
    "OTP_EXPIRED": (
        RootCauseCategory.AUTHENTICATION_FAILURE,
        "OTP_EXPIRED",
        "INSTANT_1CLICK_LINK",
        "One-Time Password expired before customer input."
    ),

    # Low Balance / Insufficient Funds
    "INSUFFICIENT_FUNDS": (
        RootCauseCategory.INSUFFICIENT_FUNDS,
        "LOW_ACCOUNT_BALANCE",
        "SALARY_CYCLE_RETRY",
        "Customer account had insufficient balance at the time of debit attempt."
    ),
    "LOW_BALANCE": (
        RootCauseCategory.INSUFFICIENT_FUNDS,
        "LOW_ACCOUNT_BALANCE",
        "SALARY_CYCLE_RETRY",
        "Insufficient available funds for debit transaction."
    ),

    # Bank Outages & Network Timeouts
    "BANK_SERVER_OUTAGE": (
        RootCauseCategory.BANK_SERVER_OUTAGE,
        "ISSUER_CORE_BANKING_DOWN",
        "SILENT_BACKEND_RETRY",
        "Issuer bank's core banking switch was temporarily unavailable."
    ),
    "ISSUER_DOWN": (
        RootCauseCategory.BANK_SERVER_OUTAGE,
        "ISSUER_DOWNTIME",
        "SILENT_BACKEND_RETRY",
        "Issuer bank switch reported downtime. Payment method is valid."
    ),
    "PSP_TIMEOUT": (
        RootCauseCategory.BANK_SERVER_OUTAGE,
        "PSP_UPI_SWITCH_TIMEOUT",
        "SILENT_BACKEND_RETRY",
        "Payment Service Provider / NPCI gateway timed out during processing."
    ),
    "NPCI_TIMEOUT": (
        RootCauseCategory.BANK_SERVER_OUTAGE,
        "NPCI_SWITCH_DELAY",
        "SILENT_BACKEND_RETRY",
        "National Payments Corporation UPI switch was overloaded."
    ),
    "GATEWAY_ERROR": (
        RootCauseCategory.BANK_SERVER_OUTAGE,
        "GATEWAY_TRANSIENT_5XX",
        "SILENT_BACKEND_RETRY",
        "Transient payment gateway failure encountered."
    ),

    # Expired Instruments & Mandates
    "EXPIRED_CARD": (
        RootCauseCategory.PAYMENT_INSTRUMENT_EXPIRED,
        "CARD_PAST_EXPIRY",
        "MANDATE_UPDATE_LINK",
        "Customer's saved credit/debit card has expired."
    ),
    "CARD_INVALID": (
        RootCauseCategory.PAYMENT_INSTRUMENT_EXPIRED,
        "CARD_INVALID_DETAILS",
        "MANDATE_UPDATE_LINK",
        "Card details were rejected or instrument has been disabled by issuing bank."
    ),
    "MANDATE_EXPIRED": (
        RootCauseCategory.PAYMENT_INSTRUMENT_EXPIRED,
        "RECURRING_MANDATE_LAPSED",
        "MANDATE_UPDATE_LINK",
        "Recurring debit mandate validity period has lapsed."
    ),

    # Intentional User Cancellation / Disputes
    "MANDATE_REVOKED": (
        RootCauseCategory.USER_VOLUNTARY_CANCEL,
        "CUSTOMER_CANCELLED_MANDATE",
        "SUPPRESS_HALT",
        "Customer explicitly revoked recurring mandate in their banking app."
    ),
    "CUSTOMER_DISPUTE": (
        RootCauseCategory.USER_VOLUNTARY_CANCEL,
        "CHARGEBACK_DISPUTE_FILED",
        "SUPPRESS_HALT",
        "Customer initiated a chargeback or dispute. Cease active collection."
    ),

    # B2B Invoices
    "INVOICE_OVERDUE": (
        RootCauseCategory.INVOICE_OVERDUE_B2B,
        "CREDIT_TERMS_EXCEEDED",
        "B2B_RECEIVABLES_CHASER",
        "B2B receivable is overdue past contractual credit terms."
    )
}

class RuleDiagnoser:
    """
    Deterministic rule-based diagnosis engine.
    Executes in < 2ms with zero token cost.
    """

    @classmethod
    def diagnose(cls, event: UnifiedEvent) -> Optional[DiagnosisResult]:
        start_time = time.perf_counter()
        
        # Check mandate consecutive failure count for chronic status
        if event.source == EventSource.SUBSCRIPTION_MANDATE:
            if event.diagnostic_context.mandate_retry_count >= 3:
                latency = round((time.perf_counter() - start_time) * 1000, 2)
                return DiagnosisResult(
                    event_id=event.event_id,
                    engine_type=DiagnosticEngineType.DETERMINISTIC_RULES,
                    root_cause=RootCauseCategory.MANDATE_CHRONIC_FAILURE,
                    sub_category="CHRONIC_SUBSCRIPTION_DROPOUT",
                    confidence=0.96,
                    explanation=f"Subscription mandate has failed {event.diagnostic_context.mandate_retry_count} consecutive billing cycles.",
                    latency_ms=max(0.4, latency),
                    recommended_strategy="VOICE_NEGOTIATION_PTP",
                    diagnosed_at=datetime.now(timezone.utc)
                )

        # Check B2B invoices
        if event.source == EventSource.B2B_INVOICE:
            latency = round((time.perf_counter() - start_time) * 1000, 2)
            dpd = event.financial.days_past_due
            return DiagnosisResult(
                event_id=event.event_id,
                engine_type=DiagnosticEngineType.DETERMINISTIC_RULES,
                root_cause=RootCauseCategory.INVOICE_OVERDUE_B2B,
                sub_category=f"OVERDUE_{dpd}_DAYS",
                confidence=0.99,
                explanation=f"B2B invoice #{event.financial.invoice_id or 'N/A'} is past due by {dpd} days.",
                latency_ms=max(0.5, latency),
                recommended_strategy="B2B_RECEIVABLES_CHASER",
                diagnosed_at=datetime.now(timezone.utc)
            )

        # Check gateway error codes
        code = (event.diagnostic_context.gateway_error_code or "").upper()
        raw_msg = (event.diagnostic_context.gateway_raw_message or "").upper()
        
        combined_text = f"{code} {raw_msg}"

        for key, (root_cause, sub_cat, strategy, explanation) in RULE_MAP.items():
            if key in combined_text:
                latency = round((time.perf_counter() - start_time) * 1000, 2)
                return DiagnosisResult(
                    event_id=event.event_id,
                    engine_type=DiagnosticEngineType.DETERMINISTIC_RULES,
                    root_cause=root_cause,
                    sub_category=sub_cat,
                    confidence=0.98,
                    explanation=explanation,
                    latency_ms=max(0.6, latency),
                    recommended_strategy=strategy,
                    diagnosed_at=datetime.now(timezone.utc)
                )

        # If it's a checkout drop-off without standard gateway code, return None to trigger LLM reasoner
        return None
