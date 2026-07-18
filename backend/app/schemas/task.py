import uuid
from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from app.models import TaskPriority, TaskStatus


class TaskSortOption(str, Enum):
    NEWEST = "newest"
    OLDEST = "oldest"
    DUE_DATE = "due_date"
    PRIORITY = "priority"
    ALPHABETICAL = "alphabetical"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: date | None = None
    category_id: uuid.UUID | None = None
    # status is deliberately not settable on create -- every task starts
    # PENDING (the model default). Changing status is what PATCH and
    # /complete are for.


class TaskUpdate(BaseModel):
    """All fields optional -- callers send only what they're changing.
    exclude_unset=True in the service is what makes "not sent" different
    from "sent as null" (e.g. clearing category_id requires sending it
    explicitly as null, not omitting it).
    """

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: date | None = None
    category_id: uuid.UUID | None = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: date | None
    completed_at: datetime | None
    category_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime
