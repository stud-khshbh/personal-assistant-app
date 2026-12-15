from paa.views.console_view import ConsoleView


class AccountView:
    def __init__(self, console: ConsoleView):
        self.c = console

    def ask_register(self) -> tuple:
        return (self.c.prompt("Name"), self.c.prompt("Email"), self.c.prompt_secret("Password"))

    def ask_login(self) -> tuple:
        return (self.c.prompt("Email"), self.c.prompt_secret("Password"))

    def ask_profile(self, user) -> tuple:
        self.c.show(f"Current: {user.name} | {user.email} | {user.phone or '-'}  (Enter = keep)")
        return (self.c.prompt("Name") or user.name, self.c.prompt("Email") or user.email,
                self.c.prompt("Phone") or user.phone)

    def ask_password_change(self) -> tuple:
        return self.c.prompt_secret("Current password"), self.c.prompt_secret("New password")
