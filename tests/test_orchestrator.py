from backend.data import CASES
from backend.models import EventKind
from backend.orchestrator import CaseOrchestrator


def test_policy_exception_recommends_approved_replacement() -> None:
    result = CaseOrchestrator().run(CASES["policy-exception"])

    assert result.resolution.action == "expedited_replacement"
    assert result.resolution.requires_human_approval is True
    assert result.resolution.risk_score == 35
    assert {event.kind for event in result.events} >= {
        EventKind.A2A,
        EventKind.MCP,
        EventKind.TOOL,
        EventKind.DECISION,
    }


def test_standard_case_needs_no_human_approval() -> None:
    result = CaseOrchestrator().run(CASES["automatic-replacement"])

    assert result.resolution.action == "standard_replacement"
    assert result.resolution.requires_human_approval is False


def test_high_risk_case_routes_to_manual_review() -> None:
    result = CaseOrchestrator().run(CASES["manual-review"])

    assert result.resolution.action == "manual_review"
    assert result.resolution.requires_human_approval is True
    assert result.resolution.risk_score >= 70
