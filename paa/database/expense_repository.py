from decimal import Decimal
from typing import Optional

from paa.config import ALL_CATEGORIES
from paa.database.base_repository import BaseRepository
from paa.models.expense import Expense
from paa.services.money import money


class ExpenseRepository(BaseRepository[Expense]):
    TABLE = "expenses"
    COLUMNS = ("amount", "date", "category", "description")

    def _from_row(self, r) -> Expense:
        return Expense(r["user_id"], money(r["amount"]), r["date"], r["category"],
                       r["description"], r["id"])

    def sum_for(self, user_id: int, start: Optional[str] = None, end: Optional[str] = None,
                category: Optional[str] = None) -> Decimal:
        """Exact total (Decimal, 2 places). start/end/category are optional filters."""
        sql, params = "SELECT amount FROM expenses WHERE user_id = ?", [user_id]
        if start:
            sql += " AND date >= ?"
            params.append(start)
        if end:
            sql += " AND date <= ?"
            params.append(end)
        if category and category != ALL_CATEGORIES:
            sql += " AND category = ?"
            params.append(category)
        rows = self._db.query_all(sql, tuple(params))
        return sum((money(r["amount"]) for r in rows), Decimal("0.00"))
