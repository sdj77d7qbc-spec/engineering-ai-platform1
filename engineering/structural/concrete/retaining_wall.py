"""Preliminary structural (RC) design of a cantilever retaining wall.

Derives the design actions in the three cantilever elements — the stem, the toe
and the heel of the base slab — from the Rankine earth pressure and the base
bearing-pressure distribution (reusing the external-stability analysis), then
sizes flexural reinforcement per metre run by reusing the dual-code beam module,
and runs a one-way shear check (ACI 318 or EC2).

Units: m, kN/m³, kPa, MPa, mm; actions per metre run (kN/m, kN·m/m).

Preliminary and simplified. A single overall `load_factor` is applied to the
service actions (it does NOT replace proper ACI/EC2 load combinations); crack
control, deflection, bar spacing/anchorage/curtailment, key/shear-friction,
temperature & shrinkage steel and detailing are excluded. Every output requires
review and sign-off by the responsible engineer.
"""
from __future__ import annotations

import math
from typing import Literal

from pydantic import BaseModel, Field

from engineering.geotechnical.retaining_wall.stability import (
    GAMMA_W,
    RetainingWallInput,
    analyze_retaining_wall,
)
from engineering.structural.concrete.beam import BeamFlexureInput, design_beam_flexure


class RetainingWallRCInput(RetainingWallInput):
    # Section-design parameters (concrete strength here is for RC design, distinct
    # from gamma_concrete_kn_m3 which is the self-weight unit weight).
    fck_mpa: float = Field(30.0, gt=0, description="Concrete strength f'c / fck (MPa)")
    fy_mpa: float = Field(500.0, gt=0, description="Reinforcement yield fy / fyk (MPa)")
    cover_mm: float = Field(50.0, ge=0, description="Clear cover to reinforcement (mm)")
    bar_diameter_mm: float = Field(16.0, gt=0, description="Assumed main bar diameter (mm)")
    design_standard: Literal["ACI318", "EC2"] = Field("ACI318", description="RC design standard")
    load_factor: float = Field(1.6, gt=0, description="Overall factor on service actions")
    gamma_c_rc: float = Field(1.5, gt=0, description="EC2 concrete partial factor (section)")
    gamma_s_rc: float = Field(1.15, gt=0, description="EC2 steel partial factor (section)")


class ElementDesign(BaseModel):
    element: str
    design_moment_knm_per_m: float
    design_shear_kn_per_m: float
    effective_depth_mm: float
    required_as_mm2_per_m: float | None
    shear_capacity_kn_per_m: float
    flexure_ok: bool
    shear_ok: bool
    note: str


class RetainingWallRCResult(BaseModel):
    design_standard: str
    load_factor: float
    bearing_pressure_toe_kpa: float
    bearing_pressure_heel_kpa: float
    stem: ElementDesign
    toe: ElementDesign
    heel: ElementDesign
    adequate: bool
    assumptions: list[str]


def _integrate(load_fn, a: float, b: float, about: float, n: int = 400) -> tuple[float, float]:
    """Midpoint integration of a distributed load over [a, b].

    Returns (shear, moment) where shear = ∫w dx and moment = ∫w·|x−about| dx.
    """
    if b <= a:
        return 0.0, 0.0
    h = (b - a) / n
    shear = 0.0
    moment = 0.0
    for i in range(n):
        x = a + (i + 0.5) * h
        w = load_fn(x)
        shear += w * h
        moment += w * abs(x - about) * h
    return shear, moment


def _shear_capacity_kn(standard: str, fck: float, d_mm: float, as_mm2: float | None,
                       gamma_c: float) -> float:
    """One-way (no shear reinforcement) concrete shear capacity, kN per metre."""
    b = 1000.0
    if standard == "ACI318":
        # φVc = 0.75 · 0.17 · √f'c · b · d  (SI, normalweight λ=1)
        return 0.75 * 0.17 * math.sqrt(fck) * b * d_mm / 1000.0
    # EC2 VRd,c
    k = min(1 + math.sqrt(200.0 / d_mm), 2.0)
    rho = min((as_mm2 or 0.0) / (b * d_mm), 0.02)
    crd_c = 0.18 / gamma_c
    v_rd_c = max(crd_c * k * (100 * rho * fck) ** (1 / 3), 0.035 * k**1.5 * math.sqrt(fck))
    return v_rd_c * b * d_mm / 1000.0


def _design_element(name: str, mu_service: float, vu_service: float, thickness_m: float,
                    x: RetainingWallRCInput) -> ElementDesign:
    d_mm = thickness_m * 1000.0 - x.cover_mm - x.bar_diameter_mm / 2.0
    mu = abs(mu_service) * x.load_factor
    vu = abs(vu_service) * x.load_factor
    as_req: float | None = None
    flexure_ok = True
    note = ""
    if d_mm <= 0:
        flexure_ok = False
        note = "Effective depth is non-positive; increase thickness or reduce cover."
    else:
        try:
            r = design_beam_flexure(
                BeamFlexureInput(
                    b=1000.0, d=d_mm, fc=x.fck_mpa, fy=x.fy_mpa, mu=max(mu, 1e-6),
                    standard=x.design_standard, gamma_c=x.gamma_c_rc, gamma_s=x.gamma_s_rc,
                )
            )
            as_req = r.required_as_mm2
        except ValueError:
            flexure_ok = False
            note = "Section too thin for the design moment; increase thickness."
    cap = _shear_capacity_kn(x.design_standard, x.fck_mpa, max(d_mm, 1.0), as_req, x.gamma_c_rc)
    shear_ok = vu <= cap
    if not note:
        note = "OK" if (flexure_ok and shear_ok) else "Shear capacity exceeded; thicken section."
    return ElementDesign(
        element=name,
        design_moment_knm_per_m=round(mu, 2),
        design_shear_kn_per_m=round(vu, 2),
        effective_depth_mm=round(d_mm, 1),
        required_as_mm2_per_m=round(as_req, 1) if as_req is not None else None,
        shear_capacity_kn_per_m=round(cap, 2),
        flexure_ok=flexure_ok,
        shear_ok=shear_ok,
        note=note,
    )


def design_retaining_wall_rc(x: RetainingWallRCInput) -> RetainingWallRCResult:
    stab = analyze_retaining_wall(x)
    ka = stab.ka
    n_vert = stab.vertical_load_kn
    e = stab.eccentricity_m
    B = x.base_width_m
    tb = x.base_thickness_m
    ts = x.stem_thickness_m
    Lt = x.toe_length_m
    Hs = x.stem_height_m
    gamma = x.gamma_backfill_kn_m3
    gamma_buoy = gamma - GAMMA_W
    hw = x.water_table_height_m
    q = x.surcharge_kpa

    # ----- Base bearing-pressure distribution p(x), x measured from the toe -----
    def p_base(xx: float) -> float:
        if abs(e) <= B / 6:
            return n_vert / B * (1 + 6 * e / B - 12 * e * xx / B**2)
        # Outside the middle third: triangular pressure peaking at the toe.
        x_bar = B / 2 - e
        x_bar = max(x_bar, 1e-6)
        length = 3 * x_bar
        peak = 2 * n_vert / length
        return peak * max(0.0, 1 - xx / length)

    p_toe = p_base(0.0)
    p_heel = p_base(B)

    # ----- Stem: lateral earth + surcharge (+ water) over the stem height -----
    hw_stem = min(max(hw - tb, 0.0), Hs)
    hd = Hs - hw_stem
    stem_parts: list[tuple[float, float]] = [(0.5 * ka * gamma * hd**2, hw_stem + hd / 3)]
    if hw_stem > 0:
        stem_parts.append((ka * gamma * hd * hw_stem, hw_stem / 2))
        stem_parts.append((0.5 * ka * gamma_buoy * hw_stem**2, hw_stem / 3))
        stem_parts.append((0.5 * GAMMA_W * hw_stem**2, hw_stem / 3))
    if q > 0:
        stem_parts.append((ka * q * Hs, Hs / 2))
    v_stem = sum(f for f, _ in stem_parts)
    m_stem = sum(f * arm for f, arm in stem_parts)

    # ----- Toe: net upward (bearing − slab self-weight), cantilever at stem face -----
    self_wt = x.gamma_concrete_kn_m3 * tb

    def w_toe(xx: float) -> float:
        return p_base(xx) - self_wt

    v_toe, m_toe = _integrate(w_toe, 0.0, Lt, about=Lt)

    # ----- Heel: net downward (soil + surcharge + self-weight − bearing) -----
    hw_soil = min(max(hw - tb, 0.0), Hs)
    soil_over_heel = gamma * (Hs - hw_soil) + gamma_buoy * hw_soil
    down = soil_over_heel + q + self_wt
    heel_start = Lt + ts

    def w_heel(xx: float) -> float:
        return down - p_base(xx)

    v_heel, m_heel = _integrate(w_heel, heel_start, B, about=heel_start)

    stem = _design_element("stem", m_stem, v_stem, ts, x)
    toe = _design_element("toe", m_toe, v_toe, tb, x)
    heel = _design_element("heel", m_heel, v_heel, tb, x)

    adequate = all(el.flexure_ok and el.shear_ok for el in (stem, toe, heel))
    std_label = "ACI 318" if x.design_standard == "ACI318" else "EN 1992-1-1"
    return RetainingWallRCResult(
        design_standard=std_label,
        load_factor=x.load_factor,
        bearing_pressure_toe_kpa=round(p_toe, 2),
        bearing_pressure_heel_kpa=round(p_heel, 2),
        stem=stem,
        toe=toe,
        heel=heel,
        adequate=adequate,
        assumptions=[
            f"Flexural steel sized per {std_label} on a 1 m strip (reuses the beam module).",
            f"Design actions = service actions × load_factor = {x.load_factor} "
            "(a single overall factor; NOT a substitute for code load combinations).",
            "Stem designed for active earth + surcharge (+ water) over the stem height; "
            "toe and heel for the net base pressure vs gravity loads.",
            "One-way shear checked at the support face without shear reinforcement "
            "(ACI φVc or EC2 VRd,c); d = thickness − cover − bar/2.",
            "Crack control, deflection, bar spacing/anchorage/curtailment, shear key / "
            "shear-friction, temperature & shrinkage steel and detailing are excluded.",
            "Technical draft — every output requires review and sign-off by the "
            "responsible engineer.",
        ],
    )
