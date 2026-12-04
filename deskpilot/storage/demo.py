
from datetime import datetime, timedelta, timezone

from deskpilot.storage.database import Database
from deskpilot.models.items import Note, Message, Event


def seed_demo_data(db):

    now = datetime.now(timezone.utc)

    samples = [
        Event(
            id="demo-event-1",
            title="Team meeting",
            start_time=now + timedelta(minutes=20)
        ),
        Message(
            id="demo-message-1",
            sender="Alex",
            subject="Report request",
            content="Can you send the report today?"
        ),
        Message(
            id="demo-message-2",
            sender="Newsletter",
            subject="Weekly news",
            content="Here is our weekly product update."
        ),
        Note(
            id="demo-note-1",
            content="Prepare slides maybe tomorrow?"
        ),
        Note(
            id="demo-note-2",
            content="Review project documentation"
        )
    ]

    for item in samples:
        db.save(item)


if __name__ == "__main__":

    seed_demo_data(Database())

    print("Demo data created successfully!")
