"""Person 3: AT-18 .. AT-21 (events and reminders) and reminder delivery."""
import unittest
from datetime import datetime

from paa.database.event_repository import EventRepository, ReminderRepository
from paa.errors import AccessDeniedError, ValidationError
from paa.models.event import Event
from paa.services.event_service import EventService
from paa.services.notification_gateway import FakeEmailGateway
from paa.services.notification_scheduler import ReminderService
from tests.helpers import make_db

NOW = datetime(2025, 3, 1, 10, 0)


class EventTests(unittest.TestCase):
    def setUp(self):
        self.db = make_db()
        self.reminders = ReminderRepository(self.db)
        self.svc = EventService(EventRepository(self.db), self.reminders, clock=lambda: NOW)
        self.gateway = FakeEmailGateway()
        self.delivery = ReminderService(self.reminders, self.gateway)

    def birthday(self, **kw):
        args = dict(user_id=1, title="Omar's Birthday", date="2025-03-20", start_time="18:00",
                    end_time="21:00", location="Home", description="Bring cake", event_type="Birthday")
        args.update(kw)
        return Event(**args)

    def add_birthday(self):
        return self.svc.add_event(self.birthday(), [datetime(2025, 3, 19, 9, 0), datetime(2025, 3, 20, 8, 0)])

    def test_at18_case_a_saved_with_reminders_delivered_on_time(self):
        e = self.add_birthday()
        self.assertEqual(len(self.svc.list_reminders(1, e.id)), 2)
        self.assertEqual(self.delivery.deliver_due(datetime(2025, 3, 19, 8, 59)), 0)   # too early
        self.assertEqual(self.delivery.deliver_due(datetime(2025, 3, 19, 9, 0)), 1)
        self.assertEqual(self.delivery.deliver_due(datetime(2025, 3, 19, 9, 0)), 0)    # not twice
        self.assertEqual(self.gateway.sent[0]["to"], "sara@test.com")
        self.assertIn("Omar's Birthday", self.gateway.sent[0]["message"])

    def test_at18_invalid_cases(self):
        for kw, field in [({"date": "2025-02-01", "start_time": "20:00"}, "date"),     # past
                          ({"title": ""}, "title"), ({"title": "x" * 101}, "title"),
                          ({"end_time": "17:00"}, "end_time"), ({"event_type": "Wedding"}, "type")]:
            with self.assertRaises(ValidationError) as cm:
                self.svc.add_event(self.birthday(**kw))
            self.assertEqual(cm.exception.field, field)
        self.assertEqual(self.svc.list_events(1), [])

    def test_reminder_in_the_past_is_rejected_and_nothing_saved(self):
        with self.assertRaises(ValidationError) as cm:
            self.svc.add_event(self.birthday(), [datetime(2025, 2, 28, 9, 0)])
        self.assertEqual(cm.exception.field, "reminder")
        self.assertEqual(self.svc.list_events(1), [])

    def test_at19_order_earliest_first(self):
        for d in ("2025-03-25", "2025-03-10", "2025-03-18"):
            self.svc.add_event(self.birthday(date=d, title=d))
        self.assertEqual([e.title for e in self.svc.list_events(1)], ["2025-03-10", "2025-03-18", "2025-03-25"])

    def test_at20_edit_moves_reminders(self):
        e = self.svc.add_event(self.birthday(), [datetime(2025, 3, 19, 18, 0), datetime(2025, 3, 20, 8, 0)])
        e.location, e.event_type = "Restaurant", "Celebration"                    # case A
        self.svc.update_event(e)
        self.assertEqual([r.remind_at for r in self.svc.list_reminders(1, e.id)],
                         [datetime(2025, 3, 19, 18, 0), datetime(2025, 3, 20, 8, 0)])
        e.start_time, e.end_time = "20:00", "22:00"                               # case B
        self.svc.update_event(e)
        self.assertEqual([r.remind_at for r in self.svc.list_reminders(1, e.id)],
                         [datetime(2025, 3, 19, 20, 0), datetime(2025, 3, 20, 10, 0)])
        e.date = "2025-02-01"                                                     # case C
        with self.assertRaises(ValidationError):
            self.svc.update_event(e)
        self.assertEqual(self.svc.get(1, e.id).date, "2025-03-20")

    def test_at21_delete_cancels_reminders(self):
        e = self.add_birthday()
        self.svc.delete_event(1, e.id)
        self.assertEqual(self.delivery.deliver_due(datetime(2025, 3, 21, 0, 0)), 0)
        self.assertEqual(self.db.query_one("SELECT COUNT(*) c FROM reminders")["c"], 0)

    def test_other_user_cannot_access_event(self):
        e = self.add_birthday()
        for call in (lambda: self.svc.get(2, e.id), lambda: self.svc.delete_event(2, e.id),
                     lambda: self.svc.list_reminders(2, e.id)):
            with self.assertRaises(AccessDeniedError):
                call()

    def test_gateway_down_reminder_stays_pending_and_is_sent_later(self):
        self.add_birthday()
        self.gateway.available = False
        self.assertEqual(self.delivery.deliver_due(datetime(2025, 3, 19, 9, 5)), 0)
        self.gateway.available = True
        self.assertEqual(self.delivery.deliver_due(datetime(2025, 3, 19, 9, 6)), 1)


if __name__ == "__main__":
    unittest.main()
