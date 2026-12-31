import time

from backend.agents import CustomerAgent, FulfillmentAgent, PolicyAgent
from backend.events import EventRecorder
from backend.llm import OpenAIAdapter
from backend.models import CaseDefinition, CaseRun, EvidenceItem, EventKind, Resolution
from backend.tools import calculate_risk, validate_resolution


class CaseOrchestrator:
    def run(self, case: CaseDefinition) -> CaseRun:
        started = time.perf_counter()
        recorder = EventRecorder()
        customer = CustomerAgent(recorder).investigate(case)
        fulfillment = FulfillmentAgent(recorder).investigate(case)
        policy = PolicyAgent(recorder).investigate(case)

        risk_score = calculate_risk(case, recorder)
        eligible = policy["standard_return_eligible"] or policy["damage_exception_eligible"]
        if not eligible or not fulfillment["available"] or risk_score >= 70:
            action = "manual_review"
            title = "Route to specialist review"
            rationale = "Available evidence does not safely support an automated resolution."
            requires_approval = True
        elif (
            fulfillment["damage_reported"]
            and not policy["standard_return_eligible"]
            and policy["damage_exception_eligible"]
        ):
            action = "expedited_replacement"
            title = "Approve expedited replacement"
            rationale = "The damage exception applies and replacement inventory is available."
            requires_approval = case.value >= 500
        else:
            action = "standard_replacement"
            title = "Approve standard replacement"
            rationale = "The order is inside the standard return window and has low claim risk."
            requires_approval = False

        evidence = [
            EvidenceItem(source="CRM MCP", label="Claim history", value=f"{customer['prior_claims']} prior claims"),
            EvidenceItem(source="Orders MCP", label="Delivery", value=f"{fulfillment['days_since_delivery']} days ago"),
            EvidenceItem(source="Inventory MCP", label="Replacement", value="Available" if fulfillment["available"] else "Unavailable"),
            EvidenceItem(source="Policy MCP", label="Damage exception", value="Eligible" if policy["damage_exception_eligible"] else "Not eligible", citation="DAM-204"),
        ]
        resolution = Resolution(
            action=action,
            title=title,
            rationale=rationale,
            requires_human_approval=requires_approval,
            evidence=evidence,
            policy_references=policy["citations"],
            risk_score=risk_score,
        )
        valid = validate_resolution(action, len(evidence), recorder)
        recorder.add(
            EventKind.DECISION,
            "resolution-agent",
            "recommend_resolution",
            title,
            {
                "action": action,
                "valid": valid,
                "requires_human_approval": requires_approval,
            },
        )
        llm = OpenAIAdapter()
        llm_explanation = None
        llm_provider = "Deterministic mode"
        if llm.enabled:
            try:
                llm_explanation = llm.explain(
                    {"case": case.model_dump(), "evidence": [item.model_dump() for item in evidence]},
                    title,
                )
                llm_provider = f"OpenAI / {llm.model}"
            except Exception as error:
                llm_provider = f"Deterministic fallback ({type(error).__name__})"
                recorder.add(
                    EventKind.TOOL,
                    "openai-adapter",
                    "explain_resolution",
                    "LLM explanation failed; deterministic resolution retained",
                )
        elapsed_ms = max(1, round((time.perf_counter() - started) * 1000))
        return CaseRun(
            case=case,
            resolution=resolution,
            events=recorder.events,
            llm_provider=llm_provider,
            llm_explanation=llm_explanation,
            elapsed_ms=elapsed_ms,
        )
