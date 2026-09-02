"""
Routers package for Ai Revenue Recovery API.
"""

from .events import router as events_router
from .recovery import router as recovery_router
from .voice import router as voice_router
from .policy import router as policy_router
from .metrics import router as metrics_router
from .webhooks import router as webhooks_router

__all__ = [
    "events_router",
    "recovery_router",
    "voice_router",
    "policy_router",
    "metrics_router",
    "webhooks_router",
]

