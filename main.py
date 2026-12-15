from paa.config import DB_PATH
from paa.controllers.appointment_controller import AppointmentController
from paa.controllers.budget_controller import BudgetController
from paa.controllers.event_controller import EventController
from paa.controllers.goal_controller import GoalController
from paa.controllers.task_controller import TaskController
from paa.database.alert_repository import AlertRepository
from paa.database.appointment_repository import AppointmentRepository
from paa.database.budget_repository import BudgetRepository
from paa.database.event_repository import EventRepository, ReminderRepository
from paa.database.expense_repository import ExpenseRepository
from paa.database.goal_repository import GoalRepository
from paa.database.task_repository import TaskRepository
from paa.services.alert_service import AlertService
from paa.services.appointment_service import AppointmentService
from paa.services.budget_calculator import BudgetCalculator
from paa.services.budget_service import BudgetService
from paa.services.conflict_checker import ConflictChecker
from paa.services.event_service import EventService
from paa.services.expense_service import ExpenseService
from paa.services.goal_service import GoalService
from paa.services.notification_gateway import FakeEmailGateway
from paa.services.notification_scheduler import NotificationScheduler, ReminderService
from paa.services.task_service import TaskService
from paa.controllers.account_controller import AccountController
from paa.controllers.app_controller import AppController
from paa.controllers.dashboard_controller import DashboardController
from paa.database.db import Database
from paa.database.user_repository import UserRepository
from paa.services.account_service import AccountService
from paa.services.dashboard_service import DashboardService
from paa.services.security import PasswordHasher
from paa.services.session import Session
from paa.views.account_view import AccountView
from paa.views.console_view import ConsoleView
from paa.views.dashboard_view import DashboardView


def build_app(db_path: str = DB_PATH, console: ConsoleView = None) -> AppController:
    """Composition root: the only place where concrete classes are wired together."""
    console = console or ConsoleView()
    db = Database(db_path)
    session = Session()
    gateway = FakeEmailGateway(output_fn=console.show)   # trial email gateway (C4)

    users = UserRepository(db)
    account = AccountController(AccountService(users, PasswordHasher()), session, AccountView(console))
    dashboard = DashboardController(DashboardService.with_default_sections(db),
                                    session, DashboardView(console))
    app = AppController(console, session, account, dashboard)

    # Person 2: appointments, tasks, goals
    checker = ConflictChecker()
    appointment_repo = AppointmentRepository(db)
    app.register_module("Appointments", AppointmentController(
        AppointmentService(appointment_repo, checker), session, console).run)
    app.register_module("Tasks", TaskController(
        TaskService(TaskRepository(db), appointment_repo, checker), session, console).run)
    app.register_module("Goals", GoalController(GoalService(GoalRepository(db)), session, console).run)

    # Person 3: events, reminders, budgets, expenses, alerts
    reminder_repo, budget_repo, expense_repo = ReminderRepository(db), BudgetRepository(db), ExpenseRepository(db)
    calculator = BudgetCalculator(expense_repo)
    alert_service = AlertService(gateway, AlertRepository(db), users, budget_repo)
    app.register_module("Events", EventController(
        EventService(EventRepository(db), reminder_repo), session, console).run)
    app.register_module("Budgets and expenses", BudgetController(
        BudgetService(budget_repo, expense_repo, calculator),
        ExpenseService(expense_repo, budget_repo, calculator, alert_service),
        session, console).run)
    app.add_tick_hook(NotificationScheduler(ReminderService(reminder_repo, gateway), alert_service).tick)
    return app


if __name__ == "__main__":
    build_app().run()
