"""
Real-time Analytics, Audit Ledger, and Benchmark Router for Ai Revenue Recovery.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict

from ..config import settings
from ..models.audit import MetricSummary, AuditLogEntry, BatchSimulationResult
from ..services.audit_service import AuditService
from ..services.batch_simulator import BatchSimulator

router = APIRouter(tags=["Analytics & Audit Ledger"])


@router.get("/metrics/summary", response_model=MetricSummary)
async def get_recovery_metrics():
    """
    Returns real-time aggregated metrics and KPIs across all processed events.
    Demo auto-seeding is disabled by default and controlled by REVRECOVER_AUTO_SEED_EMPTY_METRICS.
    """
    summary = AuditService.get_metrics_summary()
    if summary.total_events_ingested == 0 and settings.AUTO_SEED_EMPTY_METRICS:
        BatchSimulator.run_benchmark(
            total_events=settings.DEMO_SEED_EVENT_COUNT,
            reset_ledger_first=True,
        )
        summary = AuditService.get_metrics_summary()
    return summary


@router.get("/audit/logs", response_model=List[AuditLogEntry])
async def get_audit_logs(
    limit: int = Query(50, ge=1, le=500, description="Max entries to return"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    status: Optional[str] = Query(None, description="Filter by status (RECOVERED, ESCALATED, SUPPRESSED)"),
    search: Optional[str] = Query(None, description="Search query for customer name, event ID, or root cause"),
):
    """
    Retrieves chronological audit ledger entries with cryptographic SHA-256 validation hashes.
    """
    if not AuditService.get_entries(limit=1) and settings.AUTO_SEED_EMPTY_METRICS:
        BatchSimulator.run_benchmark(
            total_events=settings.DEMO_SEED_EVENT_COUNT,
            reset_ledger_first=True,
        )
    return AuditService.get_entries(limit=limit, offset=offset, status=status, search=search)


@router.post("/simulator/batch", response_model=BatchSimulationResult)
async def run_batch_simulation(
    total_events: int = Query(1000, ge=10, le=5000, description="Number of synthetic events to simulate"),
    reset_first: bool = Query(True, description="Whether to clear previous audit logs before simulation"),
):
    """
    Executes a high-speed Monte Carlo simulation across realistic multi-trigger synthetic events.
    This endpoint is intended for demos, benchmarking, and QA environments.
    """
    try:
        return BatchSimulator.run_benchmark(total_events=total_events, reset_ledger_first=reset_first)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")


@router.post("/audit/reset", response_model=Dict[str, str])
async def reset_audit_ledger():
    """
    Clears all entries in the central audit ledger.
    """
    AuditService.reset_ledger()
    return {"status": "SUCCESS", "message": "Audit ledger has been reset."}
