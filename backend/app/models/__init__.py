"""ORM models package.

Importing this package registers all models on ``Base.metadata`` so that
Alembic autogenerate and ``create_all`` can see them.
"""
from backend.app.models.project import Project

__all__ = ["Project"]
