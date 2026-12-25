"""Geotechnical design endpoints backed by the engineering library."""
from fastapi import APIRouter

from engineering.geotechnical.retaining_wall.stability import (
    RetainingWallInput,
    RetainingWallResult,
    analyze_retaining_wall,
)
from engineering.geotechnical.soil.bearing_capacity import (
    StripFootingInput,
    StripFootingResult,
    terzaghi_strip_footing,
)

router = APIRouter()


# --------------------------------------------------------------------------- #
# Shallow-foundation bearing capacity (Terzaghi strip footing)
# --------------------------------------------------------------------------- #
@router.post("/soil/bearing-capacity", response_model=StripFootingResult)
def bearing_capacity(payload: StripFootingInput) -> StripFootingResult:
    return terzaghi_strip_footing(payload)


# --------------------------------------------------------------------------- #
# Retaining-wall external stability (overturning + sliding + bearing)
# --------------------------------------------------------------------------- #
@router.post("/retaining-wall/stability", response_model=RetainingWallResult)
def retaining_wall(payload: RetainingWallInput) -> RetainingWallResult:
    return analyze_retaining_wall(payload)
