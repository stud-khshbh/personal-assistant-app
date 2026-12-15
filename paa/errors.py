class PAAError(Exception):
    """Base class for all application errors."""


class ValidationError(PAAError):
    """Invalid input. `field` lets the view print the message next to the field (NFR5)."""

    def __init__(self, field: str, message: str):
        super().__init__(message)
        self.field = field
        self.message = message


class AuthenticationError(PAAError):
    """Wrong login details or no logged-in user."""


class AccessDeniedError(PAAError):
    """Item missing or owned by another user (NFR1)."""


class ConflictWarning(PAAError):
    """A warning (not an error): the user may still save (A4). `conflicts` = the clashing items."""

    def __init__(self, message: str, conflicts: list):
        super().__init__(message)
        self.conflicts = conflicts
