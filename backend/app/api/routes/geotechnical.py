"""Geotechnical design endpoints backed by the engineering library."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from engineering.geotechnical.retaining_wall.stability import check_stability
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
# Retaining-wall global stability (overturning + sliding)
# --------------------------------------------------------------------------- #
class RetainingWallInput(BaseModel):
    resisting_moment: float = Field(..., gt=0, description="Resisting moment (kN·m/m)")
    overturning_moment: float = Field(..., gt=0, description="Overturning moment (kN·m/m)")
    resisting_force: float = Field(..., gt=0, description="Resisting (friction) force (kN/m)")
    driving_force: float = Field(..., gt=0, description="Driving (active) force (kN/m)")
    fs_ot_min: float = Field(2.0, gt=0, description="Min FS against overturning")
    fs_sl_min: float = Field(1.5, gt=0, description="Min FS against sliding")


class RetainingWallResponse(BaseModel):
    fs_overturning: float = Field(..., description="Factor of safety against overturning")
    fs_sliding: float = Field(..., description="Factor of safety against sliding")
    ok_overturning: bool
    ok_sliding: bool
    adequate: bool = Field(..., description="Both overturning and sliding satisfied")


@router.post("/retaining-wall/stability", response_model=RetainingWallResponse)
def retaining_wall(payload: RetainingWallInput) -> RetainingWallResponse:
    r = check_stability(
        payload.resisting_moment,
        payload.overturning_moment,
        payload.resisting_force,
        payload.driving_force,
        payload.fs_ot_min,
        payload.fs_sl_min,
    )
    return RetainingWallResponse(
        fs_overturning=round(r.fs_overturning, 2),
        fs_sliding=round(r.fs_sliding, 2),
        ok_overturning=r.ok_overturning,
        ok_sliding=r.ok_sliding,
        adequate=r.ok_overturning and r.ok_sliding,
    )
