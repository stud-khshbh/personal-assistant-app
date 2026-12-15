from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from paa.database.budget_repository import BudgetRepository
from paa.database.expense_repository import ExpenseRepository
from paa.errors import ValidationError
from paa.models.budget import Budget
from paa.services.budget_calculator import BudgetCalculator


@dataclass
class BudgetStatus:
    budget: Budget
    total: Decimal
    remaining: Decimal


class BudgetService:
    """UC-06 (budgets part): FR21, and the period / category totals of FR23."""

    def __init__(self, budgets: BudgetRepository, expenses: ExpenseRepository,
                 calculator: BudgetCalculator):
        self._budgets, self._expenses, self._calc = budgets, expenses, calculator

    def create(self, budget: Budget) -> Budget:
        self._prepare(budget)
        self._budgets.add(budget)
        self._sync_flags(budget)
        return budget

    def update(self, budget: Budget) -> Budget:
        self._budgets.get(budget.user_id, budget.id)             # ownership check (NFR1)
        self._prepare(budget)
        self._budgets.update(budget)
        self._sync_flags(budget)
        return budget

    def delete(self, user_id: int, budget_id: int) -> None:
        self._budgets.delete(user_id, budget_id)                 # expenses are kept (FR21)

    def get(self, user_id: int, budget_id: int) -> Budget:
        return self._budgets.get(user_id, budget_id)

    def status(self, budget: Budget) -> BudgetStatus:
        total = self._calc.total_spent(budget)
        return BudgetStatus(budget, total, self._calc.remaining(budget, total))

    def list_statuses(self, user_id: int) -> list:
        return [self.status(b) for b in self._budgets.list_for_user(user_id, order_by="start_date")]

    def total_for(self, user_id: int, start: Optional[str] = None, end: Optional[str] = None,
                  category: Optional[str] = None) -> Decimal:
        """Total expenses for a selected period and/or category (FR23)."""
        return self._expenses.sum_for(user_id, start, end, category)

    def _prepare(self, budget: Budget) -> None:
        budget.validate()
        clash = self._budgets.find_overlapping(budget.user_id, budget.category, budget.start_date,
                                               budget.end_date, budget.id)
        if clash:
            c = clash[0]
            raise ValidationError("start_date", f"Overlaps with budget '{c.title}' "
                                                f"({c.start_date} to {c.end_date})")

    def _sync_flags(self, budget: Budget) -> None:
        """After create/edit set the 'already alerted' flags from the current state, silently,
        so a later edit does not fire an old alert and a raised budget can alert again."""
        total = self._calc.total_spent(budget)
        over = total > budget.amount
        reached = over or total >= budget.threshold_amount
        budget.threshold_alert_sent, budget.over_alert_sent = reached, over
        self._budgets.set_alert_flags(budget.id, reached, over)
