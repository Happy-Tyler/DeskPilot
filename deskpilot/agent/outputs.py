
from deskpilot.agent.state import DeskPilotState
from deskpilot.models.items import Decision, Priority
from deskpilot.tools.priority import parse_time
from deskpilot.tools.language_tools import LanguageTools

def item_text(item):

    return (
        item.get("content")
        or item.get("title")
        or item.get("subject")
        or "Untitled item"
    )


def notify_now(state: DeskPilotState):

    item = state["active_item"]
    text = item_text(item)

    if state["item_type"].value == "event":

        now = parse_time(state["current_time"])
        start = parse_time(item["start_time"])

        minutes = max(
            0,
            round((start - now).total_seconds() / 60)
        )

        notification = (
            f"{text} starts in {minutes} minutes."
        )

    else:

        notification = f"Attention required: {text}"

    return {
        "notification": notification,
        "summary": notification,
        "actions": ["Review this item now"]
    }


def summarize_later(state: DeskPilotState):

    item = state["active_item"]

    return {
        "summary": item_text(item),
        "actions": ["Review later"]
    }


def generate_reply(state: DeskPilotState):

    item = state["active_item"]

    language_tools = LanguageTools()

    replies = language_tools.draft_reply({
        "sender": item.get("sender", ""),
        "subject": item.get("subject", ""),
        "content": item.get("content", "")
    })

    notification = None

    if state["urgency"] == Priority.HIGH:

        notification = (
            f"Urgent message from {item['sender']}."
        )

    return {
        "summary": (
            f"Message from {item['sender']}: "
            f"{item['content']}"
        ),
        "reply_candidates": replies,
        "notification": notification,
        "actions": [
            "Review AI-generated reply candidates",
            "Edit and approve a reply"
        ],
        "logs": state["logs"] + [
            "Reply generation completed."
        ]
    }


def ask_clarification(state: DeskPilotState):

    item = state["active_item"]
    missing_info = state["missing_info"]

    tools = LanguageTools()

    question = tools.generate_clarification(
        item,
        missing_info
    )

    return {
        "summary": (
            f"Clarification required for: "
            f"{item_text(item)}"
        ),

        "actions": [question] if question else [],

        "logs": state["logs"] + [
            "Clarification question generated."
        ]
    }

def suggest_action(state: DeskPilotState):

    item = state["active_item"]

    return {
        "summary": item_text(item),
        "actions": [
            f"Work on: {item_text(item)}",
            "Set a deadline",
            "Mark as completed"
        ]
    }


def ignore(state: DeskPilotState):

    return {
        "summary": None,
        "actions": []
    }


def finalize_output(state: DeskPilotState):

    decision = Decision(
        item_id=state["active_item"]["id"],
        item_type=state["item_type"],
        route=state["route"],
        urgency=state["urgency"],
        importance=state["importance"],
        confidence=state["confidence"],
        reason=state["reason"],
        missing_info=state["missing_info"],
        summary=state["summary"],
        notification=state["notification"],
        reply_candidates=state["reply_candidates"],
        actions=state["actions"]
    )

    return {
        "decisions": state["decisions"] + [
            decision.model_dump(mode="json")
        ],
        "item_index": state["item_index"] + 1,
        "logs": state["logs"] + [
            f"Finalized item: {decision.item_id}"
        ]
    }
