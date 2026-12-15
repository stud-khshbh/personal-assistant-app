"""Shared constants. Teammates: import from here instead of hard-coding values."""
DB_PATH = "paa.db"
MIN_PASSWORD_LENGTH = 8            # A3 / FR1
PBKDF2_ITERATIONS = 200_000        # C1: hashed passwords
MAX_TITLE_LENGTH = 100             # FR17 (used as the default for all items)

PRIORITIES = ("Low", "Medium", "High")                    # A5
TASK_STATUSES = ("To Do", "In Progress", "Done")          # A5
GOAL_STATUSES = ("Active", "Completed")                   # A5
EVENT_TYPES = ("Birthday", "Meeting", "Celebration", "Other")
DEFAULT_THRESHOLD = 80                                    # A7
ALL_CATEGORIES = "All"                                    # budget/expense category wildcard
DASHBOARD_UPCOMING_DAYS = 7                               # FR24
DASHBOARD_MAX_SECONDS = 2.0                               # NFR2
