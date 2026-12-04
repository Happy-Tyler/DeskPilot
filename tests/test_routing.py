
import pytest

from deskpilot.agent.state import create_initial_state
from deskpilot.agent.routing import decide_route
from deskpilot.models.items import ItemType, Priority, Route


@pytest.mark.parametrize(
    "item_type, urgency, item, missing, expected",
    [
        (
            ItemType.EVENT,
            Priority.HIGH,
            {"title": "Meeting"},
            [],
            Route.NOTIFY_NOW
        ),
        (
            ItemType.MESSAGE,
            Priority.LOW,
            {"content": "Weekly newsletter"},
            [],
            Route.SUMMARIZE_LATER
        ),
        (
            ItemType.MESSAGE,
            Priority.HIGH,
            {"content": "Can you send the report today?"},
            [],
            Route.GENERATE_REPLY
        ),
        (
            ItemType.NOTE,
            Priority.MEDIUM,
            {"content": "Prepare slides maybe tomorrow"},
            ["Exact deadline"],
            Route.ASK_CLARIFICATION
        ),
        (
            ItemType.NOTE,
            Priority.LOW,
            {"content": "Review documentation"},
            [],
            Route.SUGGEST_ACTION
        ),
        (
            ItemType.NOTE,
            Priority.LOW,
            {"content": "Finished task", "completed": True},
            [],
            Route.IGNORE
        )
    ]
)
def test_decision_routes(
    item_type, urgency, item, missing, expected
):

    state = create_initial_state()

    state.update({
        "active_item": item,
        "item_type": item_type,
        "urgency": urgency,
        "importance": Priority.HIGH,
        "missing_info": missing
    })

    result = decide_route(state)

    assert result["route"] == expected
