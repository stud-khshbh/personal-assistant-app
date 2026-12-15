"""Person 3: AT-22 (budgets), AT-23 (expenses), AT-24 (alerts once, 2-decimal totals)."""
import unittest
from datetime import datetime
from decimal import Decimal

from paa.database.alert_repository import AlertRepository
from paa.database.budget_repository import BudgetRepository
from paa.database.expense_repository import ExpenseRepository
from paa.database.user_repository import UserRepository
from paa.errors import AccessDeniedError, ValidationError
from paa.models.budget import Budget
from paa.models.expense import Expense
from paa.services.alert_service import AlertService
from paa.services.budget_calculator import BudgetCalculator
from paa.services.budget_service import BudgetService
from paa.services.expense_service import ExpenseService
from paa.services.notification_gateway import FakeEmailGateway
from paa.services.notification_scheduler import NotificationScheduler, ReminderService
from paa.database.event_repository import ReminderRepository
from tests.helpers import make_db

NOW = datetime(2025, 3, 10, 12, 0)


class BudgetBase(unittest.TestCase):
    def setUp(self):
        self.db = make_db()
        self.gateway = FakeEmailGateway()
        self.budget_repo, self.expense_repo = BudgetRepository(self.db), ExpenseRepository(self.db)
        calc = BudgetCalculator(self.expense_repo)
        self.alert_repo = AlertRepository(self.db)
        self.alerts = AlertService(self.gateway, self.alert_repo, UserRepository(self.db),
                                   self.budget_repo, clock=lambda: NOW)
        self.budgets = BudgetService(self.budget_repo, self.expense_repo, calc)
        self.expenses = ExpenseService(self.expense_repo, self.budget_repo, calc, self.alerts)

    def food_budget(self, **kw):
        args = dict(user_id=1, amount="500", start_date="2025-03-01", end_date="2025-03-31",
                    category="Food", threshold=80)
        args.update(kw)
        return self.budgets.create(Budget(**args))

    def spend(self, amount, date="2025-03-05", category="Food"):
        return self.expenses.record(Expense(1, amount, date, category))


class BudgetTests(BudgetBase):
    def test_at22_validation_cases(self):
        self.food_budget()
        cases = [({"amount": "0"}, "amount"),
                 ({"start_date": "2025-03-31", "end_date": "2025-03-01", "category": "Transport"}, "end_date"),
                 ({"threshold": 150, "category": "Transport"}, "threshold"),
                 ({"amount": "400", "start_date": "2025-03-15", "category": "Food"}, "start_date")]  # overlap
        for kw, field in cases:
            with self.assertRaises(ValidationError) as cm:
                self.food_budget(**kw)
            self.assertEqual(cm.exception.field, field)
        self.assertIn("Food budget", cm.exception.message)           # overlap error names the budget

    def test_at22_default_threshold_and_other_category(self):
        b = self.food_budget(amount="800", start_date="2025-04-01", end_date="2025-04-30",
                             category="Transport", threshold="80")
        self.assertEqual(b.threshold, 80)

    def test_at22_edit_and_delete_keeps_expenses(self):
        b = self.food_budget()
        self.spend("120")
        b.amount = "600"
        self.budgets.update(b)
        status = self.budgets.status(self.budgets.get(1, b.id))
        self.assertEqual((status.total, status.remaining), (Decimal("120.00"), Decimal("480.00")))
        self.budgets.delete(1, b.id)
        self.assertEqual(self.budgets.total_for(1, category="Food"), Decimal("120.00"))   # still there

    def test_users_cannot_touch_each_others_budgets(self):
        b = self.food_budget()
        with self.assertRaises(AccessDeniedError):
            self.budgets.get(2, b.id)
        with self.assertRaises(AccessDeniedError):
            self.budgets.delete(2, b.id)


