from decimal import Decimal

from paa.config import ALL_CATEGORIES
from paa.database.expense_repository import ExpenseRepository
from paa.models.budget import Budget
from paa.services.money import money


class BudgetCalculator:
    """FR23: total spent and remaining budget, exact to 2 decimals."""

    def __init__(self, expenses: ExpenseRepository):
        self._expenses = expenses

    def total_spent(self, budget: Budget) -> Decimal:
        category = None if budget.category == ALL_CATEGORIES else budget.category
        return self._expenses.sum_for(budget.user_id, budget.start_date, budget.end_date, category)

    def remaining(self, budget: Budget, total: Decimal) -> Decimal:
        return money(budget.amount) - total
