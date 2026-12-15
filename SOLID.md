# SOLID Principles in PAA

Each principle is listed with the exact place in the code where it is applied.

## S - Single Responsibility
Every class has one reason to change.
- `PasswordHasher` only hashes and verifies passwords. `AccountService` only holds account rules.
- `UserRepository` only talks to SQL. `ConsoleView` only does terminal input/output.
- `Session` only remembers who is logged in.
- Each dashboard block (`UpcomingSection`, `PendingTasksSection`, `GoalsSection`, `BudgetStatusSection`,
  `ExpenseSummarySection`) is its own class; `DashboardService` only combines them and measures time.

## O - Open/Closed
Add features by adding classes, not by editing old ones.
- New dashboard block: write a `DashboardSection` subclass and add it to the list in
  `DashboardService.with_default_sections`. `DashboardService.build` does not change.
- New module in the menu: `AppController.register_module(title, handler)`; `AppController` does not change.
- New table repository: subclass `BaseRepository`; the CRUD code is reused.
- Phase 2 example: a new item type is a new `PlannerItem` subclass.

## L - Liskov Substitution
Subclasses can replace their parent without breaking the caller.
- Any `PlannerItem` subclass (Appointment, Task, Goal, Event) can be validated with `validate()` and
  saved by `BaseRepository.add()`, because all of them provide `to_row()`, `summary()` and the same
  validation contract (`ValidationError`).
- Any `DashboardSection` subclass can be run by `DashboardService` through the same `load(user_id, filters, today)`.

## I - Interface Segregation
Small, focused contracts instead of one large interface.
- `PlannerItem` asks subclasses for only 3 methods (`_validate_fields`, `to_row`, `summary`).
- `DashboardSection` has one abstract method (`load`).
- The `register_module` hook needs only a title and a function with no parameters.
- `UserRepository` is separate from `BaseRepository` because users have no `user_id` column
  (it does not have to implement methods it cannot use).

## D - Dependency Inversion
High-level code depends on abstractions and receives its dependencies from outside.
- `DashboardService` depends on the `DashboardSection` abstraction and receives its sections and a
  `clock` function in the constructor (tests pass a fixed date).
- `AccountService` receives `UserRepository` and `PasswordHasher` in the constructor.
- `ConsoleView` receives `input_fn` / `output_fn`, so tests can run without a keyboard.
- `main.build_app()` is the only place that creates concrete objects (composition root).

## Examples added by the whole team (Person 2 and 3 code)
- **S**: `ConflictChecker` only detects conflicts; `AlertService` only decides and delivers alerts;
  `BudgetCalculator` only calculates; `ReminderService` only delivers reminders.
- **O**: `CrudMenuController` is extended by Appointment / Task / Goal / Event / Budget controllers; a new
  notification channel is a new `NotificationGateway` subclass (SMS later) without touching the services.
- **L**: `FakeEmailGateway` can replace any `NotificationGateway` (tests use it, also with `available = False`).
  `Appointment`, `Task`, `Goal`, `Event`, `Budget`, `Expense` all work with `BaseRepository` through `PlannerItem`.
- **I**: `NotificationGateway` has only two methods (`send_reminder`, `send_alert`); services never see SQL details.
- **D**: `AlertService` and `ReminderService` depend on `NotificationGateway` (abstraction), not on a concrete
  email sender. `EventService` receives a `clock` so tests can fix "now". `main.py` chooses the concrete classes.

## OOP principles (course requirement)
- **Abstraction**: `PlannerItem`, `BaseRepository`, `DashboardSection` are abstract classes (`ABC`).
- **Inheritance**: concrete sections and (Phase 3 teammates) concrete items/repositories extend them.
- **Polymorphism**: `DashboardService` calls `section.load()` on different section types; `BaseRepository`
  calls `item.to_row()` on different item types.
- **Encapsulation**: services keep their repositories private (`_users`, `_db`); other layers use the public methods only.
