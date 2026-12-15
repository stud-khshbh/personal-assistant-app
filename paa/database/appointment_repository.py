from paa.database.base_repository import BaseRepository
from paa.models.appointment import Appointment


class AppointmentRepository(BaseRepository[Appointment]):
    TABLE = "appointments"
    COLUMNS = ("title", "date", "start_time", "end_time", "location", "notes")

    def _from_row(self, r) -> Appointment:
        return Appointment(r["user_id"], r["title"], r["date"], r["start_time"], r["end_time"],
                           r["location"], r["notes"], r["id"])

    def find_by_date(self, user_id: int, date: str) -> list:
        rows = self._db.query_all(
            "SELECT * FROM appointments WHERE user_id = ? AND date = ?", (user_id, date))
        return [self._from_row(r) for r in rows]
