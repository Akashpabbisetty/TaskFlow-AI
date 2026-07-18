from uuid import UUID

from sqlalchemy import case, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task, TaskPriority, TaskStatus


def _priority_rank():
    """HIGH/MEDIUM/LOW isn't alphabetical order, so sorting "by priority"
    needs an explicit rank rather than ORDER BY priority (which would sort
    HIGH, LOW, MEDIUM -- alphabetically, and wrong).
    """
    return case(
        (Task.priority == TaskPriority.HIGH, 0),
        (Task.priority == TaskPriority.MEDIUM, 1),
        (Task.priority == TaskPriority.LOW, 2),
        else_=3,
    )


_SORT_CLAUSES = {
    "newest": lambda: (Task.created_at.desc(),),
    "oldest": lambda: (Task.created_at.asc(),),
    "due_date": lambda: (Task.due_date.asc().nulls_last(), Task.created_at.desc()),
    "priority": lambda: (_priority_rank(), Task.created_at.desc()),
    "alphabetical": lambda: (Task.title.asc(),),
}


class TaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, *, user_id: UUID, **fields) -> Task:
        task = Task(user_id=user_id, **fields)
        self.session.add(task)
        await self.session.flush()
        return task

    async def get_by_id(self, task_id: UUID, user_id: UUID) -> Task | None:
        result = await self.session.execute(select(Task).where(Task.id == task_id, Task.user_id == user_id))
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: UUID,
        *,
        status: TaskStatus | None = None,
        priority: TaskPriority | None = None,
        category_id: UUID | None = None,
        search: str | None = None,
        sort: str = "newest",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Task], int]:
        stmt = select(Task).where(Task.user_id == user_id)

        if status is not None:
            stmt = stmt.where(Task.status == status)
        if priority is not None:
            stmt = stmt.where(Task.priority == priority)
        if category_id is not None:
            stmt = stmt.where(Task.category_id == category_id)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))

        # Count against the filtered-but-unsorted/unpaginated query so
        # `total` reflects the filters, not just the current page.
        total = (
            await self.session.execute(select(func.count()).select_from(stmt.subquery()))
        ).scalar_one()

        sort_clause = _SORT_CLAUSES.get(sort, _SORT_CLAUSES["newest"])()
        stmt = stmt.order_by(*sort_clause).offset((page - 1) * page_size).limit(page_size)

        result = await self.session.execute(stmt)
        items = list(result.scalars().all())

        return items, total

    async def update(self, task: Task, **fields) -> Task:
        for key, value in fields.items():
            setattr(task, key, value)
        await self.session.flush()
        return task

    async def delete(self, task: Task) -> None:
        await self.session.delete(task)
        await self.session.flush()
