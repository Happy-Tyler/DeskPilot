
from datetime import datetime, timedelta, timezone

from deskpilot.storage.database import Database


class LocalTools:

    def __init__(self, db=None):
        self.db = db if db is not None else Database()

    def get_current_time(self):
        """Return the current UTC time."""

        return datetime.now(timezone.utc)

    def get_notes(self):
        """Return unfinished notes."""

        return [
            note for note in self.db.get_notes()
            if not note.completed
        ]

    def get_messages(self):
        """Return unread and unfinished messages."""

        return [
            message for message in self.db.get_messages()
            if message.unread and not message.completed
        ]

    def get_upcoming_events(self, minutes=60):
        """Return events within the specified time window."""

        if minutes < 0:
            raise ValueError("Minutes must be non-negative")

        now = self.get_current_time()
        limit = now + timedelta(minutes=minutes)

        events = [
            event for event in self.db.get_events()
            if not event.completed
            and now <= event.start_time <= limit
        ]

        return sorted(
            events,
            key=lambda event: event.start_time
        )

    def search_notes(self, query):
        """Search unfinished notes by keyword."""

        query = query.strip().casefold()

        if not query:
            return []

        return [
            note for note in self.get_notes()
            if query in note.content.casefold()
        ]

    def format_notification(self, text):
        """Prepare a notification payload."""

        return {
            "title": "DeskPilot",
            "message": text,
            "timestamp": self.get_current_time().isoformat()
        }
