from paa.database.user_repository import UserRepository
from paa.errors import AuthenticationError, ValidationError
from paa.models.user import User
from paa.services.security import PasswordHasher
from paa.services.validators import (validate_email, validate_name, validate_password,
                                     validate_phone)


class AccountService:
    """UC-01 business logic: FR1 register, FR2 log in, FR3 profile + password."""

    def __init__(self, users: UserRepository, hasher: PasswordHasher):
        self._users = users
        self._hasher = hasher

    def register(self, name: str, email: str, password: str) -> User:             # FR1
        name = validate_name(name)
        email = validate_email(email)
        validate_password(password)
        if self._users.email_exists(email):
            raise ValidationError("email", "This email is already registered")
        return self._users.add(User(name=name, email=email,
                                    password_hash=self._hasher.hash(password)))

    def login(self, email: str, password: str) -> User:                           # FR2
        user = self._users.find_by_email((email or "").strip().lower())
        if user is None or not self._hasher.verify(password or "", user.password_hash):
            raise AuthenticationError("Wrong login details")
        return user

    def update_profile(self, user_id: int, name: str, email: str, phone: str) -> User:  # FR3
        name, email, phone = validate_name(name), validate_email(email), validate_phone(phone)
        if self._users.email_exists(email, exclude_user_id=user_id):
            raise ValidationError("email", "This email is already registered")
        user = self._users.get(user_id)
        user.name, user.email, user.phone = name, email, phone
        self._users.update_profile(user)
        return user

    def change_password(self, user_id: int, current: str, new: str) -> None:      # FR3
        user = self._users.get(user_id)
        if not self._hasher.verify(current or "", user.password_hash):
            raise ValidationError("current_password", "Current password is incorrect")
        validate_password(new, field="new_password")
        self._users.update_password_hash(user_id, self._hasher.hash(new))
