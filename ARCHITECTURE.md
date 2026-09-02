# 🏛️ Architectural Specification: AI Revenue Recovery Brain

## 1. High-Level Design Principles

`Ai Revenue Recovery` is built on 5 fundamental architectural tenets:
1. **Unified State Normalization**: Ingest multiple event formats (webhooks, browser telemetry, mandate schedules, ERP exports) into an invariant `UnifiedEvent` object.
2. **Hybrid Dual-Speed Diagnosis**: High-frequency, deterministic banking errors are resolved in $< 2\text{ ms}$ at zero inference cost. Ambiguous behavioral churn is delegated to an LLM context interpreter.
3. **Transparent Policy-Driven Routing**: Decisions are made through declarative, auditable policy rules with explicit pre-conditions, cooldown constraints, and stopping criteria.
4. **Tiered Channel Cost-Aware Escalation**: Progress from Tier 0 (free, invisible) to Tier 1 (low-cost digital touchpoints) to Tier 2 (high-touch conversational voice).
5. **Deterministic Ledger & Attributable ROI**: Every attempt and rupee recovered is tracked against a unique recovery pipeline run ID.

---

## 2. End-to-End State Machine Flow

```mermaid
stateDiagram-v2
    [*] --> Ingested: Event Ingested (Webhook / Telemetry)
    Ingested --> Normalized: Schema Normalization & Validation
    
    Normalized --> FastRulesDiagnosis: Standard Gateway Code Present
    Normalized --> LLMDiagnosis: Ambiguous / Behavioral Session
    
    FastRulesDiagnosis --> PolicyEvaluation: Root Cause Identified
    LLMDiagnosis --> PolicyEvaluation: Behavioral Friction Categorized
    
    PolicyEvaluation --> GuardrailFilter: Policy Matched
    
    GuardrailFilter --> Aborted: DND Active / Max Touches Exceeded / Opt-Out
    GuardrailFilter --> Tier0_Retry: Transient Bank Failure / Low Balance
    GuardrailFilter --> Tier1_Message: Auth Dropout / Cart Abandonment
    GuardrailFilter --> Tier2_Voice: High Ticket (> ₹10k) / Receivables
    
    Tier0_Retry --> Succeeded: Payment Captured
    Tier0_Retry --> Escalated: Max Tier 0 Exceeded
    
    Tier1_Message --> Succeeded: Customer Completed Pay Link
    Tier1_Message --> Escalated: No Click After Window
    
    Tier2_Voice --> PromiseToPay: PTP Date Locked
    Tier2_Voice --> Succeeded: Instant Payment during Call
    Tier2_Voice --> Unrecoverable: Hard Refusal / Insolvent
    
    PromiseToPay --> Succeeded: Customer Settled on PTP Date
    PromiseToPay --> Escalated: PTP Broken
    
    Escalated --> Tier1_Message: Tier 0 -> Tier 1
    Escalated --> Tier2_Voice: Tier 1 -> Tier 2
    Escalated --> Unrecoverable: All Tiers Exhausted
    
    Succeeded --> AuditRecorded: Update Revenue Metrics
    Unrecoverable --> AuditRecorded: Log Churn Reason
    Aborted --> AuditRecorded: Log Compliance Halt
    
    AuditRecorded --> [*]
```

---

## 3. Detailed Component Architecture

### 3.1 Normalization Engine (`engine/normalizer.py`)
Standardizes inputs from 4 discrete data sources:
1. **Payment Gateway Webhooks**:
   - Sources: Razorpay, Stripe, PayU, Cashfree.
   - Extracts: `error.code`, `error.description`, `payment.method`, `vpa`/`card_network`, `amount`.
2. **Checkout Abandonment Telemetry**:
   - Sources: Web/Mobile client analytics (Segment, Mixpanel, Custom JS).
   - Extracts: Cart items, total value, time on checkout page, coupon code attempts, last interaction element.
3. **Mandate & Subscription Schedulers**:
   - Sources: Recurring billing engines (Chargebee, Stripe Billing, Razorpay Subscriptions).
   - Extracts: Mandate token ID, billing cycle, consecutive failure count, bank IFSC code.
