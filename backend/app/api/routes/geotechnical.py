"""Geotechnical design endpoints backed by the engineering library."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from engineering.geotechnical.retaining_wall.stability import check_stability
from engineering.geotechnical.soil.bearing_capacity import bearing_factors_phi, terzaghi_qult

router = APIRouter()


# --------------------------------------------------------------------------- #
# Shallow-foundation bearing capacity (Terzaghi)
# --------------------------------------------------------------------------- #
class BearingCapacityInput(BaseModel):
    c: float = Field(..., ge=0, description="Cohesion c (kPa)")
    surcharge: float = Field(..., ge=0, description="Surcharge q = γ·Df (kPa)")
    gamma: float = Field(..., gt=0, description="Soil unit weight γ (kN/m³)")
    b: float = Field(..., gt=0, description="Footing width B (m)")
    phi_deg: float = Field(..., ge=0, le=50, description="Friction angle φ (degrees)")
    fs: float = Field(3.0, gt=0, description="Factor of safety")
    applied: float = Field(0.0, ge=0, description="Applied bearing pressure (kPa)")


class BearingCapacityResponse(BaseModel):
    nq: float = Field(..., description="Bearing-capacity factor Nq")
    nc: float = Field(..., description="Bearing-capacity factor Nc")
    ngamma: float = Field(..., description="Bearing-capacity factor Nγ")
    q_ult_kpa: float = Field(..., description="Ultimate bearing capacity (kPa)")
    q_allow_kpa: float = Field(..., description="Allowable bearing capacity q_ult/FS (kPa)")
    adequate: bool = Field(..., description="Applied ≤ allowable (True if no load given)")


@router.post("/soil/bearing-capacity", response_model=BearingCapacityResponse)
def bearing_capacity(payload: BearingCapacityInput) -> BearingCapacityResponse:
    nq, nc, ngamma = bearing_factors_phi(payload.phi_deg)
    q_ult = terzaghi_qult(payload.c, payload.surcharge, payload.gamma, payload.b, nc, nq, ngamma)
    q_allow = q_ult / payload.fs
    adequate = payload.applied <= q_allow if payload.applied > 0 else True
    return BearingCapacityResponse(
        nq=round(nq, 2),
        nc=round(nc, 2),
        ngamma=round(ngamma, 2),
        q_ult_kpa=round(q_ult, 1),
        q_allow_kpa=round(q_allow, 1),
        adequate=adequate,
    )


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
