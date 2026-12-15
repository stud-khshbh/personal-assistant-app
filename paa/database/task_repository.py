from paa.database.base_repository import BaseRepository
from paa.models.task import Task


class TaskRepository(BaseRepository[Task]):
    TABLE = "tasks"
    COLUMNS = ("title", "due_date", "due_time", "description", "priority", "status")

    def _from_row(self, r) -> Task:
        return Task(r["user_id"], r["title"], r["due_date"], r["priority"], r["due_time"],
                    r["description"], r["status"], r["id"])
