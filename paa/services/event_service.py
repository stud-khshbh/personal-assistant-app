from datetime import datetime
from typing import Callable, Iterable

from paa.database.event_repository import EventRepository, ReminderRepository
from paa.errors import ValidationError
from paa.models.event import Event
from paa.models.reminder import Reminder


class EventService:
    """UC-05: FR17 add (+ reminders), FR18 view, FR19 edit (reminders move), FR20 delete."""

    def __init__(self, events: EventRepository, reminders: ReminderRepository,
                 clock: Callable[[], datetime] = datetime.now):
        self._events, self._reminders, self._clock = events, reminders, clock

    def list_events(self, user_id: int) -> list:
        return self._events.list_for_user(user_id, order_by="date, start_time")

    def get(self, user_id: int, event_id: int) -> Event:
        return self._events.get(user_id, event_id)

    def list_reminders(self, user_id: int, event_id: int) -> list:
        self._events.get(user_id, event_id)                      # ownership check (NFR1)
        return self._reminders.list_for_event(event_id)

    def add_event(self, event: Event, reminder_times: Iterable[datetime] = ()) -> Event:
        self._check(event)
        times = [self._future(t) for t in reminder_times]        # validate all before saving anything
        self._events.add(event)
        for t in times:
            self._reminders.add(Reminder(event.id, t))
        return event

    def add_reminder(self, user_id: int, event_id: int, remind_at: datetime) -> Reminder:
        self._events.get(user_id, event_id)
        return self._reminders.add(Reminder(event_id, self._future(remind_at)))

    def update_event(self, event: Event) -> Event:
        old = self._events.get(event.user_id, event.id)
        self._check(event)
        old_start, new_start = old.start_datetime(), event.start_datetime()
        self._events.update(event)
        if new_start != old_start:                               # FR19: reminders keep their offset
            for r in self._reminders.list_for_event(event.id):
                if r.status != "Pending":
                    continue
                moved = new_start - (old_start - r.remind_at)
                if moved <= self._clock():
                    self._reminders.set_status(r.id, "Cancelled")
                else:
                    self._reminders.update_time(r.id, moved)
        return event

    def delete_event(self, user_id: int, event_id: int) -> None:
        self._events.delete(user_id, event_id)                   # reminders go with it (ON DELETE CASCADE)

    def _check(self, event: Event) -> None:
        event.validate()
        if datetime.strptime(event.date, "%Y-%m-%d").date() < self._clock().date():
            raise ValidationError("date", "Date cannot be in the past")

    def _future(self, when: datetime) -> datetime:
        if when <= self._clock():
            raise ValidationError("reminder", "Reminder time already passed, choose a future time")
        return when
