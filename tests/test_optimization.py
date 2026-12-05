
from datetime import datetime, timedelta, timezone

import pytest

from deskpilot.settings import (
    Settings,
    load_settings,
    save_settings
)

from deskpilot.models.items import Note
from deskpilot.storage.database import Database
from deskpilot.services.backup import create_backup
from deskpilot.services.notifications import (
    NotificationService
)


def test_default_settings(tmp_path):

    settings = load_settings(
        tmp_path / "settings.json"
    )

    assert settings.monitoring_interval_seconds == 30


def test_save_settings(tmp_path):

    path = tmp_path / "settings.json"

    settings = Settings(
        monitoring_interval_seconds=60
    )

    save_settings(settings, path)

    loaded = load_settings(path)

    assert loaded.monitoring_interval_seconds == 60


def test_invalid_settings():

    with pytest.raises(ValueError):

        Settings(
            monitoring_interval_seconds=0
        )


def test_database_backup(tmp_path):

    path = tmp_path / "original.db"

    db = Database(path)

    db.save(Note(content="Backup test"))

    backup = create_backup(
        path,
        tmp_path / "backups"
    )

    restored = Database(backup)

    assert len(restored.get_notes()) == 1

    assert restored.get_notes()[0].content == (
        "Backup test"
    )


def test_snoozed_notification(tmp_path):

    db = Database(tmp_path / "test.db")

    service = NotificationService(db)

    now = datetime.now(timezone.utc)

    note = Note(
        content="Prepare report",
        deadline=now + timedelta(minutes=30)
    )

    db.save(note)

    service.snooze(note.id, 15, now)

    assert service.scan(now) == []


def test_snooze_expiration(tmp_path):

    db = Database(tmp_path / "test.db")

    service = NotificationService(db)

    now = datetime.now(timezone.utc)

    note = Note(
        content="Prepare report",
        deadline=now + timedelta(minutes=30)
    )

    db.save(note)

    service.snooze(note.id, 15, now)

    later = now + timedelta(minutes=16)

    assert len(service.scan(later)) == 1


def test_persistent_snooze(tmp_path):

    db = Database(tmp_path / "test.db")

    service = NotificationService(db)

    now = datetime.now(timezone.utc)

    service.snooze("example-item", 15, now)

    restarted = NotificationService(db)

    assert restarted.is_snoozed(
        "example-item", now
    )


def test_invalid_snooze(tmp_path):

    db = Database(tmp_path / "test.db")

    service = NotificationService(db)

    with pytest.raises(ValueError):

        service.snooze("example-item", 0)
