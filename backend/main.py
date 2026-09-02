"""
FastAPI Application Entrypoint for Ai Revenue Recovery Engine.
Autonomous AI Revenue Recovery Engine with Hybrid Diagnosis, Policy Matrix,
Multi-Channel Execution (Tier 0/1/2), and Persistent Audit Ledger.
"""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .engine.guardrails import GuardrailEngine
from .routers.events import router as events_router
from .routers.recovery import router as recovery_router
from .routers.voice import router as voice_router
from .routers.policy import router as policy_router
from .routers.metrics import router as metrics_router
from .routers.webhooks import router as webhooks_router
from .services.audit_service import AuditService
from .services.batch_simulator import BatchSimulator


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("revrecover.backend")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Ai Revenue Recovery Engine v%s (%s)", settings.VERSION, settings.ENVIRONMENT)
    AuditService.initialize()
    GuardrailEngine.initialize()
    logger.info("Audit ledger initialized: %s", AuditService.health_status()["db_path"])

    if settings.DEMO_SEED_ON_STARTUP:
        try:
            BatchSimulator.run_benchmark(
                total_events=settings.DEMO_SEED_EVENT_COUNT,
                reset_ledger_first=True,
            )
            logger.info("Demo seed enabled: inserted %s benchmark events.", settings.DEMO_SEED_EVENT_COUNT)
        except Exception as exc:
            logger.warning("Could not pre-seed demo data: %s", str(exc))

    yield


app = FastAPI(
    title="Ai Revenue Recovery Engine API",
    description=(
        "Autonomous AI Revenue Recovery Engine. Unified ingestion, hybrid rules + LLM diagnosis, "
        "policy guardrails, tiered execution, and persistent audit analytics."
    ),
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_and_auth(request: Request, call_next):
    start_time = time.perf_counter()

    if _requires_api_key(request):
        provided_key = request.headers.get("X-API-Key", "")
        if provided_key != settings.API_KEY:
            return JSONResponse(
                status_code=401,
                content={"detail": "Missing or invalid X-API-Key header."},
            )

    response = await call_next(request)
    process_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
    response.headers["X-Process-Time-Ms"] = str(process_time_ms)
    response.headers["X-Engine"] = "Ai-Revenue-Recovery-v1.0"
    return response


def _requires_api_key(request: Request) -> bool:
    if not settings.API_KEY:
        return False
    if not request.url.path.startswith(settings.API_V1_PREFIX):
        return False
    if request.url.path.startswith(f"{settings.API_V1_PREFIX}/webhooks"):
        return False
    if request.method.upper() in {"GET", "HEAD", "OPTIONS"}:
        return False
    return True


app.include_router(events_router, prefix=settings.API_V1_PREFIX)
app.include_router(recovery_router, prefix=settings.API_V1_PREFIX)
app.include_router(voice_router, prefix=settings.API_V1_PREFIX)
app.include_router(policy_router, prefix=settings.API_V1_PREFIX)
app.include_router(metrics_router, prefix=settings.API_V1_PREFIX)
app.include_router(webhooks_router, prefix=settings.API_V1_PREFIX)


from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

if FRONTEND_DIR.exists():
    css_dir = FRONTEND_DIR / "css"
    js_dir = FRONTEND_DIR / "js"
    if css_dir.exists():
        app.mount("/css", StaticFiles(directory=str(css_dir)), name="css")
    if js_dir.exists():
        app.mount("/js", StaticFiles(directory=str(js_dir)), name="js")


@app.get("/", tags=["Health & Status"])
async def root(request: Request):
    accept = request.headers.get("accept", "")
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists() and "text/html" in accept:
        return FileResponse(index_file)

    if index_file.exists() and "application/json" not in accept:
        return FileResponse(index_file)

    return {
        "engine": "Ai Revenue Recovery Autonomous Revenue Recovery Engine",
        "status": "ONLINE",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "api_docs": "/docs",
        "frontend_ui": "/",
        "endpoints": {
            "metrics": "/api/metrics/summary",
            "audit_ledger": "/api/audit/logs",
            "policy_table": "/api/policy/table",
            "samples": "/api/events/samples",
            "voice_scenarios": "/api/voice/scenarios",
            "batch_simulator": "/api/simulator/batch",
            "webhooks_razorpay": "/api/webhooks/razorpay",
            "webhooks_stripe": "/api/webhooks/stripe",
        },
    }


@app.get("/health", tags=["Health & Status"])
async def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "service": "revrecover-backend",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "storage": AuditService.health_status(),
        "guardrails": GuardrailEngine.health_status(),
        "integrations": {
            "mode": settings.INTEGRATION_MODE,
            "payment_link_provider": settings.PAYMENT_LINK_PROVIDER,
            "payment_link_configured": bool(
                (settings.PAYMENT_LINK_PROVIDER == "razorpay" and settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET)
                or (settings.PAYMENT_LINK_PROVIDER == "stripe" and settings.STRIPE_SECRET_KEY)
            ),
            "message_provider": settings.MESSAGE_PROVIDER,
            "message_configured": bool(
                (settings.MESSAGE_PROVIDER == "whatsapp" and settings.WHATSAPP_ACCESS_TOKEN and settings.WHATSAPP_PHONE_NUMBER_ID)
                or (settings.MESSAGE_PROVIDER == "twilio" and settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN)
            ),
            "voice_provider": settings.VOICE_PROVIDER,
            "voice_configured": bool(
                settings.VOICE_PROVIDER == "twilio"
                and settings.TWILIO_ACCOUNT_SID
                and settings.TWILIO_AUTH_TOKEN
                and (settings.TWILIO_VOICE_FROM_NUMBER or settings.TWILIO_FROM_NUMBER)
            ),
            "retry_webhook_configured": bool(settings.RETRY_WEBHOOK_URL),
            "razorpay_webhook_configured": bool(settings.RAZORPAY_WEBHOOK_SECRET),
            "stripe_webhook_configured": bool(settings.STRIPE_WEBHOOK_SECRET),
        },
        "demo_seed_on_startup": settings.DEMO_SEED_ON_STARTUP,
        "api_key_required_for_writes": bool(settings.API_KEY),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)

