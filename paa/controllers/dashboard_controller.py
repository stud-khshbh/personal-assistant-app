from dataclasses import replace

from paa.errors import ValidationError
from paa.services.dashboard_service import DashboardFilters, DashboardService, resolve_period
from paa.services.session import Session
from paa.views.dashboard_view import DashboardView


class DashboardController:
    """UC-07: show the dashboard, then let the user change filters."""

    def __init__(self, service: DashboardService, session: Session, view: DashboardView):
        self._service, self._session, self._view = service, session, view

    def show(self) -> None:
        user = self._session.require_user()
        filters = DashboardFilters()
        while True:
            self._view.render(self._service.build(user.id, filters))
            idx = self._view.c.menu("Filters", ["Expense summary: period + category",
                                                "Goal summary: period", "Reset filters"],
                                    back_label="Back to main menu")
            if idx == -1:
                return
            try:
                filters = self._apply(idx, filters)
            except ValidationError as e:               # keep the previous summary (UC-07 A2)
                self._view.c.show_error(e.field, e.message)

    def _apply(self, idx: int, filters: DashboardFilters) -> DashboardFilters:
        today = self._service.today()
        if idx == 2:
            return DashboardFilters()
        answer = self._view.ask_period()
        if answer is None:
            return filters
        period = resolve_period(*answer[:1], today, *answer[1:])
        if idx == 0:
            return replace(filters, expense_period=period,
                           category=self._view.ask_category() or None)
        return replace(filters, goal_period=period)
