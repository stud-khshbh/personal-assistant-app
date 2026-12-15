from datetime import date, datetime

from paa.config import EVENT_TYPES
from paa.errors import ValidationError
from paa.models.planner_item import PlannerItem
from paa.services.validators import parse_date, parse_time


class Event(PlannerItem):
    """Title max 100 characters comes from PlannerItem (FR17)."""

    def __init__(self, user_id, title, date, start_time, end_time=None, location="",
                 description="", event_type="Other", item_id=None):
        super().__init__(user_id, title, item_id)
        self.date, self.start_time, self.end_time = date, start_time, end_time or None
        self.location, self.description = location or "", description or ""
        self.event_type = event_type or "Other"

    def _validate_fields(self) -> None:
        self.date = parse_date(self.date, "date").isoformat()
        start = parse_time(self.start_time, "start_time")
        self.start_time = start.strftime("%H:%M")
        if self.end_time:
            end = parse_time(self.end_time, "end_time")
            if end <= start:
                raise ValidationError("end_time", "End time must be after start time")
            self.end_time = end.strftime("%H:%M")
        if self.event_type not in EVENT_TYPES:
            raise ValidationError("type", "Type must be Birthday, Meeting, Celebration or Other")

    def start_datetime(self) -> datetime:
        return datetime.strptime(f"{self.date} {self.start_time}", "%Y-%m-%d %H:%M")

    def to_row(self) -> dict:
        return {"title": self.title, "date": self.date, "start_time": self.start_time,
                "end_time": self.end_time, "location": self.location,
                "description": self.description, "type": self.event_type}

    def summary(self) -> str:
        return f"{self.date} {self.start_time}  {self.title} [{self.event_type}]"
