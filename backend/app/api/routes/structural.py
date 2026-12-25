"""Structural design endpoints backed by the engineering library."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from engineering.structural.concrete.beam import BeamFlexureInput, design_beam_flexure
from engineering.structural.steel.tension_member import design_tensile_strength_yielding

router = APIRouter()


# --------------------------------------------------------------------------- #
# Reinforced-concrete beam flexure (ACI 318)
# --------------------------------------------------------------------------- #
class BeamFlexureResponse(BaseModel):
    phi_mn_kn_m: float = Field(..., description="Design flexural strength φMn (kN·m)")
    a_mm: float = Field(..., description="Depth of equivalent stress block a (mm)")
    adequate: bool = Field(..., description="φMn ≥ Mu")


@router.post("/concrete/beam-flexure", response_model=BeamFlexureResponse)
def beam_flexure(payload: BeamFlexureInput) -> BeamFlexureResponse:
    result = design_beam_flexure(payload)
    return BeamFlexureResponse(
        phi_mn_kn_m=round(result.phi_mn, 2),
        a_mm=round(result.a, 2),
        adequate=result.adequate,
    )


# --------------------------------------------------------------------------- #
# Steel tension member — gross-section yielding (AISC 360, LRFD)
# --------------------------------------------------------------------------- #
class TensionMemberInput(BaseModel):
    ag: float = Field(..., gt=0, description="Gross cross-sectional area Ag (mm²)")
    fy: float = Field(..., gt=0, description="Yield strength Fy (MPa)")
    pu: float = Field(0.0, ge=0, description="Factored tensile load Pu (kN)")
    phi: float = Field(0.9, gt=0, le=1, description="Resistance factor φ")


class TensionMemberResponse(BaseModel):
    phi_pn_kn: float = Field(..., description="Design tensile strength φPn (kN)")
    adequate: bool = Field(..., description="φPn ≥ Pu")


@router.post("/steel/tension-member", response_model=TensionMemberResponse)
def tension_member(payload: TensionMemberInput) -> TensionMemberResponse:
    phi_pn = design_tensile_strength_yielding(payload.ag, payload.fy, payload.phi)
    return TensionMemberResponse(
        phi_pn_kn=round(phi_pn, 2),
        adequate=phi_pn >= payload.pu,
    )
