
from datetime import datetime, timedelta, timezone

import pytest

from deskpilot.models.items import Note
from deskpilot.storage.database import Database

from deskpilot.services.clarification import (
    ClarificationService
)


@pytest.fixture
def service(tmp_path):

    db = Database(tmp_path / "test.db")

    db.save(Note(
        id="test-note",
        content="Prepare slides maybe tomorrow?"
    ))

    return ClarificationService(db)


def test_get_note(service):

    note = service.get_note("test-note")

    assert note is not None


def test_resolve_note(service):

    note = service.resolve_note(
        "test-note",
        "Prepare presentation slides"
    )

    assert note.content == (
        "Prepare presentation slides"
    )

    stored_note = service.get_note("test-note")

    assert stored_note.content == note.content


def test_valid_deadline(service):

    deadline = datetime.now(
        timezone.utc
    ) + timedelta(hours=24)

    note = service.resolve_note(
        "test-note",
        "Prepare presentation slides",
        deadline.isoformat()
    )

    assert note.deadline == deadline


def test_invalid_deadline(service):

    with pytest.raises(ValueError):

        service.resolve_note(
            "test-note",
            "Prepare slides",
            "Invalid date"
        )


def test_missing_timezone(service):

    with pytest.raises(ValueError):

        service.parse_deadline(
            "2035-01-01T10:00:00"
        )


def test_past_deadline(service):

    deadline = datetime.now(
        timezone.utc
    ) - timedelta(hours=1)

    with pytest.raises(ValueError):

        service.parse_deadline(
            deadline.isoformat()
        )


def test_empty_content(service):

    with pytest.raises(ValueError):

        service.resolve_note(
            "test-note",
            ""
        )


def test_unknown_note(service):

    with pytest.raises(ValueError):

        service.resolve_note(
            "unknown-id",
            "Prepare slides"
        )
