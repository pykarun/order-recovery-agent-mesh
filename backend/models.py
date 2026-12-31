from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class EventKind(str, Enum):
    A2A = "a2a"
    MCP = "mcp"
    TOOL = "tool"
    DECISION = "decision"
    HUMAN = "human"


class A2AEnvelope(BaseModel):
    task_id: str
    sender: str
    recipient: str
    status: Literal["sent", "completed"] = "sent"
    intent: str
    payload: dict[str, Any]


class TraceEvent(BaseModel):
    id: int
    timestamp: datetime
    kind: EventKind
    actor: str
    action: str
    summary: str
    data: dict[str, Any] = Field(default_factory=dict)
    duration_ms: int = 0


class EvidenceItem(BaseModel):
    source: str
    label: str
    value: str
    citation: str | None = None


class Resolution(BaseModel):
    action: Literal["expedited_replacement", "standard_replacement", "manual_review"]
    title: str
    rationale: str
    requires_human_approval: bool
    evidence: list[EvidenceItem]
    policy_references: list[str]
    risk_score: int


class CaseDefinition(BaseModel):
    id: str
    name: str
    description: str
    order_id: str
    customer_id: str
    product: str
    value: float
    days_since_delivery: int
    return_window_days: int
    damage_reported: bool
    days_to_report_damage: int
    inventory_available: bool
    loyalty_tier: str
    prior_claims: int
    requested_deadline: str


class CaseRun(BaseModel):
    case: CaseDefinition
    resolution: Resolution
    events: list[TraceEvent]
    llm_provider: str
    llm_explanation: str | None = None
    elapsed_ms: int


class ApprovalRequest(BaseModel):
    approved: bool
    reviewer_note: str = ""
