"""Steel tension member capacity (AISC 360, LRFD) — simplified yielding limit."""
from __future__ import annotations


def design_tensile_strength_yielding(ag_mm2: float, fy_mpa: float, phi: float = 0.9) -> float:
    """φPn for tensile yielding of the gross section (kN). φ = 0.90."""
    pn = fy_mpa * ag_mm2 / 1000.0  # N -> kN
    return phi * pn
