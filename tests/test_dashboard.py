import unittest
from datetime import date
from decimal import Decimal

from paa.database.db import Database
from paa.errors import ValidationError
from paa.models.planner_item import PlannerItem
from paa.services.dashboard_service import (DashboardFilters, DashboardService, resolve_period)


class DashboardTests(unittest.TestCase):
    """AT-25 scenario: user logs in on 10 Mar 2025."""

    def setUp(self):
        self.db = Database(":memory:")
        db = self.db
        db.execute("INSERT INTO users (id,name,email,password_hash) VALUES (1,'S','s@t.com','x')")
        db.execute("INSERT INTO users (id,name,email,password_hash) VALUES (2,'O','o@t.com','x')")
        db.execute("INSERT INTO appointments (user_id,title,date,start_time,end_time) "
                   "VALUES (1,'Dentist','2025-03-14','10:00','11:00')")
        db.execute("INSERT INTO events (user_id,title,date,start_time) VALUES (1,'Party','2025-03-12','18:00')")
        db.execute("INSERT INTO events (user_id,title,date,start_time) VALUES (1,'Far','2025-03-25','18:00')")
        db.execute("INSERT INTO tasks (user_id,title,due_date,priority,status) VALUES (1,'T1','2025-03-14','High','To Do')")
        db.execute("INSERT INTO tasks (user_id,title,due_date,priority,status) VALUES (1,'T2','2025-03-10','Low','Done')")
        db.execute("INSERT INTO goals (user_id,title,progress,status,target_date) VALUES (1,'G1',40,'Active','2025-03-20')")
        db.execute("INSERT INTO goals (user_id,title,progress,status,target_date) VALUES (1,'G2',100,'Completed','2025-03-05')")
        db.execute("INSERT INTO budgets (user_id,amount,start_date,end_date,category) "
                   "VALUES (1,500,'2025-03-01','2025-03-31','Food')")
        db.execute("INSERT INTO expenses (user_id,amount,date,category) VALUES (1,200.50,'2025-03-05','Food')")
        db.execute("INSERT INTO expenses (user_id,amount,date,category) VALUES (1,99.50,'2025-03-08','Food')")
        db.execute("INSERT INTO expenses (user_id,amount,date,category) VALUES (1,40,'2025-03-09','Transport')")
        db.execute("INSERT INTO tasks (user_id,title,due_date,priority) VALUES (2,'Other user','2025-03-11','Low')")
        self.svc = DashboardService.with_default_sections(db, clock=lambda: date(2025, 3, 10))

    def test_case_a_content(self):
        s = self.svc.build(1).sections
        self.assertEqual([r["title"] for r in s["upcoming"]], ["Party", "Dentist"])   # not 'Far'
        self.assertEqual([r["title"] for r in s["tasks"]], ["T1"])                    # not Done, own only
        self.assertEqual([r["title"] for r in s["goals"]["active"]], ["G1"])
        self.assertEqual(s["budget"]["total_spent"], Decimal("300.00"))
        self.assertEqual(s["budget"]["total_remaining"], Decimal("200.00"))

    def test_load_time_under_2_seconds(self):
        self.assertLess(self.svc.build(1).elapsed, 2.0)

    def test_case_b_expense_filter(self):
        today = date(2025, 3, 10)
        f = DashboardFilters(expense_period=resolve_period("month", today), category="Food")
        self.assertEqual(self.svc.build(1, f).sections["expenses"]["total"], Decimal("300.00"))
        f = DashboardFilters(expense_period=resolve_period("custom", today, "2025-03-01", "2025-03-06"),
                             category="Food")
        self.assertEqual(self.svc.build(1, f).sections["expenses"]["total"], Decimal("200.50"))

    def test_case_c_invalid_range(self):
        with self.assertRaises(ValidationError) as cm:
            resolve_period("custom", date(2025, 3, 10), "2025-03-20", "2025-03-01")
        self.assertEqual(cm.exception.field, "date_range")

    def test_case_d_goal_filter_week(self):
        f = DashboardFilters(goal_period=resolve_period("week", date(2025, 3, 10)))  # 10-16 Mar
        goals = self.svc.build(1, f).sections["goals"]
        self.assertEqual(goals["active_count"], 0)       # G1 target is 20 Mar

    def test_empty_sections_for_new_user(self):
        self.db.execute("INSERT INTO users (id,name,email,password_hash) VALUES (3,'N','n@t.com','x')")
        s = self.svc.build(3).sections
        self.assertEqual(s["upcoming"], [])
        self.assertEqual(s["expenses"]["total"], Decimal("0.00"))


class PlannerItemTests(unittest.TestCase):
    def test_abstract_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            PlannerItem(1, "x")

    def test_template_validate(self):
        class Dummy(PlannerItem):
            def _validate_fields(self): pass
            def to_row(self): return {"title": self.title}
            def summary(self): return self.title
        with self.assertRaises(ValidationError):
            Dummy(1, "  ").validate()
        with self.assertRaises(ValidationError):
            Dummy(1, "x" * 101).validate()
        Dummy(1, "ok").validate()


if __name__ == "__main__":
    unittest.main()
