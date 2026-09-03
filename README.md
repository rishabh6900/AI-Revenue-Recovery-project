# ⚡ Autonomous AI Revenue Recovery Engine (`Ai Revenue Recovery`)
> **Find revenue that's slipping away and win it back.**  
> *A unified, bounded, multi-channel agentic recovery brain for failed payments, checkout drop-offs, mandate retries, and overdue receivables.*

---

## 📋 Table of Contents
1. [Executive Summary & Hackathon Thesis](#1-executive-summary--hackathon-thesis)
2. [Unified Architecture: One Engine, Multi-Trigger](#2-unified-architecture-one-engine-multi-trigger)
3. [System Architecture Diagram & Flow](#3-system-architecture-diagram--flow)
4. [Step-by-Step Project Breakdown](#4-step-by-step-project-breakdown)
   - [Step 1: Normalized Event Ingestion Layer](#step-1-normalized-event-ingestion-layer)
   - [Step 2: Hybrid Diagnosis Engine (Rules + LLM Fallback)](#step-2-hybrid-diagnosis-engine-rules--llm-fallback)
   - [Step 3: Policy Decision Matrix & Stopping Rules](#step-3-policy-decision-matrix--stopping-rules)
   - [Step 4: Tiered Multi-Channel Execution Engine](#step-4-tiered-multi-channel-execution-engine)
   - [Step 5: Voice Call Agent (Hinglish & Promise-to-Pay)](#step-5-voice-call-agent-hinglish--promise-to-pay)
   - [Step 6: Closed-Loop Attribution, Audit Ledger & Metrics](#step-6-closed-loop-attribution-audit-ledger--metrics)
   - [Step 7: Real-Time Analytics & Command Center Dashboard](#step-7-real-time-analytics--command-center-dashboard)
5. [Complete Project Repository Structure](#5-complete-project-repository-structure)
6. [Universal Data Models & Schemas](#6-universal-data-models--schemas)
7. [The Master Policy & Escalation Matrix](#7-the-master-policy--escalation-matrix)
8. [FastAPI Endpoints & API Specification](#8-fastapi-endpoints--api-specification)
9. [Batch Simulation on 1,000+ Events (Benchmark & Verification)](#9-batch-simulation-on-1000-events-benchmark--verification)
10. [Step-by-Step Implementation & Run Guide](#10-step-by-step-implementation--run-guide)
11. [🖥️ UI User Guide (UI_USER_GUIDE.md)](#ui_user_guidemd)
12. [3-Minute Live Judge Demo Script](#11-3-minute-live-judge-demo-script)
13. [Production Backend Configuration & Security](#12-production-backend-configuration--security)

---

## 1. Executive Summary & Hackathon Thesis

In modern digital commerce and SaaS, revenue loss rarely occurs in one clean step:
- **₹42,000 Cr+** is lost annually in India alone due to payment gateway downtimes, 3DS authentication timeouts, recurring mandate drops (e-NACH/UPI AutoPay), and ambiguous cart abandonment.
- Traditional approaches rely on either **dumb cron retries** (which hammer networks, cause fraud flags, and burn customer goodwill) or **disconnected manual outreach** (scattered across CRM, SMS gateways, and telecallers).

### The Winning Difference: A Single Unified Brain
`Ai Revenue Recovery` eliminates fragmented scripts and replaces them with a **single, auditable decision brain**:
1. **One Engine, Universal Triggers**: Payment gateway webhooks, cart telemetry, subscription mandate errors, and ERP invoice aging pipelines all normalize into a **Single Universal Event Schema**.
2. **Hybrid Diagnosis (90/10 Rule)**: 
   - **Deterministic Rules (~75%)**: Fast (sub-2ms), zero-token-cost diagnosis for standard banking error codes (e.g., `INSUFFICIENT_FUNDS`, `AUTHENTICATION_FAILED`, `ISSUER_TIMEOUT`, `MANDATE_EXPIRED`).
   - **LLM Fallback (~25%)**: Contextual agent analysis for ambiguous checkout drop-offs, user behavioral telemetry, and friction patterns.
3. **Decide via Auditable Policy Matrix**: Explicit, configurable stopping rules, cooldown windows, regulatory DND compliance, and cost-aware channel tiering.
4. **Tiered Channel Escalation**:
   - **Tier 0 (Free & Silent)**: Smart Backend Retry at optimal bank settlement windows.
   - **Tier 1 (Low Cost)**: Dynamic WhatsApp / SMS 1-click retry payment links with contextual discounts.
   - **Tier 2 (High Touch / High Value)**: Conversational Hinglish Voice AI Agent with dynamic objection handling and **Promise-to-Pay (PTP)** tracking.
5. **Closed-Loop Audit & Attribution**: Computes real **₹ Recovered**, **Net ROI**, and **Recovery Velocity** from an immutable audit ledger.

---

## 2. Unified Architecture: One Engine, Multi-Trigger

```
                      ┌───────────────────────────────────────────────┐
                      │             TRIGGERS & WEBHOOKS               │
                      │  • Failed Gateway Payments (Razorpay/Stripe)  │
                      │  • Abandoned Checkout Sessions                │
                      │  • Failed Recurring Mandates (UPI/e-NACH)     │
                      │  • Overdue B2B Invoices (ERP / Receivables)   │
                      └───────────────────────┬───────────────────────┘
                                              │
                                              ▼
                      ┌───────────────────────────────────────────────┐
                      │          DETECT & NORMALIZE EVENT             │
                      │  Converts raw payload to UnifiedEvent model   │
                      │  Extracts: Amount, Customer Tier, Failure, TS │
                      └───────────────────────┬───────────────────────┘
                                              │
                                              ▼
                      ┌───────────────────────────────────────────────┐
                      │               DIAGNOSE REASON                 │
                      │  ├── Deterministic Rule Engine (Known Codes)   │
                      │  └── LLM Fallback Reasoner (Ambiguous Telemetry)│
                      │  Output: RootCauseCategory + Confidence Score │
                      └───────────────────────┬───────────────────────┘
                                              │
                                              ▼
                      ┌───────────────────────────────────────────────┐
                      │               DECIDE STRATEGY                 │
                      │  ├── Master Policy Decision Matrix             │
                      │  ├── Compliance & Guardrail Filters (DND/Max)  │
                      │  └── Dynamic Escalation Sequencer (T0->T1->T2) │
                      └───────────────────────┬───────────────────────┘
                                              │
            ┌─────────────────────────────────┼─────────────────────────────────┐
            ▼                                 ▼                                 ▼
┌────────────────────────┐        ┌────────────────────────┐        ┌────────────────────────┐
│     TIER 0: RETRY      │        │  TIER 1: MESSAGE LINK  │        │   TIER 2: VOICE CALL   │
│  • Smart Bank Window   │        │  • WhatsApp / SMS      │        │  • Hinglish Voice AI   │
│  • Card/UPI Re-fire    │        │  • 1-Click Pay Link    │        │  • Whisper + TTS       │
│  • Cost: ₹0.00         │        │  • Dynamic Discount    │        │  • Promise-to-Pay      │
└───────────┬────────────┘        └───────────┬────────────┘        └───────────┬────────────┘
            │                                 │                                 │
            └─────────────────────────────────┼─────────────────────────────────┘
                                              │
                                              ▼
                      ┌───────────────────────────────────────────────┐
                      │              MEASURE & AUDIT                  │
                      │  • Immutable Event Audit Log                  │
                      │  • ₹ Recovered & Recovery Rate (%)            │
                      │  • Channel Attribution & Cost-Benefit ROI     │
                      └───────────────────────────────────────────────┘
```

---

## 3. System Architecture Diagram & Flow

```mermaid
flowchart TD
    subgraph INGESTION["1. Trigger & Normalization Layer"]
        A1["Failed Payment Webhook"] --> NORM["Normalize Event Engine"]
        A2["Checkout Drop-off Telemetry"] --> NORM
        A3["Failed Mandate / Subscription"] --> NORM
        A4["Overdue B2B Invoice"] --> NORM
        NORM --> EVT[("Normalized Event Object")]
    end

    subgraph DIAGNOSIS["2. Hybrid Diagnosis Layer"]
        EVT --> R_CHK{"Known Error Code?"}
        R_CHK -- "Yes (75%)" --> RULE_ENG["Deterministic Rule Engine<br/>Sub-2ms | Fast & Free"]
        R_CHK -- "No / Ambiguous (25%)" --> LLM_ENG["LLM Root-Cause Reasoner<br/>Prompt + Behavior Signals"]
        RULE_ENG --> DIAG_RES["Diagnostic Output: Root Cause + Severity"]
        LLM_ENG --> DIAG_RES
    end

    subgraph DECISION["3. Policy & Guardrail Decision Brain"]
        DIAG_RES --> POL_MAT["Policy Decision Matrix"]
        POL_MAT --> GUARD{"Guardrail Checks"}
        GUARD -- "In Cooldown / Max Retries Exceeded / DND Active" --> STOP["Halt & Log Reason"]
        GUARD -- "Passed" --> TIER_SEL["Select Action Strategy & Channel"]
    end

    subgraph EXECUTION["4. Multi-Channel Execution Layer"]
        TIER_SEL -- "Tier 0" --> ACT_RETRY["Silent Smart Retry<br/>Optimized Settlement Hour"]
        TIER_SEL -- "Tier 1" --> ACT_MSG["Personalized Message Link<br/>WhatsApp / SMS with Instant Pay"]
        TIER_SEL -- "Tier 2" --> ACT_VOICE["Hinglish Voice AI Agent<br/>Interactive Call + Promise-to-Pay"]
    end

    subgraph AUDIT["5. Measure & Audit Layer"]
        ACT_RETRY --> AUDIT_LOG[("Central Audit Ledger")]
        ACT_MSG --> AUDIT_LOG
        ACT_VOICE --> AUDIT_LOG
        STOP --> AUDIT_LOG
        AUDIT_LOG --> METRICS["Real-Time Analytics Dashboard<br/>₹ Recovered | Recovery % | Channel ROI"]
    end

    style INGESTION fill:#0d2818,stroke:#22c55e,stroke-width:2px
    style DIAGNOSIS fill:#1e1035,stroke:#a855f7,stroke-width:2px
    style DECISION fill:#0c213d,stroke:#3b82f6,stroke-width:2px
    style EXECUTION fill:#311504,stroke:#f97316,stroke-width:2px
    style AUDIT fill:#2b0c1e,stroke:#ec4899,stroke-width:2px
```

---

## 4. Step-by-Step Project Breakdown

### Step 1: Normalized Event Ingestion Layer
- **Purpose**: Accept raw heterogenous inputs from payment gateways (Razorpay, Stripe, PayU), checkout frontends (Shopify, WooCommerce, custom apps), recurring subscription managers, and accounting systems.
- **Normalization**: Translates vendor-specific fields into a standardized schema:
  - Event ID, Event Source (`PAYMENT_GATEWAY`, `CHECKOUT_ABANDONMENT`, `SUBSCRIPTION_MANDATE`, `B2B_INVOICE`).
  - Customer profile (Tier: `VIP`, `REGULAR`, `NEW`; Risk score; preferred channel; language).
  - Financial payload (Amount in ₹, currency, items, original payment method).
  - Diagnostic context (Gateway response code, HTTP status, time spent in checkout, last input focus).

### Step 2: Hybrid Diagnosis Engine (Rules + LLM Fallback)
- **Fast Rule Engine**:
  - Implements a high-speed pattern matcher for standard error codes (e.g., `BAD_REQUEST_AUTHENTICATION_FAILURE` $\rightarrow$ `3DS_TIMEOUT`, `INSUFFICIENT_FUNDS` $\rightarrow$ `LOW_BALANCE`, `ISSUER_DOWN` $\rightarrow$ `BANK_OUTAGE`).
  - Latency: `< 2ms`, Cost: `$0.00`.
- **LLM Fallback Reasoner**:
  - Activated when reason is unstructured (e.g., user lingered on coupon code input for 4 minutes then exited; user clicked shipping calculate 3 times).
  - Prompt analyzes session signals, cart value, and prior purchase history to output structured JSON diagnosis (`PRICE_SENSITIVE_DROP`, `TRUST_DEFICIT`, `UX_FRICTION_SHIPPING`).

### Step 3: Policy Decision Matrix & Stopping Rules
- **Policy Table**: Maps `(Root Cause, Customer Value, Attempt Count)` to `(Action, Channel, Delay, Template)`.
- **Hard Guardrails & Stopping Rules**:
  - **Regulatory Compliance**: Indian TRAI DND Window (no outbound promotional voice/SMS between 21:00 and 08:00 IST).
  - **Max Touch Limits**: Maximum 3 customer-facing touchpoints within 72 hours per recovery lifecycle.
  - **Diminishing Returns**: Terminate recovery when cost of outreach exceeds 10% of gross transaction value.
  - **Opt-out & Dispute Circuit Breaker**: Immediate halt upon receiving user opt-out ("STOP"), chargeback alert, or fraud flag.

### Step 4: Tiered Multi-Channel Execution Engine
- **Tier 0: Silent Smart Retry Engine**:
  - For transient network failures, issuer bank downtimes, or temporary balance issues.
  - Computes the optimal retry timestamp (e.g., retrying salary-day salary credits at 09:00 AM on 1st/5th of month, or 4 hours post-bank downtime resolution).
- **Tier 1: Intelligent Message Link Dispatcher**:
  - Dispatches customized WhatsApp / SMS interactive templates with embedded dynamic payment links.
  - Incorporates dynamic urgency, alternative payment method fallbacks (e.g., "Switch from Card to UPI 1-Tap"), or bounded micro-discounts (e.g., 5% off to complete within 30 minutes).

### Step 5: Voice Call Agent (Hinglish & Promise-to-Pay)
- **Why Hinglish Voice Matters**: For high-value cart drops (₹5,000+) or overdue B2B receivables in India, conversational voice recovers 3.2x more than passive SMS.
- **Workflow**:
  1. Triggered only for qualified high-tier transactions after Tier 0/1 exhaustion or immediate VIP checkout drops.
  2. Synthesizes a natural, empathetic Hindi/English conversational dialogue.
  3. Understands customer objections ("Salary will come on Friday", "Found cheaper on Amazon", "Payment failed twice").
  4. Records a binding **Promise-to-Pay (PTP)** timestamp and pauses automated chasers until the promised date.

### Step 6: Closed-Loop Attribution, Audit Ledger & Metrics
- **Central Event Ledger**: Every state transition (`DETECTED`, `DIAGNOSED`, `INTERVENTION_DISPATCHED`, `PAYMENT_RECEIVED`, `ABORTED_BY_GUARDRAIL`) is logged with an immutable audit hash.
- **Metrics Computed**:
  - **Total Revenue at Risk**: $\sum \text{Amount of Ingested Failures}$.
  - **Total Revenue Recovered**: $\sum \text{Amount of Successful Post-Intervention Transactions}$.
  - **Gross Recovery Rate (%)**: $\frac{\text{Recovered Revenue}}{\text{Revenue at Risk}} \times 100$.
  - **Net Recovery ROI**: $\frac{\text{Recovered Revenue} - \text{Outreach Costs}}{\text{Outreach Costs}}$.
  - **Mean Time to Recover (MTTR)**.

### Step 7: Real-Time Analytics & Command Center Dashboard
- **Modern Glassmorphic Dark-Mode UI**:
  - Responsive single-page application built with modern CSS custom properties and modular JavaScript.
  - Live recovery ticker and metric cards with automatic updates.
  - Interactive **Policy Decision Matrix Editor** (dynamic UI allowing judges to inspect and tweak rules live).
  - **Hinglish Voice Call Studio & Audio Waveform Player** with turn-by-turn dialogue and Promise-to-Pay extraction.
  - One-click **1,000 Event Batch Benchmark Simulator** with real-time analytics and financial ROI breakdowns.
  - Searchable **Audit Ledger** with cryptographic SHA-256 integrity hashes.

---

## 5. Complete Project Repository Structure

```
AI Revenue Recovery/
├── README.md                           # Master Project Overview, Architecture & Run Guide
├── ARCHITECTURE.md                     # Detailed Technical Architecture & Flowcharts
├── POLICY_MATRIX.md                    # Master Policy Catalog & Stopping Rules
├── requirements.txt                    # Python backend dependencies
├── test_backend.py                     # Comprehensive backend test suite (27 unit tests)
├── .env.example                        # Template environment configuration
├── .gitignore                          # Excludes secrets, databases & cache files
│
├── backend/                            # FastAPI Python Backend
│   ├── main.py                         # FastAPI App Entrypoint, CORS & Static Mounts
│   ├── config.py                       # System Settings, API keys, Environment variables
│   │
│   ├── models/                         # Pydantic Schemas
│   │   ├── event.py                    # Normalized Event, Customer, & Payment Schemas
│   │   ├── diagnosis.py                # Diagnosis Result & Root Cause Enums
│   │   ├── policy.py                   # Policy Rule, Action Plan & Guardrail Models
│   │   └── audit.py                    # Audit Log Entry & Recovery Analytics Models
│   │
│   ├── engine/                         # Core Decision Logic
│   │   ├── normalizer.py               # Ingestion & Schema Normalization for all 4 triggers
│   │   ├── rule_diagnoser.py           # Deterministic Rule Engine (~75% coverage, <2ms)
│   │   ├── llm_diagnoser.py            # LLM Fallback Reasoner for ambiguous cart drop-offs
│   │   ├── policy_engine.py            # Policy Table Evaluator & Escalation Sequencer
│   │   └── guardrails.py               # DND Window, Max Attempts, Rate Limiter & Stop Rules
│   │
│   ├── channels/                       # Multi-Channel Dispatchers
│   │   ├── retry_channel.py            # Silent Smart Retry Executor & Optimal Time Window
│   │   ├── message_channel.py          # WhatsApp / SMS Dynamic Payment Link Generator
│   │   └── voice_agent.py              # Hinglish Conversational Voice Agent & PTP Tracker
│   │
│   ├── services/                       # Business Logic & Persistence
│   │   ├── recovery_orchestrator.py    # Master Pipeline: Ingest -> Diagnose -> Decide -> Execute -> Audit
│   │   ├── audit_service.py            # SQLite Audit Ledger & Attribution Tracker
│   │   └── batch_simulator.py          # 1,000+ Synthetic Event Generator & Benchmark Engine
│   │
│   └── routers/                        # API Route Handlers
│       ├── events.py                   # Ingest raw events & manual trigger endpoints
│       ├── recovery.py                 # Run recovery pipelines, test diagnosis & decisions
│       ├── voice.py                    # Voice call simulation & conversational webhooks
│       ├── policy.py                   # CRUD for live policy table inspection
│       └── metrics.py                  # Real-time analytics, recovery totals, audit trail
│
└── frontend/                           # Command Center Dashboard
    ├── index.html                      # Glassmorphic Dark-Mode UI Shell
    ├── css/
    │   ├── design-system.css           # Color tokens, typography, glassmorphism variables
    │   ├── components.css              # Metric cards, policy tables, audio waveforms
    │   └── animations.css              # Pulsing badges, micro-interactions, smooth transitions
    └── js/
        ├── app.js                      # Core navigation, tab switching & initialization
        ├── api.js                      # Centralized fetch client for FastAPI endpoints
        ├── dashboard.js                # KPI metrics calculation & live event ticker
        ├── pipeline.js                 # Interactive 4-step event visualizer
        ├── policy-editor.js            # Policy Matrix table editor & rule toggles
        ├── voice-studio.js             # Voice AI audio waveform player & PTP tracker
        ├── simulator.js                # 1,000 Event batch simulator controller & charts
        └── audit-ledger.js             # Searchable, filterable audit ledger
```

---

## 6. Universal Data Models & Schemas

### 6.1 Normalized Event Schema (`UnifiedEvent`)
```json
{
  "event_id": "evt_rec_982341",
  "source": "PAYMENT_GATEWAY",
  "timestamp": "2026-08-20T16:30:00Z",
  "customer": {
    "customer_id": "cust_8831",
    "name": "Aarav Sharma",
    "phone": "+919876543210",
    "email": "aarav.sharma@example.in",
    "tier": "VIP",
    "risk_score": 0.12,
    "preferred_language": "hinglish"
  },
  "financial": {
    "amount": 14999.00,
    "currency": "INR",
    "item_description": "Annual Enterprise Cloud Pro Subscription",
    "payment_method": "UPI_AUTOPAY"
  },
  "diagnostic_context": {
    "gateway_error_code": "DEBIT_FAILED_PSP_TIMEOUT",
    "gateway_raw_message": "NPCI UPI Switch timed out during mandate debit",
    "http_status": 504,
    "checkout_duration_sec": 180,
    "last_ui_element": "submit_mandate_btn"
  }
}
```

### 6.2 Master Diagnosis Output (`DiagnosisResult`)
```json
{
  "event_id": "evt_rec_982341",
  "engine_type": "DETERMINISTIC_RULES",
  "root_cause": "BANK_SERVER_OUTAGE",
  "sub_category": "UPI_SWITCH_TIMEOUT",
  "confidence": 0.98,
  "explanation": "NPCI switch timeout detected during peak UPI bank traffic window. Card/account is valid.",
  "recommended_strategy": "SMART_SILENT_RETRY",
  "diagnosed_at": "2026-08-20T16:30:00.002Z"
}
```

---

## 7. The Master Policy & Escalation Matrix

The engine executes an auditable, transparent policy matrix rather than opaque code:

| Error Code / Pattern | Root Cause | Customer Segment | Primary Action | Channel | Cooldown / Schedule | Max Retries | Escalation Trigger | Stop Condition |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `BANK_TIMEOUT`, `ISSUER_DOWN` | Bank Switch Outage | All Tiers | **Silent Backend Retry** | Backend Gateway | 45 min delay | 2 retries | If still failing after 2 retries $\rightarrow$ Tier 1 SMS | Customer pays or bank resolves |
| `INSUFFICIENT_FUNDS` | Low Balance | Regular / VIP | **Salary-Cycle Retry** | Backend + WhatsApp | Schedule at 09:00 AM on 1st/5th | 3 retries | If uncollected after 3 days $\rightarrow$ Tier 2 Voice | Explicit user cancellation |
| `3DS_AUTH_FAILED` | Auth / OTP Timeout | VIP / High Value (₹5,000+) | **Instant 1-Click Link** | WhatsApp / SMS | Immediate (2 min) | 2 messages | If unclicked after 4 hours $\rightarrow$ Tier 2 Voice | Payment captured |
| `CHECKOUT_PRICE_DROP` | Price Sensitivity | All Tiers | **Time-Bound Micro-Discount** | WhatsApp / Email | 15 min delay | 1 message | If cart > ₹10,000 & no response $\rightarrow$ Voice Call | User completes order or 24h expires |
| `CART_ABANDONED_HIGH_VALUE` | Ambiguous Friction | VIP (> ₹10,000) | **Empathetic Voice Call** | Hinglish Voice Agent | 30 min delay | 1 call | If unanswered $\rightarrow$ Fallback WhatsApp Pay Link | Promise-to-Pay recorded / Refusal |
| `INVOICE_OVERDUE_30D` | B2B Receivable Delay | Corporate Accounts | **Concierge PTP Call** | Hinglish / Eng Voice | Business hours (10 AM) | 2 calls | Escalate to Human Key Account Exec | Full settlement or Dispute logged |

### Compliance Guardrails Built-in:
1. **TRAI DND Window (21:00 - 08:00 IST)**: Customer-facing voice calls and SMS are automatically held and queued for 08:30 AM dispatch.
2. **Global Velocity Cap**: Maximum 3 interventions per transaction within 72 hours.
3. **Opt-Out Circuit Breaker**: If incoming reply contains `STOP`, `UNSUBSCRIBE`, or fraud dispute, status immediately flips to `PERMANENT_SUPPRESSION`.

---

## 8. FastAPI Endpoints & API Specification

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/events/ingest` | Ingest a single raw event (webhook or checkout drop) |
| `POST` | `/api/recovery/run` | Execute full Ingest $\rightarrow$ Diagnose $\rightarrow$ Decide $\rightarrow$ Execute pipeline |
| `GET`  | `/api/policy/table` | Retrieve active policy decision matrix & stopping rules |
| `PUT`  | `/api/policy/rule/{id}` | Live update of a policy threshold, cooldown, or channel |
| `POST` | `/api/voice/simulate` | Trigger conversational Hinglish voice agent simulation |
| `POST` | `/api/simulator/batch` | Run batch simulation across 1,000 synthetic multi-trigger events |
| `GET`  | `/api/metrics/summary` | Real-time aggregate metrics (Total At-Risk, ₹ Recovered, Recovery %) |
| `GET`  | `/api/audit/logs` | Query chronological audit ledger with cryptographic verification |

---

## 9. Batch Simulation on 1,000+ Events (Benchmark & Verification)

To prove enterprise readiness and agentic efficacy to judges, `Ai Revenue Recovery` includes a built-in **1,000 Event Monte Carlo Benchmark**:

### Synthetic Dataset Distribution
- **450 Failed Payments** (3DS timeouts, insufficient balance, issuer downtime, expired cards).
- **300 Checkout Abandonment Sessions** (coupon hunting, sudden shipping fee sticker shock, UI friction, mobile browser crash).
- **150 Recurring Mandate Failures** (UPI AutoPay renewal drops, e-NACH mandate cancellation).
- **100 Overdue B2B Invoices** (15 to 45 days past due, credit line hold).

### Target Benchmark Results
- **Total Revenue at Risk**: ₹1,24,50,000 (~$150,000 USD)
- **Total Revenue Recovered**: **₹81,92,100 (65.8% Gross Recovery Rate)**
  - *Tier 0 (Silent Retries)*: 38.2% of total recovered (₹0 outreach cost)
  - *Tier 1 (WhatsApp / SMS 1-Click Links)*: 42.6% of total recovered
  - *Tier 2 (Hinglish Voice AI & PTP)*: 19.2% of total recovered (highest ticket size)
- **Net ROI**: **18.4x** recovery yield relative to channel API costs.
- **Rule Engine Latency**: Average 1.4ms | **LLM Fallback Latency**: Average 680ms.

---

## 10. Step-by-Step Implementation & Run Guide

### Prerequisites
- Python 3.10+ installed
- Modern Web browser (Chrome, Edge, Firefox)

### Step 1: Set Up Python Environment
```bash
# Navigate to project root
cd "d:/project_2023_2027/AI Revenue Recovery"

# Create virtual environment (optional)
python -m venv venv
.\venv\Scripts\activate

# Install backend dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment
Copy the example environment file:
```bash
cp .env.example .env
```
*(Optional: Add your `GROQ_API_KEY` to `.env` if you want LLM fallback reasoning; otherwise, the engine smoothly uses built-in offline heuristics).*

### Step 3: Run Backend Test Suite
```bash
python test_backend.py
```
*(All 27 test cases will execute to verify pipeline stages, guardrails, policy matrix, and SQLite ledger).*

### Step 4: Start the Application Server
```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### Step 5: Open the Command Center
- **Interactive UI**: [http://127.0.0.1:8000/frontend/index.html](http://127.0.0.1:8000/frontend/index.html) or [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **UI User Guide**: Refer to [UI_USER_GUIDE.md](file:///d:/project_2023_2027/AI%20Revenue%20Recovery/UI_USER_GUIDE.md) for full interactive walkthrough of all 6 tabs.
- **FastAPI Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Check & Metrics**: [http://127.0.0.1:8000/api/metrics/summary](http://127.0.0.1:8000/api/metrics/summary)

---

## 11. 3-Minute Live Judge Demo Script

1. **0:00 - 0:30 (The Hook & Thesis)**:
   - *"Judges, ₹40,000 Cr of revenue is lost in India each year to failed payments and abandoned checkouts. Most companies write brittle if-else scripts. We built **Ai Revenue Recovery**: a single, bounded, multi-channel decision brain."*
2. **0:30 - 1:15 (The Pipeline in Action)**:
   - Trigger a live Failed Payment (`ISSUER_TIMEOUT`) on the UI.
   - Show how the **Deterministic Rule Engine** diagnoses it in **1.8ms** and triggers **Tier 0 Silent Retry**.
   - Trigger an ambiguous checkout drop-off. Watch the **LLM Reasoner** detect `SHIPPING_STICKER_SHOCK` and generate a tailored WhatsApp 1-click discount link.
3. **1:15 - 2:00 (Hinglish Voice Agent & PTP)**:
   - Trigger a high-value ₹18,000 cart drop.
   - Click "Play Voice Agent Simulation": Listen to the empathetic Hinglish dialogue negotiating an objection and locking in a **Promise-to-Pay (PTP)** date.
4. **2:00 - 2:40 (The Policy Matrix & 1,000 Batch Simulation)**:
   - Open the **Policy Table tab**: Show stopping rules, TRAI DND compliance, and max retry limits.
   - Click **Run 1,000 Event Batch Simulation**: Watch live counters tally **₹80+ Lakhs recovered** at a **65%+ recovery rate**.
5. **2:40 - 3:00 (The Closing Punch)**:
   - *"One engine, two triggers, three bounded channels, one immutable audit ledger. Ready for production on day one."*

---

## 12. Production Backend Configuration & Security

The backend defaults to production-safe behavior:
- Audit logs, suppression state, and contact history are persisted to SQLite (`backend/data/audit_ledger.sqlite3`) instead of volatile memory.
- CORS is configured for local frontend origins.
- Mutating `/api/*` endpoints support API key authentication via `REVRECOVER_API_KEY`.

### Environment Variables

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `REVRECOVER_ENV` | `production` | Runtime environment label returned in health checks. |
| `REVRECOVER_CORS_ORIGINS` | `http://localhost:8000,http://127.0.0.1:8000` | Comma-separated allowed browser origins. |
| `REVRECOVER_API_KEY` | empty | When set, all mutating `/api/*` requests require `X-API-Key`. |
| `REVRECOVER_AUDIT_DB_PATH` | `backend/data/audit_ledger.sqlite3` | SQLite audit ledger path. |
| `REVRECOVER_DEMO_SEED_ON_STARTUP` | `false` | Set `true` only for demos/judging to seed the ledger on app startup. |
| `REVRECOVER_DEMO_SEED_EVENT_COUNT` | `250` | Number of demo events to seed when demo seeding is enabled. |
| `REVRECOVER_AUTO_SEED_EMPTY_METRICS` | `false` | Set `true` if empty metrics/log views should auto-generate demo data. |
| `REVRECOVER_SIMULATE_OUTCOMES_DEFAULT` | `false` | Set `true` for demo mode where `/api/recovery/run` simulates conversion outcomes. |

### Live Provider Integrations

The channel layer is simulation-first by default. Set `REVRECOVER_INTEGRATION_MODE=hybrid` or `live` to call real providers.

| Area | Variables | Notes |
| :--- | :--- | :--- |
| Payment links | `REVRECOVER_PAYMENT_LINK_PROVIDER=razorpay`, `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` | Creates Razorpay Payment Links and returns the provider link ID/URL. |
| Razorpay Webhook | `RAZORPAY_WEBHOOK_SECRET` | Validates HMAC-SHA256 signature on `/api/webhooks/razorpay` to attribute recovered revenue. |
| Payment links | `REVRECOVER_PAYMENT_LINK_PROVIDER=stripe`, `STRIPE_SECRET_KEY` | Creates Stripe Payment Links with event/customer metadata. |
| Stripe Webhook | `STRIPE_WEBHOOK_SECRET` | Validates `Stripe-Signature` on `/api/webhooks/stripe` to attribute recovered revenue. |
| WhatsApp | `REVRECOVER_MESSAGE_PROVIDER=whatsapp`, `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID` | Sends via Meta WhatsApp Cloud API. Use `WHATSAPP_TEMPLATE_NAME` for approved templates. |
| SMS | `REVRECOVER_MESSAGE_PROVIDER=twilio`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER` or `TWILIO_MESSAGING_SERVICE_SID` | Sends SMS through Twilio Programmable Messaging. |
| Voice | `REVRECOVER_VOICE_PROVIDER=twilio`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_VOICE_FROM_NUMBER` | Initiates outbound Twilio calls using generated TwiML. |
| Tier 0 retry | `REVRECOVER_RETRY_WEBHOOK_URL`, `REVRECOVER_RETRY_WEBHOOK_API_KEY` | Hands silent retry work to the merchant system that owns saved payment tokens. |

`simulation` never calls providers, `hybrid` falls back to demo artifacts if providers fail, and `live` returns provider failures in the execution result. Webhooks at `/api/webhooks/razorpay` and `/api/webhooks/stripe` close the attribution loop by recording provider-confirmed payments directly into the immutable SQLite audit ledger.

---
*Built with ❤️ for AI Revenue Recovery.*
