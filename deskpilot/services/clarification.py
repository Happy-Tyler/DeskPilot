
from datetime import datetime, timezone

from deskpilot.storage.database import Database


class ClarificationService:

    def __init__(self, db=None):

        self.db = db if db is not None else Database()

    def get_note(self, note_id):

        for note in self.db.get_notes():

            if note.id == note_id:
                return note

        return None

    def parse_deadline(self, value):

        try:
            deadline = datetime.fromisoformat(
                value.strip().replace("Z", "+00:00")
            )

        except ValueError:
            raise ValueError(
                "Invalid deadline format."
            )

        if deadline.tzinfo is None:

            raise ValueError(
                "Deadline must include a timezone."
            )

        deadline = deadline.astimezone(timezone.utc)

        if deadline <= datetime.now(timezone.utc):

            raise ValueError(
                "Deadline must be in the future."
            )

        return deadline

    def resolve_note(
        self,
        note_id,
        clarified_content,
        deadline=None
    ):

        note = self.get_note(note_id)

        if note is None:
            raise ValueError("Note not found.")

        if note.completed:
            raise ValueError("Note already completed.")

        content = clarified_content.strip()

        if not content:
            raise ValueError(
                "Clarified content cannot be empty."
            )

        parsed_deadline = note.deadline

        if deadline:
            parsed_deadline = self.parse_deadline(
                deadline
            )

        updated_note = note.model_copy(
            update={
                "content": content,
                "deadline": parsed_deadline
            }
        )

        self.db.save(updated_note)

        return updated_note
