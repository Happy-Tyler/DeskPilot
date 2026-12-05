
from deskpilot.agent.state import DeskPilotState
from deskpilot.tools.local_tools import LocalTools

from deskpilot.models.items import ItemType
from deskpilot.tools.priority import priority_scorer

def ingest_data(state: DeskPilotState):

    tools = LocalTools()

    current_time = tools.get_current_time()

    notes = [
        note.model_dump(mode="json")
        for note in tools.get_notes()
    ]

    messages = [
        message.model_dump(mode="json")
        for message in tools.get_messages()
    ]

    events = [
        event.model_dump(mode="json")
        for event in tools.get_upcoming_events(60)
    ]

    log = (
        f"Ingested {len(notes)} notes, "
        f"{len(messages)} messages, "
        f"{len(events)} events."
    )

    return {
        "current_time": current_time.isoformat(),
        "notes": notes,
        "messages": messages,
        "events": events,
        "logs": state["logs"] + [log]
    }


def prepare_items(state: DeskPilotState):

    items = []

    for item_type, records in [
        ("event", state["events"]),
        ("message", state["messages"]),
        ("note", state["notes"])
    ]:
        for record in records:
            items.append({
                "type": item_type,
                "data": record
            })

    return {
        "items": items,
        "item_index": 0,
        "logs": state["logs"] + [
            f"Prepared {len(items)} items."
        ]
    }


def select_item(state: DeskPilotState):

    index = state["item_index"]
    items = state["items"]

    if index >= len(items):
        return {
            "active_item": None,
            "item_type": None
        }

    selected = items[index]

    return {
        "active_item": selected["data"],
        "item_type": ItemType(selected["type"]),
        "urgency": None,
        "importance": None,
        "confidence": 0.0,
        "missing_info": [],
        "route": None,
        "reason": None,
        "summary": None,
        "notification": None,
        "reply_candidates": [],
        "actions": [],
        "logs": state["logs"] + [
            f"Selected item {index + 1}."
        ],
        "clarification_response": None,
        "clarification_status": None,
        "clarification_error": None
    }


def classify_item(state: DeskPilotState):

    item_type = state["item_type"]

    return {
        "confidence": 1.0,
        "logs": state["logs"] + [
            f"Classified item as {item_type.value}."
        ]
    }


def score_urgency(state: DeskPilotState):

    urgency, importance = priority_scorer(
        state["active_item"],
        state["item_type"].value,
        state["current_time"]
    )

    return {
        "urgency": urgency,
        "importance": importance,
        "logs": state["logs"] + [
            f"Urgency: {urgency.value}, "
            f"Importance: {importance.value}"
        ]
    }

def detect_missing_info(state: DeskPilotState):

    item = state["active_item"]
    item_type = state["item_type"].value

    missing = []

    if item_type == "note":

        content = item.get("content", "").lower()

        vague_words = [
            "maybe",
            "sometime",
            "not sure",
            "later"
        ]

        if any(word in content for word in vague_words):
            missing.append("Unclear task details")

        if not item.get("deadline"):

            if any(word in content for word in [
                "tomorrow",
                "today",
                "before",
                "soon"
            ]):
                missing.append("Exact deadline")

    elif item_type == "message":

        if not item.get("sender"):
            missing.append("Sender")

        if not item.get("content"):
            missing.append("Message content")

    elif item_type == "event":

        if not item.get("start_time"):
            missing.append("Event start time")

    return {
        "missing_info": missing,
        "logs": state["logs"] + [
            f"Missing information: {missing}"
        ]
    }
