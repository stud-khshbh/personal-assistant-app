"""Person 2: AT-05 (overlap warning) and the rest of appointments, tasks and goals."""
import unittest

from paa.database.appointment_repository import AppointmentRepository
from paa.database.goal_repository import GoalRepository
from paa.database.task_repository import TaskRepository
from paa.errors import AccessDeniedError, ConflictWarning, ValidationError
from paa.models.appointment import Appointment
from paa.models.goal import Goal
from paa.models.task import Task
from paa.services.appointment_service import AppointmentService
from paa.services.conflict_checker import ConflictChecker
from paa.services.goal_service import GoalService
from paa.services.task_service import TaskService
from tests.helpers import make_db


class AppointmentTests(unittest.TestCase):
    def setUp(self):
        db = make_db()
        self.repo = AppointmentRepository(db)
        self.svc = AppointmentService(self.repo, ConflictChecker())
        self.svc.add(Appointment(1, "Team Sync", "2025-03-12", "09:00", "10:00"))

    def test_at05_case_a_valid_saved(self):
        self.svc.add(Appointment(1, "Dentist", "2025-03-12", "14:00", "15:00", "Clinic", "Bring card"))
        self.assertEqual(len(self.svc.list(1)), 2)

    def test_at05_case_b_end_before_start(self):
        with self.assertRaises(ValidationError) as cm:
            self.svc.add(Appointment(1, "Call", "2025-03-12", "15:00", "14:00"))
        self.assertEqual(cm.exception.field, "end_time")
        self.assertEqual(len(self.svc.list(1)), 1)

    def test_at05_case_c_overlap_warning_names_existing(self):
        review = Appointment(1, "Review", "2025-03-12", "09:30", "10:30")
        with self.assertRaises(ConflictWarning) as cm:
            self.svc.add(review)
        self.assertIn("Team Sync", str(cm.exception))
        self.assertEqual(len(self.svc.list(1)), 1)                  # Cancel: nothing saved
        self.svc.add(review, force=True)                            # Save anyway
        self.assertEqual(len(self.svc.list(1)), 2)

    def test_back_to_back_is_not_overlap(self):
        self.svc.add(Appointment(1, "Next", "2025-03-12", "10:00", "11:00"))

    def test_other_users_appointments_do_not_conflict(self):
        self.svc.add(Appointment(2, "Omar", "2025-03-12", "09:00", "10:00"))

    def test_at06_ordering(self):
        for t, d, s in [("B", "2025-03-15", "11:00"), ("A", "2025-03-12", "16:00"),
                        ("C", "2025-03-12", "08:00"), ("D", "2025-03-20", "08:00")]:
            self.svc.add(Appointment(1, t, d, s, f"{int(s[:2]) + 1:02d}:00"))
        order = [a.title for a in self.svc.list(1)]
        self.assertEqual(order, ["C", "Team Sync", "A", "B", "D"])

    def test_at07_edit_with_overlap_and_ownership(self):
        lunch = self.svc.add(Appointment(1, "Lunch", "2025-03-12", "13:00", "14:00"))
        lunch.title = "Lunch with Omar"
        self.svc.update(lunch)                                      # case A
        lunch.start_time, lunch.end_time = "09:30", "10:30"
        with self.assertRaises(ConflictWarning):                    # case C
            self.svc.update(lunch)
        self.assertEqual(self.svc.get(1, lunch.id).start_time, "13:00")   # original kept
        with self.assertRaises(AccessDeniedError):                  # NFR1
            self.svc.get(2, lunch.id)

    def test_at08_delete(self):
        a = self.svc.list(1)[0]
        self.svc.delete(1, a.id)
        self.assertEqual(self.svc.list(1), [])
        with self.assertRaises(AccessDeniedError):
            self.svc.delete(2, 999)


