"""
Event Ingestion & Sample Events Router for Ai Revenue Recovery.
"""

from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, List
from datetime import datetime, timezone, timedelta

from ..models.event import (
    UnifiedEvent,
    EventSource,
    CustomerProfile,
    CustomerTier,
    FinancialPayload,
    DiagnosticContext
)
from ..engine.normalizer import EventNormalizer

router = APIRouter(prefix="/events", tags=["Event Ingestion"])

@router.post("/ingest", response_model=UnifiedEvent)
async def ingest_event(payload: Dict[str, Any] = Body(...)):
    """
    Ingests and normalizes any raw or structured recovery event.
    Supports Payment Gateway webhooks, Cart Abandonment sessions,
    UPI/Mandate failures, and B2B Invoices.
    """
    try:
        normalized = EventNormalizer.auto_normalize(payload)
        return normalized
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Normalization failed: {str(e)}")

@router.get("/samples", response_model=List[Dict[str, Any]])
async def get_sample_events():
    """
    Returns pre-configured sample events representing each failure type for quick 1-click testing in UI.
    """
    samples = [
        {
            "id": "sample_bank_outage",
            "title": "Failed Payment - HDFC Bank Switch Timeout",
            "trigger_type": "PAYMENT_GATEWAY",
            "description": "Peak hour UPI switch failure on ₹14,999 annual SaaS renewal.",
            "payload": {
                "gateway": "razorpay",
                "payment_id": "pay_O1k892jX89",
                "amount": 14999.0,
                "currency": "INR",
                "customer_name": "Aarav Sharma",
                "customer_phone": "+919876543210",
                "customer_email": "aarav.sharma@example.in",
                "payment_method": "UPI",
                "error_code": "ISSUER_DOWN",
                "error_description": "NPCI switch timeout during peak bank traffic window"
            }
        },
        {
            "id": "sample_3ds_timeout",
            "title": "Failed Payment - 3DS OTP Dropout",
            "trigger_type": "PAYMENT_GATEWAY",
            "description": "Customer waited 180s on bank OTP screen without submitting.",
            "payload": {
                "gateway": "stripe",
                "amount": 4999.0,
                "currency": "INR",
                "customer_name": "Pooja Verma",
                "customer_phone": "+919811223344",
                "payment_method": "CARD",
                "error_code": "3DS_TIMEOUT",
                "error_description": "3D Secure customer challenge session timed out"
            }
        },
        {
            "id": "sample_cart_coupon",
            "title": "Cart Abandonment - Coupon Hunter Drop-off",
            "trigger_type": "CHECKOUT_ABANDONMENT",
            "description": "Shopper tried 2 invalid promo codes then exited checkout.",
            "payload": {
                "customer_name": "Vikram Patel",
                "customer_phone": "+919922334455",
                "customer_tier": "REGULAR",
                "cart_total": 3499.0,
                "time_spent_seconds": 195,
                "coupon_tried": "SAVE50",
                "coupon_status": "INVALID",
                "last_action": "coupon_apply_click",
                "cart_items": [{"name": "Noise Cancelling Wireless Headphones", "qty": 1, "price": 3499}]
            }
        },
        {
            "id": "sample_cart_vip",
            "title": "Cart Abandonment - ₹28,000 High-Ticket VIP Drop",
            "trigger_type": "CHECKOUT_ABANDONMENT",
            "description": "VIP customer spent 5 minutes reviewing high-value tech purchase.",
            "payload": {
                "customer_name": "Meera Iyer",
                "customer_phone": "+919833445566",
                "customer_tier": "VIP",
                "cart_total": 28500.0,
                "time_spent_seconds": 320,
                "last_action": "payment_selection_step",
                "cart_items": [{"name": "Apple MacBook Air 15-inch M3", "qty": 1, "price": 28500}]
            }
        },
        {
            "id": "sample_mandate_low_balance",
            "title": "Mandate Dropout - Insufficient Salary Balance",
            "trigger_type": "SUBSCRIPTION_MANDATE",
            "description": "Monthly recurring gym subscription debit failed due to low balance.",
            "payload": {
                "subscription_id": "sub_fit_882",
                "customer_id": "cust_fit_201",
                "customer_name": "Rohan Mehta",
                "customer_phone": "+919877112233",
                "plan_name": "Elite Fitness Annual Pass",
                "amount": 2999.0,
                "mandate_type": "UPI_AUTOPAY",
                "failure_code": "INSUFFICIENT_FUNDS",
                "failure_reason": "Account balance insufficient for auto-debit",
                "consecutive_failures": 1
            }
        },
        {
            "id": "sample_b2b_overdue",
            "title": "B2B Accounts Receivable - 30-Day Overdue Invoice",
            "trigger_type": "B2B_INVOICE",
            "description": "Corporate client invoice ₹1,25,000 past Net-30 credit terms.",
            "payload": {
                "invoice_number": "INV-2026-981",
                "corporate_client_name": "Nexus Logix India",
                "contact_person": "Sunil Deshmukh (Finance Director)",
                "contact_phone": "+919844556677",
                "contact_email": "finance@nexuslogix.in",
                "invoice_amount": 125000.0,
                "due_date": (datetime.now(timezone.utc) - timedelta(days=30)).isoformat(),
                "days_past_due": 30,
                "payment_terms": "Net 30"
            }
        }
    ]
    return samples
