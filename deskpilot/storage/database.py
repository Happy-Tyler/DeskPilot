
import sqlite3

from contextlib import contextmanager

from deskpilot.config import DATABASE_PATH
from deskpilot.models.items import Note, Message, Event


class Database:

    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        self.initialize()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)

        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY,
                    item_type TEXT NOT NULL,
                    data TEXT NOT NULL
                )
            """)

    def save(self, item):
        item_type = type(item).__name__.lower()

        with self.connect() as conn:
            conn.execute("""
                INSERT INTO items (id, item_type, data)
                VALUES (?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    item_type = excluded.item_type,
                    data = excluded.data
            """, (
                item.id,
                item_type,
                item.model_dump_json()
            ))

    def get_all(self, model):
        item_type = model.__name__.lower()

        with self.connect() as conn:
            rows = conn.execute("""
                SELECT data FROM items
                WHERE item_type = ?
            """, (item_type,)).fetchall()

        return [
            model.model_validate_json(row[0])
            for row in rows
        ]

    def get_notes(self):
        return self.get_all(Note)

    def get_messages(self):
        return self.get_all(Message)

    def get_events(self):
        return self.get_all(Event)

    def delete(self, item_id):
        with self.connect() as conn:
            conn.execute("""
                DELETE FROM items WHERE id = ?
            """, (item_id,))
