"""Project CRUD endpoints.

Backed by a process-local in-memory store for now. Swap the store calls for the
SQLAlchemy session layer (backend.app.database) when persistence is wired up.
"""
from fastapi import APIRouter, HTTPException

from backend.app.schemas.project import Project, ProjectCreate

router = APIRouter()

# Monotonic id counter so ids are never reused after a delete.
_PROJECTS: dict[int, Project] = {}
_next_id = 0


@router.get("", response_model=list[Project])
def list_projects() -> list[Project]:
    return list(_PROJECTS.values())


@router.post("", response_model=Project, status_code=201)
def create_project(payload: ProjectCreate) -> Project:
    global _next_id
    _next_id += 1
    project = Project(id=_next_id, **payload.model_dump())
    _PROJECTS[_next_id] = project
    return project


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: int) -> Project:
    project = _PROJECTS.get(project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int) -> None:
    if _PROJECTS.pop(project_id, None) is None:
        raise HTTPException(status_code=404, detail="Project not found")
