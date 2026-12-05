from PySide6.QtWidgets import QListWidgetItem

from deskpilot.settings import load_settings

import logging

from deskpilot.logging_config import configure_logging

import sys
from deskpilot.ui.monitor import MonitoringService

from PySide6.QtWidgets import (
    QSystemTrayIcon,
    QStyle,
    QCheckBox
)

from PySide6.QtCore import Qt, Slot

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QPlainTextEdit,
    QProgressBar,
    QMessageBox
)

from deskpilot.ui.worker import AgentWorker
from deskpilot.ui.dialogs import ClarificationDialog
from deskpilot.ui.management import ManagementWindow

from langgraph.checkpoint.sqlite import SqliteSaver

from deskpilot.ui.worker import CHECKPOINT_PATH, CONFIG
from deskpilot.agent.graph import build_graph

class DeskPilotWindow(QMainWindow):

    def __init__(self):

        super().__init__()
        self.worker = None
        self.decisions = []
        self.pending_feedback = None
        self.pending_question = None

        self.setWindowTitle(
            "DeskPilot - Personal Operations Agent"
        )

        self.resize(1100, 750)

        container = QWidget()
        self.setCentralWidget(container)

        layout = QVBoxLayout(container)

        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Application title

        title = QLabel("DeskPilot")

        title.setStyleSheet(
            "font-size: 32px; font-weight: bold;"
        )

        layout.addWidget(title)

        layout.addWidget(
            QLabel("Your personal operations agent")
        )

        # Statistics

        statistics = QHBoxLayout()

        self.urgent_count = QLabel("Urgent: --")
        self.pending_count = QLabel("Pending: --")
        self.clarification_count = QLabel(
            "Clarifications: --"
        )

        for label in [
            self.urgent_count,
            self.pending_count,
            self.clarification_count
        ]:

            label.setStyleSheet("""
                background-color: #1e293b;
                padding: 20px;
                border-radius: 8px;
                font-size: 18px;
                font-weight: bold;
            """)

            statistics.addWidget(label)

        layout.addLayout(statistics)

        # Operational summary

        layout.addWidget(QLabel("What Matters Now"))

        self.summary = QLabel(
            "Click Run AI Agent to analyze your workload."
        )

        self.summary.setWordWrap(True)

        self.summary.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.summary.setStyleSheet("""
            background-color: #1e293b;
            padding: 20px;
            border-radius: 8px;
            font-size: 16px;
        """)

        layout.addWidget(self.summary)

        # Priority list and details

        panels = QHBoxLayout()

        left = QVBoxLayout()
        left.addWidget(QLabel("Priority Queue"))

        self.priority_list = QListWidget()

        self.priority_list.currentRowChanged.connect(
            self.show_details
        )

        left.addWidget(self.priority_list)

        right = QVBoxLayout()

        right.addWidget(
            QLabel("Decision Details")
        )

        self.details = QPlainTextEdit()

        self.details.setReadOnly(True)

        right.addWidget(self.details)

        panels.addLayout(left, 1)
        panels.addLayout(right, 1)

        layout.addLayout(panels, 1)

        # Progress indicator

        self.progress = QProgressBar()

        self.progress.setRange(0, 0)

        self.progress.hide()

        layout.addWidget(self.progress)

        # Run agent button

        self.run_button = QPushButton(
            "Run AI Agent"
        )

        self.run_button.clicked.connect(
            self.run_agent
        )

        layout.addWidget(self.run_button)

        self.manage_button = QPushButton(
            "Manage Notes, Messages and Events"
        )

        self.manage_button.clicked.connect(
            self.open_management
        )

        layout.addWidget(self.manage_button)

        # Automatic monitoring

        self.monitor = MonitoringService(self)

        self.monitor.notification_ready.connect(
            self.show_notification
        )

        self.monitor.error_occurred.connect(
            self.monitoring_error
        )

        self.tray = QSystemTrayIcon(self)

        icon = self.style().standardIcon(
            QStyle.StandardPixmap.SP_ComputerIcon
        )

        self.tray.setIcon(icon)

        self.tray.setToolTip("DeskPilot")

        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()

        self.monitor_checkbox = QCheckBox(
            "Enable automatic monitoring"
        )

        self.monitor_checkbox.toggled.connect(
            self.toggle_monitoring
        )

        layout.addWidget(self.monitor_checkbox)

        layout.addWidget(
            QLabel("Notification History")
        )

        self.notification_list = QListWidget()

        self.notification_list.setMaximumHeight(130)

        self.snooze_button = QPushButton(
            "Snooze Selected Notification"
        )

        self.snooze_button.clicked.connect(
            self.snooze_selected_notification
        )

        layout.addWidget(self.snooze_button)

        layout.addWidget(self.notification_list)

        self.monitor_checkbox.setChecked(
            load_settings().monitoring_enabled
        )

        self.statusBar().showMessage(
            "Agent ready."
        )

    def snooze_selected_notification(self):

        item = self.notification_list.currentItem()

        if item is None:
            return

        alert = item.data(
            Qt.ItemDataRole.UserRole
        )

        if not alert:
            return

        try:

            minutes = load_settings().snooze_minutes

            self.monitor.service.snooze_alert(
                alert,
                minutes
            )

            row = self.notification_list.row(item)

            self.notification_list.takeItem(row)

            self.statusBar().showMessage(
                f"Notification snoozed for {minutes} minutes."
            )

        except Exception as error:

            self.monitoring_error(str(error))

    def toggle_monitoring(self, enabled):

        if enabled:

            self.monitor.start()

            self.statusBar().showMessage(
                "Automatic monitoring enabled."
            )

        else:

            self.monitor.stop()

            self.statusBar().showMessage(
                "Automatic monitoring disabled."
            )

    def show_notification(self, alert):

        try:

            text = (
                f"{alert['title']}: "
                f"{alert['message']}"
            )

            item = QListWidgetItem(text)

            item.setData(
                Qt.ItemDataRole.UserRole,
                alert
            )

            self.notification_list.insertItem(
                0, item
            )

            # Keep the visible notification list compact.
            while self.notification_list.count() > 100:

                self.notification_list.takeItem(
                    self.notification_list.count() - 1
                )

            if (
                self.tray.isVisible()
                and QSystemTrayIcon.supportsMessages()
            ):

                self.tray.showMessage(
                    alert["title"],
                    alert["message"],
                    QSystemTrayIcon.MessageIcon.Information,
                    10000
                )

            self.monitor.acknowledge(
                alert["key"]
            )

            self.statusBar().showMessage(
                text, 10000
            )

        except Exception as error:

            self.monitoring_error(str(error))

    def monitoring_error(self, message):

        self.statusBar().showMessage(
            f"Monitoring error: {message}"
        )

        logging.warning("Monitoring operation failed.")

    def run_agent(self):

        self.start_worker()

    def open_management(self):

        if self.worker and self.worker.isRunning():

            QMessageBox.information(
                self,
                "DeskPilot",
                "Analysis is currently running."
            )

            return

        with SqliteSaver.from_conn_string(
            str(CHECKPOINT_PATH)
        ) as saver:

            graph = build_graph(checkpointer=saver)

            snapshot = graph.get_state(CONFIG)

            if snapshot.next:

                QMessageBox.information(
                    self,
                    "Pending workflow",
                    "Please resume or finish the pending "
                    "agent workflow before editing data."
                )

                return

        dialog = ManagementWindow(self)

        dialog.exec()

        self.decisions = []

        self.priority_list.clear()
        self.details.clear()

        self.urgent_count.setText("Urgent: --")
        self.pending_count.setText("Pending: --")

        self.clarification_count.setText(
            "Clarifications: --"
        )

        self.summary.setText(
            "Click Run AI Agent to analyze current data."
        )

        self.statusBar().showMessage(
            "Data management closed. Reanalysis recommended."
        )

    def start_worker(self, feedback=None):

        if self.worker and self.worker.isRunning():
            return

        self.run_button.setEnabled(False)
        self.progress.show()

        self.statusBar().showMessage(
            "Analyzing workload..."
        )

        self.worker = AgentWorker(
            feedback=feedback,
            parent=self
        )

        self.worker.result_ready.connect(
            self.display_result
        )

        self.worker.clarification_required.connect(
            self.receive_clarification
        )

        self.worker.error_occurred.connect(
            self.show_error
        )

        self.worker.finished.connect(
            self.worker_finished
        )

        self.worker.start()

    @Slot(dict)
    def display_result(self, result):

        self.summary.setText(
            result.get("daily_summary")
            or "No summary available."
        )

        stats = result.get("statistics", {})

        self.urgent_count.setText(
            f"Urgent: {stats.get('urgent', 0)}"
        )

        self.pending_count.setText(
            f"Pending: {stats.get('pending', 0)}"
        )

        self.clarification_count.setText(
            f"Clarifications: "
            f"{stats.get('clarifications', 0)}"
        )

        self.decisions = result.get(
            "prioritized_decisions", []
        )

        self.priority_list.clear()
        self.details.clear()

        for item in self.decisions:

            route = item["route"]

            summary = (
                item.get("summary")
                or "No summary"
            )

            score = item.get(
                "priority_score", 0
            )

            self.priority_list.addItem(
                f"[{score}] {route}\n{summary}"
            )

        if self.decisions:
            self.priority_list.setCurrentRow(0)

        self.statusBar().showMessage(
            "Analysis completed."
        )

    @Slot(int)
    def show_details(self, index):

        if index < 0 or index >= len(self.decisions):
            return

        item = self.decisions[index]

        lines = [
            f"Route: {item['route']}",
            f"Urgency: {item['urgency']}",
            f"Importance: {item['importance']}",
            "",
            f"Reason: {item['reason']}",
            "",
            item.get("summary") or ""
        ]

        if item.get("notification"):

            lines.extend([
                "",
                "NOTIFICATION",
                item["notification"]
            ])

        if item.get("reply_candidates"):

            lines.extend([
                "",
                "REPLY CANDIDATES"
            ])

            for reply in item["reply_candidates"]:
                lines.append("- " + reply)

        if item.get("actions"):

            lines.extend([
                "",
                "SUGGESTED ACTIONS"
            ])

            for action in item["actions"]:
                lines.append("- " + action)

        self.details.setPlainText(
            "\n".join(lines)
        )

    @Slot(dict)
    def receive_clarification(self, payload):

        self.pending_question = payload

    def show_clarification(self, payload):

        self.statusBar().showMessage(
            "Waiting for human input."
        )

        dialog = ClarificationDialog(
            payload,
            self
        )

        dialog.exec()

        if dialog.feedback is not None:

            self.start_worker(
                feedback=dialog.feedback
            )

        else:

            self.statusBar().showMessage(
                "Workflow suspended. "
                "Click Run AI Agent to resume."
            )

    @Slot(str)
    def show_error(self, message):

        self.statusBar().showMessage(
            "Agent execution failed."
        )

        QMessageBox.critical(
            self,
            "DeskPilot Error",
            message
        )
        logging.error("Agent execution failed.")

    @Slot()
    def worker_finished(self):

        worker = self.worker
        self.worker = None

        if worker:
            worker.wait()
            worker.deleteLater()

        self.progress.hide()
        self.run_button.setEnabled(True)

        if self.pending_question is not None:

            payload = self.pending_question
            self.pending_question = None

            self.show_clarification(payload)


    def closeEvent(self, event):

        if self.worker and self.worker.isRunning():

            QMessageBox.information(
                self,
                "DeskPilot",
                "Analysis is still running."
            )

            event.ignore()

        else:

            self.monitor.stop()

            self.tray.hide()

            event.accept()


def main():
    configure_logging()

    logging.info("DeskPilot desktop started.")

    app = QApplication(sys.argv)

    app.setStyleSheet("""
        QWidget {
            background-color: #0f172a;
            color: #e2e8f0;
            font-family: Arial;
            font-size: 14px;
        }

        QPushButton {
            background-color: #2563eb;
            color: white;
            padding: 12px;
            border-radius: 6px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #1d4ed8;
        }

        QPushButton:disabled {
            background-color: #475569;
        }

        QListWidget, QPlainTextEdit, QTextEdit {
            background-color: #1e293b;
            border: 1px solid #334155;
            border-radius: 6px;
            padding: 8px;
        }

        QListWidget::item {
            padding: 10px;
        }

        QListWidget::item:selected {
            background-color: #2563eb;
        }

        QProgressBar {
            border: 1px solid #334155;
            border-radius: 4px;
        }

        QProgressBar::chunk {
            background-color: #2563eb;
        }
    """)

    window = DeskPilotWindow()

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
