import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL, date TEXT NOT NULL,            -- 'YYYY-MM-DD'
    start_time TEXT NOT NULL, end_time TEXT NOT NULL,   -- 'HH:MM'
    location TEXT DEFAULT '', notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL, due_date TEXT NOT NULL, due_time TEXT,
    description TEXT DEFAULT '',
    priority TEXT NOT NULL CHECK (priority IN ('Low','Medium','High')),
    status TEXT NOT NULL DEFAULT 'To Do' CHECK (status IN ('To Do','In Progress','Done'))
);
CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL, description TEXT DEFAULT '', target_date TEXT,
    progress INTEGER NOT NULL DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
    status TEXT NOT NULL DEFAULT 'Active' CHECK (status IN ('Active','Completed'))
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL, date TEXT NOT NULL, start_time TEXT NOT NULL, end_time TEXT,
    location TEXT DEFAULT '', description TEXT DEFAULT '', type TEXT DEFAULT 'Other'
);
CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,  -- FR20: cancelled with event
    remind_at TEXT NOT NULL,                                            -- 'YYYY-MM-DD HH:MM'
    status TEXT NOT NULL DEFAULT 'Pending'
);
CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount REAL NOT NULL, start_date TEXT NOT NULL, end_date TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'All',
    threshold INTEGER NOT NULL DEFAULT 80,
    threshold_alert_sent INTEGER NOT NULL DEFAULT 0,
    over_alert_sent INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS alerts (     -- budget alerts; Pending until the gateway delivers them
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    budget_id INTEGER NOT NULL,
    alert_type TEXT NOT NULL,                      -- THRESHOLD_REACHED | OVER_BUDGET
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',        -- Pending | Sent
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS expenses (   -- no FK to budgets: deleting a budget keeps expenses (FR21)
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount REAL NOT NULL, date TEXT NOT NULL, category TEXT NOT NULL,
    description TEXT DEFAULT ''
);
"""


class Database:
    """Thin wrapper over one SQLite connection. Use ':memory:' in tests."""

    def __init__(self, path: str = ":memory:"):
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.executescript(SCHEMA)

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        with self._conn:  # commit on success, rollback on error
            return self._conn.execute(sql, params)

    def query_all(self, sql: str, params: tuple = ()) -> list:
        return self._conn.execute(sql, params).fetchall()

    def query_one(self, sql: str, params: tuple = ()):
        return self._conn.execute(sql, params).fetchone()

    def close(self) -> None:
        self._conn.close()
