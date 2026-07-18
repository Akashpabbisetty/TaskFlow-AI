from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.postgres import get_db
from app.models import Task, TaskPriority, TaskStatus, User
from app.repositories.category_repository import CategoryRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.common import PaginatedResponse
from app.schemas.task import TaskCreate, TaskResponse, TaskSortOption, TaskUpdate
from app.services.task_service import TaskService
from app.utils.pagination import calculate_total_pages

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_service(db: AsyncSession = Depends(get_db)) -> TaskService:
    return TaskService(TaskRepository(db), CategoryRepository(db))


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    data: TaskCreate,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
) -> Task:
    return await task_service.create(current_user.id, data)


@router.get("", response_model=PaginatedResponse[TaskResponse])
async def list_tasks(
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    priority: TaskPriority | None = Query(default=None),
    category_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None, min_length=1, max_length=200),
    sort: TaskSortOption = Query(default=TaskSortOption.NEWEST),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
) -> PaginatedResponse:
    # One list endpoint with query-param filters instead of a separate
    # /tasks/search route -- a search term is just another filter, and two
    # endpoints would mean two places to keep the filter/sort/pagination
    # logic in sync.
    items, total = await task_service.list(
        current_user.id,
        status=status_filter,
        priority=priority,
        category_id=category_id,
        search=search,
        sort=sort.value,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=calculate_total_pages(total, page_size),
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
) -> Task:
    return await task_service.get(task_id, current_user.id)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
) -> Task:
    return await task_service.update(task_id, current_user.id, data)


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
) -> Task:
    return await task_service.mark_complete(task_id, current_user.id)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
) -> None:
    await task_service.delete(task_id, current_user.id)
