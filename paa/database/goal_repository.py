from paa.database.base_repository import BaseRepository
from paa.models.goal import Goal


class GoalRepository(BaseRepository[Goal]):
    TABLE = "goals"
    COLUMNS = ("title", "description", "target_date", "progress", "status")

    def _from_row(self, r) -> Goal:
        return Goal(r["user_id"], r["title"], r["description"], r["target_date"],
                    r["progress"], r["id"])
