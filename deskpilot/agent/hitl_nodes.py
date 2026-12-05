
from datetime import datetime, timezone

from langgraph.types import interrupt

from deskpilot.agent.state import DeskPilotState
from deskpilot.models.items import ItemType
from deskpilot.services.clarification import (
    ClarificationService
)


def should_request_feedback(state: DeskPilotState):

    if state["item_type"] == ItemType.NOTE:
        return "request_feedback"

    return "finalize"


def request_feedback(state: DeskPilotState):

    response = interrupt({
        "item_id": state["active_item"]["id"],
        "content": state["active_item"].get("content", ""),
        "questions": state["actions"],
        "missing_info": state["missing_info"],
        "error": state.get("clarification_error")
    })

    return {
        "clarification_response": response
    }


def apply_feedback(state: DeskPilotState):

    response = state["clarification_response"]

    if not isinstance(response, dict):

        return {
            "clarification_status": "invalid",
            "clarification_error": "Invalid response."
        }

    if response.get("skip"):

        return {
            "clarification_status": "skipped",
            "clarification_error": None
        }

    service = ClarificationService()

    try:

        content = response.get("content", "")
        deadline = response.get("deadline")

        if not isinstance(content, str):
            raise ValueError("Task must be text.")

        if deadline is not None and not isinstance(deadline, str):
            raise ValueError("Deadline must be text.")

        if (
            "Exact deadline" in state["missing_info"]
            and not deadline
            and not state["active_item"].get("deadline")
        ):
            raise ValueError("An exact deadline is required.")

        note = service.resolve_note(
            note_id=state["active_item"]["id"],
            clarified_content=content,
            deadline=deadline or None
        )

        return {
            "active_item": note.model_dump(mode="json"),
            "current_time": datetime.now(
                timezone.utc
            ).isoformat(),
            "clarification_status": "resolved",
            "clarification_error": None,
            "missing_info": [],
            "summary": None,
            "notification": None,
            "actions": [],
            "reply_candidates": [],
            "logs": state["logs"] + [
                f"Updated note: {note.id}"
            ]
        }

    except ValueError as error:

        return {
            "clarification_status": "invalid",
            "clarification_error": str(error)
        }


def feedback_route(state: DeskPilotState):

    status = state["clarification_status"]

    if status == "resolved":
        return "reanalyze"

    if status == "skipped":
        return "finalize"

    return "retry"
