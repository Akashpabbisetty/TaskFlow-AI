from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column


class TimestampMixin:
    """Adds created_at/updated_at to any model that inherits it.

    Both are set by the database, not the application -- server_default and
    onupdate run as part of the SQL itself, so they're correct even if a row
    is touched outside this codebase (a migration script, psql, etc.).

    eager_defaults=True makes SQLAlchemy fetch these DB-computed values via
    RETURNING immediately after INSERT/UPDATE, instead of marking them
    "expired" for lazy refresh on next access. Without this, code that reads
    updated_at synchronously after a flush (e.g. Pydantic's model_validate)
    crashes with MissingGreenlet, because a lazy refresh needs an async
    query and Pydantic isn't calling into SQLAlchemy's async machinery.
    """

    __mapper_args__ = {"eager_defaults": True}

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
