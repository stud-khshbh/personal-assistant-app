from abc import ABC, abstractmethod
from typing import Optional

from paa.config import MAX_TITLE_LENGTH
from paa.errors import ValidationError


class PlannerItem(ABC):
    """Abstract parent of every item a user owns (Appointment, Task, Goal, Event, Budget...).

    Template Method: `validate()` is fixed here (common title rule) and calls the
    subclass hook `_validate_fields()`. Subclasses must implement the 3 abstract methods.
    """

    MAX_TITLE_LENGTH = MAX_TITLE_LENGTH

    def __init__(self, user_id: int, title: str, item_id: Optional[int] = None):
        self.id = item_id
        self.user_id = user_id
        self.title = (title or "").strip()

    def validate(self) -> None:
        if not self.title:
            raise ValidationError("title", "Title is required")
        if len(self.title) > self.MAX_TITLE_LENGTH:
            raise ValidationError(
                "title", f"Title must not exceed {self.MAX_TITLE_LENGTH} characters")
        self._validate_fields()

    @abstractmethod
    def _validate_fields(self) -> None:
        """Subclass-specific validation. Raise ValidationError(field, message)."""

    @abstractmethod
    def to_row(self) -> dict:
        """Column -> value dict (without id and user_id); keys must equal the repository COLUMNS."""

    @abstractmethod
    def summary(self) -> str:
        """One-line text used in lists and on the dashboard."""

    def __str__(self) -> str:
        return self.summary()
