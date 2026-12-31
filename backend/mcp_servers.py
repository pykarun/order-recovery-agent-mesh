import time
from typing import Any

from backend.events import EventRecorder
from backend.models import CaseDefinition, EventKind


class MCPServer:
    def __init__(self, name: str, recorder: EventRecorder) -> None:
        self.name = name
        self.recorder = recorder

    def call(self, tool: str, case: CaseDefinition, result: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        started = time.perf_counter()
        duration_ms = max(1, round((time.perf_counter() - started) * 1000))
        self.recorder.add(
            EventKind.MCP,
            case.customer_id if self.name == "crm-mcp" else case.order_id,
            f"{self.name}.{tool}",
            f"{tool} returned evidence from {self.name}",
            {"arguments": arguments, "result": result},
            duration_ms,
        )
        return result


class CRMServer(MCPServer):
    def __init__(self, recorder: EventRecorder) -> None:
        super().__init__("crm-mcp", recorder)

    def get_customer_profile(self, case: CaseDefinition) -> dict[str, Any]:
        return self.call(
            "get_customer_profile",
            case,
            {"customer_id": case.customer_id, "loyalty_tier": case.loyalty_tier, "prior_claims": case.prior_claims},
            {"customer_id": case.customer_id},
        )


class OrdersServer(MCPServer):
    def __init__(self, recorder: EventRecorder) -> None:
        super().__init__("orders-mcp", recorder)

    def get_order_evidence(self, case: CaseDefinition) -> dict[str, Any]:
        return self.call(
            "get_order_evidence",
            case,
            {
                "order_id": case.order_id,
                "product": case.product,
                "value": case.value,
                "days_since_delivery": case.days_since_delivery,
                "return_window_days": case.return_window_days,
                "damage_reported": case.damage_reported,
                "days_to_report_damage": case.days_to_report_damage,
            },
            {"order_id": case.order_id},
        )


class InventoryServer(MCPServer):
    def __init__(self, recorder: EventRecorder) -> None:
        super().__init__("inventory-mcp", recorder)

    def check_replacement(self, case: CaseDefinition) -> dict[str, Any]:
        return self.call(
            "check_replacement",
            case,
            {"sku": case.product, "available": case.inventory_available},
            {"order_id": case.order_id},
        )


class PolicyServer(MCPServer):
    def __init__(self, recorder: EventRecorder) -> None:
        super().__init__("policy-mcp", recorder)

    def evaluate_damage_policy(self, case: CaseDefinition) -> dict[str, Any]:
        standard_window = case.days_since_delivery <= case.return_window_days
        exception_window = case.damage_reported and case.days_to_report_damage <= 14
        return self.call(
            "evaluate_damage_policy",
            case,
            {
                "standard_return_eligible": standard_window,
                "damage_exception_eligible": exception_window,
                "citations": ["RET-101: 30-day standard return", "DAM-204: 14-day damage exception"],
            },
            {"order_id": case.order_id, "policy_set": "returns-v3"},
        )
