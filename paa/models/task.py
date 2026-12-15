from paa.config import PRIORITIES, TASK_STATUSES
from paa.errors import ValidationError
from paa.models.planner_item import PlannerItem
from paa.services.validators import parse_date, parse_time


class Task(PlannerItem):
    def __init__(self, user_id, title, due_date, priority="Medium", due_time=None,
                 description="", status="To Do", item_id=None):
        super().__init__(user_id, title, item_id)
        self.due_date, self.priority = due_date, priority
        self.due_time = due_time or None
        self.description, self.status = description or "", status

    def _validate_fields(self) -> None:
        self.due_date = parse_date(self.due_date, "due_date").isoformat()
        if self.due_time:
            self.due_time = parse_time(self.due_time, "due_time").strftime("%H:%M")
        if self.priority not in PRIORITIES:
            raise ValidationError("priority", "Priority must be Low, Medium or High")
        if self.status not in TASK_STATUSES:
            raise ValidationError("status", "Status must be To Do, In Progress or Done")

    def to_row(self) -> dict:
        return {"title": self.title, "due_date": self.due_date, "due_time": self.due_time,
                "description": self.description, "priority": self.priority, "status": self.status}

    def summary(self) -> str:
        return f"[{self.status}] {self.title}  due {self.due_date} {self.due_time or ''} ({self.priority})"