class TaskTests(unittest.TestCase):
    def setUp(self):
        db = make_db()
        self.appts = AppointmentRepository(db)
        self.appts.add(Appointment(1, "Team Sync", "2025-03-12", "09:00", "10:00"))
        self.svc = TaskService(TaskRepository(db), self.appts, ConflictChecker())

    def test_at09_create_and_conflict(self):
        t = self.svc.create(Task(1, "Write report", "2025-03-14", "High", "10:00", "Q1 summary"))
        self.assertEqual((t.status, t.priority), ("To Do", "High"))
        inv = Task(1, "Send invoice", "2025-03-12", "Medium", "09:15")
        with self.assertRaises(ConflictWarning) as cm:
            self.svc.create(inv)
        self.assertIn("Team Sync", str(cm.exception))
        self.assertEqual(self.svc.create(inv, force=True).status, "To Do")

    def test_new_task_is_always_todo(self):
        self.assertEqual(self.svc.create(Task(1, "X", "2025-03-14", "Low", status="Done")).status, "To Do")

    def test_invalid_priority_and_missing_fields(self):
        with self.assertRaises(ValidationError) as cm:
            self.svc.create(Task(1, "X", "2025-03-14", "Urgent"))
        self.assertEqual(cm.exception.field, "priority")
        with self.assertRaises(ValidationError):
            self.svc.create(Task(1, "", "2025-03-14", "Low"))
        with self.assertRaises(ValidationError):
            self.svc.create(Task(1, "X", "", "Low"))

    def test_at11_edit_with_conflict(self):
        t = self.svc.create(Task(1, "Write report", "2025-03-14", "Medium", "10:00"))
        t.title, t.due_date, t.priority = "Write Q1 report", "2025-03-16", "High"
        self.svc.update(t)
        t.due_date, t.due_time = "2025-03-12", "09:30"
        with self.assertRaises(ConflictWarning):
            self.svc.update(t)
        self.svc.update(t, force=True)
        self.assertEqual(self.svc.get(1, t.id).due_time, "09:30")

    def test_at13_status_changes_touch_only_status(self):
        t = self.svc.create(Task(1, "Write report", "2025-03-14", "High", "10:00"))
        for status in ("In Progress", "Done", "To Do"):
            self.svc.set_status(1, t.id, status)
            saved = self.svc.get(1, t.id)
            self.assertEqual((saved.status, saved.title, saved.priority), (status, "Write report", "High"))
        with self.assertRaises(ValidationError):
            self.svc.set_status(1, t.id, "Finished")

    def test_at12_delete_and_ownership(self):
        t = self.svc.create(Task(1, "Send invoice", "2025-03-14", "Low"))
        with self.assertRaises(AccessDeniedError):
            self.svc.delete(2, t.id)
        self.svc.delete(1, t.id)
        self.assertEqual(self.svc.list(1), [])


class GoalTests(unittest.TestCase):
    def setUp(self):
        self.svc = GoalService(GoalRepository(make_db()))

    def test_at14_create_active_zero(self):
        a = self.svc.create(Goal(1, "Learn Spanish", "B1 level", "2025-12-31"))
        b = self.svc.create(Goal(1, "Run 10 km"))
        for g in (a, b):
            self.assertEqual((g.status, g.progress), ("Active", 0))

    def test_at16_progress_rules(self):
        g = self.svc.create(Goal(1, "Learn Spanish", "", "2025-12-31"))
        g.title, g.target_date, g.progress = "Learn Spanish fluently", "2026-06-30", 65
        self.svc.update(g)
        self.assertEqual((self.svc.get(1, g.id).progress, self.svc.get(1, g.id).status), (65, "Active"))
        g.progress = 100
        self.svc.update(g)
        self.assertEqual(self.svc.get(1, g.id).status, "Completed")
        g.progress = 90                                             # UC-04 A4: back to Active
        self.svc.update(g)
        self.assertEqual(self.svc.get(1, g.id).status, "Active")
        for bad in (120, -5):
            g.progress = bad
            with self.assertRaises(ValidationError) as cm:
                self.svc.update(g)
            self.assertEqual(cm.exception.field, "progress")
        self.assertEqual(self.svc.get(1, g.id).progress, 90)        # previous value retained

    def test_goal_requires_title_and_valid_date(self):
        with self.assertRaises(ValidationError):
            self.svc.create(Goal(1, ""))
        with self.assertRaises(ValidationError) as cm:
            self.svc.create(Goal(1, "X", target_date="31/12/2025"))
        self.assertEqual(cm.exception.field, "target_date")

    def test_at17_delete(self):
        g = self.svc.create(Goal(1, "Run 10 km"))
        self.svc.delete(1, g.id)
        self.assertEqual(self.svc.list(1), [])


if __name__ == "__main__":
    unittest.main()
