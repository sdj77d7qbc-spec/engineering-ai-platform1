"""Structural design endpoints backed by the engineering library."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from engineering.structural.concrete.beam import BeamFlexureInput, design_beam_flexure

router = APIRouter()


class BeamFlexureResponse(BaseModel):
    phi_mn_kn_m: float = Field(..., description="Design flexural strength φMn (kN·m)")
    adequate: bool


@router.post("/concrete/beam-flexure", response_model=BeamFlexureResponse)
def beam_flexure(payload: BeamFlexureInput) -> BeamFlexureResponse:
    result = design_beam_flexure(payload)
    return BeamFlexureResponse(phi_mn_kn_m=result.phi_mn, adequate=result.adequate)
