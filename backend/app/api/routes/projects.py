"""Project CRUD endpoints (stub)."""
from fastapi import APIRouter

from backend.app.schemas.project import Project, ProjectCreate

router = APIRouter()

_FAKE_DB: list[Project] = []


@router.get("", response_model=list[Project])
def list_projects() -> list[Project]:
    return _FAKE_DB


@router.post("", response_model=Project, status_code=201)
def create_project(payload: ProjectCreate) -> Project:
    project = Project(id=len(_FAKE_DB) + 1, **payload.model_dump())
    _FAKE_DB.append(project)
    return project
