
from typing import TypedDict, Any

from deskpilot.models.items import ItemType, Route, Priority


class DeskPilotState(TypedDict):

    # Input state
    current_time: str
    notes: list[dict[str, Any]]
    messages: list[dict[str, Any]]
    events: list[dict[str, Any]]

    # Item management
    items: list[dict[str, Any]]
    item_index: int

    # Processing state
    active_item: dict[str, Any] | None
    item_type: ItemType | None
    urgency: Priority | None
    importance: Priority | None
    confidence: float
    missing_info: list[str]

    # Decision state
    route: Route | None
    reason: str | None

    # Output state
    summary: str | None
    reply_candidates: list[str]
    actions: list[str]
    notification: str | None
    decisions: list[dict[str, Any]]

    # Workload aggregation
    prioritized_decisions: list[dict[str, Any]]
    daily_summary: str | None
    statistics: dict[str, int]

    # Execution state
    logs: list[str]

    clarification_response: dict[str, Any] | None
    clarification_status: str | None
    clarification_error: str | None

def create_initial_state() -> DeskPilotState:

    return {
        "current_time": "",
        "notes": [],
        "messages": [],
        "events": [],

        "items": [],
        "item_index": 0,

        "active_item": None,
        "item_type": None,
        "urgency": None,
        "importance": None,
        "confidence": 0.0,
        "missing_info": [],

        "route": None,
        "reason": None,

        "summary": None,
        "reply_candidates": [],
        "actions": [],
        "notification": None,
        "decisions": [],

        "prioritized_decisions": [],
        "daily_summary": None,
        "statistics": {},

        "logs": [],

        "clarification_response": None,
        "clarification_status": None,
        "clarification_error": None
    }
