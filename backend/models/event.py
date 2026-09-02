"""
Universal Event schemas and raw input schemas for Ai Revenue Recovery.
"""

from enum import Enum
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field
import uuid

class EventSource(str, Enum):
    PAYMENT_GATEWAY = "PAYMENT_GATEWAY"
    CHECKOUT_ABANDONMENT = "CHECKOUT_ABANDONMENT"
    SUBSCRIPTION_MANDATE = "SUBSCRIPTION_MANDATE"
    B2B_INVOICE = "B2B_INVOICE"

class CustomerTier(str, Enum):
    VIP = "VIP"
    REGULAR = "REGULAR"
    NEW = "NEW"
    CORPORATE = "CORPORATE"

class CustomerProfile(BaseModel):
    customer_id: str = Field(default_factory=lambda: f"cust_{uuid.uuid4().hex[:6]}")
    name: str = "Valued Customer"
    phone: str = "+919876543210"
    email: Optional[str] = "customer@example.in"
    tier: CustomerTier = CustomerTier.REGULAR
    risk_score: float = Field(default=0.1, ge=0.0, le=1.0)
    preferred_language: str = "hinglish"  # hinglish, hindi, english
    prior_ltv: float = 0.0
    failed_attempts_72h: int = 0
    last_contact_ts: Optional[datetime] = None
    opted_out: bool = False

class FinancialPayload(BaseModel):
    amount: float = Field(..., gt=0)
    currency: str = "INR"
    item_description: str = "Order Checkout"
    payment_method: str = "UPI"  # CARD, UPI, UPI_AUTOPAY, NETBANKING, NACH, INVOICE
    invoice_id: Optional[str] = None
    due_date: Optional[datetime] = None
    days_past_due: int = 0
    discount_offered: float = 0.0

class DiagnosticContext(BaseModel):
    gateway_error_code: Optional[str] = None
    gateway_raw_message: Optional[str] = None
    http_status: Optional[int] = None
    checkout_duration_sec: Optional[int] = None
    last_ui_element: Optional[str] = None
    coupon_attempts: int = 0
    shipping_pincode: Optional[str] = None
    mandate_retry_count: int = 0
    user_agent: Optional[str] = None
    session_referrer: Optional[str] = None

class UnifiedEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:8]}")
    source: EventSource
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    customer: CustomerProfile
    financial: FinancialPayload
    diagnostic_context: DiagnosticContext = Field(default_factory=DiagnosticContext)
    metadata: Dict[str, Any] = Field(default_factory=dict)

# --- Raw Trigger Ingestion Schemas ---

class RawPaymentGatewayPayload(BaseModel):
    gateway: str = "razorpay"  # razorpay, stripe, payu, cashfree
    payment_id: Optional[str] = None
    order_id: Optional[str] = None
    amount_in_paisa: Optional[int] = None
    amount: Optional[float] = None
    currency: str = "INR"
    customer_id: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    payment_method: Optional[str] = "card"
    error_code: Optional[str] = None
    error_description: Optional[str] = None
    http_status: Optional[int] = 400
    created_at: Optional[datetime] = None

class RawCheckoutPayload(BaseModel):
    session_id: str = Field(default_factory=lambda: f"sess_{uuid.uuid4().hex[:6]}")
    customer_id: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_tier: Optional[str] = "REGULAR"
    cart_items: List[Dict[str, Any]] = Field(default_factory=list)
    cart_total: float
    time_spent_seconds: int = 60
    coupon_tried: Optional[str] = None
    coupon_status: Optional[str] = None  # INVALID, EXPIRED, NONE
    last_action: Optional[str] = "shipping_step"
    shipping_pincode: Optional[str] = None
    preferred_language: Optional[str] = "hinglish"

class RawMandatePayload(BaseModel):
    subscription_id: str
    customer_id: str
    customer_name: str
    customer_phone: str
    plan_name: str
    amount: float
    mandate_type: str = "UPI_AUTOPAY"  # UPI_AUTOPAY, E_NACH, DEBIT_CARD
    bank_ifsc: Optional[str] = None
    failure_code: str
    failure_reason: str
    consecutive_failures: int = 1

class RawInvoicePayload(BaseModel):
    invoice_number: str
    corporate_client_name: str
    contact_person: str
    contact_phone: str
    contact_email: str
    invoice_amount: float
    due_date: datetime
    days_past_due: int
    payment_terms: str = "Net 30"
    last_communication: Optional[str] = None
