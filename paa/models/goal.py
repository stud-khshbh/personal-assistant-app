from paa.errors import ValidationError
from paa.models.planner_item import PlannerItem
from paa.services.validators import parse_date


class Goal(PlannerItem):
    def __init__(self, user_id, title, description="", target_date=None, progress=0, item_id=None):
        super().__init__(user_id, title, item_id)
        self.description, self.target_date = description or "", target_date or None
        self.progress = progress

    @property
    def status(self) -> str:
        """A5: a goal is Completed at 100, otherwise Active (also when progress is lowered)."""
        return "Completed" if self.progress == 100 else "Active"

    def _validate_fields(self) -> None:
        if not isinstance(self.progress, int) or isinstance(self.progress, bool) \
                or not 0 <= self.progress <= 100:
            raise ValidationError("progress", "Progress must be between 0 and 100")
        if self.target_date:
            self.target_date = parse_date(self.target_date, "target_date").isoformat()

    def to_row(self) -> dict:
        return {"title": self.title, "description": self.description,
                "target_date": self.target_date, "progress": self.progress, "status": self.status}

    def summary(self) -> str:
        return f"{self.title}: {self.progress}% ({self.status})"
