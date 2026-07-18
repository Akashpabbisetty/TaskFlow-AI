"""SQLAlchemy ORM models -- table definitions for User, Task, and
Category. The only layer that maps directly onto PostgreSQL tables.

Importing the model classes here (not just defining them in their own
files) is what makes them register on Base.metadata, which is what Alembic
autogenerate compares the database against. Anything imported only from
inside a function, or never imported at all, is invisible to autogenerate.
"""

from app.models.category import Category
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User

__all__ = ["User", "Category", "Task", "TaskStatus", "TaskPriority"]
