# 📋 Master Policy Decision Matrix & Stopping Rules

The heart of `Ai Revenue Recovery` is its auditable, transparent policy table. Rather than embedding logic inside impenetrable if-else trees, every intervention is governed by this declarative policy catalog.

---

## 1. Complete Decision Matrix

| Policy ID | Failure / Event Code | Trigger Category | Root Cause | Target Customer Tier | Action Strategy | Primary Channel | Cooldown / Delay | Max Attempts | Escalation Trigger | Stop Rule / Hard Halt |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `POL-001` | `ISSUER_DOWN`, `PSP_TIMEOUT`, `GATEWAY_ERROR` | Failed Payment | Transient Bank Outage | All Tiers (VIP, Regular, New) | **Silent Backend Retry** | Backend Gateway | 45 min exponential backoff | 2 | If still failing after 2 retries $\rightarrow$ POL-004 | Customer succeeds OR Bank failure persists > 24h |
| `POL-002` | `INSUFFICIENT_FUNDS`, `LOW_BALANCE` | Failed Mandate / AutoPay | Temporary Cashflow Sh ortage | Regular & VIP | **Salary-Cycle Smart Retry** | Backend + WhatsApp alert | Next 1st or 5th of month (09:00 IST) | 3 | If unpaid after 3rd cycle $\rightarrow$ POL-007 (Voice Call) | Customer updates payment method OR cancels mandate |
| `POL-003` | `BAD_REQUEST_AUTHENTICATION_FAILURE`, `3DS_TIMEOUT` | Failed Payment | OTP / 3DS Session Dropout | VIP & Regular | **Instant 1-Click Pay Link** | WhatsApp / SMS | 2 min delay | 2 | If unopened after 4 hours $\rightarrow$ POL-007 | Payment captured OR session expires |
| `POL-004` | `EXPIRED_CARD`, `INVALID_CARD_NUMBER` | Failed Mandate | Dead Payment Instrument | All Tiers | **Mandate Update Request** | Email + WhatsApp interactive button | Immediate (10 min) | 2 | If un-updated after 48h $\rightarrow$ POL-008 (Concierge Voice) | Card updated OR customer opt-out |
| `POL-005` | `SHIPPING_STICKER_SHOCK`, `COUPON_FAIL` | Checkout Drop-off | Price Sensitivity Friction | Cart Value > ₹1,500 | **Dynamic Micro-Discount Link** | WhatsApp / SMS | 15 min delay | 1 | If cart > ₹8,000 & untouched $\rightarrow$ POL-006 | Cart converted OR 24-hour voucher window expires |
| `POL-006` | `CART_HIGH_VALUE_ABANDONED` | Checkout Drop-off | High-Touch Purchase Hesitation | VIP Cart (> ₹10,000) | **Empathetic Hinglish Voice Outreach** | AI Voice Agent | 30 min delay | 1 | If call drops / unanswered $\rightarrow$ Fallback WhatsApp VIP Concierge Link | Promise-to-Pay locked OR User indicates not interested |
| `POL-007` | `MANDATE_CONSECUTIVE_FAIL_3` | Failed Mandate | Chronic Non-Payment | High LTV Accounts | **Interactive Voice Negotiation & PTP** | AI Voice Agent | Scheduled at 11:00 AM IST | 2 | If uncontactable $\rightarrow$ Escalate to Human Credit Ops | Full payment collected OR Dispute flagged |
| `POL-008` | `INVOICE_OVERDUE_30D` | B2B Receivables | Late Corporate Settlement | Corporate / SMB Accounts | **Accounts Receivable Chaser** | Voice Call + Email Statement | Business Hours (Mon-Fri 10:00-17:00) | 3 | If broken PTP twice $\rightarrow$ Human Collections Legal Hold | Payment remitted OR Credit hold applied |

---

## 2. Regulatory Compliance & Stop Rules

### 2.1 TRAI DND Window Enforcement (India)
- **Restricted Hours**: 21:00 to 08:30 IST.
- **Enforcement Action**: Any customer-facing touchpoint (SMS, WhatsApp promotional messages, Voice calls) generated during this window is automatically enqueued into a deferred execution queue with release timestamp set to `08:30:00 IST`.
- **Exception**: Silent backend retries (Tier 0) are exempt as they involve zero customer interruption.

### 2.2 Global Velocity & Fatigue Limits
- **Max Customer Contacts**: No user may receive more than **3 outreach attempts** across all channels within a rolling **72-hour window**.
- **Voice Call Cooldown**: Minimum 24 hours between voice calls for the same event ID.

### 2.3 Opt-Out & Suppression Circuit Breaker
- **Trigger Keywords**: `STOP`, `UNSUBSCRIBE`, `DO NOT CALL`, `FRAUD`, `DISPUTE`, `ALREADY PAID`.
- **Enforcement**:
  1. Instantly halts all active chasers and timers for that `customer_id`.
  2. Flags the account in the suppression table.
  3. Emits an audit event `CIRCUIT_BREAKER_TRIGGERED`.

---

## 3. Cost-Benefit Economic Guardrail Table

| Action Channel | Marginal Unit Cost | Minimum Viable Cart / Invoice Threshold | Expected Conversion Lift |
| :--- | :--- | :--- | :--- |
| **Tier 0: Silent Backend Retry** | ₹0.00 | ₹0 (Any amount) | +18% to +32% |
| **Tier 1: SMS Dynamic Link** | ₹0.18 | ₹200 | +12% to +22% |
| **Tier 1: WhatsApp Interactive Message** | ₹0.75 | ₹500 | +24% to +38% |
| **Tier 2: Hinglish AI Voice Agent Call (2 min)** | ₹3.50 | ₹3,000 | +42% to +58% |

> *Rule*: If $(\text{Unit Cost} / \text{Event Value}) > 0.05$, downgrade to lower-cost channel automatically.
