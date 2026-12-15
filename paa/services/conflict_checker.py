from paa.services.validators import parse_time


class ConflictChecker:
    """Finds scheduling conflicts (A4: conflicts only warn).
    - two appointments overlap if they are on the same day and start < other end and other start < end
      (back-to-back, e.g. 09-10 and 10-11, is NOT an overlap)
    - a task conflicts if its due time is inside an appointment: start <= due time < end
    """

    @staticmethod
    def _t(text: str):
        return parse_time(text)

    def appointment_conflicts(self, appointment, existing: list) -> list:
        start, end = self._t(appointment.start_time), self._t(appointment.end_time)
        return [a for a in existing
                if a.id != appointment.id and a.date == appointment.date
                and start < self._t(a.end_time) and self._t(a.start_time) < end]

    def task_conflicts(self, task, appointments: list) -> list:
        if not task.due_time:
            return []
        due = self._t(task.due_time)
        return [a for a in appointments
                if a.date == task.due_date and self._t(a.start_time) <= due < self._t(a.end_time)]
