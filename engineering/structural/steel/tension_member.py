"""Preliminary concentric steel tension-member resistance checks.

Gross-section yielding and net-section rupture only, for AISC 360 (LRFD) or
EN 1993-1-1. Ported from the ENGINEER AI desktop core. Areas in mm², stresses
in MPa, resistances in kN. Block shear, connection design, fatigue, slenderness
and local effects are excluded — verify against the adopted code.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class SteelTensionInput(BaseModel):
    gross_area_mm2: float = Field(..., gt=0, description="Gross cross-sectional area Ag (mm²)")
    net_area_mm2: float = Field(..., gt=0, description="Net cross-sectional area An (mm²)")
    fy: float = Field(..., gt=0, description="Yield strength Fy / fy (MPa)")
    fu: float = Field(..., gt=0, description="Ultimate strength Fu / fu (MPa)")
    standard: Literal["AISC360", "EC3"] = Field("AISC360", description="Design standard")
    pu: float = Field(0.0, ge=0, description="Factored tensile demand Pu / NEd (kN)")
    gamma_m0: float = Field(1.0, gt=0, description="EC3 partial factor γM0 (yielding)")
    gamma_m2: float = Field(1.25, gt=0, description="EC3 partial factor γM2 (rupture)")
    u_factor: float = Field(1.0, gt=0, le=1, description="AISC shear-lag factor U")

    @model_validator(mode="after")
    def _net_not_more_than_gross(self) -> SteelTensionInput:
        if self.net_area_mm2 > self.gross_area_mm2:
            raise ValueError("net_area_mm2 cannot exceed gross_area_mm2")
        return self


class SteelTensionResult(BaseModel):
    standard: str
    gross_yield_kn: float
    net_rupture_kn: float
    design_resistance_kn: float
    governing_mode: str
    utilization: float | None
    adequate: bool
    assumptions: list[str]


def design_tension_member(x: SteelTensionInput) -> SteelTensionResult:
    if x.standard == "AISC360":
        yield_cap = 0.90 * x.fy * x.gross_area_mm2 / 1000
        rupture_cap = 0.75 * x.fu * x.net_area_mm2 * x.u_factor / 1000
        label = "AISC 360 LRFD (yielding and rupture only)"
    else:  # EC3
        yield_cap = x.fy * x.gross_area_mm2 / x.gamma_m0 / 1000
        rupture_cap = 0.9 * x.fu * x.net_area_mm2 / x.gamma_m2 / 1000
        label = "EN 1993-1-1 tension resistance (yielding and rupture only)"
    governing = min(yield_cap, rupture_cap)
    utilization = x.pu / governing if x.pu > 0 else None
    adequate = x.pu <= governing if x.pu > 0 else True
    return SteelTensionResult(
        standard=label,
        gross_yield_kn=round(yield_cap, 2),
        net_rupture_kn=round(rupture_cap, 2),
        design_resistance_kn=round(governing, 2),
        governing_mode="gross yielding" if yield_cap <= rupture_cap else "net-section rupture",
        utilization=round(utilization, 3) if utilization is not None else None,
        adequate=adequate,
        assumptions=[
            "Concentric axial tension only.",
            "AISC shear-lag factor U is user-supplied; the default 1.0 is not "
            "universally applicable.",
            "Block shear, connection design, fatigue, slenderness, local effects "
            "and detailing excluded.",
            "Confirm applicable edition, material specification and National Annex.",
        ],
    )
