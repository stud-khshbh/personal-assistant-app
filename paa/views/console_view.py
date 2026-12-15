import getpass
import sys
from typing import Callable


class ConsoleView:
    """All terminal I/O lives here (MVC View). Input/output functions are injectable for tests."""

    def __init__(self, input_fn: Callable[[str], str] = input, output_fn: Callable[[str], None] = print):
        self._input, self._output = input_fn, output_fn

    def show(self, text: str = "") -> None:
        self._output(text)

    def show_error(self, field: str, message: str) -> None:
        label = f"[{field}] " if field else ""
        self._output(f"  x {label}{message}")          # message appears next to the field (NFR5)

    def show_success(self, message: str) -> None:
        self._output(f"  ok {message}")

    def prompt(self, label: str) -> str:
        return self._input(f"{label}: ").strip()

    def prompt_secret(self, label: str) -> str:
        if sys.stdin.isatty() and self._input is input:
            return getpass.getpass(f"{label}: ")
        return self._input(f"{label}: ")

    def confirm(self, question: str) -> bool:
        return self._input(f"{question} (y/n): ").strip().lower() in ("y", "yes")

    def menu(self, title: str, options: list, back_label: str = "Back") -> int:
        """Show numbered options. Returns the 0-based index, or -1 for 0 / back."""
        while True:
            self._output(f"\n== {title} ==")
            for i, opt in enumerate(options, 1):
                self._output(f"  {i}. {opt}")
            self._output(f"  0. {back_label}")
            choice = self._input("Choose: ").strip()
            if choice == "0":
                return -1
            if choice.isdigit() and 1 <= int(choice) <= len(options):
                return int(choice) - 1
            self._output("  x Invalid choice, try again")

    def prompt_default(self, label: str, default="") -> str:
        """Ask with a default shown in brackets; Enter keeps it (used by edit forms)."""
        shown = f" [{default}]" if default not in (None, "") else ""
        value = self._input(f"{label}{shown}: ").strip()
        return value or (default or "")

    def pick(self, title: str, items: list, describe):
        """Let the user choose one item from a list. Returns the item or None."""
        if not items:
            self._output("  (nothing to select)")
            return None
        idx = self.menu(title, [describe(i) for i in items], back_label="Cancel")
        return None if idx == -1 else items[idx]
