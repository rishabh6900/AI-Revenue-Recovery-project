# Session 3: Conda Setup & Execution Guide

## 👤 User Prompt
> *"can you tell me how to run it use under the conda env"*

---

## 🤖 Assistant Response & Execution Instructions

Here is the complete step-by-step guide to run **Ai Revenue Recovery** inside a **Conda environment** on Windows:

---

### Step 1: Open your Terminal
Open **Anaconda Prompt**, **PowerShell**, or **Command Prompt (cmd)**.

---

### Step 2: Create and Activate a Conda Environment

```bash
# 1. Create a new Conda environment with Python 3.11 (or 3.10)
conda create -n revrecover python=3.11 -y

# 2. Activate the environment (or use your custom env: conda activate Ai_revenue_recovery)
conda activate revrecover
```

---

### Step 3: Navigate to the Project Root

```bash
cd "d:\project_2023_2027\AI Revenue Recovery"
```

---

### Step 4: Install Dependencies from `requirements.txt`

```bash
pip install -r requirements.txt
```

---

### Step 5: (Optional) Run the Backend Verification Test Suite

Run this quick test to make sure all models, rules, policy engines, and audit services pass:

```bash
python test_backend.py
```

---

### Step 6: Start the Server

#### Option A: Normal / Demo Mode (Recommended for Testing & Judging)
This automatically loads the frontend and enables live simulations:

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

#### Option B: Pre-Seeded Demo Data Mode (Optional)
If you want the dashboard pre-populated with 250 benchmark events on launch:

- **In PowerShell:**
  ```powershell
  $env:REVRECOVER_DEMO_SEED_ON_STARTUP="true"
  $env:REVRECOVER_AUTO_SEED_EMPTY_METRICS="true"
  $env:REVRECOVER_SIMULATE_OUTCOMES_DEFAULT="true"
  python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
  ```

- **In Command Prompt (cmd) / Anaconda Prompt:**
  ```cmd
  set REVRECOVER_DEMO_SEED_ON_STARTUP=true
  set REVRECOVER_AUTO_SEED_EMPTY_METRICS=true
  set REVRECOVER_SIMULATE_OUTCOMES_DEFAULT=true
  python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
  ```

---

### Step 7: Open in Your Browser

Once the server is running, open your web browser to:

| Destination | URL | Description |
| :--- | :--- | :--- |
| **Command Center UI** | [http://127.0.0.1:8000/](http://127.0.0.1:8000/) | Full interactive dashboard, 5-stage pipeline, voice studio, and policy editor |
| **Swagger API Docs** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Interactive FastAPI OpenAPI documentation |
| **Health Check** | [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) | System health and SQLite storage status |

---

### Stopping the Server
Press `Ctrl + C` in your terminal to stop the server when done.
