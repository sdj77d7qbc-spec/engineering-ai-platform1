"""Drained effective-stress Terzaghi strip-footing bearing capacity.

Ported from the ENGINEER AI desktop core. Simplified preliminary model:
horizontal ground, vertical concentric load, strip footing, homogeneous soil,
no groundwater correction and no shape / depth / inclination factors.
Units: m, kN/m³, kPa, degrees.

Convention note: uses the Terzaghi values Nc = 5.7 at φ'=0 and
Nγ = 1.5·(Nq−1)·tan φ'. (This differs from the Vesić Nγ = 2·(Nq+1)·tan φ' and
Nc = 5.14 used in the earlier web stub.)
"""
from __future__ import annotations

import math

from pydantic import BaseModel, Field


class StripFootingInput(BaseModel):
    width_m: float = Field(..., gt=0, description="Footing width B (m)")
    embedment_m: float = Field(0.0, ge=0, description="Founding depth Df (m)")
    gamma_kn_m3: float = Field(..., gt=0, description="Soil unit weight γ (kN/m³)")
    c_effective_kpa: float = Field(0.0, ge=0, description="Effective cohesion c' (kPa)")
    phi_effective_deg: float = Field(
        ..., ge=0, lt=50, description="Effective friction angle φ' (degrees)"
    )
    factor_of_safety: float = Field(3.0, gt=0, description="Factor of safety")
    applied_kpa: float = Field(0.0, ge=0, description="Applied bearing pressure (kPa)")


class StripFootingResult(BaseModel):
    method: str
    nc: float
    nq: float
    ngamma: float
    surcharge_kpa: float
    ultimate_gross_kpa: float
    allowable_gross_kpa: float
    factor_of_safety: float
    adequate: bool
    assumptions: list[str]


def terzaghi_strip_footing(x: StripFootingInput) -> StripFootingResult:
    phi = math.radians(x.phi_effective_deg)
    if abs(phi) < 1e-12:
        nq, nc, ngamma = 1.0, 5.7, 0.0
    else:
        nq = math.exp(math.pi * math.tan(phi)) * math.tan(math.radians(45) + phi / 2) ** 2
        nc = (nq - 1) / math.tan(phi)
        ngamma = 1.5 * (nq - 1) * math.tan(phi)  # common Terzaghi Nγ approximation
    surcharge = x.gamma_kn_m3 * x.embedment_m
    qult = (
        x.c_effective_kpa * nc
        + surcharge * nq
        + 0.5 * x.gamma_kn_m3 * x.width_m * ngamma
    )
    qallow = qult / x.factor_of_safety
    adequate = x.applied_kpa <= qallow if x.applied_kpa > 0 else True
    return StripFootingResult(
        method="Terzaghi drained effective-stress strip footing (simplified)",
        nc=round(nc, 3),
        nq=round(nq, 3),
        ngamma=round(ngamma, 3),
        surcharge_kpa=round(surcharge, 2),
        ultimate_gross_kpa=round(qult, 2),
        allowable_gross_kpa=round(qallow, 2),
        factor_of_safety=x.factor_of_safety,
        adequate=adequate,
        assumptions=[
            "Drained effective-stress parameters c' and φ'.",
            "Homogeneous soil and strip footing.",
            "No groundwater correction; apply effective unit weight / water-table "
            "corrections where required.",
            "No shape, depth, load inclination, eccentricity, sloping ground, "
            "layered soil or seismic corrections.",
            "Nγ uses a common Terzaghi approximation; verify the factor convention "
            "against the selected reference.",
            "Settlement, overall stability, basal heave and structural footing "
            "design are separate checks.",
        ],
    )
