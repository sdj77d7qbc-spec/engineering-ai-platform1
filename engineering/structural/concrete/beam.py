"""Preliminary singly-reinforced rectangular RC beam flexural design.

Dual-code design (ACI 318 and EN 1992-1-1) that solves for the *required*
tension steel for a factored moment, ported from the ENGINEER AI desktop core.

Geometry in mm, stresses in MPa, moments in kN·m. Simplified and preliminary:
singly-reinforced rectangular section, positive bending only; shear, torsion,
deflection, crack control, anchorage, spacing, fire and seismic detailing are
excluded. Verify against the adopted code edition / National Annex and have a
licensed engineer review before use.
"""
from __future__ import annotations

import math
from typing import Literal

from pydantic import BaseModel, Field


class BeamFlexureInput(BaseModel):
    b: float = Field(..., gt=0, description="Section width b (mm)")
    d: float = Field(..., gt=0, description="Effective depth d (mm)")
    fc: float = Field(..., gt=0, description="Concrete strength f'c (ACI) / fck (EC2) (MPa)")
    fy: float = Field(..., gt=0, description="Steel yield fy (ACI) / fyk (EC2) (MPa)")
    mu: float = Field(..., gt=0, description="Factored moment Mu (ACI) / MEd (EC2) (kN·m)")
    standard: Literal["ACI318", "EC2"] = Field("ACI318", description="Design standard")
    # EC2 National-Annex parameters (ignored for ACI).
    gamma_c: float = Field(1.5, gt=0, description="EC2 concrete partial factor γc")
    gamma_s: float = Field(1.15, gt=0, description="EC2 steel partial factor γs")
    alpha_cc: float = Field(0.85, gt=0, description="EC2 long-term factor αcc")
    lambda_ec2: float = Field(0.8, gt=0, le=1, description="EC2 stress-block depth factor λ")
    eta_ec2: float = Field(1.0, gt=0, le=1, description="EC2 stress-block strength factor η")


class BeamFlexureResult(BaseModel):
    standard: str
    required_as_mm2: float
    provided_as_mm2: float
    nominal_moment_knm: float
    design_moment_knm: float
    demand_moment_knm: float
    utilization: float
    neutral_axis_mm: float
    tensile_strain: float | None
    status: str
    assumptions: list[str]


def design_beam_flexure(data: BeamFlexureInput) -> BeamFlexureResult:
    """Size tension reinforcement for the factored moment. Raises ValueError if
    the demand exceeds the simplified section's search capacity."""
    if data.standard == "ACI318":
        return _aci(data)
    return _ec2(data)


def _aci(x: BeamFlexureInput) -> BeamFlexureResult:
    b, d, fc, fy = x.b, x.d, x.fc, x.fy
    beta1 = max(0.65, min(0.85, 0.85 - 0.05 * max(fc - 28.0, 0.0) / 7.0))
    es = 200000.0
    eps_y = fy / es
    mu_nmm = x.mu * 1e6

    def state(as_mm2: float) -> tuple[float, float, float, float, float]:
        a = as_mm2 * fy / (0.85 * fc * b)
        c = a / beta1
        eps_t = 0.003 * (d - c) / c if c > 0 else float("inf")
        mn = as_mm2 * fy * (d - a / 2.0)
        if eps_t <= eps_y:
            phi = 0.65
        elif eps_t >= 0.005:
            phi = 0.90
        else:
            phi = 0.65 + (eps_t - eps_y) * (0.25 / (0.005 - eps_y))
        return a, c, eps_t, mn, phi

    lo, hi = 1e-9, 0.85 * fc * b * beta1 * d / fy * 0.999
    if state(hi)[3] <= 0 or state(hi)[4] * state(hi)[3] < mu_nmm:
        raise ValueError(
            "Demand exceeds the simplified section's search capacity; "
            "increase section size or use a full code design"
        )
    for _ in range(100):
        mid = (lo + hi) / 2
        if state(mid)[4] * state(mid)[3] >= mu_nmm:
            hi = mid
        else:
            lo = mid
    as_req = hi
    as_min = max(0.25 * math.sqrt(fc) / fy, 1.4 / fy) * b * d
    as_prov = max(as_req, as_min)
    a, c, eps_t, mn, phi = state(as_prov)
    md = phi * mn / 1e6
    return BeamFlexureResult(
        standard="ACI 318 simplified flexure",
        required_as_mm2=round(as_req, 2),
        provided_as_mm2=round(as_prov, 2),
        nominal_moment_knm=round(mn / 1e6, 2),
        design_moment_knm=round(md, 2),
        demand_moment_knm=x.mu,
        utilization=round(x.mu / md, 3),
        neutral_axis_mm=round(c, 2),
        tensile_strain=round(eps_t, 5),
        status="PASS" if md >= x.mu - 1e-8 else "FAIL",
        assumptions=[
            "Singly reinforced rectangular section; positive bending only.",
            "Whitney stress block; β1 per simplified ACI expression.",
            "φ based on net tensile strain; Es = 200,000 MPa.",
            "Minimum reinforcement included; shear, torsion, development, "
            "spacing, seismic and detailing checks excluded.",
            "Confirm governing ACI edition and all project-specific amendments.",
        ],
    )


def _ec2(x: BeamFlexureInput) -> BeamFlexureResult:
    b, d, fck, fyk = x.b, x.d, x.fc, x.fy
    fcd = x.alpha_cc * fck / x.gamma_c
    fyd = fyk / x.gamma_s
    lam, eta = x.lambda_ec2, x.eta_ec2
    mu = x.mu * 1e6
    # M = η·fcd·b·λ·x·(d − 0.5·λ·x); solve for the neutral-axis depth x.
    aa = eta * fcd * b * lam
    disc = d * d - 2 * lam * mu / aa
    if disc < 0:
        raise ValueError(
            "Demand exceeds simplified EC2 rectangular-block capacity; "
            "increase section size"
        )
    neutral = (d - math.sqrt(disc)) / lam
    compression = eta * fcd * b * lam * neutral
    as_req = compression / fyd
    # EC2 2004 minimum longitudinal tension reinforcement.
    if fck <= 50:
        fctm = 0.3 * fck ** (2 / 3)
    else:
        fctm = 2.12 * math.log(1 + (fck + 8) / 10)
    as_min = max(0.26 * fctm / fyk, 0.0013) * b * d
    as_prov = max(as_req, as_min)
    neutral_prov = as_prov * fyd / (eta * fcd * b * lam)
    mrd = eta * fcd * b * lam * neutral_prov * (d - 0.5 * lam * neutral_prov) / 1e6
    return BeamFlexureResult(
        standard="EN 1992-1-1 simplified flexure",
        required_as_mm2=round(as_req, 2),
        provided_as_mm2=round(as_prov, 2),
        nominal_moment_knm=round(mrd, 2),
        design_moment_knm=round(mrd, 2),
        demand_moment_knm=x.mu,
        utilization=round(x.mu / mrd, 3),
        neutral_axis_mm=round(neutral_prov, 2),
        tensile_strain=None,
        status="PASS" if mrd >= x.mu - 1e-8 else "FAIL",
        assumptions=[
            "Singly reinforced rectangular section with EC2 rectangular compression block.",
            f"National Annex parameters assumed: αcc={x.alpha_cc}, γc={x.gamma_c}, γs={x.gamma_s}.",
            f"λ={lam}, η={eta}; confirm applicability for concrete strength and National Annex.",
            "Minimum reinforcement estimated using the EC2 2004 fctm expression.",
            "Shear, torsion, crack width, deflection, anchorage, spacing, fire and "
            "detailing excluded.",
        ],
    )
