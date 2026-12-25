"""Preliminary concentric steel tension-member resistance checks."""
from dataclasses import dataclass

@dataclass(frozen=True)
class SteelTensionInput:
    gross_area_mm2: float
    net_area_mm2: float
    fy_mpa: float
    fu_mpa: float
    standard: str = "AISC360"
    gamma_m0: float = 1.0
    gamma_m2: float = 1.25
    u_factor: float = 1.0


def design_tension_member(x: SteelTensionInput) -> dict:
    for n in ("gross_area_mm2", "net_area_mm2", "fy_mpa", "fu_mpa"):
        if getattr(x, n) <= 0:
            raise ValueError(f"{n} must be positive")
    if x.net_area_mm2 > x.gross_area_mm2:
        raise ValueError("Net area cannot exceed gross area")
    std=x.standard.upper()
    if std == "AISC360":
        yield_cap=0.90*x.fy_mpa*x.gross_area_mm2/1000
        rupture_cap=0.75*x.fu_mpa*x.net_area_mm2*x.u_factor/1000
        label="AISC 360 LRFD (yielding and rupture only)"
    elif std in {"EC3", "EN1993"}:
        yield_cap=x.fy_mpa*x.gross_area_mm2/x.gamma_m0/1000
        rupture_cap=0.9*x.fu_mpa*x.net_area_mm2/x.gamma_m2/1000
        label="EN 1993-1-1 tension resistance (yielding and rupture only)"
    else:
        raise ValueError("standard must be AISC360 or EC3")
    governing=min(yield_cap,rupture_cap)
    return {"standard":label,"gross_yield_kN":yield_cap,"net_rupture_kN":rupture_cap,
            "design_resistance_kN":governing,"governing_mode":"gross yielding" if yield_cap<=rupture_cap else "net-section rupture",
            "assumptions":["Concentric axial tension only.","AISC U-factor is user-supplied; default 1.0 is not universally applicable.",
             "Block shear, connection design, fatigue, slenderness, local effects and detailing excluded.",
             "Confirm applicable edition, material specification and National Annex."]}