4. **B2B Accounts Receivable**:
   - Sources: QuickBooks, Tally, Zoho Books, SAP.
   - Extracts: Invoice number, client credit tier, days past due (DPD), payment terms (Net 30/60).

---

### 3.2 Hybrid Diagnosis Layer (`engine/rule_diagnoser.py` & `engine/llm_diagnoser.py`)

#### Rule Engine (Deterministic, $O(1)$)
Maps known gateway taxonomy to actionable root causes:

| Gateway Code Substring | Mapped Root Cause | Diagnostic Strategy |
| :--- | :--- | :--- |
| `BAD_REQUEST_AUTHENTICATION_FAILURE`, `3DS_TIMEOUT` | `AUTHENTICATION_FAILURE` | Instant SMS/WhatsApp with 1-click fallback OTP link |
| `INSUFFICIENT_FUNDS`, `LOW_BALANCE` | `INSUFFICIENT_FUNDS` | Delay to salary day / Smart silent retry |
| `BANK_SERVER_OUTAGE`, `PSP_TIMEOUT`, `ISSUER_DOWN` | `TRANSIENT_BANK_OUTAGE` | Silent backend retry at $+45\text{ mins}$ |
| `EXPIRED_CARD`, `CARD_INVALID` | `PAYMENT_INSTRUMENT_EXPIRED` | Digital mandate update link via WhatsApp |
| `MANDATE_REVOKED`, `CUSTOMER_DISPUTE` | `USER_VOLUNTARY_CANCEL` | Suppress chasers, trigger churn analysis |

#### LLM Reasoner (Contextual Churn Analyzer)
For non-coded events (e.g. checkout drop-offs):
- Prompt evaluates:
  - Session Duration: Did they spend 12 minutes comparing items or 10 seconds?
  - Coupon Activity: Did they attempt 3 coupon codes and fail before leaving?
  - Shipping Cost Trigger: Did abandonment occur immediately after entering pincode / shipping address?
- Output format:
  ```json
  {
    "root_cause": "SHIPPING_FEE_SURPRISE",
    "price_elasticity_score": 0.85,
    "recommended_incentive_pct": 5.0,
    "confidence": 0.92
  }
  ```

---

### 3.3 The Policy & Guardrail Brain (`engine/policy_engine.py` & `engine/guardrails.py`)

Every potential recovery action is subjected to a 4-step compliance evaluation:
1. **TRAI DND & Anti-Spam Check**:
   - Current Indian Standard Time (IST) checked. If $21:00 \le t < 08:30$, customer-facing actions are queued in Redis/DB with scheduled execution at $08:30\text{ IST}$.
2. **Frequency & Fatigue Cap**:
   - $\text{Total Touches in 72h} \le 3$.
   - Minimum cooldown between digital touches: $\ge 4\text{ hours}$.
   - Minimum cooldown between voice calls: $\ge 24\text{ hours}$.
3. **Unit Economics Guardrail**:
   - $\text{Cost}(\text{Channel Action}) < 0.10 \times \text{Expected Recovery Value}$.
   - Example: A ₹3.50 voice call is blocked for a ₹49 cart, but fully justified for a ₹4,999 cart.
4. **Opt-Out / Suppression Filter**:
   - Customer blacklist table checked for active opt-outs, fraud flags, or open chargeback disputes.

---

### 3.4 Multi-Tier Execution Channels (`channels/`)

