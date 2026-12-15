from paa.controllers.crud_menu import CrudMenuController
from paa.models.budget import Budget
from paa.models.expense import Expense


class BudgetController(CrudMenuController):
    TITLE = "Budgets and expenses"
    ACTIONS = (("List budgets (spent / remaining)", "_list_budgets"), ("Create budget", "_create_budget"),
               ("Edit budget", "_edit_budget"), ("Delete budget", "_delete_budget"),
               ("Record expense", "_record_expense"), ("List expenses", "_list_expenses"),
               ("Edit expense", "_edit_expense"), ("Delete expense", "_delete_expense"),
               ("Total for a period / category", "_totals"))

    def __init__(self, budgets, expenses, session, console):
        super().__init__(session, console)
        self._budgets, self._expenses = budgets, expenses

    # ----- budgets -----
    def _list_budgets(self, user):
        statuses = self._budgets.list_statuses(user.id)
        for s in statuses:
            self._c.show(f"  {s.budget.summary()}\n     spent {s.total:.2f} | remaining {s.remaining:.2f}")
        if not statuses:
            self._c.show("  No budgets yet.")

    def _create_budget(self, user):
        c = self._c
        budget = Budget(user.id, c.prompt("Amount"), c.prompt("Start date (YYYY-MM-DD)"),
                        c.prompt("End date (YYYY-MM-DD)"), c.prompt("Category (or All)") or "All",
                        c.prompt_default("Alert threshold % (1-100)", "80"))
        self._budgets.create(budget)
        c.show_success("Budget saved")

    def _edit_budget(self, user):
        budget = self._c.pick("Edit which budget?", [s.budget for s in self._budgets.list_statuses(user.id)],
                              lambda b: b.summary())
        if budget is None:
            return
        c = self._c
        budget.amount = c.prompt_default("Amount", f"{budget.amount:.2f}")
        budget.start_date = c.prompt_default("Start date", budget.start_date)
        budget.end_date = c.prompt_default("End date", budget.end_date)
        budget.category = c.prompt_default("Category", budget.category)
        budget.threshold = c.prompt_default("Threshold %", str(budget.threshold))
        self._budgets.update(budget)
        c.show_success("Budget saved, totals recalculated")

    def _delete_budget(self, user):
        budget = self._c.pick("Delete which budget?", [s.budget for s in self._budgets.list_statuses(user.id)],
                              lambda b: b.summary())
        if budget and self._c.confirm(f"Delete '{budget.title}'? (its expenses are kept)"):
            self._budgets.delete(user.id, budget.id)
            self._c.show_success("Deleted")

    # ----- expenses -----
    def _record_expense(self, user):
        c = self._c
        expense = Expense(user.id, c.prompt("Amount"), c.prompt("Date (YYYY-MM-DD)"),
                          c.prompt("Category"), c.prompt("Description (optional, max 200)"))
        self._show_result(self._expenses.record(expense))

    def _list_expenses(self, user):
        items = self._expenses.list(user.id)
        for e in items:
            self._c.show(f"  {e.summary()}")
        if not items:
            self._c.show("  No expenses yet.")

    def _edit_expense(self, user):
        e = self._c.pick("Edit which expense?", self._expenses.list(user.id), lambda x: x.summary())
        if e is None:
            return
        c = self._c
        e.amount = c.prompt_default("Amount", f"{e.amount:.2f}")
        e.date = c.prompt_default("Date", e.date)
        e.category = c.prompt_default("Category", e.category)
        e.description = c.prompt_default("Description", e.description)
        self._show_result(self._expenses.update(e))

    def _delete_expense(self, user):
        e = self._c.pick("Delete which expense?", self._expenses.list(user.id), lambda x: x.summary())
        if e and self._c.confirm("Delete this expense?"):
            self._show_result(self._expenses.delete(user.id, e.id))

    def _totals(self, user):
        c = self._c
        start, end = c.prompt("From date (Enter = no limit)"), c.prompt("To date (Enter = no limit)")
        category = c.prompt("Category (Enter = all)")
        c.show(f"  Total: {self._budgets.total_for(user.id, start or None, end or None, category or None):.2f}")

    def _show_result(self, result):
        self._c.show_success("Saved")
        for s in result.statuses:
            self._c.show(f"  {s.budget.title}: spent {s.total:.2f} | remaining {s.remaining:.2f}")
        for a in result.alerts:
            self._c.show(f"  !! ALERT [{a['type']}] {a['message']}")
