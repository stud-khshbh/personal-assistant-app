import logging
from abc import ABC, abstractmethod
from typing import Callable, Optional

log = logging.getLogger("paa.notifications")


class NotificationGateway(ABC):
    """External email service (C4). Methods return True when the message was delivered."""

    @abstractmethod
    def send_reminder(self, reminder_id: int, message: str, to_email: str = "") -> bool: ...

    @abstractmethod
    def send_alert(self, alert_type: str, message: str, to_email: str = "") -> bool: ...


class FakeEmailGateway(NotificationGateway):
    """Trial implementation: no real email, it records messages (and optionally prints them).
    Set `available = False` to simulate the gateway being down."""

    def __init__(self, output_fn: Optional[Callable[[str], None]] = None):
        self.available = True
        self.sent: list = []
        self._out = output_fn

    def _deliver(self, kind: str, message: str, to_email: str) -> bool:
        if not self.available:
            return False
        self.sent.append({"kind": kind, "to": to_email, "message": message})
        if self._out:
            self._out(f"  [EMAIL to {to_email or '?'}] {message}")
        return True

    def send_reminder(self, reminder_id, message, to_email=""):
        return self._deliver("REMINDER", message, to_email)

    def send_alert(self, alert_type, message, to_email=""):
        return self._deliver(alert_type, message, to_email)


def send_with_retry(send: Callable[[], bool], attempts: int = 2) -> bool:
    """UC-05 A6 / UC-06 A7: retry, and log the failure if it still does not work."""
    for _ in range(attempts):
        try:
            if send():
                return True
        except Exception:                          # a broken gateway must never crash the app
            log.exception("Notification gateway raised an error")
    log.warning("Notification could not be delivered; it stays Pending")
    return False
