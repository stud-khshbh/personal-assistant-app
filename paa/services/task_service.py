from paa.config import TASK_STATUSES
from paa.database.appointment_repository import AppointmentRepository
from paa.database.task_repository import TaskRepository
from paa.errors import ConflictWarning, ValidationError
from paa.models.task import Task
from paa.services.conflict_checker import ConflictChecker


class TaskService:
    """UC-03: FR8 create, FR9 view, FR10 edit, FR11 delete, FR12 status."""

    def __init__(self, repo: TaskRepository, appointments: AppointmentRepository,
                 checker: ConflictChecker):
        self._repo, self._appointments, self._checker = repo, appointments, checker

    def list(self, user_id: int) -> list:
        return self._repo.list_for_user(user_id, order_by="due_date, due_time")

    def get(self, user_id: int, item_id: int) -> Task:
        return self._repo.get(user_id, item_id)

    def create(self, task: Task, force: bool = False) -> Task:
        task.status = "To Do"                                   # FR8: a new task starts as To Do
        self._prepare(task, force)
        return self._repo.add(task)

    def update(self, task: Task, force: bool = False) -> Task:
        self._repo.get(task.user_id, task.id)
        self._prepare(task, force)
        return self._repo.update(task)

    def set_status(self, user_id: int, item_id: int, status: str) -> Task:
        if status not in TASK_STATUSES:
            raise ValidationError("status", "Status must be To Do, In Progress or Done")
        task = self._repo.get(user_id, item_id)
        task.status = status                                    # no other field is touched
        return self._repo.update(task)

    def delete(self, user_id: int, item_id: int) -> None:
        self._repo.delete(user_id, item_id)

    def _prepare(self, task: Task, force: bool) -> None:
        task.validate()
        appointments = self._appointments.find_by_date(task.user_id, task.due_date)
        conflicts = self._checker.task_conflicts(task, appointments)
        if conflicts and not force:
            names = ", ".join(f"'{c.title}' ({c.start_time}-{c.end_time})" for c in conflicts)
            raise ConflictWarning(f"Due time falls inside {names}", conflicts)
