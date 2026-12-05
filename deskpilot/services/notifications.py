from datetime import datetime, timedelta, timezone

from math import ceil

from deskpilot.storage.database import Database


class NotificationService:

    def __init__(self, db=None):

        self.db = db if db is not None else Database()

        self.initialize()

    def initialize(self):

        with self.db.connect() as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS notification_history (
                    notification_key TEXT PRIMARY KEY,
                    delivered_at TEXT NOT NULL
                )
            """),
            conn.execute("""
                CREATE TABLE IF NOT EXISTS notification_snooze (
                    item_id TEXT PRIMARY KEY,
                    until_time TEXT NOT NULL
                )
            """)

    def was_delivered(self, key):

        with self.db.connect() as conn:

            result = conn.execute("""
                SELECT 1
                FROM notification_history
                WHERE notification_key = ?
            """, (key,)).fetchone()

        return result is not None

    def mark_delivered(self, key):

        now = datetime.now(timezone.utc)

        with self.db.connect() as conn:

            conn.execute("""
                INSERT OR IGNORE INTO notification_history
                (notification_key, delivered_at)
                VALUES (?, ?)
            """, (key, now.isoformat()))

    def create_alert(
        self, item, level, title, message, due_time
    ):

        key = (
            f"{item.id}:{level}:"
            f"{due_time.isoformat()}"
        )

        if self.was_delivered(key):
            return None

        return {
            "key": key,
            "item_id": item.id,
            "level": level,
            "title": title,
            "message": message
        }

    def snooze(self, item_id, minutes=15, now=None):

        if not 1 <= minutes <= 1440:

            raise ValueError(
                "Invalid snooze duration."
            )

        now = now or datetime.now(timezone.utc)

        until = now + timedelta(minutes=minutes)

        with self.db.connect() as conn:

            conn.execute("""
                INSERT INTO notification_snooze
                (item_id, until_time)
                VALUES (?, ?)
                ON CONFLICT(item_id)
                DO UPDATE SET until_time = excluded.until_time
            """, (item_id, until.isoformat()))

        return until

    def is_snoozed(self, item_id, now=None):

        now = now or datetime.now(timezone.utc)

        with self.db.connect() as conn:

            row = conn.execute("""
                SELECT until_time
                FROM notification_snooze
                WHERE item_id = ?
            """, (item_id,)).fetchone()

        if row is None:
            return False

        until = datetime.fromisoformat(row[0])

        return now < until

    def snooze_alert(self, alert, minutes=15):

        until = self.snooze(
            alert["item_id"],
            minutes
        )

        with self.db.connect() as conn:

            conn.execute("""
                DELETE FROM notification_history
                WHERE notification_key = ?
            """, (alert["key"],))

        return until

    def scan(self, now=None):

        now = now or datetime.now(timezone.utc)

        alerts = []

        # Monitor upcoming events.

        for event in self.db.get_events():
            if self.is_snoozed(event.id, now):
                continue
            if event.completed:
                continue

            remaining = (
                event.start_time - now
            ).total_seconds() / 60

            if remaining < 0 or remaining > 30:
                continue

            minutes = ceil(remaining)

            if remaining <= 5:

                level = "event_5"
                title = "Final meeting reminder"

            else:

                level = "event_30"
                title = "Upcoming event"

            alert = self.create_alert(
                event,
                level,
                title,
                f"{event.title} starts in "
                f"{minutes} minutes.",
                event.start_time
            )

            if alert:
                alerts.append(alert)

        # Monitor unfinished tasks.

        for note in self.db.get_notes():
            
            if self.is_snoozed(note.id, now):
                continue

            if note.completed or not note.deadline:
                continue

            remaining = (
                note.deadline - now
            ).total_seconds() / 60

            if remaining < 0:

                level = "overdue"
                title = "Overdue task"

                message = (
                    f"{note.content} is overdue."
                )

            elif remaining <= 15:

                level = "deadline_15"
                title = "Urgent deadline"

                message = (
                    f"{note.content} is due in "
                    f"{ceil(remaining)} minutes."
                )

            elif remaining <= 60:

                level = "deadline_60"
                title = "Deadline approaching"

                message = (
                    f"{note.content} is due in "
                    f"{ceil(remaining)} minutes."
                )

            else:

                continue

            alert = self.create_alert(
                note,
                level,
                title,
                message,
                note.deadline
            )

            if alert:
                alerts.append(alert)

        return alerts
