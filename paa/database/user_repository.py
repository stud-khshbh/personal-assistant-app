from typing import Optional

from paa.database.db import Database
from paa.models.user import User


class UserRepository:
    def __init__(self, db: Database):
        self._db = db

    @staticmethod
    def _from_row(row) -> User:
        return User(id=row["id"], name=row["name"], email=row["email"],
                    password_hash=row["password_hash"], phone=row["phone"])

    def add(self, user: User) -> User:
        user.id = self._db.execute(
            "INSERT INTO users (name, email, password_hash, phone) VALUES (?, ?, ?, ?)",
            (user.name, user.email, user.password_hash, user.phone)).lastrowid
        return user

    def get(self, user_id: int) -> Optional[User]:
        row = self._db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))
        return self._from_row(row) if row else None

    def find_by_email(self, email: str) -> Optional[User]:
        row = self._db.query_one("SELECT * FROM users WHERE email = ?", (email,))
        return self._from_row(row) if row else None

    def email_exists(self, email: str, exclude_user_id: Optional[int] = None) -> bool:
        row = self._db.query_one(
            "SELECT 1 FROM users WHERE email = ? AND id IS NOT ?", (email, exclude_user_id))
        return row is not None

    def update_profile(self, user: User) -> None:
        self._db.execute("UPDATE users SET name = ?, email = ?, phone = ? WHERE id = ?",
                         (user.name, user.email, user.phone, user.id))

    def update_password_hash(self, user_id: int, password_hash: str) -> None:
        self._db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))
