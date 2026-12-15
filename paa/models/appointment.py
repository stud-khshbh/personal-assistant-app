from paa.errors import ValidationError
from paa.models.planner_item import PlannerItem
from paa.services.validators import parse_date, parse_time


class Appointment(PlannerItem):
    def __init__(self, user_id, title, date, start_time, end_time, location="", notes="", item_id=None):
        super().__init__(user_id, title, item_id)
        self.date, self.start_time, self.end_time = date, start_time, end_time
        self.location, self.notes = location or "", notes or ""

    def _validate_fields(self) -> None:
        self.date = parse_date(self.date, "date").isoformat()
        start = parse_time(self.start_time, "start_time")
        end = parse_time(self.end_time, "end_time")
        if end <= start:
            raise ValidationError("end_time", "End time must be after start time")
        self.start_time, self.end_time = start.strftime("%H:%M"), end.strftime("%H:%M")

    def to_row(self) -> dict:
        return {"title": self.title, "date": self.date, "start_time": self.start_time,
                "end_time": self.end_time, "location": self.location, "notes": self.notes}

    def summary(self) -> str:
        return f"{self.date} {self.start_time}-{self.end_time}  {self.title}"
