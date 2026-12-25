"""Structural design endpoints backed by the engineering library."""
from fastapi import APIRouter, HTTPException

from engineering.structural.concrete.beam import (
    BeamFlexureInput,
    BeamFlexureResult,
    design_beam_flexure,
)
from engineering.structural.steel.tension_member import (
    SteelTensionInput,
    SteelTensionResult,
    design_tension_member,
)

router = APIRouter()


@router.post("/concrete/beam-flexure", response_model=BeamFlexureResult)
def beam_flexure(payload: BeamFlexureInput) -> BeamFlexureResult:
    """Size tension reinforcement for a factored moment (ACI 318 or EC2)."""
    try:
        return design_beam_flexure(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/steel/tension-member", response_model=SteelTensionResult)
def tension_member(payload: SteelTensionInput) -> SteelTensionResult:
    """Tension-member yielding + net-section rupture (AISC 360 or EC3)."""
    return design_tension_member(payload)
