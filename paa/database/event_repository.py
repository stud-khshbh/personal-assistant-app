from datetime import datetime
from typing import Optional

from paa.database.base_repository import BaseRepository
from paa.database.db import Database
from paa.models.event import Event
from paa.models.reminder import REMINDER_FORMAT, Reminder


class EventRepository(BaseRepository[Event]):
    TABLE = "events"
    COLUMNS = ("title", "date", "start_time", "end_time", "location", "description", "type")

    def _from_row(self, r) -> Event:
        return Event(r["user_id"], r["title"], r["date"], r["start_time"], r["end_time"],
                     r["location"], r["description"], r["type"], r["id"])


class ReminderRepository:
    """Reminders have no user_id: ownership is checked through their event (EventService)."""

    def __init__(self, db: Database):
        self._db = db

    @staticmethod
    def _from_row(r) -> Reminder:
        return Reminder(r["event_id"], datetime.strptime(r["remind_at"], REMINDER_FORMAT),
                        r["status"], r["id"])

    def add(self, reminder: Reminder) -> Reminder:
        reminder.id = self._db.execute(
            "INSERT INTO reminders (event_id, remind_at, status) VALUES (?, ?, ?)",
            (reminder.event_id, reminder.formatted(), reminder.status)).lastrowid
        return reminder

    def list_for_event(self, event_id: int) -> list:
        rows = self._db.query_all(
            "SELECT * FROM reminders WHERE event_id = ? AND status != 'Cancelled' ORDER BY remind_at",
            (event_id,))
        return [self._from_row(r) for r in rows]

    def update_time(self, reminder_id: int, remind_at: datetime) -> None:
        self._db.execute("UPDATE reminders SET remind_at = ? WHERE id = ?",
                         (remind_at.strftime(REMINDER_FORMAT), reminder_id))

    def set_status(self, reminder_id: int, status: str) -> None:
        self._db.execute("UPDATE reminders SET status = ? WHERE id = ?", (status, reminder_id))

    def list_due(self, now: datetime) -> list:
        rows = self._db.query_all(
            """SELECT r.id, r.remind_at, e.title, e.date, e.start_time, u.email
               FROM reminders r JOIN events e ON e.id = r.event_id JOIN users u ON u.id = e.user_id
               WHERE r.status = 'Pending' AND r.remind_at <= ? ORDER BY r.remind_at""",
            (now.strftime(REMINDER_FORMAT),))
        return [dict(r) for r in rows]
