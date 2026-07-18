from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, *, user_id: UUID, **fields) -> Category:
        category = Category(user_id=user_id, **fields)
        self.session.add(category)
        await self.session.flush()
        return category

    async def get_by_id(self, category_id: UUID, user_id: UUID) -> Category | None:
        result = await self.session.execute(
            select(Category).where(Category.id == category_id, Category.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, user_id: UUID, name: str) -> Category | None:
        result = await self.session.execute(
            select(Category).where(Category.user_id == user_id, Category.name == name)
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, user_id: UUID) -> list[Category]:
        result = await self.session.execute(
            select(Category).where(Category.user_id == user_id).order_by(Category.name)
        )
        return list(result.scalars().all())

    async def update(self, category: Category, **fields) -> Category:
        for key, value in fields.items():
            setattr(category, key, value)
        await self.session.flush()
        return category

    async def delete(self, category: Category) -> None:
        await self.session.delete(category)
        await self.session.flush()
