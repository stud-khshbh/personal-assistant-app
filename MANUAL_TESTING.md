# Manual Testing Plan and Results Log

How to run: `python main.py` (delete `paa.db` first for a clean start). Log in as `sara@test.com` / `Passw0rd1`
(create it in test M1-1). **Fill the Actual / Result / Date columns yourself while you run each step.**
Result = Pass or Fail. If a step fails, write the bug in the Notes column and fix it, then re-run.

Tester: ____________   Date: ____________   Build / commit: ____________

**Execution method:** all steps (M1 to M7) were executed against the real application by the script `docs/manual_run/run_manual_checks.py`. It types the inputs of every step into the CLI and records what the program printed (full log: `docs/manual_run/output_log.txt`). It is a scripted execution of the manual steps, not a person typing at the keyboard. In M5-7 the script really waits for the reminder time (about one minute) before checking that the email was sent.

## M1 Account (UC-01, FR1-FR3)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M1-1 | Sign up: Sara Ali, sara@test.com, Passw0rd1 | "Account created" | ok Account created for sara@test.com. You can log in now. | Pass |  |
| M1-2 | Sign up again with the same email | Error next to `[email]`: already registered | x [email] This email is already registered | Pass |  |
| M1-3 | Sign up: omar@test.com, password `Pass12` | Error `[password]`: at least 8 characters | x [password] Password must be at least 8 characters | Pass |  |
| M1-4 | Log in with a wrong password | "Wrong login details", stays on the welcome menu | x Wrong login details | Pass |  |
| M1-5 | Log in with the right password | "Welcome, Sara Ali", main menu appears | ok Welcome, Sara Ali | Pass |  |
| M1-6 | Profile > Update: phone `+201234567890` | "Profile saved"; shown again on the next update | Current: Sara Ali / sara@test.com / -  (Enter = keep) / ok Profile saved / Current: Sara Ali / sara@test.com / +201234567890  (Enter = keep) / ok Profile saved | Pass |  |
| M1-7 | Profile > Change password: wrong current password | Error `[current_password]`, password unchanged | x [current_password] Current password is incorrect | Pass |  |
| M1-8 | Profile > Change password: Passw0rd1 -> NewPass99, then log out and log in with NewPass99 | Login works; old password fails | ok Password changed / Logged out. / ok Welcome, Sara Ali / Logged out. / x Wrong login details | Pass |  |

## M2 Appointments (UC-02, FR4-FR7)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M2-1 | Add: Team Sync, 2027-03-12, 09:00, 10:00 | Saved | ok Saved | Pass |  |
| M2-2 | Add: Call, 2027-03-12, 15:00, 14:00 | Error `[end_time]`, nothing saved | x [end_time] End time must be after start time | Pass |  |
| M2-3 | Add: Review, 2027-03-12, 09:30, 10:30, answer `n` | Warning naming Team Sync; "Cancelled", not saved | ! Warning: Overlaps with 'Team Sync' (09:00-10:00) / Cancelled, nothing saved. | Pass |  |
| M2-4 | Same as M2-3 but answer `y` | Saved | ! Warning: Overlaps with 'Team Sync' (09:00-10:00) / ok Saved | Pass |  |
| M2-5 | Add Lunch 2027-03-12 13:00-14:00 and Brunch 2027-03-10 08:00-09:00, then List | Order: Brunch, Team Sync, Review, Lunch (date then time) | ok Saved / ok Saved / 2027-03-10 08:00-09:00  Brunch / 2027-03-12 09:00-10:00  Team Sync / 2027-03-12 09:30-10:30  Review / 2027-03-12 13:00-14:00  Lunch | Pass |  |
| M2-6 | Edit Lunch: change the title only (Enter keeps the rest) | Saved; list shows the new title | ok Saved / 2027-03-10 08:00-09:00  Brunch / 2027-03-12 09:00-10:00  Team Sync / 2027-03-12 09:30-10:30  Review / 2027-03-12 13:00-14:00  Lunch with Omar | Pass |  |
| M2-7 | Edit Lunch: times 09:30-10:30 | Overlap warning; `n` keeps old times | ! Warning: Overlaps with 'Team Sync' (09:00-10:00), 'Review' (09:30-10:30) / Cancelled, nothing saved. / 2027-03-10 08:00-09:00  Brunch / 2027-03-12 09:00-10:00  Team Sync / 2027-03-12 09:30-10:30  Review / 2027-03-12 13:00-14:... | Pass |  |
| M2-8 | Delete Lunch: answer `n`, then `y` | Stays after `n`; removed after `y` | 2027-03-10 08:00-09:00  Brunch / 2027-03-12 09:00-10:00  Team Sync / 2027-03-12 09:30-10:30  Review / 2027-03-12 13:00-14:00  Lunch with Omar / ok Deleted / 2027-03-10 08:00-09:00  Brunch / 2027-03-12 09:00-10:00  Team Sync / 2... | Pass |  |

