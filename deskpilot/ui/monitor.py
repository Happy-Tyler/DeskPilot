from deskpilot.settings import load_settings
from PySide6.QtCore import QObject, QTimer, Signal

from deskpilot.services.notifications import (
    NotificationService
)


class MonitoringService(QObject):

    notification_ready = Signal(dict)
    error_occurred = Signal(str)

    def __init__(self, parent=None):

        super().__init__(parent)

        self.service = NotificationService()

        self.timer = QTimer(self)

        self.timer.setInterval(
            load_settings().monitoring_interval_seconds * 1000
        )

        self.timer.timeout.connect(
            self.check_notifications
        )

    def start(self):

        self.timer.start()

        self.check_notifications()

    def stop(self):

        self.timer.stop()

    def is_active(self):

        return self.timer.isActive()

    def check_notifications(self):

        try:

            alerts = self.service.scan()

            for alert in alerts:

                self.notification_ready.emit(alert)

        except Exception as error:

            self.error_occurred.emit(str(error))

    def acknowledge(self, key):

        self.service.mark_delivered(key)
