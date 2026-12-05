
from datetime import datetime, timedelta

from PySide6.QtCore import QDateTime, Qt

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QDateTimeEdit,
    QCheckBox,
    QPushButton
)


class ClarificationDialog(QDialog):

    def __init__(self, payload, parent=None):

        super().__init__(parent)

        self.feedback = None

        self.setWindowTitle(
            "DeskPilot - Clarification Required"
        )

        self.resize(500, 350)

        layout = QVBoxLayout(self)

        title = QLabel("Clarification Required")

        title.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

        layout.addWidget(title)

        original = QLabel(
            "Original note: " + payload["content"]
        )

        original.setTextFormat(Qt.TextFormat.PlainText)
        original.setWordWrap(True)

        layout.addWidget(original)

        for question in payload.get("questions", []):

            label = QLabel(question)
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setWordWrap(True)

            layout.addWidget(label)

        if payload.get("error"):

            error_label = QLabel(payload["error"])
            error_label.setWordWrap(True)

            error_label.setStyleSheet(
                "color: #f87171;"
            )

            layout.addWidget(error_label)

        layout.addWidget(
            QLabel("Clarified task description")
        )

        self.content = QTextEdit()

        self.content.setPlainText(
            payload["content"]
        )

        layout.addWidget(self.content)

        self.use_deadline = QCheckBox(
            "Set a deadline"
        )

        self.use_deadline.setChecked(
            "Exact deadline" in payload.get(
                "missing_info", []
            )
        )

        layout.addWidget(self.use_deadline)

        self.deadline = QDateTimeEdit()

        self.deadline.setCalendarPopup(True)

        self.deadline.setDisplayFormat(
            "yyyy-MM-dd HH:mm"
        )

        self.deadline.setDateTime(
            QDateTime.currentDateTime().addDays(1)
        )

        self.deadline.setEnabled(
            self.use_deadline.isChecked()
        )

        self.use_deadline.toggled.connect(
            self.deadline.setEnabled
        )

        layout.addWidget(self.deadline)

        layout.addWidget(
            QLabel("Deadline uses the runtime's local timezone.")
        )

        buttons = QHBoxLayout()

        resolve = QPushButton("Resolve")

        resolve.clicked.connect(
            self.resolve
        )

        skip = QPushButton("Skip")

        skip.clicked.connect(
            self.skip
        )

        cancel = QPushButton("Later")

        cancel.clicked.connect(
            self.reject
        )

        buttons.addWidget(resolve)
        buttons.addWidget(skip)
        buttons.addWidget(cancel)

        layout.addLayout(buttons)

    def resolve(self):

        content = self.content.toPlainText().strip()

        if not content:
            return

        deadline = None

        if self.use_deadline.isChecked():

            deadline = (
                self.deadline.dateTime()
                .toPython()
                .astimezone()
                .isoformat()
            )

        self.feedback = {
            "skip": False,
            "content": content,
            "deadline": deadline
        }

        self.accept()

    def skip(self):

        self.feedback = {"skip": True}

        self.accept()
