from typing import Any
from uuid import uuid4

from backend.events import EventRecorder
from backend.mcp_servers import CRMServer, InventoryServer, OrdersServer, PolicyServer
from backend.models import A2AEnvelope, CaseDefinition, EventKind


class Agent:
    name: str

    def __init__(self, recorder: EventRecorder) -> None:
        self.recorder = recorder

    def receive(self, sender: str, intent: str, case: CaseDefinition) -> A2AEnvelope:
        task = A2AEnvelope(
            task_id=f"task-{uuid4().hex[:8]}",
            sender=sender,
            recipient=self.name,
            intent=intent,
            payload={"case_id": case.id, "order_id": case.order_id},
        )
        self.recorder.add(
            EventKind.A2A,
            sender,
            f"task/{self.name}",
            f"Delegated {intent} to {self.name}",
            task.model_dump(),
        )
        return task

    def complete(self, task: A2AEnvelope, result: dict[str, Any]) -> None:
        task.status = "completed"
        task.payload = result
        self.recorder.add(
            EventKind.A2A,
            self.name,
            "task/result",
            f"{self.name} returned structured evidence",
            task.model_dump(),
        )


class CustomerAgent(Agent):
    name = "customer-agent"

    def investigate(self, case: CaseDefinition) -> dict[str, Any]:
        task = self.receive("orchestrator", "verify_customer_context", case)
        profile = CRMServer(self.recorder).get_customer_profile(case)
        self.complete(task, profile)
        return profile


class FulfillmentAgent(Agent):
    name = "fulfillment-agent"

    def investigate(self, case: CaseDefinition) -> dict[str, Any]:
        task = self.receive("orchestrator", "investigate_order_and_inventory", case)
        order = OrdersServer(self.recorder).get_order_evidence(case)
        inventory = InventoryServer(self.recorder).check_replacement(case)
        result = {**order, **inventory}
        self.complete(task, result)
        return result


class PolicyAgent(Agent):
    name = "policy-agent"

    def investigate(self, case: CaseDefinition) -> dict[str, Any]:
        task = self.receive("orchestrator", "evaluate_entitlement", case)
        policy = PolicyServer(self.recorder).evaluate_damage_policy(case)
        self.complete(task, policy)
        return policy
