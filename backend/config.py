"""
System configuration settings and environment constants for Ai Revenue Recovery Engine.
"""

from pathlib import Path
from typing import List
from pydantic import BaseModel
import os


BASE_DIR = Path(__file__).resolve().parent


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_list(name: str, default: List[str]) -> List[str]:
    raw = os.getenv(name)
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


class SystemSettings(BaseModel):
    PROJECT_NAME: str = "Ai Revenue Recovery Engine"
    API_V1_PREFIX: str = "/api"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("REVRECOVER_ENV", "production")

    # CORS Configuration. Use REVRECOVER_CORS_ORIGINS as a comma-separated list.
    CORS_ORIGINS: List[str] = _env_list(
        "REVRECOVER_CORS_ORIGINS",
        [
            "http://localhost:4200",
            "http://127.0.0.1:4200",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ],
    )

    # Optional write-protection for API routes. If set, mutating /api requests must
    # include X-API-Key with this value.
    API_KEY: str = os.getenv("REVRECOVER_API_KEY", "")

    # Persistent audit ledger storage.
    AUDIT_DB_PATH: str = os.getenv(
        "REVRECOVER_AUDIT_DB_PATH",
        str(BASE_DIR / "data" / "audit_ledger.sqlite3"),
    )

    # Demo data is useful for judging/local dashboards, but must be opt-in.
    DEMO_SEED_ON_STARTUP: bool = _env_bool("REVRECOVER_DEMO_SEED_ON_STARTUP", False)
    DEMO_SEED_EVENT_COUNT: int = int(os.getenv("REVRECOVER_DEMO_SEED_EVENT_COUNT", "250"))
    AUTO_SEED_EMPTY_METRICS: bool = _env_bool("REVRECOVER_AUTO_SEED_EMPTY_METRICS", False)
    SIMULATE_OUTCOMES_DEFAULT: bool = _env_bool("REVRECOVER_SIMULATE_OUTCOMES_DEFAULT", False)

    # TRAI DND Compliance Hours (Indian Standard Time in 24h format)
    # Regulatory compliance: No promotional voice/SMS between 21:00 (9 PM) and 08:30 (8:30 AM) IST
    DND_START_HOUR: int = 21
    DND_START_MINUTE: int = 0
    DND_END_HOUR: int = 8
    DND_END_MINUTE: int = 30

    # Economic Guardrail: Outreach cost cannot exceed 10% of potential recovery amount
    MAX_CHANNEL_COST_RATIO: float = 0.10

    # Fatigue limits: Max touches per event within 72 hours
    MAX_TOUCHES_PER_EVENT: int = 3
    MIN_TOUCH_COOLDOWN_HOURS: int = 4
    MIN_VOICE_COOLDOWN_HOURS: int = 24

    # Channel Cost Model (in INR)
    COST_TIER_0_RETRY: float = 0.00
    COST_TIER_1_SMS: float = 0.18
    COST_TIER_1_WHATSAPP: float = 0.75
    COST_TIER_2_VOICE_PER_MIN: float = 1.75
    COST_TIER_2_DEFAULT_CALL: float = 3.50

    # LLM Settings (Optional API keys, fallback to smart offline reasoning)
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # External provider integration mode:
    # - simulation: never call external providers.
    # - hybrid: call configured providers, fall back to simulated artifacts if they fail.
    # - live: call configured providers and surface provider failures in execution results.
    INTEGRATION_MODE: str = os.getenv("REVRECOVER_INTEGRATION_MODE", "simulation").lower()

    PAYMENT_LINK_PROVIDER: str = os.getenv("REVRECOVER_PAYMENT_LINK_PROVIDER", "simulation").lower()
    RAZORPAY_KEY_ID: str = os.getenv("RAZORPAY_KEY_ID", "")
    RAZORPAY_KEY_SECRET: str = os.getenv("RAZORPAY_KEY_SECRET", "")
    RAZORPAY_WEBHOOK_SECRET: str = os.getenv("RAZORPAY_WEBHOOK_SECRET", "")
    STRIPE_SECRET_KEY: str = os.getenv("STRIPE_SECRET_KEY", "")
    STRIPE_WEBHOOK_SECRET: str = os.getenv("STRIPE_WEBHOOK_SECRET", "")

    MESSAGE_PROVIDER: str = os.getenv("REVRECOVER_MESSAGE_PROVIDER", "simulation").lower()
    WHATSAPP_ACCESS_TOKEN: str = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
    WHATSAPP_PHONE_NUMBER_ID: str = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    WHATSAPP_GRAPH_VERSION: str = os.getenv("WHATSAPP_GRAPH_VERSION", "v20.0")
    WHATSAPP_TEMPLATE_NAME: str = os.getenv("WHATSAPP_TEMPLATE_NAME", "")
    WHATSAPP_TEMPLATE_LANGUAGE: str = os.getenv("WHATSAPP_TEMPLATE_LANGUAGE", "en_US")

    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_FROM_NUMBER: str = os.getenv("TWILIO_FROM_NUMBER", "")
    TWILIO_MESSAGING_SERVICE_SID: str = os.getenv("TWILIO_MESSAGING_SERVICE_SID", "")

    VOICE_PROVIDER: str = os.getenv("REVRECOVER_VOICE_PROVIDER", "simulation").lower()
    TWILIO_VOICE_FROM_NUMBER: str = os.getenv("TWILIO_VOICE_FROM_NUMBER", "")
    TWILIO_VOICE_STATUS_CALLBACK_URL: str = os.getenv("TWILIO_VOICE_STATUS_CALLBACK_URL", "")

    # Optional merchant-owned retry endpoint for Tier 0 silent retries. The backend
    # cannot re-charge cards/mandates directly without the merchant's saved payment
    # instrument context, so live retry is exposed as a signed webhook handoff.
    RETRY_WEBHOOK_URL: str = os.getenv("REVRECOVER_RETRY_WEBHOOK_URL", "")
    RETRY_WEBHOOK_API_KEY: str = os.getenv("REVRECOVER_RETRY_WEBHOOK_API_KEY", "")


settings = SystemSettings()
