"""
Regulatory, Compliance, and Economic Guardrail Engine for Ai Revenue Recovery.
Enforces TRAI DND hours (India), customer fatigue limits, persistent opt-outs,
and cost-benefit guardrails.
"""

import sqlite3
import threading
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional, Tuple, Dict, Any

from ..config import settings
from ..models.event import UnifiedEvent
from ..models.policy import ChannelTier, GuardrailCheckResult


ZERO_HASH = "0000000000000000000000000000000000000000000000000000000000000000"


class GuardrailEngine:
    """
    Evaluates regulatory compliance, anti-spam fatigue, customer suppression,
    and unit economic viability before any outreach is executed.
    """

    _lock = threading.RLock()
    _initialized = False

    @classmethod
    def _db_path(cls) -> Path:
        return Path(settings.AUDIT_DB_PATH)

    @classmethod
    def _connect(cls) -> sqlite3.Connection:
        conn = sqlite3.connect(cls._db_path(), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    @classmethod
    def initialize(cls) -> None:
        with cls._lock:
            db_path = cls._db_path()
            db_path.parent.mkdir(parents=True, exist_ok=True)
            with cls._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS customer_suppression (
                        customer_id TEXT PRIMARY KEY,
                        reason TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS contact_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        customer_id TEXT NOT NULL,
                        touched_at TEXT NOT NULL,
                        channel TEXT NOT NULL
                    )
                    """
                )
                conn.execute("CREATE INDEX IF NOT EXISTS idx_contact_customer_time ON contact_history(customer_id, touched_at)")
            cls._initialized = True

    @classmethod
    def _ensure_initialized(cls) -> None:
        if not cls._initialized:
            cls.initialize()

    @staticmethod
    def get_current_ist_time() -> datetime:
        """Returns the current Indian Standard Time (UTC+5:30)."""
        utc_now = datetime.now(timezone.utc)
        ist_offset = timedelta(hours=5, minutes=30)
        return utc_now + ist_offset

    @classmethod
    def is_trai_dnd_active(cls) -> Tuple[bool, Optional[datetime]]:
        """
        Checks if the current time falls inside the TRAI DND Window (21:00 to 08:30 IST).
        Returns (is_dnd, next_allowed_window_time in UTC).
        """
        ist_now = cls.get_current_ist_time()
        hour = ist_now.hour
        minute = ist_now.minute

        is_night = (
            hour >= settings.DND_START_HOUR
            or hour < settings.DND_END_HOUR
            or (hour == settings.DND_END_HOUR and minute < settings.DND_END_MINUTE)
        )

        if is_night:
            if hour >= settings.DND_START_HOUR:
                next_morning = (ist_now + timedelta(days=1)).replace(hour=8, minute=30, second=0, microsecond=0)
            else:
                next_morning = ist_now.replace(hour=8, minute=30, second=0, microsecond=0)
            return True, next_morning - timedelta(hours=5, minutes=30)

        return False, None

    @classmethod
    def _is_suppressed(cls, customer_id: str) -> bool:
        cls._ensure_initialized()
        with cls._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM customer_suppression WHERE customer_id = ? LIMIT 1",
                (customer_id,),
            ).fetchone()
        return row is not None

    @classmethod
    def _touches_in_window(cls, customer_id: str, hours: int = 72) -> int:
        cls._ensure_initialized()
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
        with cls._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS count FROM contact_history WHERE customer_id = ? AND touched_at > ?",
                (customer_id, cutoff),
            ).fetchone()
        return int(row["count"])

    @classmethod
    def check_guardrails(
        cls,
        event: UnifiedEvent,
        proposed_channel: ChannelTier,
        channel_cost_inr: float,
    ) -> GuardrailCheckResult:
        cls._ensure_initialized()
        applied_rules = []

        # 1. Suppression / Opt-Out Check
        if event.customer.opted_out or cls._is_suppressed(event.customer.customer_id):
            applied_rules.append("RULE_SUPPRESSION_OPT_OUT")
            return GuardrailCheckResult(
                passed=False,
                suppression_active=True,
                halt_reason="Customer has opted out of automated communications (Circuit Breaker active).",
                applied_rules=applied_rules,
            )

        # 2. Fatigue & Max Touches Check
        touches_72h = max(
            event.customer.failed_attempts_72h,
            cls._touches_in_window(event.customer.customer_id, hours=72),
        )
        if touches_72h >= settings.MAX_TOUCHES_PER_EVENT:
            applied_rules.append("RULE_FATIGUE_MAX_TOUCHES_EXCEEDED")
            return GuardrailCheckResult(
                passed=False,
                fatigue_limit_hit=True,
                halt_reason=f"Fatigue limit reached ({touches_72h} touches in 72h). Suppressing further outreach.",
                applied_rules=applied_rules,
            )

        # 3. Economic Viability Check
        cart_value = event.financial.amount
        if proposed_channel != ChannelTier.TIER_0_SILENT_RETRY and cart_value > 0:
            cost_ratio = channel_cost_inr / cart_value
            if cost_ratio > settings.MAX_CHANNEL_COST_RATIO:
                applied_rules.append("RULE_ECONOMIC_GUARDRAIL_EXCEEDED")
                return GuardrailCheckResult(
                    passed=False,
                    economic_viability_passed=False,
                    halt_reason=(
                        f"Channel cost (INR {channel_cost_inr:.2f}) exceeds "
                        f"{settings.MAX_CHANNEL_COST_RATIO * 100}% of cart value (INR {cart_value:.2f})."
                    ),
                    applied_rules=applied_rules,
                )

        # 4. TRAI DND Window Enforcement (Exempts Tier 0 Silent Retries)
        dnd_active = False
        scheduled_release = None
        if proposed_channel in [ChannelTier.TIER_1_MESSAGE_LINK, ChannelTier.TIER_2_VOICE_CALL]:
            is_dnd, next_time = cls.is_trai_dnd_active()
            if is_dnd:
                dnd_active = True
                scheduled_release = next_time
                applied_rules.append("RULE_TRAI_DND_WINDOW_QUEUED")

        applied_rules.append("RULE_GUARDRAIL_COMPLIANCE_PASSED")

        return GuardrailCheckResult(
            passed=True,
            dnd_active=dnd_active,
            dnd_scheduled_for=scheduled_release,
            fatigue_limit_hit=False,
            suppression_active=False,
            economic_viability_passed=True,
            halt_reason=None if not dnd_active else "Outreach scheduled for release at 08:30 IST to comply with TRAI DND.",
            applied_rules=applied_rules,
        )

    @classmethod
    def record_touch(cls, customer_id: str, channel: str = "UNKNOWN") -> None:
        """Records an outreach touch in persistent contact history."""
        cls._ensure_initialized()
        with cls._lock:
            with cls._connect() as conn:
                conn.execute(
                    "INSERT INTO contact_history (customer_id, touched_at, channel) VALUES (?, ?, ?)",
                    (customer_id, datetime.now(timezone.utc).isoformat(), channel),
                )

    @classmethod
    def add_to_suppression(cls, customer_id: str, reason: str = "CUSTOMER_OPT_OUT") -> None:
        """Suppresses customer permanently until an operator removes them from storage."""
        cls._ensure_initialized()
        with cls._lock:
            with cls._connect() as conn:
                conn.execute(
                    """
                    INSERT INTO customer_suppression (customer_id, reason, created_at)
                    VALUES (?, ?, ?)
                    ON CONFLICT(customer_id) DO UPDATE SET
                        reason = excluded.reason,
                        created_at = excluded.created_at
                    """,
                    (customer_id, reason, datetime.now(timezone.utc).isoformat()),
                )

    @classmethod
    def health_status(cls) -> Dict[str, Any]:
        cls._ensure_initialized()
        with cls._connect() as conn:
            suppressed = conn.execute("SELECT COUNT(*) AS count FROM customer_suppression").fetchone()["count"]
            contacts = conn.execute("SELECT COUNT(*) AS count FROM contact_history").fetchone()["count"]
        return {
            "suppressed_customers": int(suppressed),
            "contact_history_entries": int(contacts),
        }