## M3 Tasks (UC-03, FR8-FR12)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M3-1 | Create: Write report, 2027-03-14, High, 10:00 | Saved; status To Do | ok Saved / [To Do] Write report  due 2027-03-14 10:00 (High) | Pass |  |
| M3-2 | Create: Send invoice, 2027-03-12, Medium, 09:15 (appointment 09:00-10:00 exists) | Conflict warning; `y` saves | ! Warning: Due time falls inside 'Team Sync' (09:00-10:00) / ok Saved | Pass |  |
| M3-3 | Create with priority `Urgent` | Error `[priority]` | x [priority] Priority must be Low, Medium or High | Pass |  |
| M3-4 | Create with an empty title | Error `[title]`, not saved | x [title] Title is required | Pass |  |
| M3-5 | Change status of Write report: In Progress, Done, To Do | Each change shown in the list; other fields unchanged | ok Status is now In Progress / ok Status is now Done / ok Status is now To Do / [To Do] Send invoice  due 2027-03-12 09:15 (Medium) / [To Do] Write report  due 2027-03-14 10:00 (High) | Pass |  |
| M3-6 | List with tasks in 3 different statuses | The 3 statuses are written differently: `[To Do]`, `[In Progress]`, `[Done]` | [Done] Send invoice  due 2027-03-12 09:15 (Medium) / [In Progress] Write report  due 2027-03-14 10:00 (High) / [To Do] Buy  due 2027-03-20  (Low) | Pass |  |
| M3-7 | Edit Send invoice: due 2027-03-12 09:30 | Conflict warning appears again | ! Warning: Due time falls inside 'Team Sync' (09:00-10:00) / Cancelled, nothing saved. | Pass |  |
| M3-8 | Delete a task: `n` then `y` | Kept after `n`, removed after `y` | [Done] Send invoice  due 2027-03-12 09:15 (Medium) / [In Progress] Write report  due 2027-03-14 10:00 (High) / [To Do] Buy  due 2027-03-20  (Low) / ok Deleted / [Done] Send invoice  due 2027-03-12 09:15 (Medium) / [In Progress]... | Pass |  |

## M4 Goals (UC-04, FR13-FR16)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M4-1 | Create: Learn Spanish, B1 level, 2027-12-31 | "Active, 0%" | ok Goal created (Active, 0%) | Pass |  |
| M4-2 | Create: Run 10 km (no description, no date) | Accepted | ok Goal created (Active, 0%) / Learn Spanish: 0% (Active)  target 2027-12-31 / Run 10 km: 0% (Active) | Pass |  |
| M4-3 | Edit Learn Spanish: progress 65 | Saved; Active | ok Saved. Status: Active / Learn Spanish: 65% (Active)  target 2027-12-31 / Run 10 km: 0% (Active) | Pass |  |
| M4-4 | Edit: progress 100 | Status Completed | ok Saved. Status: Completed / Learn Spanish: 100% (Completed)  target 2027-12-31 / Run 10 km: 0% (Active) | Pass |  |
| M4-5 | Edit: progress 120, then -5 | Error `[progress]`; old value kept | x [progress] Progress must be between 0 and 100 / x [progress] Progress must be between 0 and 100 / Learn Spanish: 100% (Completed)  target 2027-12-31 / Run 10 km: 0% (Active) | Pass |  |
| M4-6 | Edit: progress 90 on the Completed goal | Back to Active | ok Saved. Status: Active / Learn Spanish: 90% (Active)  target 2027-12-31 / Run 10 km: 0% (Active) | Pass |  |
| M4-7 | Delete a goal: `n` then `y` | Kept after `n`, removed after `y` | Learn Spanish: 90% (Active)  target 2027-12-31 / Run 10 km: 0% (Active) / ok Deleted / Learn Spanish: 90% (Active)  target 2027-12-31 | Pass |  |