class ExpenseTests(BudgetBase):
    def test_at23_validation(self):
        bad = [({"amount": "0"}, "amount"), ({"amount": "abc"}, "amount"), ({"date": ""}, "date"),
               ({"category": ""}, "category"), ({"description": "x" * 201}, "description")]
        for kw, field in bad:
            args = dict(user_id=1, amount="45.50", date="2025-03-05", category="Food", description="")
            args.update(kw)
            with self.assertRaises(ValidationError) as cm:
                self.expenses.record(Expense(**args))
            self.assertEqual(cm.exception.field, field)
        self.assertEqual(self.expenses.list(1), [])

    def test_at23_record_edit_delete(self):
        e = self.expenses.record(Expense(1, "45.50", "2025-03-05", "Food", "Groceries")).expense
        e.amount = "55.00"
        self.expenses.update(e)
        self.assertEqual(self.budgets.total_for(1), Decimal("55.00"))
        self.expenses.delete(1, e.id)
        self.assertEqual(self.expenses.list(1), [])
        with self.assertRaises(AccessDeniedError):
            self.expenses.delete(2, 1)


class AlertTests(BudgetBase):
    """AT-24: budget 500, threshold 80% (= 400), expenses already total 350.00."""

    def setUp(self):
        super().setUp()
        self.budget = self.food_budget()
        self.spend("350.00", "2025-03-02")

    def test_at24_full_scenario(self):
        r = self.spend("30.15")                                              # case A
        s = r.statuses[0]
        self.assertEqual((s.total, s.remaining, r.alerts), (Decimal("380.15"), Decimal("119.85"), []))
        r = self.spend("20.00")                                              # case B
        self.assertEqual((r.statuses[0].total, r.statuses[0].remaining),
                         (Decimal("400.15"), Decimal("99.85")))
        self.assertEqual([a["type"] for a in r.alerts], ["THRESHOLD_REACHED"])
        big = self.spend("120.00")                                           # case C
        self.assertEqual((big.statuses[0].total, big.statuses[0].remaining),
                         (Decimal("520.15"), Decimal("-20.15")))
        self.assertEqual([a["type"] for a in big.alerts], ["OVER_BUDGET"])
        r = self.expenses.delete(1, big.expense.id)                          # case D
        self.assertEqual((r.statuses[0].total, r.statuses[0].remaining, r.alerts),
                         (Decimal("400.15"), Decimal("99.85"), []))
        self.assertEqual(self.budgets.total_for(1, "2025-03-01", "2025-03-07", "Food"),   # case E
                         Decimal("400.15") - Decimal("0.00"))
        self.assertEqual(self.spend("10.00").alerts, [])                     # case F: nothing more... 
        self.assertEqual([m["kind"] for m in self.gateway.sent], ["THRESHOLD_REACHED", "OVER_BUDGET"])

    def test_no_repeat_after_going_over_again(self):
        self.spend("200.00")                                                 # 550: over in one jump
        self.assertEqual([m["kind"] for m in self.gateway.sent], ["OVER_BUDGET"])   # one alert, not two
        self.spend("10.00")
        self.assertEqual(len(self.gateway.sent), 1)

    def test_exactly_at_threshold_alerts(self):
        r = self.spend("50.00")                                              # 400.00 = 80% of 500
        self.assertEqual([a["type"] for a in r.alerts], ["THRESHOLD_REACHED"])

    def test_period_total_is_exact_to_2_decimals(self):
        self.spend("0.10", "2025-03-03")
        self.spend("0.20", "2025-03-03")
        self.assertEqual(self.budgets.total_for(1, "2025-03-03", "2025-03-03"), Decimal("0.30"))

    def test_gateway_down_alert_stays_pending_then_is_sent(self):
        self.gateway.available = False
        r = self.spend("60.00")                                              # 410: threshold
        self.assertEqual(len(r.alerts), 1)
        self.assertEqual(self.alert_repo.list_pending()[0]["status"], "Pending")
        self.assertEqual(self.gateway.sent, [])
        self.gateway.available = True
        sched = NotificationScheduler(ReminderService(ReminderRepository(self.db), self.gateway),
                                      self.alerts, clock=lambda: NOW)
        self.assertEqual(sched.tick(), 1)
        self.assertEqual(self.alert_repo.list_pending(), [])
        self.assertEqual(len(self.gateway.sent), 1)
        self.spend("5.00")                                                   # never sent twice
        self.assertEqual(len(self.gateway.sent), 1)

    def test_raising_budget_allows_new_alert(self):
        self.spend("60.00")                                                  # 410 -> threshold alert
        self.budget.amount = "1000"
        self.budgets.update(self.budget)                                     # 410 < 800: flags reset
        self.assertEqual([a["type"] for a in self.spend("400.00").alerts], ["THRESHOLD_REACHED"])


if __name__ == "__main__":
    unittest.main()
