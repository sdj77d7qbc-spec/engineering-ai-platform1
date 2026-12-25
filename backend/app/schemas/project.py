"""Pydantic schemas for projects."""
from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200, description="Project name")
    client: str = Field("", max_length=200, description="Client / owner")
    description: str = Field("", max_length=2000, description="Short description")


class Project(ProjectCreate):
    # Allow building the response straight from a SQLAlchemy ORM object.
    model_config = ConfigDict(from_attributes=True)

    id: int
