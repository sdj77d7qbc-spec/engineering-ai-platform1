"""Top-level API router aggregating feature routers."""
from fastapi import APIRouter

from backend.app.api.routes import projects, structural

api_router = APIRouter()
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(structural.router, prefix="/structural", tags=["structural"])
