
from datetime import datetime

from deskpilot.models.items import Priority


HIGH_URGENCY_WORDS = [
    "urgent",
    "asap",
    "immediately",
    "today",
    "emergency"
]

MEDIUM_URGENCY_WORDS = [
    "tomorrow",
    "soon",
    "this week"
]

IMPORTANT_WORDS = [
    "report",
    "deadline",
    "client",
    "invoice",
    "meeting",
    "project",
    "payment",
    "presentation"
]


def parse_time(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def priority_scorer(item, item_type, current_time):

    now = parse_time(current_time)

    urgency = Priority.LOW
    importance = Priority.LOW

    text = " ".join([
        str(item.get("title", "")),
        str(item.get("subject", "")),
        str(item.get("content", "")),
        str(item.get("description", ""))
    ]).lower()

    # Content-based urgency

    if any(word in text for word in HIGH_URGENCY_WORDS):
        urgency = Priority.HIGH

    elif any(word in text for word in MEDIUM_URGENCY_WORDS):
        urgency = Priority.MEDIUM

    # Content-based importance

    if any(word in text for word in IMPORTANT_WORDS):
        importance = Priority.HIGH

    elif item_type in ("note", "message"):
        importance = Priority.MEDIUM

    # Calendar event urgency

    if item_type == "event":

        start = parse_time(item["start_time"])

        minutes = (start - now).total_seconds() / 60

        importance = Priority.HIGH

        if 0 <= minutes <= 30:
            urgency = Priority.HIGH

        elif 30 < minutes <= 60:
            urgency = Priority.MEDIUM

    # Note deadline urgency

    if item_type == "note" and item.get("deadline"):

        deadline = parse_time(item["deadline"])

        minutes = (deadline - now).total_seconds() / 60

        if minutes <= 60:
            urgency = Priority.HIGH

        elif minutes <= 1440 and urgency == Priority.LOW:
            urgency = Priority.MEDIUM

    return urgency, importance
