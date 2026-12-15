from dataclasses import dataclass
from typing import Callable

from paa.controllers.account_controller import AccountController
from paa.controllers.dashboard_controller import DashboardController
from paa.services.session import Session
from paa.views.console_view import ConsoleView


@dataclass
class MenuEntry:
    title: str
    handler: Callable[[], None]


class AppController:
    """Main menu. Other modules plug in with register_module() (Open/Closed)."""

    def __init__(self, console: ConsoleView, session: Session,
                 account: AccountController, dashboard: DashboardController):
        self._c, self._session = console, session
        self._account, self._dashboard = account, dashboard
        self._modules: list = []
        self._tick_hooks: list = []

    def register_module(self, title: str, handler: Callable[[], None]) -> None:
        self._modules.append(MenuEntry(title, handler))

    def add_tick_hook(self, hook: Callable[[], None]) -> None:
        """Hooks run every time a menu is about to be shown (e.g. send due reminders)."""
        self._tick_hooks.append(hook)

    def run(self) -> None:
        self._c.show("Personal Assistant Application")
        while True:
            for hook in self._tick_hooks:
                hook()
            if not self._session.is_authenticated:
                if not self._guest_menu():
                    return
            else:
                self._user_menu()

    def _guest_menu(self) -> bool:
        idx = self._c.menu("Welcome", ["Sign up", "Log in"], back_label="Exit")
        if idx == -1:
            self._c.show("Goodbye.")
            return False
        (self._account.register, self._account.login)[idx]()
        return True

    def _user_menu(self) -> None:
        entries = [MenuEntry("Dashboard", self._dashboard.show),
                   MenuEntry("Profile", self._account.profile), *self._modules]
        idx = self._c.menu("Main menu", [e.title for e in entries], back_label="Log out")
        if idx == -1:
            self._account.logout()
        else:
            entries[idx].handler()
