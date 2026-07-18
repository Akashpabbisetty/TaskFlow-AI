from datetime import datetime, timezone
from uuid import UUID

from app.core.exceptions import NotFoundException
from app.models import Task, TaskStatus
from app.repositories.category_repository import CategoryRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, task_repo: TaskRepository, category_repo: CategoryRepository) -> None:
        self.task_repo = task_repo
        self.category_repo = category_repo

    async def _ensure_category_ownership(self, category_id: UUID | None, user_id: UUID) -> None:
        if category_id is None:
            return
        if await self.category_repo.get_by_id(category_id, user_id) is None:
            raise NotFoundException("Category not found", error_code="CATEGORY_NOT_FOUND")

    async def create(self, user_id: UUID, data: TaskCreate) -> Task:
        await self._ensure_category_ownership(data.category_id, user_id)
        return await self.task_repo.create(user_id=user_id, **data.model_dump())

    async def get(self, task_id: UUID, user_id: UUID) -> Task:
        task = await self.task_repo.get_by_id(task_id, user_id)
        if task is None:
            # Same response whether the task doesn't exist or belongs to a
            # different user -- confirming "it exists but isn't yours"
            # would leak information about other users' data.
            raise NotFoundException("Task not found", error_code="TASK_NOT_FOUND")
        return task

    async def list(self, user_id: UUID, **filters) -> tuple[list[Task], int]:
        return await self.task_repo.list_for_user(user_id, **filters)

    async def update(self, task_id: UUID, user_id: UUID, data: TaskUpdate) -> Task:
        task = await self.get(task_id, user_id)
        updates = data.model_dump(exclude_unset=True)
        if "category_id" in updates:
            await self._ensure_category_ownership(updates["category_id"], user_id)
        return await self.task_repo.update(task, **updates)

    async def delete(self, task_id: UUID, user_id: UUID) -> None:
        task = await self.get(task_id, user_id)
        await self.task_repo.delete(task)

    async def mark_complete(self, task_id: UUID, user_id: UUID) -> Task:
        task = await self.get(task_id, user_id)
        if task.status == TaskStatus.COMPLETED:
            # Idempotent: completing an already-completed task is a no-op,
            # not a reason to overwrite the original completed_at.
            return task
        return await self.task_repo.update(
            task, status=TaskStatus.COMPLETED, completed_at=datetime.now(timezone.utc)
        )
