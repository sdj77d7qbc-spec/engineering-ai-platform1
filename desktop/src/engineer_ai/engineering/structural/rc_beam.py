"""Preliminary singly-reinforced rectangular RC beam flexural design.

All geometry in mm, stresses in MPa, and moment in kN*m. This is a
transparent educational/preliminary module, not a complete code design.
"""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class RCBeamInput:
    b_mm: float
    d_mm: float
    fc_mpa: float
    fy_mpa: float
    mu_knm: float
    standard: str = "ACI318"
    gamma_c: float = 1.5
    gamma_s: float = 1.15
    alpha_cc: float = 0.85
    lambda_ec2: float = 0.8
    eta_ec2: float = 1.0

@dataclass(frozen=True)
class RCBeamResult:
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
    assumptions: tuple[str, ...]


def _positive(name: str, value: float) -> None:
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive number")


def design_rectangular_beam(data: RCBeamInput) -> RCBeamResult:
    for name in ("b_mm", "d_mm", "fc_mpa", "fy_mpa", "mu_knm"):
        _positive(name, getattr(data, name))
    if data.d_mm <= 0 or data.b_mm <= 0:
        raise ValueError("Section dimensions must be positive")
    if data.standard.upper() == "ACI318":
        return _aci(data)
    if data.standard.upper() in {"EC2", "EN1992", "EUROCODE2"}:
        return _ec2(data)
    raise ValueError("standard must be 'ACI318' or 'EC2'")


def _aci(x: RCBeamInput) -> RCBeamResult:
    b, d, fc, fy = x.b_mm, x.d_mm, x.fc_mpa, x.fy_mpa
    beta1 = max(0.65, min(0.85, 0.85 - 0.05 * max(fc - 28.0, 0.0) / 7.0))
    es = 200000.0
    eps_y = fy / es
    mu_nmm = x.mu_knm * 1e6
    # Solve phi(As)*Mn(As) >= Mu by monotonic bisection.
    def state(as_mm2: float):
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
        raise ValueError("Demand exceeds the simplified section's search capacity; increase section size or use a full code design")
    for _ in range(100):
        mid = (lo + hi) / 2
        if state(mid)[4] * state(mid)[3] >= mu_nmm:
            hi = mid
        else:
            lo = mid
    as_req = hi
    a, c, eps_t, mn, phi = state(as_req)
    as_min = max(0.25 * math.sqrt(fc) / fy, 1.4 / fy) * b * d
    as_prov = max(as_req, as_min)
    a, c, eps_t, mn, phi = state(as_prov)
    md = phi * mn / 1e6
    return RCBeamResult("ACI 318 simplified flexure", as_req, as_prov, mn/1e6, md,
        x.mu_knm, x.mu_knm/md, c, eps_t, "PASS" if md >= x.mu_knm - 1e-8 else "FAIL",
        ("Singly reinforced rectangular section; positive bending only.",
         "Whitney stress block; beta1 per simplified ACI expression.",
         "phi based on tensile strain; Es = 200,000 MPa.",
         "Minimum reinforcement included; shear, torsion, development, spacing, seismic and detailing checks excluded.",
         "Confirm governing ACI edition and all project-specific amendments."))


def _ec2(x: RCBeamInput) -> RCBeamResult:
    b, d, fck, fyk = x.b_mm, x.d_mm, x.fc_mpa, x.fy_mpa
    fcd = x.alpha_cc * fck / x.gamma_c
    fyd = fyk / x.gamma_s
    lam, eta = x.lambda_ec2, x.eta_ec2
    if not (0 < lam <= 1 and 0 < eta <= 1):
        raise ValueError("EC2 lambda and eta must be in (0, 1]")
    mu = x.mu_knm * 1e6
    # M = eta*fcd*b*lambda*x*(d - 0.5*lambda*x); solve for x.
    aa = eta*fcd*b*lam
    disc = d*d - 2*lam*mu/aa
    if disc < 0:
        raise ValueError("Demand exceeds simplified EC2 rectangular-block capacity; increase section size")
    neutral = (d - math.sqrt(disc)) / lam
    compression = eta*fcd*b*lam*neutral
    as_req = compression/fyd
    # EC2 2004 minimum longitudinal tension reinforcement; fctm estimate by fck range.
    if fck <= 50:
        fctm = 0.3 * fck**(2/3)
    else:
        fctm = 2.12 * math.log(1 + (fck + 8)/10)
    as_min = max(0.26*fctm/fyk, 0.0013)*b*d
    as_prov = max(as_req, as_min)
    neutral_prov = as_prov*fyd/(eta*fcd*b*lam)
    mrd = eta*fcd*b*lam*neutral_prov*(d-0.5*lam*neutral_prov)/1e6
    return RCBeamResult("EN 1992-1-1 simplified flexure", as_req, as_prov, mrd, mrd,
        x.mu_knm, x.mu_knm/mrd, neutral_prov, None, "PASS" if mrd >= x.mu_knm - 1e-8 else "FAIL",
        ("Singly reinforced rectangular section with EC2 rectangular compression block.",
         f"National Annex parameters assumed: alpha_cc={x.alpha_cc}, gamma_c={x.gamma_c}, gamma_s={x.gamma_s}.",
         f"lambda={lam}, eta={eta}; confirm applicability for concrete strength and National Annex.",
         "Minimum reinforcement estimated using EC2 2004 fctm expression.",
         "Shear, torsion, crack width, deflection, anchorage, spacing, fire and detailing excluded."))
