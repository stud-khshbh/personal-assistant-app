from paa.config import DASHBOARD_MAX_SECONDS
from paa.views.console_view import ConsoleView


class DashboardView:
    def __init__(self, console: ConsoleView):
        self.c = console

    def render(self, result) -> None:
        s = result.sections
        self.c.show(f"\n######## DASHBOARD ({result.today}) ########")
        self.c.show("\n-- Next 7 days --")
        for r in s["upcoming"]:
            self.c.show(f"  [{r['kind']}] {r['date']} {r['start_time']}  {r['title']}")
        if not s["upcoming"]:
            self.c.show("  Nothing planned. Add an appointment or an event.")
        self.c.show("\n-- Pending tasks --")
        for r in s["tasks"]:
            self.c.show(f"  [{r['status']}] {r['title']}  due {r['due_date']}  ({r['priority']})")
        if not s["tasks"]:
            self.c.show("  No pending tasks.")
        g = s["goals"]
        self.c.show(f"\n-- Active goals ({g['active_count']} active, {g['completed_count']} completed) --")
        for r in g["active"]:
            self.c.show(f"  {r['title']}: {r['progress']}%")
        if not g["active"]:
            self.c.show("  No active goals.")
        b = s["budget"]
        self.c.show("\n-- Budget status --")
        for r in b["budgets"]:
            self.c.show(f"  {r['category']}: spent {r['spent']:.2f} of {r['amount']:.2f}, "
                        f"remaining {r['remaining']:.2f}")
        self.c.show(f"  TOTAL spent {b['total_spent']:.2f} | remaining {b['total_remaining']:.2f}"
                    if b["budgets"] else "  No active budget.")
        e = s["expenses"]
        self.c.show(f"\n-- Expense summary ({e['period'].start} to {e['period'].end}, "
                    f"{e['category']}) --\n  Total: {e['total']:.2f}")
        if result.elapsed > DASHBOARD_MAX_SECONDS:
            self.c.show(f"\n  (slow load: {result.elapsed:.2f}s, target is {DASHBOARD_MAX_SECONDS}s)")

    def ask_period(self) -> tuple:
        idx = self.c.menu("Period", ["This week", "This month", "Custom range"])
        if idx == -1:
            return None
        kind = ("week", "month", "custom")[idx]
        if kind == "custom":
            return kind, self.c.prompt("Start date (YYYY-MM-DD)"), self.c.prompt("End date (YYYY-MM-DD)")
        return kind, "", ""

    def ask_category(self) -> str:
        return self.c.prompt("Category (Enter = all)")
