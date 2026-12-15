from paa.config import PRIORITIES, TASK_STATUSES
from paa.controllers.crud_menu import CrudMenuController
from paa.models.task import Task


class TaskController(CrudMenuController):
    TITLE = "Tasks"
    ACTIONS = (("List", "_list"), ("Create", "_create"), ("Edit", "_edit"),
               ("Change status", "_status"), ("Delete", "_delete"))

    def __init__(self, service, session, console):
        super().__init__(session, console)
        self._svc = service

    def _list(self, user):
        items = self._svc.list(user.id)
        for t in items:
            self._c.show(f"  {t.summary()}")
        if not items:
            self._c.show("  No tasks yet.")

    def _create(self, user):
        c = self._c
        task = Task(user.id, c.prompt("Title"), c.prompt("Due date (YYYY-MM-DD)"),
                    c.prompt("Priority (Low/Medium/High)").capitalize(),
                    c.prompt("Due time HH:MM (optional)"), c.prompt("Description (optional)"))
        self._save_with_warning(self._svc.create, task)

    def _edit(self, user):
        task = self._c.pick("Edit which task?", self._svc.list(user.id), lambda t: t.summary())
        if task is None:
            return
        c = self._c
        task.title = c.prompt_default("Title", task.title)
        task.due_date = c.prompt_default("Due date", task.due_date)
        task.due_time = c.prompt_default("Due time", task.due_time)
        task.description = c.prompt_default("Description", task.description)
        task.priority = c.prompt_default("Priority", task.priority).capitalize()
        self._save_with_warning(self._svc.update, task)

    def _status(self, user):
        task = self._c.pick("Which task?", self._svc.list(user.id), lambda t: t.summary())
        if task is None:
            return
        idx = self._c.menu("New status", list(TASK_STATUSES))
        if idx != -1:
            self._svc.set_status(user.id, task.id, TASK_STATUSES[idx])
            self._c.show_success(f"Status is now {TASK_STATUSES[idx]}")

    def _delete(self, user):
        task = self._c.pick("Delete which task?", self._svc.list(user.id), lambda t: t.summary())
        if task and self._c.confirm(f"Delete '{task.title}'?"):
            self._svc.delete(user.id, task.id)
            self._c.show_success("Deleted")
