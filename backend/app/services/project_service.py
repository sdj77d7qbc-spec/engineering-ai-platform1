"""Business logic for projects (stub)."""
from __future__ import annotations

from backend.app.schemas.project import Project, ProjectCreate


def create_project(payload: ProjectCreate, next_id: int) -> Project:
    return Project(id=next_id, **payload.model_dump())
