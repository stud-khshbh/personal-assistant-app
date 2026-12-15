from paa.database.base_repository import BaseRepository
from paa.models.budget import Budget
from paa.services.money import money


class BudgetRepository(BaseRepository[Budget]):
    TABLE = "budgets"
    COLUMNS = ("amount", "start_date", "end_date", "category", "threshold",
               "threshold_alert_sent", "over_alert_sent")

    def _from_row(self, r) -> Budget:
        return Budget(r["user_id"], money(r["amount"]), r["start_date"], r["end_date"],
                      r["category"], r["threshold"], r["threshold_alert_sent"],
                      r["over_alert_sent"], r["id"])

    def find_matching(self, user_id: int, date: str, category: str) -> list:
        """Budgets an expense counts toward (A7): date inside the period, same category or 'All'."""
        rows = self._db.query_all(
            """SELECT * FROM budgets WHERE user_id = ? AND start_date <= ? AND end_date >= ?
               AND (category = ? OR category = 'All')""", (user_id, date, date, category))
        return [self._from_row(r) for r in rows]

    def find_overlapping(self, user_id: int, category: str, start: str, end: str,
                         exclude_id=None) -> list:
        rows = self._db.query_all(
            """SELECT * FROM budgets WHERE user_id = ? AND category = ? AND start_date <= ?
               AND end_date >= ? AND id IS NOT ?""", (user_id, category, end, start, exclude_id))
        return [self._from_row(r) for r in rows]

    def set_alert_flags(self, budget_id: int, threshold_sent: bool, over_sent: bool) -> None:
        self._db.execute(
            "UPDATE budgets SET threshold_alert_sent = ?, over_alert_sent = ? WHERE id = ?",
            (int(threshold_sent), int(over_sent), budget_id))
