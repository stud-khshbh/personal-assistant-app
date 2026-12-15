from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from paa.database.db import Database
from paa.errors import AccessDeniedError

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """Generic CRUD for per-user tables. Every query filters by user_id (NFR1).

    A subclass only sets TABLE, COLUMNS and implements _from_row().
    Example:
        class TaskRepository(BaseRepository[Task]):
            TABLE = "tasks"
            COLUMNS = ("title", "due_date", "due_time", "description", "priority", "status")
            def _from_row(self, row): return Task(...)
    """

    TABLE: str = ""
    COLUMNS: tuple = ()

    def __init__(self, db: Database):
        self._db = db

    @abstractmethod
    def _from_row(self, row) -> T:
        """Convert a sqlite3.Row into an entity."""

    def add(self, item: T) -> T:
        cols = ("user_id",) + self.COLUMNS
        row = item.to_row()
        values = (item.user_id,) + tuple(row[c] for c in self.COLUMNS)
        sql = f"INSERT INTO {self.TABLE} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})"
        item.id = self._db.execute(sql, values).lastrowid
        return item

    def update(self, item: T) -> T:
        row = item.to_row()
        sets = ", ".join(f"{c} = ?" for c in self.COLUMNS)
        sql = f"UPDATE {self.TABLE} SET {sets} WHERE id = ? AND user_id = ?"
        cur = self._db.execute(sql, tuple(row[c] for c in self.COLUMNS) + (item.id, item.user_id))
        if cur.rowcount == 0:
            raise AccessDeniedError("Item not found or not accessible")
        return item

    def get(self, user_id: int, item_id: int) -> T:
        row = self._db.query_one(
            f"SELECT * FROM {self.TABLE} WHERE id = ? AND user_id = ?", (item_id, user_id))
        if row is None:
            raise AccessDeniedError("Item not found or not accessible")
        return self._from_row(row)

    def list_for_user(self, user_id: int, order_by: str = "id") -> list:
        allowed = ("id",) + self.COLUMNS
        parts = [p.strip() for p in order_by.split(",")]
        if any(p not in allowed for p in parts):      # whitelist: no SQL injection
            raise ValueError(f"Invalid order_by: {order_by}")
        rows = self._db.query_all(
            f"SELECT * FROM {self.TABLE} WHERE user_id = ? ORDER BY {', '.join(parts)}", (user_id,))
        return [self._from_row(r) for r in rows]

    def delete(self, user_id: int, item_id: int) -> None:
        cur = self._db.execute(
            f"DELETE FROM {self.TABLE} WHERE id = ? AND user_id = ?", (item_id, user_id))
        if cur.rowcount == 0:
            raise AccessDeniedError("Item not found or not accessible")
