from paa.controllers.crud_menu import CrudMenuController
from paa.models.appointment import Appointment


class AppointmentController(CrudMenuController):
    TITLE = "Appointments"
    ACTIONS = (("List", "_list"), ("Add", "_add"), ("Edit", "_edit"), ("Delete", "_delete"))

    def __init__(self, service, session, console):
        super().__init__(session, console)
        self._svc = service

    def _list(self, user):
        items = self._svc.list(user.id)
        for a in items:
            self._c.show(f"  {a.summary()}" + (f"  @ {a.location}" if a.location else ""))
        if not items:
            self._c.show("  No appointments yet. Choose Add to create the first one.")

    def _add(self, user):
        c = self._c
        appt = Appointment(user.id, c.prompt("Title"), c.prompt("Date (YYYY-MM-DD)"),
                           c.prompt("Start time (HH:MM)"), c.prompt("End time (HH:MM)"),
                           c.prompt("Location (optional)"), c.prompt("Notes (optional)"))
        self._save_with_warning(self._svc.add, appt)

    def _edit(self, user):
        appt = self._c.pick("Edit which appointment?", self._svc.list(user.id), lambda a: a.summary())
        if appt is None:
            return
        c = self._c
        appt.title = c.prompt_default("Title", appt.title)
        appt.date = c.prompt_default("Date", appt.date)
        appt.start_time = c.prompt_default("Start time", appt.start_time)
        appt.end_time = c.prompt_default("End time", appt.end_time)
        appt.location = c.prompt_default("Location", appt.location)
        appt.notes = c.prompt_default("Notes", appt.notes)
        self._save_with_warning(self._svc.update, appt)

    def _delete(self, user):
        appt = self._c.pick("Delete which appointment?", self._svc.list(user.id), lambda a: a.summary())
        if appt and self._c.confirm(f"Delete '{appt.title}'?"):
            self._svc.delete(user.id, appt.id)
            self._c.show_success("Deleted")
