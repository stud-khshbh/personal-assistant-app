from paa.errors import ValidationError
from paa.models.planner_item import PlannerItem
from paa.services.money import money, parse_amount
from paa.services.validators import parse_date

MAX_DESCRIPTION = 200


class Expense(PlannerItem):
    """Title is generated from the category, same idea as Budget."""

    def __init__(self, user_id, amount, date, category, description="", item_id=None):
        super().__init__(user_id, f"{(category or '').strip() or 'Unnamed'} expense", item_id)
        self.amount, self.date, self.category = amount, date, category
        self.description = description or ""

    def _validate_fields(self) -> None:
        self.amount = parse_amount(self.amount)
        if self.amount <= 0:
            raise ValidationError("amount", "Amount must be greater than 0")
        self.date = parse_date(self.date, "date").isoformat()
        self.category = (self.category or "").strip()
        if not self.category:
            raise ValidationError("category", "Category is required")
        if len(self.description) > MAX_DESCRIPTION:
            raise ValidationError("description",
                                  f"Description must not exceed {MAX_DESCRIPTION} characters")
        self.title = f"{self.category} expense"

    def to_row(self) -> dict:
        return {"amount": float(money(self.amount)), "date": self.date,
                "category": self.category, "description": self.description}

    def summary(self) -> str:
        return f"{self.date}  {money(self.amount):.2f}  {self.category}  {self.description}".rstrip()
