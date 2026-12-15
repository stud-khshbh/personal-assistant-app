from paa.database.appointment_repository import AppointmentRepository
from paa.errors import ConflictWarning
from paa.models.appointment import Appointment
from paa.services.conflict_checker import ConflictChecker


class AppointmentService:
    """UC-02: FR4 add, FR5 view, FR6 edit, FR7 delete."""

    def __init__(self, repo: AppointmentRepository, checker: ConflictChecker):
        self._repo, self._checker = repo, checker

    def list(self, user_id: int) -> list:
        return self._repo.list_for_user(user_id, order_by="date, start_time")

    def get(self, user_id: int, item_id: int) -> Appointment:
        return self._repo.get(user_id, item_id)

    def add(self, appointment: Appointment, force: bool = False) -> Appointment:
        self._prepare(appointment, force)
        return self._repo.add(appointment)

    def update(self, appointment: Appointment, force: bool = False) -> Appointment:
        self._repo.get(appointment.user_id, appointment.id)       # ownership check (NFR1)
        self._prepare(appointment, force)
        return self._repo.update(appointment)

    def delete(self, user_id: int, item_id: int) -> None:
        self._repo.delete(user_id, item_id)

    def _prepare(self, appointment: Appointment, force: bool) -> None:
        appointment.validate()
        conflicts = self._checker.appointment_conflicts(
            appointment, self._repo.find_by_date(appointment.user_id, appointment.date))
        if conflicts and not force:
            names = ", ".join(f"'{c.title}' ({c.start_time}-{c.end_time})" for c in conflicts)
            raise ConflictWarning(f"Overlaps with {names}", conflicts)