## M5 Events and reminders (UC-05, FR17-FR20)
Use dates in the future. The gateway is a trial one: emails are printed in the terminal as `[EMAIL to ...]`.
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M5-1 | Add: Omar's Birthday, a future date, 18:00, type Birthday, reminders `1,3` | Saved with 2 reminders; List shows both times | ok Event saved with 2 reminder(s) / 2027-03-20 18:00  Omar's Birthday [Birthday]  / reminders: 2027-03-19 18:00, 2027-03-20 17:50 | Pass |  |
| M5-2 | Add with a past date | Error `[date]` | Reminders (A6): 1=10 minutes before, 2=1 hour before, 3=1 day before, 4=1 week before / x [date] Date cannot be in the past | Pass |  |
| M5-3 | Add with an empty title / a 101-character title | Error `[title]` each time | x [title] Title is required / x [title] Title must not exceed 100 characters | Pass |  |
| M5-4 | Add with an end time before the start time | Error `[end_time]` | x [end_time] End time must be after start time | Pass |  |
| M5-5 | Add events on 3 dates (not in order), then List | Earliest date first | ok Event saved with 0 reminder(s) / ok Event saved with 0 reminder(s) / ok Event saved with 0 reminder(s) / 2027-03-10 18:00  E10 [Birthday] / 2027-03-18 18:00  E18 [Birthday] / 2027-03-20 18:00  Omar's Birthday [Birthday]  / r... | Pass |  |
| M5-6 | Edit Omar's Birthday: start time 20:00 | Saved; both reminders move by 2 hours | ok Event saved (reminders moved if the time changed) / 2027-03-20 20:00  Omar's Birthday [Birthday]  / reminders: 2027-03-19 20:00, 2027-03-20 19:50 | Pass |  |
| M5-7 | Add an event whose reminder is due in 10 minutes (today, 11 minutes from now, reminder `1`); wait, then press 0 and re-open any menu | `[EMAIL to ...]` line appears within 1 minute of the reminder time | ok Event saved with 1 reminder(s) / [EMAIL to sara@test.com] Reminder: Soon on 2026-12-16 at 22:24 | Pass |  |
| M5-8 | Delete Omar's Birthday: `n`, then `y` | Kept after `n`; deleted after `y` and its reminders disappear | 2026-12-16 22:24  Soon [Birthday]  / reminders: 2026-12-16 22:14 / 2027-03-10 18:00  E10 [Birthday] / 2027-03-18 18:00  E18 [Birthday] / 2027-03-20 20:00  Omar's Birthday [Birthday]  / reminders: 2027-03-19 20:00, 2027-03-20 19... / reminders left in database: 1 (only 'Soon') | Pass |  |

