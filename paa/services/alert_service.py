from datetime import datetime
from typing import Callable

from paa.database.alert_repository import AlertRepository
from paa.database.user_repository import UserRepository
from paa.models.budget import Budget
from paa.services.money import money
from paa.services.notification_gateway import NotificationGateway, send_with_retry

THRESHOLD_REACHED = "THRESHOLD_REACHED"
OVER_BUDGET = "OVER_BUDGET"


class AlertService:
    """FR23 alerts. Each alert is sent ONCE per budget (A8): the budget keeps two flags.
    Alerts are stored first (Pending) and delivered through the gateway; if the gateway is down
    they stay Pending and are retried by deliver_pending()."""

    def __init__(self, gateway: NotificationGateway, alerts: AlertRepository, users: UserRepository,
                 budgets, clock: Callable[[], datetime] = datetime.now):
        self._gateway, self._alerts, self._users = gateway, alerts, users
        self._budgets, self._clock = budgets, clock

    def evaluate(self, budget: Budget, total) -> list:
        """Raise the alerts that are due for this total. Returns [{'type', 'message'}]."""
        total, amount = money(total), money(budget.amount)
        raised = []
        if total > amount:
            if not budget.over_alert_sent:
                raised.append(self._raise(budget, OVER_BUDGET,
                              f"Budget '{budget.title}' exceeded: spent {total:.2f} of {amount:.2f}"))
                self._set_flags(budget, True, True)      # threshold level is also passed: no 2nd alert
        elif total >= budget.threshold_amount and not budget.threshold_alert_sent:
            raised.append(self._raise(budget, THRESHOLD_REACHED,
                          f"Budget '{budget.title}' reached {budget.threshold}%: "
                          f"spent {total:.2f} of {amount:.2f}"))
            self._set_flags(budget, True, budget.over_alert_sent)
        return raised

    def deliver_pending(self) -> int:
        return sum(1 for row in self._alerts.list_pending() if self._deliver(row))

    def _raise(self, budget: Budget, alert_type: str, message: str) -> dict:
        row = self._alerts.add(budget.user_id, budget.id, alert_type, message, self._clock())
        self._deliver(row)
        return {"type": alert_type, "message": message}

    def _deliver(self, row: dict) -> bool:
        user = self._users.get(row["user_id"])
        email = user.email if user else ""
        if send_with_retry(lambda: self._gateway.send_alert(row["alert_type"], row["message"], email)):
            self._alerts.mark_sent(row["id"])
            return True
        return False

    def _set_flags(self, budget: Budget, threshold: bool, over: bool) -> None:
        budget.threshold_alert_sent, budget.over_alert_sent = threshold, over
        self._budgets.set_alert_flags(budget.id, threshold, over)
