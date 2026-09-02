# 🖥️ Ai Revenue Recovery: Complete UI User Guide

> **A comprehensive, step-by-step guide to operating the Ai Revenue Recovery Command Center & Autonomous Recovery Engine through the Web UI.**

---

## 📑 Table of Contents

1. [Quick Start & UI Access](#1-quick-start--ui-access)
2. [Global Header HUD (Heads-Up Display)](#2-global-header-hud-heads-up-display)
3. [Tab 1: Dashboard & Live KPIs](#3-tab-1-dashboard--live-kpis)
4. [Tab 2: Interactive 5-Stage Pipeline Studio](#4-tab-2-interactive-5-stage-pipeline-studio)
5. [Tab 3: Policy Matrix & Regulatory Guardrails](#5-tab-3-policy-matrix--regulatory-guardrails)
6. [Tab 4: Hinglish Voice AI Studio & PTP Extraction](#6-tab-4-hinglish-voice-ai-studio--ptp-extraction)
7. [Tab 5: 1,000+ Event Benchmark Simulator](#7-tab-5-1000-event-benchmark-simulator)
8. [Tab 6: Cryptographic SHA-256 Audit Ledger](#8-tab-6-cryptographic-sha-256-audit-ledger)
9. [Step-by-Step Demo Walkthroughs](#9-step-by-step-demo-walkthroughs)
10. [Troubleshooting & FAQs](#10-troubleshooting--faqs)

---

## 1. Quick Start & UI Access

### Prerequisites
- Python 3.10+ installed
- Dependencies installed (`pip install -r requirements.txt`)

### Launching the Application
Run the backend server from the project root directory:

```bash
# Windows PowerShell / CMD
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

### Opening the UI
Open your web browser (Chrome, Edge, Firefox, or Safari) and navigate to:
👉 **`http://127.0.0.1:8000`**

*(Interactive Swagger API docs are also available at `http://127.0.0.1:8000/docs`)*.

---

## 2. Global Header HUD (Heads-Up Display)

The top header stays pinned across all tabs and displays real-time system status:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ ⚡ Ai Revenue Recovery v1.0.0 16:30:15 IST │ ● TRAI Window Clear │ ● Engine ONLINE │ SIM │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

* **⚡ Brand & Version**: Shows current engine release version (`v1.0.0`).
* **IST Time Clock**: Live Indian Standard Time clock (`UTC + 5:30`) used by the engine to evaluate time-of-day policies.
* **TRAI Regulatory Window Status**:
  * 🟢 **`TRAI Window Clear`** (08:30 to 21:00 IST): Communication window is active. Outbound WhatsApp/SMS and Voice AI calls are permitted.
  * 🟡 **`DND (Night Hold)`** (21:00 to 08:30 IST): Automatic Indian regulatory compliance hold. Outbound calls and SMS are held until morning; only silent Tier 0 bank retries execute.
* **Engine Status**: Live health indicator of the backend orchestrator.
* **Mode Badge**: Indicates whether channels are in `SIMULATION` or `LIVE_PRODUCTION` mode.

---

## 3. Tab 1: Dashboard & Live KPIs

The **Dashboard** is the financial command center for tracking revenue recovery yields and efficiency.

```
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ Revenue At Risk │ │ Total Recovered │ │ Recovery Rate   │ │ Net ROI Yield   │ │ Active PTP Held │
│   ₹1,24,50,000  │ │   ₹81,92,100    │ │     65.8%       │ │     18.4x       │ │       24        │
└─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘
```

### Features & How to Read:
1. **Primary KPI Cards**:
   * **Revenue At Risk**: Cumulative gross value of all ingested failures across 4 triggers.
   * **Total Recovered**: Total rupee amount successfully recovered.
   * **Gross Recovery Rate**: Percentage of at-risk revenue captured back (>60% benchmark target).
   * **Net Recovery ROI**: Rupee yield gained per ₹1 spent on outreach communications.
   * **Active PTP & Held**: Count of customers on active Promise-to-Pay callback schedules.

2. **Tier-Wise Sub-KPI Card Strip**:
   * **Tier 0 (Silent Retries)**: Value won back at **₹0.00** outreach cost via smart bank settlement timing.
   * **Tier 1 (1-Click Pay Links)**: Value won back via interactive WhatsApp/SMS tokenized payment links.
   * **Tier 2 (Hinglish Voice AI)**: Value won back via conversational voice calls for high-ticket items and B2B invoices.

3. **Live Provider Integrations Grid**:
   * Shows real-time connectivity status across Payment Gateway, WhatsApp/SMS, Whisper/TTS Voice, and Direct Bank Retries.

4. **Interactive Analytics Charts**:
   * **Channel Yield & Outreach Cost Analysis**: Visualizes cost-effectiveness across all recovery tiers.
   * **Root Cause Breakdown**: Interactive donut chart breaking down failure types (`INSUFFICIENT_FUNDS`, `3DS_TIMEOUT`, `MANDATE_EXPIRED`, etc.).

5. **Live Autonomous Recovery Stream**:
   * Auto-updating activity ticker showing real-time decisions, recovery payouts, and state transitions.

---

## 4. Tab 2: Interactive 5-Stage Pipeline Studio

The **Pipeline Studio** lets you test real-world failure events against the 5-stage AI recovery engine interactively.

```mermaid
flowchart LR
    S1[1. Ingest & Normalize] --> S2[2. Dual-Speed Diagnosis]
    S2 --> S3[3. Policy & Guardrails]
    S3 --> S4[4. Tiered Execution]
    S4 --> S5[5. SHA-256 Audit]
```

### Step-by-Step Instructions:

1. **Select a Scenario**:  
   Click any test scenario card in the top grid:
   * 💳 **Insufficient Balance UPI** (`₹2,499` - Failed gateway payment)
   * 🔐 **3DS OTP Dropout** (`₹8,750` - Card authentication drop)
   * 🛒 **High-Value Cart Abandonment** (`₹42,999` - E-commerce checkout drop)
   * 🔄 **Mandate Execution Failure** (`₹1,299` - Recurring subscription drop)
   * 🏢 **B2B Net-30 Overdue** (`₹1,85,000` - ERP aging invoice)
   * 🛑 **Hard Card Decline (Stolen)** (Security suppression guardrail)

2. **Inspect Scenario Payload**:  
   Review the raw JSON parameters in the **Payload Snapshot** window.

3. **Execute Pipeline**:  
   Click the **`Execute 5-Stage Brain`** button. Watch the stepper animate through all 5 stages:
   * **Stage 1 (Normalized Event)**: Normalizes disparate trigger formats into standard schema.
   * **Stage 2 (Dual-Speed Diagnosis)**: Shows sub-2ms deterministic rule match or LLM fallback classification.
   * **Stage 3 (Policy Decision)**: Applies cooldowns, discount limits, and TRAI DND checks.
   * **Stage 4 (Channel Action)**: Dispatches Tier 0, Tier 1, or Tier 2 outreach action.
   * **Stage 5 (Cryptographic Audit)**: Computes SHA-256 state hash and immutably records the entry.

---

## 5. Tab 3: Policy Matrix & Regulatory Guardrails

The **Policy Matrix** tab displays the rule catalog that governs the AI brain's decisions.

### Features:

1. **TRAI Regulatory Status Banner**:
   * Displays live Indian Standard Time and compliance window (`21:00 to 08:30 IST` nighttime quiet hours).

2. **Live Editable Policy Table**:
   * **Policy ID**: Unique rule identifier (e.g., `POL_AUTO_RETRY_BANK_DOWN`, `POL_UPI_LOW_BAL_SALARY`, `POL_CART_ABANDON_HIGH_TICKET`).
   * **Trigger & Root Cause**: Matching condition.
   * **Channel Tier**: Tier 0, 1, or 2.
   * **Cooldown Window**: Minimum required cooldown between customer contacts (e.g., 4h, 24h).
   * **Max Retries**: Strict touchpoint limit to prevent spam.
   * **Max Discount %**: Permitted dynamic concession limit.
   * **Stop Condition**: Rule that terminates retries (e.g., `PAYMENT_SUCCESS`, `DND_ACTIVE`).

3. **Reset Matrix**:
   * Click **`Reset Matrix to Defaults`** to restore factory default configuration anytime.

---

## 6. Tab 4: Hinglish Voice AI Studio & PTP Extraction

The **Voice AI Studio** allows you to test the Tier 2 conversational voice agent with natural Hindi-English code-switching and **Promise-to-Pay (PTP)** commitment extraction.

### How to Use:

1. **Select a Voice Conversation**:
   * Use the scenario dropdown to pick:
     * `Salary Delay - Cloud Pro Renewal (Aarav)`: Handles cash-flow delay until salary date.
     * `High-Value Cart Drop - MacBook Air (Vikram)`: Resolves pricing objection with bundle offer.
     * `B2B Net-30 Overdue - Nexus Logix (Sunil)`: Professional vendor invoice reconciliation.

2. **Play Hinglish Dialogue**:
   * Click **`▶ Play`** on the audio player.
   * The audio visualizer animates real-time waveform bars.
   * The turn-by-turn dialogue highlights spoken lines dynamically.

3. **Lock Promise-to-Pay (PTP)**:
   * View the extracted settlement date in the **PTP Extracted Card** (e.g., `2026-08-28 10:00 AM IST`).
   * Click **`Lock PTP & SMS`** to commit the promise to the backend ledger and trigger a payment reminder.

---

## 7. Tab 5: 1,000+ Event Benchmark Simulator

The **Benchmark Simulator** executes Monte Carlo stress tests across 1,000+ multi-trigger events to verify recovery throughput and financial returns.

### How to Run:

1. Enter desired event count (default: `1000`, range: `50` to `5000`).
2. Click **`Run 1,000 Event Benchmark`**.
3. Watch the progress bar simulate:
   * 450 Failed Payment Webhooks
   * 300 Cart Abandonment Sessions
   * 150 Recurring Mandate Drops
   * 100 B2B Overdue Invoices
4. Review the verified outputs: Total ₹ Recovered, Recovery Rate %, Net ROI, and Tier 0/1/2 distribution.

---

## 8. Tab 6: Cryptographic SHA-256 Audit Ledger

The **Audit Ledger** provides a tamper-proof record of every event processed by the engine.

### How to Inspect & Filter:

1. **Search**: Search by customer name, event ID, root cause, or policy.
2. **Filter by Status**: Click `All`, `Recovered`, `In Progress`, or `Suppressed`.
3. **Inspect Record Modal**: Click any row or SHA-256 hash to open the detailed record inspector modal showing full event parameters and previous/current hash chain verification.
4. **Clear Ledger**: Click `Clear Ledger` to reset ledger records for testing.

---

## 9. Step-by-Step Demo Walkthroughs

### 🎬 Demo 1: Instant Gateway Recovery (30 Seconds)
1. Go to **5-Stage Pipeline Studio**.
2. Click the **Insufficient Balance UPI** card.
3. Click **`Execute 5-Stage Brain`**.
4. Observe the sub-2ms deterministic diagnosis, policy evaluation, Tier 0 retry scheduling, and SHA-256 hash generation.
5. Switch to **Cryptographic Audit Ledger** to view the recorded transaction.

---

### 🎬 Demo 2: Hinglish Voice Call & PTP Lock (45 Seconds)
1. Go to **Hinglish Voice AI Studio**.
2. Select `Salary Delay - Cloud Pro Renewal (Aarav)`.
3. Click **`▶ Play`** to listen to the code-switched Hinglish dialogue.
4. Review the extracted PTP date (`2026-08-28`).
5. Click **`Lock PTP & SMS`** to record the commitment.

---

### 🎬 Demo 3: 1,000 Event Simulation (20 Seconds)
1. Go to **1,000 Event Benchmark**.
2. Click **`Run 1,000 Event Benchmark`**.
3. Once completed, navigate to **Dashboard & KPIs** to see all live charts and KPI metrics refreshed with the 1,000 simulated events.

---

## 10. Troubleshooting & FAQs

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| **KPIs show ₹0 or "Cannot connect"** | Backend server is not running | Start the server with `uvicorn backend.main:app --reload` on port 8000. |
| **TRAI status says "DND (Night Hold)"** | Current IST time is 21:00 - 08:30 IST | This is expected regulatory compliance behavior. Non-urgent communications are held until morning. |
| **How to view raw REST API specs?** | Need interactive endpoints | Visit `http://127.0.0.1:8000/docs` in your browser. |

---

*Related Documentation: [ARCHITECTURE.md](file:///d:/project_2023_2027/AI%20Revenue%20Recovery/ARCHITECTURE.md) • [POLICY_MATRIX.md](file:///d:/project_2023_2027/AI%20Revenue%20Recovery/POLICY_MATRIX.md) • [README.md](file:///d:/project_2023_2027/AI%20Revenue%20Recovery/README.md)*
