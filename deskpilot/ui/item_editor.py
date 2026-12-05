
from datetime import datetime, timedelta, timezone

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QDialogButtonBox,
    QMessageBox,
    QLabel
)


class ItemEditor(QDialog):

    def __init__(self, item_type, item=None, parent=None):

        super().__init__(parent)

        self.item_type = item_type
        self.item = item
        self.fields = {}
        self.result_data = None

        self.setWindowTitle(
            f"{'Edit' if item else 'Add'} {item_type.title()}"
        )

        self.resize(520, 350)

        layout = QVBoxLayout(self)
        self.form = QFormLayout()

        layout.addLayout(self.form)

        data = item.model_dump() if item else {}

        now = datetime.now(timezone.utc)

        if item_type == "note":

            self.add_field(
                "content", "Note",
                data.get("content", ""),
                multiline=True
            )

            self.add_field(
                "deadline", "Deadline (optional)",
                data.get("deadline")
            )

        elif item_type == "message":

            self.add_field(
                "sender", "Sender",
                data.get("sender", "")
            )

            self.add_field(
                "subject", "Subject",
                data.get("subject", "")
            )

            self.add_field(
                "content", "Message",
                data.get("content", ""),
                multiline=True
            )

        elif item_type == "event":

            self.add_field(
                "title", "Event title",
                data.get("title", "")
            )

            self.add_field(
                "description", "Description",
                data.get("description", ""),
                multiline=True
            )

            self.add_field(
                "start_time", "Start time",
                data.get(
                    "start_time",
                    now + timedelta(minutes=30)
                )
            )

            self.add_field(
                "end_time", "End time (optional)",
                data.get("end_time")
            )

        hint = QLabel(
            "Use ISO datetime with a timezone.\n"
            "Example: 2026-12-07T10:00:00-05:00"
        )

        hint.setWordWrap(True)

        layout.addWidget(hint)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.save)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def add_field(
        self, name, label, value="", multiline=False
    ):

        if isinstance(value, datetime):
            value = value.isoformat()

        value = str(value) if value is not None else ""

        if multiline:

            widget = QTextEdit()
            widget.setPlainText(value)

        else:

            widget = QLineEdit(value)

        self.fields[name] = widget

        self.form.addRow(label, widget)

    def save(self):

        data = {}

        for name, widget in self.fields.items():

            if isinstance(widget, QTextEdit):
                value = widget.toPlainText().strip()
            else:
                value = widget.text().strip()

            if name in (
                "deadline", "start_time", "end_time"
            ):

                data[name] = value or None

            else:

                data[name] = value

        required = {
            "note": ["content"],
            "message": ["sender", "subject", "content"],
            "event": ["title", "start_time"]
        }

        for name in required[self.item_type]:

            if not data.get(name):

                QMessageBox.warning(
                    self,
                    "Invalid input",
                    f"{name} is required."
                )

                return

        if self.item_type == "event" and data["end_time"]:

            try:

                start = datetime.fromisoformat(
                    data["start_time"].replace("Z", "+00:00")
                )

                end = datetime.fromisoformat(
                    data["end_time"].replace("Z", "+00:00")
                )

                if end <= start:
                    raise ValueError(
                        "End time must follow start time."
                    )

            except (ValueError, TypeError) as error:

                QMessageBox.warning(
                    self, "Invalid event time", str(error)
                )

                return

        self.result_data = data

        self.accept()
