import logging
from datetime import datetime
from typing import Callable

from paa.database.event_repository import ReminderRepository
from paa.models.reminder import REMINDER_FORMAT
from paa.services.alert_service import AlertService
from paa.services.notification_gateway import NotificationGateway, send_with_retry

log = logging.getLogger("paa.notifications")


class ReminderService:
    """Sends every Pending reminder whose time has come (FR17, NFR2)."""

    def __init__(self, reminders: ReminderRepository, gateway: NotificationGateway):
        self._reminders, self._gateway = reminders, gateway

    def deliver_due(self, now: datetime) -> int:
        sent = 0
        for r in self._reminders.list_due(now):
            message = f"Reminder: {r['title']} on {r['date']} at {r['start_time']}"
            if send_with_retry(lambda: self._gateway.send_reminder(r["id"], message, r["email"])):
                self._reminders.set_status(r["id"], "Sent")
                sent += 1
            else:
                log.warning("Reminder %s not delivered, still Pending", r["id"])
        return sent


class NotificationScheduler:
    """tick() delivers due reminders and pending alerts. The CLI calls it every time a menu is shown;
    a real deployment would call it from a timer every 30 seconds."""

    def __init__(self, reminders: ReminderService, alerts: AlertService,
                 clock: Callable[[], datetime] = datetime.now):
        self._reminders, self._alerts, self._clock = reminders, alerts, clock

    def tick(self, now: datetime = None) -> int:
        now = now or self._clock()
        return self._reminders.deliver_due(now) + self._alerts.deliver_pending()
