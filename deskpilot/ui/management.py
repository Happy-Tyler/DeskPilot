
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QComboBox,
    QListWidget,
    QPushButton,
    QLabel,
    QMessageBox
)

from deskpilot.services.item_manager import ItemManager
from deskpilot.ui.item_editor import ItemEditor


class ManagementWindow(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.manager = ItemManager()
        self.items = []

        self.setWindowTitle("DeskPilot - Data Management")
        self.resize(800, 500)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Manage your information"))

        self.type_selector = QComboBox()

        self.type_selector.addItem("Notes", "note")
        self.type_selector.addItem("Messages", "message")
        self.type_selector.addItem("Events", "event")

        self.type_selector.currentIndexChanged.connect(
            self.refresh
        )

        layout.addWidget(self.type_selector)

        self.item_list = QListWidget()

        layout.addWidget(self.item_list)

        self.item_list.itemDoubleClicked.connect(
            self.edit_item
        )

        buttons = QHBoxLayout()

        actions = [
            ("Add", self.add_item),
            ("Edit", self.edit_item),
            ("Complete / Reopen", self.toggle_completed),
            ("Delete", self.delete_item),
            ("Refresh", self.refresh)
        ]

        for title, function in actions:

            button = QPushButton(title)

            button.clicked.connect(function)

            buttons.addWidget(button)

        layout.addLayout(buttons)

        close_button = QPushButton("Close")

        close_button.clicked.connect(self.accept)

        layout.addWidget(close_button)

        self.refresh()

    def current_type(self):

        return self.type_selector.currentData()

    def selected_item(self):

        index = self.item_list.currentRow()

        if 0 <= index < len(self.items):
            return self.items[index]

        return None

    def refresh(self):

        self.items = self.manager.list_items(
            self.current_type()
        )

        self.item_list.clear()

        for item in self.items:

            status = (
                "[Completed]"
                if item.completed
                else "[Active]"
            )

            if self.current_type() == "note":

                text = item.content

                if item.deadline:
                    text += f"\nDue: {item.deadline.isoformat()}"

            elif self.current_type() == "message":

                text = f"{item.sender}: {item.subject}"

            else:

                text = (
                    f"{item.title}\n"
                    f"{item.start_time.isoformat()}"
                )

            self.item_list.addItem(
                f"{status} {text}"
            )

    def add_item(self):

        dialog = ItemEditor(
            self.current_type(),
            parent=self
        )

        if dialog.exec() and dialog.result_data:

            try:

                self.manager.create_item(
                    self.current_type(),
                    dialog.result_data
                )

                self.refresh()

            except ValueError as error:

                self.show_error(error)

    def edit_item(self):

        item = self.selected_item()

        if item is None:
            return

        dialog = ItemEditor(
            self.current_type(),
            item,
            self
        )

        if dialog.exec() and dialog.result_data:

            try:

                self.manager.update_item(
                    self.current_type(),
                    item.id,
                    dialog.result_data
                )

                self.refresh()

            except ValueError as error:

                self.show_error(error)

    def toggle_completed(self):

        item = self.selected_item()

        if item is None:
            return

        self.manager.set_completed(
            self.current_type(),
            item.id,
            not item.completed
        )

        self.refresh()

    def delete_item(self):

        item = self.selected_item()

        if item is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm deletion",
            "Permanently delete this item?"
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.manager.delete_item(
                self.current_type(),
                item.id
            )

            self.refresh()

    def show_error(self, error):

        QMessageBox.warning(
            self,
            "DeskPilot",
            str(error)
        )
