from typing import Optional

from paa.errors import AuthenticationError
from paa.models.user import User


class Session:
    """Holds the logged-in user. Controllers call require_user() before touching data (NFR1)."""

    def __init__(self):
        self._user: Optional[User] = None

    @property
    def is_authenticated(self) -> bool:
        return self._user is not None

    def login(self, user: User) -> None:
        self._user = user

    def logout(self) -> None:
        self._user = None

    def require_user(self) -> User:
        if self._user is None:
            raise AuthenticationError("Please log in first")
        return self._user
