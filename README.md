# Personal Assistant Application (PAA)

team ID's( 20220934- 20220750- 20240282)

Console (CLI) application for managing appointments, tasks, goals, events and budgets.
Python 3.10+, SQLite, standard library only (no `pip install` needed).

## Run
```bash
python main.py                              # starts the CLI, creates paa.db on first run
python -m unittest discover -s tests -v     # all automated tests
```
Emails are sent by `FakeEmailGateway` (trial implementation): they are printed as `[EMAIL to ...]`.

## Architecture (MVC)
```
main.py                  composition root: the only place that creates and connects objects
paa/
  config.py  errors.py   shared constants; ValidationError(field, msg), ConflictWarning, ...
  models/                PlannerItem (abstract) -> Appointment, Task, Goal, Event, Budget, Expense; User; Reminder
  database/              db.py (schema), BaseRepository + one repository per table
  services/              business rules (no printing, no input): Account, Appointment, Task, Goal, Event,
                         Budget, Expense, Alert, Dashboard, ConflictChecker, NotificationGateway, scheduler
  controllers/           menu logic; CrudMenuController is the shared base of the module menus
  views/                 ConsoleView (all terminal I/O), AccountView, DashboardView
tests/                   unittest, 51 tests
docs/MANUAL_TESTING.md   manual test steps + results log (fill in)
SOLID.md                 SOLID principles with places in the code
```
Flow: **View** -> **Controller** -> **Service** -> **Repository** -> **Database**.

## Who did what / requirement coverage
| Requirement | Class(es) | Automated test |
|---|---|---|
| FR1-FR3 account, C1 hashing | `AccountService`, `PasswordHasher` | AT-01..04 `test_account.py` |
| FR4-FR7 appointments | `AppointmentService`, `ConflictChecker` | AT-05..08 `test_schedule.py` |
| FR8-FR12 tasks | `TaskService`, `ConflictChecker` | AT-09..13 `test_schedule.py` |
| FR13-FR16 goals | `GoalService`, `Goal.status` | AT-14..17 `test_schedule.py` |
| FR17-FR20 events, reminders | `EventService`, `ReminderService`, `NotificationScheduler` | AT-18..21 `test_events.py` |
| FR21-FR22 budgets, expenses | `BudgetService`, `ExpenseService` | AT-22, AT-23 `test_budget.py` |
| FR23 totals + alerts once | `BudgetCalculator`, `AlertService` | AT-24 `test_budget.py` |
| FR24 dashboard + filters | `DashboardService` + 5 sections | AT-25 `test_dashboard.py` |
| NFR1 own data only | every repository query filters by `user_id` | `AccessDeniedError` tests |
| NFR2 speed | dashboard `elapsed`; reminders / alerts sent on each `tick()` | dashboard + gateway tests |
| NFR5 error next to field | `ValidationError.field` -> `ConsoleView.show_error` | validation tests |

## Decisions and assumptions added in Phase 3 (justify them in the report)
**General**
- Emails are stored lowercase. Phone (optional): 7-20 characters of digits, `+`, space, `()` or `-`.
- `Budget` and `Expense` have no title, so their title is generated from the category ("Food budget") to reuse `PlannerItem`.

**Appointments / tasks / goals**
- Two appointments overlap when `start < other end and other start < end` (back-to-back is fine).
- A task conflicts when `appointment start <= due time < appointment end`. Tasks without a due time never conflict.
- Conflicts are a `ConflictWarning` (A4): the controller asks "Save anyway?" and calls the service again with `force=True`.
- A new task is always To Do. A goal is Completed at progress 100 and returns to Active if lowered (UC-04 A4).

**Events and reminders**
- The menu offers the 4 fixed offsets of A6; the service accepts any future time (needed by AT-18 / AT-20, which use other times).
- When the event time changes, each Pending reminder keeps its offset (FR19). A reminder that would land in the past is Cancelled.
- "Date in the past" compares dates only (an event today is allowed).
- Reminders and alerts are sent by `NotificationScheduler.tick()`, which the CLI runs every time a menu is shown.
  A background timer would be the production choice (NFR2: within 1 minute).
- If the gateway is down: 2 attempts, the failure is logged, the message stays Pending and is retried on the next tick.

**Budgets**
- "Exceeded" means `total > amount`. Reaching exactly the threshold already alerts (`total >= amount * threshold / 100`).
- If one expense jumps from below the threshold to over the budget, only the OVER_BUDGET alert is sent (matches the sequence diagram, one alert).
- Alert flags are never reset by deleting/editing expenses (A8, AT-24 cases D and F).
  When the budget itself is created or edited, the flags are recomputed silently from the current total,
  so raising a budget lets alerts fire again and an edit never fires an old alert.
- Money uses `Decimal` with 2 places (round half up). The database stores it as REAL with 2 decimals.
- An expense counts toward every budget of its category (or `All`) whose dates contain it. Only budgets of the same category cannot overlap (A7).

**Dashboard**
- "Next 7 days" = today through today + 7 days. Goal period filter compares with the goal **target date**.
- Expense summary default = current month, all categories. "Current budget" = budget whose period contains today.