```
   ┌─────────────────────────────────────────────────────────────────┐
   │                       TIER 0: SILENT RETRY                      │
   │  • Zero customer annoyance, ₹0 outreach cost                   │
   │  • Algorithms:                                                  │
   │    - Exponential backoff with bank settlement jitter           │
   │    - Salary date detection (1st, 5th, 10th of calendar month)   │
   │    - Dynamic gateway rerouting (e.g. Switch HDFC to Axis PSP)  │
   └─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
   ┌─────────────────────────────────────────────────────────────────┐
   │                  TIER 1: SMART MESSAGE & PAY LINK               │
   │  • Channels: WhatsApp Business API & SMS Route                  │
   │  • Dynamic Tokenized 1-Click Payment Link (Razorpay/Stripe)     │
   │  • Smart Alternatives (Card Failed? Suggest UPI 1-Tap)          │
   │  • Bound Micro-Incentives (e.g. ₹100 instant checkout voucher)  │
   └─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
   ┌─────────────────────────────────────────────────────────────────┐
   │                 TIER 2: HINGLISH VOICE CONVERSATION             │
   │  • Conversational Agent (STT + Dialogue LLM + Neural TTS)       │
   │  • Natural Indian English & Hindi code-switching                │
   │  • Intent Detection: Overdraft / Delay / Objection / Dispute   │
   │  • Slot Extraction: Promised Payment Date (PTP)                 │
   │  • Automated Scheduler & SMS Confirmation on Call Hangup        │
   └─────────────────────────────────────────────────────────────────┘
```

---

### 3.5 Closed-Loop Measurement & Attribution Engine (`services/audit_service.py`)

#### Attribution Logic
When a successful transaction webhook arrives:
1. Matches `customer_id` and `amount` against active `recovery_session_id`.
2. Computes **Time-to-Recovery (TTR)**: $\Delta t = t_{\text{captured}} - t_{\text{failed}}$.
3. Assigns **Attribution Tier**:
   - Direct: Payment completed via dynamic link token or during voice call.
   - Assisted: Payment completed within 24 hours of Tier 0/1/2 action.
4. Computes Ledger Entry:
   $$\text{Net Yield} = \text{Recovered Amount} - (\text{SMS Cost} + \text{Voice Cost} + \text{Discount Amount})$$

---

### 3.6 Angular Reactive Frontend Architecture (`frontend/src/app/`)

The frontend is engineered with **Angular 18+**, leveraging Standalone Components, Signal-based reactivity (`signal()`, `computed()`), and RxJS streams:

```
frontend/src/app/
├── components/
│   ├── dashboard/           # Master KPI Summary (Total at risk, ₹ recovered, Recovery %)
│   ├── event-pipeline/      # Dynamic step visualizer (Ingest -> Diagnose -> Decide -> Execute)
│   ├── policy-editor/       # Reactive policy table with live rule updating & DND guardrails
│   ├── voice-agent/         # Interactive Hinglish voice simulation, audio waveforms & PTP logs
│   ├── batch-simulator/     # 1,000 Event batch simulator with ApexCharts / Chart.js graphs
│   └── audit-ledger/        # Chronological audit ledger with hash verification
├── services/
│   ├── recovery-api.service.ts # Typed HttpClient wrappers for FastAPI backend
│   ├── voice-player.service.ts # Web Audio API & synthesizer for Hinglish voice demo
│   └── websocket.service.ts    # SSE / WebSocket stream for live event ingestion
└── models/
    ├── recovery-event.model.ts # TypeScript interfaces mirroring backend Pydantic models
    └── policy-rule.model.ts    # Policy & compliance interfaces
```

- **Reactive State Management**: Component UI updates automatically via Angular Signals without heavy zone.js overhead.
- **Audio Waveform Integration**: Visualizes Hinglish voice call agent dialogue with turn-by-turn transcription and promise-to-pay extraction badges.
- **Dynamic Policy Interceptor**: Allows judges to toggle rules, change cooldown periods, and simulate DND hours live in the browser.

---

## 4. Scalability & Performance Benchmarks

| Metric | Target | Design Implementation |
| :--- | :--- | :--- |
| **Rule Diagnosis Latency** | $< 5\text{ ms}$ | In-memory hash lookup & regex mapping |
| **LLM Diagnosis Latency** | $< 800\text{ ms}$ | Lightweight structured JSON output model |
| **Frontend UI Frame Rate** | $60\text{ FPS}$ | Angular 18 Signals & OnPush Change Detection |
| **Throughput Capacity** | $2,500+\text{ events/sec}$ | Non-blocking asynchronous FastAPI / AsyncIO |
| **Data Durability** | $99.999\%$ | Write-ahead audit ledger with idempotent event keys |
| **False Positive Escalations** | $< 0.5\%$ | Strict guardrail and verification filters |

