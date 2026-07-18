from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Wraps any list response with paging info, e.g. PaginatedResponse[TaskResponse].
    Chosen over a bare array so the frontend can show "1-20 of 143" without
    a separate count request.
    """

    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int
