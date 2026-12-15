from dataclasses import dataclass
from datetime import datetime
from typing import Optional

REMINDER_FORMAT = "%Y-%m-%d %H:%M"

# A6: the offsets offered in the menu (label -> minutes before the event)
REMINDER_OFFSETS = (("10 minutes before", 10), ("1 hour before", 60),
                    ("1 day before", 24 * 60), ("1 week before", 7 * 24 * 60))


@dataclass
class Reminder:
    event_id: int
    remind_at: datetime
    status: str = "Pending"        # Pending | Sent | Cancelled
    id: Optional[int] = None

    def formatted(self) -> str:
        return self.remind_at.strftime(REMINDER_FORMAT)
