from datetime import datetime

from paa.database.db import Database


class AlertRepository:
    def __init__(self, db: Database):
        self._db = db

    def add(self, user_id: int, budget_id: int, alert_type: str, message: str, now: datetime) -> dict:
        alert_id = self._db.execute(
            "INSERT INTO alerts (user_id, budget_id, alert_type, message, created_at) VALUES (?,?,?,?,?)",
            (user_id, budget_id, alert_type, message, now.strftime("%Y-%m-%d %H:%M:%S"))).lastrowid
        return dict(self._db.query_one("SELECT * FROM alerts WHERE id = ?", (alert_id,)))

    def list_pending(self) -> list:
        return [dict(r) for r in self._db.query_all(
            "SELECT * FROM alerts WHERE status = 'Pending' ORDER BY id")]

    def list_for_user(self, user_id: int) -> list:
        return [dict(r) for r in self._db.query_all(
            "SELECT * FROM alerts WHERE user_id = ? ORDER BY id", (user_id,))]

    def mark_sent(self, alert_id: int) -> None:
        self._db.execute("UPDATE alerts SET status = 'Sent' WHERE id = ?", (alert_id,))
