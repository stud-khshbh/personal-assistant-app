from paa.controllers.crud_menu import CrudMenuController
from paa.models.goal import Goal
from paa.services.validators import parse_int


class GoalController(CrudMenuController):
    TITLE = "Goals"
    ACTIONS = (("List", "_list"), ("Create", "_create"), ("Edit / update progress", "_edit"),
               ("Delete", "_delete"))

    def __init__(self, service, session, console):
        super().__init__(session, console)
        self._svc = service

    def _list(self, user):
        items = self._svc.list(user.id)
        for g in items:
            self._c.show(f"  {g.summary()}" + (f"  target {g.target_date}" if g.target_date else ""))
        if not items:
            self._c.show("  No goals yet.")

    def _create(self, user):
        c = self._c
        goal = Goal(user.id, c.prompt("Title"), c.prompt("Description (optional)"),
                    c.prompt("Target date YYYY-MM-DD (optional)"))
        self._svc.create(goal)
        self._c.show_success("Goal created (Active, 0%)")

    def _edit(self, user):
        goal = self._c.pick("Edit which goal?", self._svc.list(user.id), lambda g: g.summary())
        if goal is None:
            return
        c = self._c
        goal.title = c.prompt_default("Title", goal.title)
        goal.description = c.prompt_default("Description", goal.description)
        goal.target_date = c.prompt_default("Target date", goal.target_date)
        goal.progress = parse_int(c.prompt_default("Progress 0-100", str(goal.progress)), "progress")
        self._svc.update(goal)
        self._c.show_success(f"Saved. Status: {goal.status}")

    def _delete(self, user):
        goal = self._c.pick("Delete which goal?", self._svc.list(user.id), lambda g: g.summary())
        if goal and self._c.confirm(f"Delete '{goal.title}'?"):
            self._svc.delete(user.id, goal.id)
            self._c.show_success("Deleted")
