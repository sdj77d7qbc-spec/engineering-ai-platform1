"""Drained effective-stress Terzaghi strip-footing bearing capacity.

Simplified preliminary model: horizontal ground, vertical concentric load,
strip footing, homogeneous soil, no groundwater correction or shape/depth/
inclination factors. Units: kN, m, kPa, degrees.
"""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class StripFootingInput:
    width_m: float
    embedment_m: float
    gamma_kN_m3: float
    c_effective_kpa: float
    phi_effective_deg: float
    factor_of_safety: float = 3.0


def terzaghi_strip_footing(x: StripFootingInput) -> dict:
    for name in ("width_m","gamma_kN_m3","factor_of_safety"):
        if getattr(x,name)<=0: raise ValueError(f"{name} must be positive")
    if x.embedment_m<0 or x.c_effective_kpa<0 or not 0<=x.phi_effective_deg<50:
        raise ValueError("Require embedment >= 0, c' >= 0 and 0 <= phi' < 50 degrees")
    phi=math.radians(x.phi_effective_deg)
    if abs(phi)<1e-12:
        nq, nc, ngamma = 1.0, 5.7, 0.0
    else:
        nq=math.exp(math.pi*math.tan(phi))*math.tan(math.radians(45)+phi/2)**2
        nc=(nq-1)/math.tan(phi)
        ngamma=1.5*(nq-1)*math.tan(phi)  # Common Terzaghi N_gamma approximation.
    surcharge=x.gamma_kN_m3*x.embedment_m
    qult=x.c_effective_kpa*nc+surcharge*nq+0.5*x.gamma_kN_m3*x.width_m*ngamma
    qallow=qult/x.factor_of_safety
    return {"method":"Terzaghi drained effective-stress strip footing (simplified)",
        "Nc":nc,"Nq":nq,"Ngamma":ngamma,"surcharge_kpa":surcharge,
        "ultimate_gross_kpa":qult,"allowable_gross_kpa":qallow,
        "factor_of_safety":x.factor_of_safety,
        "assumptions":["Drained effective-stress parameters c' and phi'.","Homogeneous soil and strip footing.",
         "No groundwater correction; use effective unit weight and water table corrections where required.",
         "No shape, depth, load inclination, eccentricity, sloping ground, layered soil or seismic corrections.",
         "Ngamma uses a common Terzaghi approximation; verify the factor convention against the selected reference.",
         "Settlement, overall stability, basal heave and structural footing design are separate checks."]}
