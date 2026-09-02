"""
Master Policy Matrix & Guardrail Management Router for Ai Revenue Recovery.
"""

from fastapi import APIRouter, HTTPException, Body, Path
from typing import List, Dict, Any

from ..models.policy import PolicyRule
from ..engine.policy_engine import PolicyEngine
from ..engine.guardrails import GuardrailEngine

router = APIRouter(prefix="/policy", tags=["Policy Matrix & Guardrails"])

@router.get("/table", response_model=List[PolicyRule])
async def get_policy_table():
    """
    Returns the Master Policy Decision Matrix rules catalog.
    """
    return PolicyEngine.get_all_policies()

@router.get("/rule/{rule_id}", response_model=PolicyRule)
async def get_policy_rule(rule_id: str = Path(..., description="The Policy ID e.g. POL-001")):
    """
    Retrieves details of a specific policy rule.
    """
    rule = PolicyEngine.get_policy(rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail=f"Policy rule '{rule_id}' not found.")
    return rule

@router.put("/rule/{rule_id}", response_model=PolicyRule)
async def update_policy_rule(
    rule_id: str = Path(..., description="The Policy ID to update e.g. POL-001"),
    updates: Dict[str, Any] = Body(...)
):
    """
    Live updates a policy rule's parameters (cooldown, max attempts, discount limit, active status).
    """
    updated = PolicyEngine.update_policy(rule_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Policy rule '{rule_id}' not found.")
    return updated

@router.post("/reset", response_model=List[PolicyRule])
async def reset_policy_table():
    """
    Resets the policy table to initial system defaults.
    """
    PolicyEngine.reset_policies()
    return PolicyEngine.get_all_policies()

@router.get("/guardrails/status", response_model=Dict[str, Any])
async def get_guardrail_status():
    """
    Returns current regulatory compliance status:
    Current Indian Standard Time (IST), TRAI DND state (21:00-08:30), and next release window.
    """
    ist_time = GuardrailEngine.get_current_ist_time()
    is_dnd, next_window = GuardrailEngine.is_trai_dnd_active()
    
    return {
        "current_ist_time": ist_time.strftime("%Y-%m-%d %H:%M:%S IST"),
        "trai_dnd_active": is_dnd,
        "dnd_window_hours": "21:00 to 08:30 IST",
        "next_allowed_release_time": next_window.isoformat() if next_window else None,
        "regulatory_authority": "TRAI (Telecom Regulatory Authority of India)",
        "max_touches_in_72h": 3,
        "max_cost_ratio": "10% of transaction value"
    }
