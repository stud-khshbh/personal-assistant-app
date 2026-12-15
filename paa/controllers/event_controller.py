from datetime import datetime, timedelta

from paa.config import EVENT_TYPES
from paa.controllers.crud_menu import CrudMenuController
from paa.errors import ValidationError
from paa.models.event import Event
from paa.models.reminder import REMINDER_OFFSETS


class EventController(CrudMenuController):
    TITLE = "Events"
    ACTIONS = (("List", "_list"), ("Add event (with reminders)", "_add"), ("Edit event", "_edit"),
               ("Add reminder to an event", "_add_reminder"), ("Delete event", "_delete"))

    def __init__(self, service, session, console):
        super().__init__(session, console)
        self._svc = service

    def _list(self, user):
        events = self._svc.list_events(user.id)
        for e in events:
            times = ", ".join(r.formatted() for r in self._svc.list_reminders(user.id, e.id))
            self._c.show(f"  {e.summary()}" + (f"  | reminders: {times}" if times else ""))
        if not events:
            self._c.show("  No events yet.")

    def _add(self, user):
        c = self._c
        event = Event(user.id, c.prompt("Title (max 100)"), c.prompt("Date (YYYY-MM-DD)"),
                      c.prompt("Start time (HH:MM)"), c.prompt("End time (optional)"),
                      c.prompt("Location (optional)"), c.prompt("Description (optional)"),
                      self._ask_type())
        event.validate()
        times = [event.start_datetime() - timedelta(minutes=m) for m in self._ask_offsets()]
        self._svc.add_event(event, times)
        c.show_success(f"Event saved with {len(times)} reminder(s)")

    def _ask_type(self) -> str:
        idx = self._c.menu("Type", list(EVENT_TYPES), back_label="Other (default)")
        return EVENT_TYPES[idx] if idx != -1 else "Other"

    def _ask_offsets(self) -> list:
        self._c.show("Reminders (A6): " + ", ".join(f"{i}={l}" for i, (l, _) in enumerate(REMINDER_OFFSETS, 1)))
        text = self._c.prompt("Choose numbers separated by commas (Enter = none)")
        minutes = []
        for part in filter(None, (p.strip() for p in text.split(","))):
            if not part.isdigit() or not 1 <= int(part) <= len(REMINDER_OFFSETS):
                raise ValidationError("reminder", f"Choose numbers from 1 to {len(REMINDER_OFFSETS)}")
            minutes.append(REMINDER_OFFSETS[int(part) - 1][1])
        return minutes

    def _edit(self, user):
        event = self._c.pick("Edit which event?", self._svc.list_events(user.id), lambda e: e.summary())
        if event is None:
            return
        c = self._c
        event.title = c.prompt_default("Title", event.title)
        event.date = c.prompt_default("Date", event.date)
        event.start_time = c.prompt_default("Start time", event.start_time)
        event.end_time = c.prompt_default("End time", event.end_time)
        event.location = c.prompt_default("Location", event.location)
        event.description = c.prompt_default("Description", event.description)
        event.event_type = c.prompt_default("Type", event.event_type)
        self._svc.update_event(event)
        c.show_success("Event saved (reminders moved if the time changed)")

    def _add_reminder(self, user):
        event = self._c.pick("Which event?", self._svc.list_events(user.id), lambda e: e.summary())
        if event is None:
            return
        for minutes in self._ask_offsets():
            self._svc.add_reminder(user.id, event.id, event.start_datetime() - timedelta(minutes=minutes))
        self._c.show_success("Reminder(s) added")

    def _delete(self, user):
        event = self._c.pick("Delete which event?", self._svc.list_events(user.id), lambda e: e.summary())
        if event and self._c.confirm(f"Delete '{event.title}' and its reminders?"):
            self._svc.delete_event(user.id, event.id)
            self._c.show_success("Deleted, reminders cancelled")
