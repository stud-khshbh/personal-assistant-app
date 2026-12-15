from paa.errors import AuthenticationError, ValidationError
from paa.services.account_service import AccountService
from paa.services.session import Session
from paa.views.account_view import AccountView


class AccountController:
    """UC-01: connects AccountView, AccountService and Session (MVC Controller)."""

    def __init__(self, service: AccountService, session: Session, view: AccountView):
        self._service, self._session, self._view = service, session, view

    def register(self) -> None:
        try:
            user = self._service.register(*self._view.ask_register())
            self._view.c.show_success(f"Account created for {user.email}. You can log in now.")
        except ValidationError as e:
            self._view.c.show_error(e.field, e.message)

    def login(self) -> None:
        try:
            user = self._service.login(*self._view.ask_login())
            self._session.login(user)
            self._view.c.show_success(f"Welcome, {user.name}")
        except AuthenticationError as e:
            self._view.c.show_error("", str(e))

    def profile(self) -> None:
        user = self._session.require_user()
        idx = self._view.c.menu("Profile", ["Update name / email / phone", "Change password"])
        try:
            if idx == 0:
                updated = self._service.update_profile(user.id, *self._view.ask_profile(user))
                self._session.login(updated)
                self._view.c.show_success("Profile saved")
            elif idx == 1:
                self._service.change_password(user.id, *self._view.ask_password_change())
                self._view.c.show_success("Password changed")
        except ValidationError as e:
            self._view.c.show_error(e.field, e.message)

    def logout(self) -> None:
        self._session.logout()
        self._view.c.show("Logged out.")
