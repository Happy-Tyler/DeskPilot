
from datetime import timedelta

import pytest

from deskpilot.storage.database import Database
from deskpilot.tools.local_tools import LocalTools
from deskpilot.models.items import Note, Message, Event


@pytest.fixture
def tools(tmp_path):
    db = Database(tmp_path / "test.db")
    return LocalTools(db)


def test_current_time(tools):
    assert tools.get_current_time().tzinfo is not None


def test_get_notes(tools):
    tools.db.save(Note(content="Prepare slides"))
    assert len(tools.get_notes()) == 1


def test_completed_notes(tools):
    tools.db.save(Note(
        content="Finished report",
        completed=True
    ))
    assert len(tools.get_notes()) == 0


def test_get_messages(tools):
    tools.db.save(Message(
        sender="Alex",
        subject="Report",
        content="Send the report."
    ))
    assert len(tools.get_messages()) == 1


def test_upcoming_events(tools):
    now = tools.get_current_time()

    tools.db.save(Event(
        title="Meeting",
        start_time=now + timedelta(minutes=20)
    ))

    tools.db.save(Event(
        title="Later meeting",
        start_time=now + timedelta(minutes=90)
    ))

    assert len(tools.get_upcoming_events(30)) == 1


def test_search_notes(tools):
    tools.db.save(Note(content="Prepare slides"))
    tools.db.save(Note(content="Review invoice"))

    assert len(tools.search_notes("slides")) == 1


def test_notification(tools):
    result = tools.format_notification("Meeting soon")

    assert result["title"] == "DeskPilot"
    assert result["message"] == "Meeting soon"


def test_empty_database(tools):
    assert tools.get_notes() == []
    assert tools.get_messages() == []
    assert tools.get_upcoming_events() == []
