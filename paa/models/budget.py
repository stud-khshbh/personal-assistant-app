from decimal import Decimal

from paa.config import ALL_CATEGORIES, DEFAULT_THRESHOLD
from paa.errors import ValidationError
from paa.models.planner_item import PlannerItem
from paa.services.money import money, parse_amount
from paa.services.validators import parse_date, parse_int


class Budget(PlannerItem):
    """A budget has no title of its own: the title is generated from the category ("Food budget")
    so it can reuse PlannerItem (validation template, repository CRUD)."""

    def __init__(self, user_id, amount, start_date, end_date, category=ALL_CATEGORIES,
                 threshold=DEFAULT_THRESHOLD, threshold_alert_sent=False, over_alert_sent=False,
                 item_id=None):
        super().__init__(user_id, f"{(category or '').strip() or 'Unnamed'} budget", item_id)
        self.amount, self.start_date, self.end_date = amount, start_date, end_date
        self.category, self.threshold = category, threshold
        self.threshold_alert_sent, self.over_alert_sent = bool(threshold_alert_sent), bool(over_alert_sent)

    def _validate_fields(self) -> None:
        self.amount = parse_amount(self.amount)
        if self.amount <= 0:
            raise ValidationError("amount", "Amount must be greater than 0")
        start = parse_date(self.start_date, "start_date")
        end = parse_date(self.end_date, "end_date")
        if end <= start:
            raise ValidationError("end_date", "End date must be after the start date")
        self.start_date, self.end_date = start.isoformat(), end.isoformat()
        self.category = (self.category or "").strip()
        if not self.category:
            raise ValidationError("category", "Category is required (or use All)")
        self.title = f"{self.category} budget"
        if not isinstance(self.threshold, int):
            self.threshold = parse_int(self.threshold, "threshold")
        if not 1 <= self.threshold <= 100:
            raise ValidationError("threshold", "Threshold must be from 1 to 100")

    @property
    def threshold_amount(self) -> Decimal:
        return money(Decimal(str(self.amount)) * self.threshold / 100)

    def to_row(self) -> dict:
        return {"amount": float(money(self.amount)), "start_date": self.start_date,
                "end_date": self.end_date, "category": self.category, "threshold": self.threshold,
                "threshold_alert_sent": int(self.threshold_alert_sent),
                "over_alert_sent": int(self.over_alert_sent)}

    def summary(self) -> str:
        return (f"{self.category}: {money(self.amount):.2f} "
                f"({self.start_date} to {self.end_date}, alert at {self.threshold}%)")
