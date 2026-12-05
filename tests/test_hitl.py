
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from deskpilot.agent.hitl import build_clarification_graph


INITIAL_STATE = {
    "note": "Prepare slides maybe tomorrow?",
    "question": "",
    "answer": "",
    "status": "started"
}


CONFIG = {
    "configurable": {
        "thread_id": "test-session"
    }
}


def test_interrupt():

    with SqliteSaver.from_conn_string(
        ":memory:"
    ) as saver:

        graph = build_clarification_graph(saver)

        result = graph.invoke(
            INITIAL_STATE.copy(),
            config=CONFIG
        )

        assert "__interrupt__" in result


def test_resume():

    with SqliteSaver.from_conn_string(
        ":memory:"
    ) as saver:

        graph = build_clarification_graph(saver)

        graph.invoke(
            INITIAL_STATE.copy(),
            config=CONFIG
        )

        result = graph.invoke(
            Command(resume="Tomorrow at 10 AM"),
            config=CONFIG
        )

        assert result["status"] == "completed"

        assert result["answer"] == (
            "Tomorrow at 10 AM"
        )


def test_persistent_checkpoint(tmp_path):

    path = str(tmp_path / "checkpoints.db")

    with SqliteSaver.from_conn_string(path) as saver:

        graph = build_clarification_graph(saver)

        graph.invoke(
            INITIAL_STATE.copy(),
            config=CONFIG
        )

    # Original database connection is closed.
    # Reopen it using a new graph instance.

    with SqliteSaver.from_conn_string(path) as saver:

        graph = build_clarification_graph(saver)

        result = graph.invoke(
            Command(resume="Friday morning"),
            config=CONFIG
        )

        assert result["status"] == "completed"
        assert result["answer"] == "Friday morning"


def test_thread_isolation():

    with SqliteSaver.from_conn_string(
        ":memory:"
    ) as saver:

        graph = build_clarification_graph(saver)

        graph.invoke(
            INITIAL_STATE.copy(),
            config=CONFIG
        )

        other_config = {
            "configurable": {
                "thread_id": "another-session"
            }
        }

        snapshot = graph.get_state(other_config)

        assert not snapshot.values
