"""UC-07 / FR24. Each dashboard block is a DashboardSection (Open/Closed: add a block = add a class)."""
import calendar
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from typing import Callable, Optional

from paa.config import ALL_CATEGORIES, DASHBOARD_UPCOMING_DAYS
from paa.database.db import Database
from paa.errors import ValidationError
from paa.services.money import money
from paa.services.validators import parse_date

@dataclass(frozen=True)
class DateRange:
    start: date
    end: date


def resolve_period(kind: str, today: date, start_text: str = "", end_text: str = "") -> DateRange:
    """kind: 'week' | 'month' | 'custom'."""
    if kind == "week":
        start = today - timedelta(days=today.weekday())
        return DateRange(start, start + timedelta(days=6))
    if kind == "month":
        last = calendar.monthrange(today.year, today.month)[1]
        return DateRange(today.replace(day=1), today.replace(day=last))
    if kind == "custom":
        start, end = parse_date(start_text, "start_date"), parse_date(end_text, "end_date")
        if start > end:
            raise ValidationError("date_range", "Start date must not be after end date")
        return DateRange(start, end)
    raise ValidationError("period", "Period must be week, month or custom")


@dataclass(frozen=True)
class DashboardFilters:
    expense_period: Optional[DateRange] = None   # default: this month
    category: Optional[str] = None               # default: all categories
    goal_period: Optional[DateRange] = None      # default: no period restriction


@dataclass
class DashboardResult:
    sections: dict = field(default_factory=dict)
    elapsed: float = 0.0
    today: Optional[date] = None


class DashboardSection(ABC):
    name: str = ""

    def __init__(self, db: Database):
        self._db = db

    @abstractmethod
    def load(self, user_id: int, filters: DashboardFilters, today: date):
        """Return the data of this block."""

    def _spent(self, user_id: int, start: date, end: date, category: Optional[str]) -> Decimal:
        sql = "SELECT amount FROM expenses WHERE user_id = ? AND date BETWEEN ? AND ?"
        params = [user_id, start.isoformat(), end.isoformat()]
        if category and category != ALL_CATEGORIES:
            sql += " AND category = ?"
            params.append(category)
        return sum((money(r["amount"]) for r in self._db.query_all(sql, tuple(params))), Decimal("0.00"))


class UpcomingSection(DashboardSection):
    """Appointments and events in the next 7 days."""
    name = "upcoming"

    def load(self, user_id, filters, today):
        end = today + timedelta(days=DASHBOARD_UPCOMING_DAYS)
        rows = self._db.query_all(
            """SELECT 'Appointment' AS kind, title, date, start_time FROM appointments
                   WHERE user_id = ? AND date BETWEEN ? AND ?
               UNION ALL
               SELECT 'Event' AS kind, title, date, start_time FROM events
                   WHERE user_id = ? AND date BETWEEN ? AND ?
               ORDER BY date, start_time""",
            (user_id, today.isoformat(), end.isoformat()) * 2)
        return [dict(r) for r in rows]


class PendingTasksSection(DashboardSection):
    """Tasks that are not Done."""
    name = "tasks"

    def load(self, user_id, filters, today):
        rows = self._db.query_all(
            """SELECT title, due_date, due_time, priority, status FROM tasks
               WHERE user_id = ? AND status != 'Done'
               ORDER BY due_date, CASE priority WHEN 'High' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END""",
            (user_id,))
        return [dict(r) for r in rows]


class GoalsSection(DashboardSection):
    """Active goals with progress. The goal period filter applies to the goal target date."""
    name = "goals"

    def load(self, user_id, filters, today):
        sql = "SELECT title, progress, target_date, status FROM goals WHERE user_id = ?"
        params = [user_id]
        if filters.goal_period:
            sql += " AND target_date BETWEEN ? AND ?"
            params += [filters.goal_period.start.isoformat(), filters.goal_period.end.isoformat()]
        rows = [dict(r) for r in self._db.query_all(sql + " ORDER BY target_date", tuple(params))]
        active = [r for r in rows if r["status"] == "Active"]
        return {"active": active, "active_count": len(active),
                "completed_count": len(rows) - len(active)}


class BudgetStatusSection(DashboardSection):
    """Current budget status: budgets whose period contains today."""
    name = "budget"

    def load(self, user_id, filters, today):
        rows = self._db.query_all(
            "SELECT * FROM budgets WHERE user_id = ? AND start_date <= ? AND end_date >= ?",
            (user_id, today.isoformat(), today.isoformat()))
        budgets, total_budget, total_spent = [], Decimal("0.00"), Decimal("0.00")
        for r in rows:
            amount = money(r["amount"])
            spent = self._spent(user_id, date.fromisoformat(r["start_date"]),
                                date.fromisoformat(r["end_date"]), r["category"])
            budgets.append({"category": r["category"], "amount": amount, "spent": spent,
                            "remaining": amount - spent, "threshold": r["threshold"]})
            total_budget += amount
            total_spent += spent
        return {"budgets": budgets, "total_budget": total_budget,
                "total_spent": total_spent, "total_remaining": total_budget - total_spent}


class ExpenseSummarySection(DashboardSection):
    """Filtered expense total (period + category)."""
    name = "expenses"

    def load(self, user_id, filters, today):
        period = filters.expense_period or resolve_period("month", today)
        category = filters.category or ALL_CATEGORIES
        return {"period": period, "category": category,
                "total": self._spent(user_id, period.start, period.end, category)}


class DashboardService:
    """Depends on the DashboardSection abstraction and an injectable clock (DIP)."""

    def __init__(self, sections: list, clock: Callable[[], date] = date.today):
        self._sections = sections
        self._clock = clock

    @classmethod
    def with_default_sections(cls, db: Database, clock: Callable[[], date] = date.today):
        return cls([UpcomingSection(db), PendingTasksSection(db), GoalsSection(db),
                    BudgetStatusSection(db), ExpenseSummarySection(db)], clock)

    def today(self) -> date:
        return self._clock()

    def build(self, user_id: int, filters: Optional[DashboardFilters] = None) -> DashboardResult:
        filters = filters or DashboardFilters()
        today, started = self._clock(), time.perf_counter()
        sections = {s.name: s.load(user_id, filters, today) for s in self._sections}
        return DashboardResult(sections, time.perf_counter() - started, today)