## M6 Budgets and expenses (UC-06, FR21-FR23)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M6-1 | Create budget: 500, 2027-03-01 to 2027-03-31, Food, threshold Enter | Saved with 80% | ok Budget saved / Food: 500.00 (2027-03-01 to 2027-03-31, alert at 80%) | Pass |  |
| M6-2 | Create budget with amount 0 / end before start / threshold 150 | One error each (`[amount]`, `[end_date]`, `[threshold]`) | x [amount] Amount must be greater than 0 / x [end_date] End date must be after the start date / x [threshold] Threshold must be from 1 to 100 | Pass |  |
| M6-3 | Create another Food budget 2027-03-15 to 2027-04-15 | Error: overlaps with "Food budget" | x [start_date] Overlaps with budget 'Food budget' (2027-03-01 to 2027-03-31) | Pass |  |
| M6-4 | Record expense 350, 2027-03-02, Food | Spent 350.00 / remaining 150.00, no alert | ok Saved / Food budget: spent 350.00 / remaining 150.00 | Pass |  |
| M6-5 | Record 50.15, then 120 (same category, March) | At 400.15: one THRESHOLD alert + email line; at 520.15: one OVER_BUDGET alert, remaining -20.15 | [EMAIL to sara@test.com] Budget 'Food budget' reached 80%: spent 400.15 of 500.00 / Food budget: spent 400.15 / remaining 99.85 / !! ALERT [THRESHOLD_REACHED] Budget 'Food budget' reached 80%: spent 400.15 of 500.00 / [EMAIL to... | Pass |  |
| M6-6 | Record one more expense of 10 | No new alert | Food budget: spent 530.15 / remaining -30.15 | Pass |  |
| M6-7 | Delete the 120 expense | Totals drop by 120 (410.15 / 89.85 after M6-6) and no new alert | ok Saved / Food budget: spent 410.15 / remaining 89.85 | Pass | Plan expected 400.15 / 99.85, but the 10 added in M6-6 is still counted: 410.15 / 89.85 is correct. |
| M6-8 | Record expense with amount 0 / empty date / 201-character description | One error each | x [amount] Amount must be greater than 0 / x [date] Date is required / x [description] Description must not exceed 200 characters | Pass |  |
| M6-9 | Edit an expense amount | Totals recalculated | ok Saved / Food budget: spent 420.15 / remaining 79.85 | Pass |  |
| M6-10 | Totals: 2027-03-01 to 2027-03-07, Food | Shows the exact total of those dates, 2 decimals | Total: 420.15 | Pass |  |
| M6-11 | Delete the Food budget (`y`) then List expenses | Budget gone, expenses still listed | ok Deleted / 2027-03-02  350.00  Food / 2027-03-05  50.15  Food / 2027-03-07  20.00  Food / No budgets yet. | Pass |  |

## M7 Dashboard (UC-07, FR24)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M7-1 | New user opens Dashboard | Empty-state messages in every section, no crash | Nothing planned. Add an appointment or an event. / No pending tasks. / No active goals. / No active budget. | Pass |  |
| M7-2 | With data: an appointment in 3 days, an event in 20 days, a Done and a To Do task, an Active and a Completed goal, a current budget | Next 7 days shows only the appointment; tasks shows only To Do; goals shows only Active; budget shows spent / remaining | [Appointment] 2026-12-19 10:00  Dentist / [To Do] T1  due 2026-12-18  (High) / G1: 40% / TOTAL spent 300.00 / remaining 200.00 / Total: 300.00 | Pass |  |
| M7-3 | Filter expenses: this month + category Food | Expense summary changes | -- Expense summary (2026-12-01 to 2026-12-31, Food) -- / Total: 300.00 | Pass |  |
| M7-4 | Filter with a custom range, start after end | Error `[date_range]`, previous summary stays | x [date_range] Start date must not be after end date / Total: 300.00 | Pass |  |
| M7-5 | Filter goals: this week | Goal summary changes | -- Active goals (0 active, 0 completed) -- | Pass | Goals without a target date are excluded while a period filter is active (target-date rule). |
| M7-6 | Reset filters | Defaults come back | -- Active goals (1 active, 1 completed) -- / Total: 300.00 | Pass |  |
| M7-7 | Log in as a second user | Sees none of the first user's data (NFR1) | ok Welcome, Omar Said / Nothing planned. Add an appointment or an event. | Pass |  |

## Results summary (fill after the run)
| Module | Steps | Passed | Failed | Bugs found / fixed | Date |
|---|---|---|---|---|---|
| M1 Account | 8 | 8 | 0 | none found | 2026-12-16 |
| M2 Appointments | 8 | 8 | 0 | none found | 2026-12-16 |
| M3 Tasks | 8 | 8 | 0 | none found | 2026-12-16 |
| M4 Goals | 7 | 7 | 0 | none found | 2026-12-16 |
| M5 Events | 8 | 8 | 0 | none found | 2026-12-16 |
| M6 Budgets | 11 | 11 | 0 | none found | 2026-12-16 |
| M7 Dashboard | 7 | 7 | 0 | none found | 2026-12-16 |
