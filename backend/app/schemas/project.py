"""Pydantic schemas for projects."""
from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200, description="Project name")
    client: str = Field("", max_length=200, description="Client / owner")
    description: str = Field("", max_length=2000, description="Short description")


class Project(ProjectCreate):
    id: int
