# Manual Testing Plan and Results Log

How to run: `python main.py` (delete `paa.db` first for a clean start). Log in as `sara@test.com` / `Passw0rd1`
(create it in test M1-1). **Fill the Actual / Result / Date columns yourself while you run each step.**
Result = Pass or Fail. If a step fails, write the bug in the Notes column and fix it, then re-run.

Tester: ____________   Date: ____________   Build / commit: ____________

## M1 Account (UC-01, FR1-FR3)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M1-1 | Sign up: Sara Ali, sara@test.com, Passw0rd1 | "Account created" | | | |
| M1-2 | Sign up again with the same email | Error next to `[email]`: already registered | | | |
| M1-3 | Sign up: omar@test.com, password `Pass12` | Error `[password]`: at least 8 characters | | | |
| M1-4 | Log in with a wrong password | "Wrong login details", stays on the welcome menu | | | |
| M1-5 | Log in with the right password | "Welcome, Sara Ali", main menu appears | | | |
| M1-6 | Profile > Update: phone `+201234567890` | "Profile saved"; shown again on the next update | | | |
| M1-7 | Profile > Change password: wrong current password | Error `[current_password]`, password unchanged | | | |
| M1-8 | Profile > Change password: Passw0rd1 -> NewPass99, then log out and log in with NewPass99 | Login works; old password fails | | | |

## M2 Appointments (UC-02, FR4-FR7)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M2-1 | Add: Team Sync, 2027-03-12, 09:00, 10:00 | Saved | | | |
| M2-2 | Add: Call, 2027-03-12, 15:00, 14:00 | Error `[end_time]`, nothing saved | | | |
| M2-3 | Add: Review, 2027-03-12, 09:30, 10:30, answer `n` | Warning naming Team Sync; "Cancelled", not saved | | | |
| M2-4 | Same as M2-3 but answer `y` | Saved | | | |
| M2-5 | Add Lunch 2027-03-12 13:00-14:00 and Brunch 2027-03-10 08:00-09:00, then List | Order: Brunch, Team Sync, Review, Lunch (date then time) | | | |
| M2-6 | Edit Lunch: change the title only (Enter keeps the rest) | Saved; list shows the new title | | | |
| M2-7 | Edit Lunch: times 09:30-10:30 | Overlap warning; `n` keeps old times | | | |
| M2-8 | Delete Lunch: answer `n`, then `y` | Stays after `n`; removed after `y` | | | |

## M3 Tasks (UC-03, FR8-FR12)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M3-1 | Create: Write report, 2027-03-14, High, 10:00 | Saved; status To Do | | | |
| M3-2 | Create: Send invoice, 2027-03-12, Medium, 09:15 (appointment 09:00-10:00 exists) | Conflict warning; `y` saves | | | |
| M3-3 | Create with priority `Urgent` | Error `[priority]` | | | |
| M3-4 | Create with an empty title | Error `[title]`, not saved | | | |
| M3-5 | Change status of Write report: In Progress, Done, To Do | Each change shown in the list; other fields unchanged | | | |
| M3-6 | List with tasks in 3 different statuses | The 3 statuses are written differently: `[To Do]`, `[In Progress]`, `[Done]` | | | |
| M3-7 | Edit Send invoice: due 2027-03-12 09:30 | Conflict warning appears again | | | |
| M3-8 | Delete a task: `n` then `y` | Kept after `n`, removed after `y` | | | |

## M4 Goals (UC-04, FR13-FR16)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M4-1 | Create: Learn Spanish, B1 level, 2027-12-31 | "Active, 0%" | | | |
| M4-2 | Create: Run 10 km (no description, no date) | Accepted | | | |
| M4-3 | Edit Learn Spanish: progress 65 | Saved; Active | | | |
| M4-4 | Edit: progress 100 | Status Completed | | | |
| M4-5 | Edit: progress 120, then -5 | Error `[progress]`; old value kept | | | |
| M4-6 | Edit: progress 90 on the Completed goal | Back to Active | | | |
| M4-7 | Delete a goal: `n` then `y` | Kept after `n`, removed after `y` | | | |

