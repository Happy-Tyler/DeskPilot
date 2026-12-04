
from typing import TypedDict, Any

from deskpilot.models.items import ItemType, Route, Priority


class DeskPilotState(TypedDict):

    # Input state
    current_time: str
    notes: list[dict[str, Any]]
    messages: list[dict[str, Any]]
    events: list[dict[str, Any]]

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

    # Execution state
    logs: list[str]

    items: list[dict[str, Any]]
    item_index: int

def create_initial_state() -> DeskPilotState:

    return {
        "items": [],
        "item_index": 0,

        "current_time": "",
        "notes": [],
        "messages": [],
        "events": [],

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

        "logs": []
    }
