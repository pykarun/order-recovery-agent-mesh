from datetime import UTC, datetime
from typing import Any

from backend.models import EventKind, TraceEvent


class EventRecorder:
    def __init__(self) -> None:
        self._events: list[TraceEvent] = []

    def add(
        self,
        kind: EventKind,
        actor: str,
        action: str,
        summary: str,
        data: dict[str, Any] | None = None,
        duration_ms: int = 0,
    ) -> None:
        self._events.append(
            TraceEvent(
                id=len(self._events) + 1,
                timestamp=datetime.now(UTC),
                kind=kind,
                actor=actor,
                action=action,
                summary=summary,
                data=data or {},
                duration_ms=duration_ms,
            )
        )

    @property
    def events(self) -> list[TraceEvent]:
        return self._events.copy()
