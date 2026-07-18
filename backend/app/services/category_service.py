from uuid import UUID

from app.core.exceptions import ConflictException, NotFoundException
from app.models import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, category_repo: CategoryRepository) -> None:
        self.category_repo = category_repo

    async def create(self, user_id: UUID, data: CategoryCreate) -> Category:
        if await self.category_repo.get_by_name(user_id, data.name) is not None:
            raise ConflictException(
                "A category with this name already exists", error_code="CATEGORY_NAME_TAKEN"
            )
        return await self.category_repo.create(user_id=user_id, **data.model_dump())

    async def list(self, user_id: UUID) -> list[Category]:
        return await self.category_repo.list_for_user(user_id)

    async def get(self, category_id: UUID, user_id: UUID) -> Category:
        category = await self.category_repo.get_by_id(category_id, user_id)
        if category is None:
            # Same response for "doesn't exist" and "belongs to someone
            # else" -- see task_service.get for why.
            raise NotFoundException("Category not found", error_code="CATEGORY_NOT_FOUND")
        return category

    async def update(self, category_id: UUID, user_id: UUID, data: CategoryUpdate) -> Category:
        category = await self.get(category_id, user_id)
        updates = data.model_dump(exclude_unset=True)

        new_name = updates.get("name")
        if new_name is not None and new_name != category.name:
            if await self.category_repo.get_by_name(user_id, new_name) is not None:
                raise ConflictException(
                    "A category with this name already exists", error_code="CATEGORY_NAME_TAKEN"
                )

        return await self.category_repo.update(category, **updates)

    async def delete(self, category_id: UUID, user_id: UUID) -> None:
        category = await self.get(category_id, user_id)
        # Tasks in this category aren't deleted -- the FK is ON DELETE SET
        # NULL (see app/models/task.py), so they become uncategorized.
        await self.category_repo.delete(category)
