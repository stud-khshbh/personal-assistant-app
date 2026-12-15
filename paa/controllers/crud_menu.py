from paa.errors import AccessDeniedError, ConflictWarning, ValidationError


class CrudMenuController:
    """Shared menu loop for list / add / edit / delete screens (avoids repeating the same code)."""

    TITLE = ""
    ACTIONS: tuple = ()          # (label, method_name)

    def __init__(self, session, console):
        self._session, self._c = session, console

    def run(self) -> None:
        user = self._session.require_user()
        while True:
            idx = self._c.menu(self.TITLE, [label for label, _ in self.ACTIONS])
            if idx == -1:
                return
            try:
                getattr(self, self.ACTIONS[idx][1])(user)
            except ValidationError as e:
                self._c.show_error(e.field, e.message)
            except AccessDeniedError as e:
                self._c.show_error("", str(e))

    def _save_with_warning(self, action, item) -> bool:
        """Run action(item); on a conflict show the warning and offer Save anyway / Cancel (A4)."""
        try:
            action(item)
        except ConflictWarning as w:
            self._c.show(f"  ! Warning: {w}")
            if not self._c.confirm("Save anyway?"):
                self._c.show("  Cancelled, nothing saved.")
                return False
            action(item, force=True)
        self._c.show_success("Saved")
        return True