## M5 Events and reminders (UC-05, FR17-FR20)
Use dates in the future. The gateway is a trial one: emails are printed in the terminal as `[EMAIL to ...]`.
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M5-1 | Add: Omar's Birthday, a future date, 18:00, type Birthday, reminders `1,3` | Saved with 2 reminders; List shows both times | | | |
| M5-2 | Add with a past date | Error `[date]` | | | |
| M5-3 | Add with an empty title / a 101-character title | Error `[title]` each time | | | |
| M5-4 | Add with an end time before the start time | Error `[end_time]` | | | |
| M5-5 | Add events on 3 dates (not in order), then List | Earliest date first | | | |
| M5-6 | Edit Omar's Birthday: start time 20:00 | Saved; both reminders move by 2 hours | | | |
| M5-7 | Add an event whose reminder is due in 10 minutes (today, 11 minutes from now, reminder `1`); wait, then press 0 and re-open any menu | `[EMAIL to ...]` line appears within 1 minute of the reminder time | | | |
| M5-8 | Delete Omar's Birthday: `n`, then `y` | Kept after `n`; deleted after `y` and its reminders disappear | | | |

## M6 Budgets and expenses (UC-06, FR21-FR23)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M6-1 | Create budget: 500, 2027-03-01 to 2027-03-31, Food, threshold Enter | Saved with 80% | | | |
| M6-2 | Create budget with amount 0 / end before start / threshold 150 | One error each (`[amount]`, `[end_date]`, `[threshold]`) | | | |
| M6-3 | Create another Food budget 2027-03-15 to 2027-04-15 | Error: overlaps with "Food budget" | | | |
| M6-4 | Record expense 350, 2027-03-02, Food | Spent 350.00 / remaining 150.00, no alert | | | |
| M6-5 | Record 50.15, then 120 (same category, March) | At 400.15: one THRESHOLD alert + email line; at 520.15: one OVER_BUDGET alert, remaining -20.15 | | | |
| M6-6 | Record one more expense of 10 | No new alert | | | |
| M6-7 | Delete the 120 expense | Totals go back to 400.15 / 99.85, no alert | | | |
| M6-8 | Record expense with amount 0 / empty date / 201-character description | One error each | | | |
| M6-9 | Edit an expense amount | Totals recalculated | | | |
| M6-10 | Totals: 2027-03-01 to 2027-03-07, Food | Shows the exact total of those dates, 2 decimals | | | |
| M6-11 | Delete the Food budget (`y`) then List expenses | Budget gone, expenses still listed | | | |

## M7 Dashboard (UC-07, FR24)
| # | Steps | Expected | Actual | Result | Notes |
|---|---|---|---|---|---|
| M7-1 | New user opens Dashboard | Empty-state messages in every section, no crash | | | |
| M7-2 | With data: an appointment in 3 days, an event in 20 days, a Done and a To Do task, an Active and a Completed goal, a current budget | Next 7 days shows only the appointment; tasks shows only To Do; goals shows only Active; budget shows spent / remaining | | | |
| M7-3 | Filter expenses: this month + category Food | Expense summary changes | | | |
| M7-4 | Filter with a custom range, start after end | Error `[date_range]`, previous summary stays | | | |
| M7-5 | Filter goals: this week | Goal summary changes | | | |
| M7-6 | Reset filters | Defaults come back | | | |
| M7-7 | Log in as a second user | Sees none of the first user's data (NFR1) | | | |

## Results summary (fill after the run)
| Module | Steps | Passed | Failed | Bugs found / fixed | Date |
|---|---|---|---|---|---|
| M1 Account | 8 | | | | |
| M2 Appointments | 8 | | | | |
| M3 Tasks | 8 | | | | |
| M4 Goals | 7 | | | | |
| M5 Events | 8 | | | | |
| M6 Budgets | 11 | | | | |
| M7 Dashboard | 7 | | | | |
