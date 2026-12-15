from dataclasses import dataclass, field

from paa.database.budget_repository import BudgetRepository
from paa.database.expense_repository import ExpenseRepository
from paa.models.expense import Expense
from paa.services.alert_service import AlertService
from paa.services.budget_calculator import BudgetCalculator
from paa.services.budget_service import BudgetStatus


@dataclass
class ExpenseResult:
    expense: Expense
    statuses: list = field(default_factory=list)   # BudgetStatus of every affected budget
    alerts: list = field(default_factory=list)     # alerts raised by this change


class ExpenseService:
    """UC-06 (expenses part): FR22. After every record / edit / delete the budget is recalculated
    and alerts are evaluated (FR23)."""

    def __init__(self, expenses: ExpenseRepository, budgets: BudgetRepository,
                 calculator: BudgetCalculator, alerts: AlertService):
        self._expenses, self._budgets, self._calc, self._alerts = expenses, budgets, calculator, alerts

    def list(self, user_id: int) -> list:
        return self._expenses.list_for_user(user_id, order_by="date")

    def get(self, user_id: int, expense_id: int) -> Expense:
        return self._expenses.get(user_id, expense_id)

    def record(self, expense: Expense) -> ExpenseResult:
        expense.validate()
        self._expenses.add(expense)
        return self._recalculate([expense])

    def update(self, expense: Expense) -> ExpenseResult:
        old = self._expenses.get(expense.user_id, expense.id)
        expense.validate()
        self._expenses.update(expense)
        return self._recalculate([old, expense])                 # budgets of the old AND new date/category

    def delete(self, user_id: int, expense_id: int) -> ExpenseResult:
        old = self._expenses.get(user_id, expense_id)
        self._expenses.delete(user_id, expense_id)
        return self._recalculate([old])

    def _recalculate(self, touched: list) -> ExpenseResult:
        budgets = {}
        for e in touched:
            for b in self._budgets.find_matching(e.user_id, e.date, e.category):
                budgets[b.id] = b
        result = ExpenseResult(touched[-1])
        for b in budgets.values():
            total = self._calc.total_spent(b)
            result.statuses.append(BudgetStatus(b, total, self._calc.remaining(b, total)))
            result.alerts += self._alerts.evaluate(b, total)
        return result
