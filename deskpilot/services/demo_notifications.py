
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from deskpilot.models.items import Note, Event
from deskpilot.storage.database import Database

from deskpilot.services.notifications import (
    NotificationService
)


def main():

    with TemporaryDirectory() as directory:

        db = Database(
            Path(directory) / "test.db"
        )

        now = datetime.now(timezone.utc)

        db.save(Event(
            title="Team meeting",
            start_time=now + timedelta(minutes=20)
        ))

        db.save(Note(
            content="Finish presentation",
            deadline=now + timedelta(minutes=10)
        ))

        service = NotificationService(db)

        print("\n=== FIRST MONITORING CYCLE ===")

        alerts = service.scan(now)

        for alert in alerts:

            print(alert["title"])
            print(alert["message"])

            service.mark_delivered(alert["key"])

        print("\n=== SECOND MONITORING CYCLE ===")

        alerts = service.scan(now)

        print("New notifications:", len(alerts))

        print("\nNotification test completed!")


if __name__ == "__main__":
    main()
