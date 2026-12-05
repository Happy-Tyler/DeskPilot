
import pytest

from deskpilot.storage.database import Database
from deskpilot.services.item_manager import ItemManager


@pytest.fixture
def manager(tmp_path):

    db = Database(tmp_path / "test.db")

    return ItemManager(db)


def test_create_note(manager):

    note = manager.create_item(
        "note",
        {"content": "Prepare slides"}
    )

    assert note.content == "Prepare slides"
    assert len(manager.list_items("note")) == 1


def test_edit_note(manager):

    note = manager.create_item(
        "note",
        {"content": "Prepare slides"}
    )

    updated = manager.update_item(
        "note",
        note.id,
        {"content": "Prepare final presentation"}
    )

    assert updated.id == note.id

    assert updated.content == (
        "Prepare final presentation"
    )


def test_complete_note(manager):

    note = manager.create_item(
        "note",
        {"content": "Review documentation"}
    )

    result = manager.set_completed(
        "note", note.id
    )

    assert result.completed is True


def test_reopen_note(manager):

    note = manager.create_item(
        "note",
        {"content": "Review documentation"}
    )

    manager.set_completed("note", note.id)

    result = manager.set_completed(
        "note", note.id, False
    )

    assert result.completed is False


def test_delete_note(manager):

    note = manager.create_item(
        "note",
        {"content": "Temporary note"}
    )

    manager.delete_item("note", note.id)

    assert manager.list_items("note") == []


def test_create_message(manager):

    message = manager.create_item(
        "message",
        {
            "sender": "Alex",
            "subject": "Report",
            "content": "Please send the report."
        }
    )

    assert message.unread is True


def test_create_event(manager):

    event = manager.create_item(
        "event",
        {
            "title": "Meeting",
            "start_time": "2035-01-01T10:00:00+00:00"
        }
    )

    assert event.start_time.tzinfo is not None


def test_invalid_note(manager):

    with pytest.raises(ValueError):

        manager.create_item(
            "note",
            {"content": ""}
        )


def test_invalid_event_time(manager):

    with pytest.raises(ValueError):

        manager.create_item(
            "event",
            {
                "title": "Meeting",
                "start_time": "invalid"
            }
        )


def test_missing_item(manager):

    with pytest.raises(ValueError):

        manager.get_item(
            "note", "unknown-id"
        )
