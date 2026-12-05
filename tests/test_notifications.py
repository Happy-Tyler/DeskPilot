
from datetime import datetime, timedelta, timezone

import pytest

from deskpilot.models.items import Note, Event
from deskpilot.storage.database import Database
from deskpilot.services.notifications import (
    NotificationService
)


@pytest.fixture
def service(tmp_path):

    db = Database(tmp_path / "test.db")

    return NotificationService(db)


def test_upcoming_event(service):

    now = datetime.now(timezone.utc)

    service.db.save(Event(
        title="Meeting",
        start_time=now + timedelta(minutes=20)
    ))

    alerts = service.scan(now)

    assert len(alerts) == 1
    assert alerts[0]["level"] == "event_30"


def test_final_event_reminder(service):

    now = datetime.now(timezone.utc)

    service.db.save(Event(
        title="Meeting",
        start_time=now + timedelta(minutes=3)
    ))

    alerts = service.scan(now)

    assert alerts[0]["level"] == "event_5"


def test_future_event_ignored(service):

    now = datetime.now(timezone.utc)

    service.db.save(Event(
        title="Meeting",
        start_time=now + timedelta(hours=3)
    ))

    assert service.scan(now) == []


def test_deadline_alert(service):

    now = datetime.now(timezone.utc)

    service.db.save(Note(
        content="Prepare report",
        deadline=now + timedelta(minutes=45)
    ))

    alerts = service.scan(now)

    assert alerts[0]["level"] == "deadline_60"


def test_urgent_deadline(service):

    now = datetime.now(timezone.utc)

    service.db.save(Note(
        content="Prepare report",
        deadline=now + timedelta(minutes=10)
    ))

    alerts = service.scan(now)

    assert alerts[0]["level"] == "deadline_15"


def test_overdue_note(service):

    now = datetime.now(timezone.utc)

    service.db.save(Note(
        content="Prepare report",
        deadline=now - timedelta(minutes=20)
    ))

    alerts = service.scan(now)

    assert alerts[0]["level"] == "overdue"


def test_completed_note_ignored(service):

    now = datetime.now(timezone.utc)

    service.db.save(Note(
        content="Finished report",
        deadline=now + timedelta(minutes=5),
        completed=True
    ))

    assert service.scan(now) == []


def test_duplicate_notification(service):

    now = datetime.now(timezone.utc)

    service.db.save(Event(
        title="Meeting",
        start_time=now + timedelta(minutes=20)
    ))

    alerts = service.scan(now)

    assert len(alerts) == 1

    service.mark_delivered(alerts[0]["key"])

    assert service.scan(now) == []


def test_persistent_notification_history(service):

    now = datetime.now(timezone.utc)

    service.db.save(Event(
        title="Meeting",
        start_time=now + timedelta(minutes=20)
    ))

    alerts = service.scan(now)

    service.mark_delivered(alerts[0]["key"])

    restarted = NotificationService(service.db)

    assert restarted.scan(now) == []


def test_empty_database(service):

    assert service.scan() == []


def test_final_reminder_after_first(service):

    now = datetime.now(timezone.utc)

    service.db.save(Event(
        title="Meeting",
        start_time=now + timedelta(minutes=20)
    ))

    alerts = service.scan(now)

    service.mark_delivered(alerts[0]["key"])

    later = now + timedelta(minutes=17)

    alerts = service.scan(later)

    assert len(alerts) == 1
    assert alerts[0]["level"] == "event_5"


def test_rescheduled_event(service):

    now = datetime.now(timezone.utc)

    event = Event(
        title="Meeting",
        start_time=now + timedelta(minutes=20)
    )

    service.db.save(event)

    alerts = service.scan(now)

    service.mark_delivered(alerts[0]["key"])

    event.start_time = now + timedelta(minutes=25)

    service.db.save(event)

    assert len(service.scan(now)) == 1
