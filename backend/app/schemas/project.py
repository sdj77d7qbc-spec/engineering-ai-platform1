"""Pydantic schemas for projects."""
from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str
    client: str = ""
    description: str = ""


class Project(ProjectCreate):
    id: int
