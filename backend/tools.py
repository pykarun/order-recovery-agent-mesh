from backend.events import EventRecorder
from backend.models import CaseDefinition, EventKind


def calculate_risk(case: CaseDefinition, recorder: EventRecorder) -> int:
    score = 10
    if case.value >= 2000:
        score += 45
    elif case.value >= 500:
        score += 25
    if case.prior_claims:
        score += min(case.prior_claims * 18, 54)
    if case.days_to_report_damage > 14:
        score += 25
    score = min(score, 100)
    recorder.add(
        EventKind.TOOL,
        "resolution-agent",
        "calculate_risk",
        f"Calculated risk score {score}/100",
        {"score": score, "formula": "value + claim history + reporting delay"},
    )
    return score


def validate_resolution(resolution: str, evidence_count: int, recorder: EventRecorder) -> bool:
    valid = evidence_count >= 4 and resolution in {
        "expedited_replacement",
        "standard_replacement",
        "manual_review",
    }
    recorder.add(
        EventKind.TOOL,
        "resolution-agent",
        "validate_resolution",
        "Resolution schema and evidence requirements checked",
        {"valid": valid, "resolution": resolution, "evidence_count": evidence_count},
    )
    return valid
