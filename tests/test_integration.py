
from datetime import datetime, timedelta, timezone

import pytest

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from deskpilot.models.items import Note, Message, Event
from deskpilot.storage.database import Database
from deskpilot.tools.local_tools import LocalTools
from deskpilot.tools.language_tools import LanguageTools
from deskpilot.services.clarification import ClarificationService

from deskpilot.agent.graph import build_graph
from deskpilot.agent.state import create_initial_state

import deskpilot.agent.nodes as nodes
import deskpilot.agent.hitl_nodes as hitl_nodes


CONFIG = {
    "configurable": {
        "thread_id": "integration-test"
    },
    "recursion_limit": 1000
}


@pytest.fixture
def db(tmp_path, monkeypatch):

    database = Database(tmp_path / "integration.db")

    monkeypatch.setattr(
        nodes,
        "LocalTools",
        lambda: LocalTools(database)
    )

    monkeypatch.setattr(
        hitl_nodes,
        "ClarificationService",
        lambda: ClarificationService(database)
    )

    # Simulate an unavailable LLM.
    # The application must use its fallback logic.

    class OfflineLLM:

        def generate(self, *args, **kwargs):
            return None

    def fake_init(self, llm=None):

        self.llm = OfflineLLM()

    monkeypatch.setattr(
        LanguageTools,
        "__init__",
        fake_init
    )

    return database


def run_agent():

    graph = build_graph()

    return graph.invoke(
        create_initial_state(),
        config=CONFIG
    )


def test_empty_workload(db):

    result = run_agent()

    assert result["prioritized_decisions"] == []

    assert result["statistics"]["processed"] == 0


def test_note_workflow(db):

    db.save(Note(
        content="Review project documentation"
    ))

    result = run_agent()

    decisions = result["prioritized_decisions"]

    assert len(decisions) == 1

    assert decisions[0]["route"] == "suggest_action"


def test_message_workflow(db):

    db.save(Message(
        sender="Alex",
        subject="Report",
        content="Can you send the report today?"
    ))

    result = run_agent()

    decision = result["prioritized_decisions"][0]

    assert decision["route"] == "generate_reply"

    assert len(decision["reply_candidates"]) > 0


def test_event_workflow(db):

    db.save(Event(
        title="Team meeting",
        start_time=datetime.now(timezone.utc)
        + timedelta(minutes=15)
    ))

    result = run_agent()

    decision = result["prioritized_decisions"][0]

    assert decision["route"] == "notify_now"

    assert decision["notification"]


def test_completed_note_excluded(db):

    db.save(Note(
        content="Completed project",
        completed=True
    ))

    result = run_agent()

    assert result["prioritized_decisions"] == []


def test_mixed_workload(db):

    db.save(Note(
        content="Review documentation"
    ))

    db.save(Message(
        sender="Alex",
        subject="Report",
        content="Please send the report today."
    ))

    db.save(Event(
        title="Team meeting",
        start_time=datetime.now(timezone.utc)
        + timedelta(minutes=10)
    ))

    result = run_agent()

    decisions = result["prioritized_decisions"]

    assert len(decisions) == 3

    assert result["daily_summary"]

    scores = [
        item["priority_score"]
        for item in decisions
    ]

    assert scores == sorted(
        scores, reverse=True
    )


def test_clarification_resume(db):

    note = Note(
        content="Prepare slides maybe tomorrow?"
    )

    db.save(note)

    with SqliteSaver.from_conn_string(
        ":memory:"
    ) as saver:

        graph = build_graph(checkpointer=saver)

        result = graph.invoke(
            create_initial_state(),
            config=CONFIG
        )

        assert result.get("__interrupt__")

        deadline = (
            datetime.now(timezone.utc)
            + timedelta(hours=2)
        ).isoformat()

        result = graph.invoke(
            Command(resume={
                "skip": False,
                "content": "Prepare presentation slides",
                "deadline": deadline
            }),
            config=CONFIG
        )

        assert not result.get("__interrupt__")

        updated = next(
            n for n in db.get_notes()
            if n.id == note.id
        )

        assert updated.content == (
            "Prepare presentation slides"
        )

        assert updated.deadline is not None

        assert result["daily_summary"]


def test_skip_clarification(db):

    note = Note(
        content="Prepare slides maybe tomorrow?"
    )

    db.save(note)

    with SqliteSaver.from_conn_string(
        ":memory:"
    ) as saver:

        graph = build_graph(checkpointer=saver)

        result = graph.invoke(
            create_initial_state(),
            config=CONFIG
        )

        assert result.get("__interrupt__")

        result = graph.invoke(
            Command(resume={"skip": True}),
            config=CONFIG
        )

        assert not result.get("__interrupt__")

        decision = result["prioritized_decisions"][0]

        assert decision["route"] == "ask_clarification"

        updated = db.get_notes()[0]

        assert updated.content == note.content
