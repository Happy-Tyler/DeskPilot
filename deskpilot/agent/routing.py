
from deskpilot.agent.state import DeskPilotState
from deskpilot.models.items import ItemType, Route, Priority


def decide_route(state: DeskPilotState):

    item = state["active_item"]
    item_type = state["item_type"]
    urgency = state["urgency"]
    missing = state["missing_info"]

    content = item.get("content", "").lower()

    if item.get("completed"):

        route = Route.IGNORE
        reason = "Item has already been completed."

    elif missing:

        route = Route.ASK_CLARIFICATION
        reason = "Required information is missing."

    elif item_type == ItemType.EVENT:

        if urgency == Priority.HIGH:
            route = Route.NOTIFY_NOW
            reason = "An important event is approaching."
        else:
            route = Route.SUMMARIZE_LATER
            reason = "Event does not require immediate attention."

    elif item_type == ItemType.MESSAGE:

        request_words = [
            "can you",
            "could you",
            "please",
            "let me know",
            "would you",
            "reply"
        ]

        needs_reply = (
            "?" in content
            or any(word in content for word in request_words)
        )

        if needs_reply:
            route = Route.GENERATE_REPLY
            reason = "Message appears to require a response."

        elif urgency == Priority.HIGH:
            route = Route.NOTIFY_NOW
            reason = "Message requires immediate attention."

        else:
            route = Route.SUMMARIZE_LATER
            reason = "Message can be reviewed later."

    elif item_type == ItemType.NOTE:

        if urgency == Priority.HIGH:
            route = Route.NOTIFY_NOW
            reason = "Task deadline requires attention."
        else:
            route = Route.SUGGEST_ACTION
            reason = "Unfinished task requires an action."

    else:

        route = Route.IGNORE
        reason = "Unsupported item type."

    return {
        "route": route,
        "reason": reason,
        "logs": state["logs"] + [
            f"Selected route: {route.value}"
        ]
    }


def get_route(state: DeskPilotState):

    return state["route"].value
