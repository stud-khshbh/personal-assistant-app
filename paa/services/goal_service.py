from paa.database.goal_repository import GoalRepository
from paa.models.goal import Goal
from paa.services.validators import parse_int


class GoalService:
    """UC-04: FR13 create, FR14 view, FR15 edit + progress, FR16 delete."""

    def __init__(self, repo: GoalRepository):
        self._repo = repo

    def list(self, user_id: int) -> list:
        return self._repo.list_for_user(user_id, order_by="id")

    def get(self, user_id: int, item_id: int) -> Goal:
        return self._repo.get(user_id, item_id)

    def create(self, goal: Goal) -> Goal:
        goal.progress = 0                                       # a new goal is Active at 0%
        goal.validate()
        return self._repo.add(goal)

    def update(self, goal: Goal) -> Goal:
        self._repo.get(goal.user_id, goal.id)
        if not isinstance(goal.progress, int):
            goal.progress = parse_int(goal.progress, "progress")
        goal.validate()                                         # status follows progress automatically
        return self._repo.update(goal)

    def delete(self, user_id: int, item_id: int) -> None:
        self._repo.delete(user_id, item_id)
