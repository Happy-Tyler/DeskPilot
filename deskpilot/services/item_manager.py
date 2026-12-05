
from deskpilot.models.items import Note, Message, Event
from deskpilot.storage.database import Database


MODELS = {
    "note": Note,
    "message": Message,
    "event": Event
}


class ItemManager:

    def __init__(self, db=None):

        self.db = db if db is not None else Database()

    def list_items(self, item_type):

        model = MODELS[item_type]

        return self.db.get_all(model)

    def get_item(self, item_type, item_id):

        for item in self.list_items(item_type):

            if item.id == item_id:
                return item

        raise ValueError("Item not found.")

    def create_item(self, item_type, fields):

        model = MODELS[item_type]

        item = model.model_validate(fields)

        self.db.save(item)

        return item

    def update_item(self, item_type, item_id, fields):

        item = self.get_item(item_type, item_id)

        data = item.model_dump()

        data.update(fields)

        # Preserve the original identity.
        data["id"] = item.id
        data["created_at"] = item.created_at

        model = MODELS[item_type]

        updated = model.model_validate(data)

        self.db.save(updated)

        return updated

    def set_completed(
        self, item_type, item_id, completed=True
    ):

        return self.update_item(
            item_type,
            item_id,
            {"completed": completed}
        )

    def delete_item(self, item_type, item_id):

        self.get_item(item_type, item_id)

        self.db.delete(item_id)
