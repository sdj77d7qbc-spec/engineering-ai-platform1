"""Preliminary cantilever / gravity retaining-wall stability analysis.

Rankine active earth pressure on the vertical plane through the heel
(horizontal backfill, vertical virtual back face), with checks against the
three external failure mechanisms: overturning, sliding and bearing /
eccentricity. Optional uniform surcharge and a static water table.

Units: m, kN/m³, kPa, degrees; forces per metre run (kN/m), moments (kN·m/m).

Simplified and preliminary. Passive resistance in front of the toe is
conservatively neglected; seismic action, wall–soil adhesion on the virtual
back, inclined backfill, layered soil, global (slope) stability, settlement and
all structural (stem/base RC) design are NOT included. Every output requires
review and sign-off by the responsible engineer.
"""
from __future__ import annotations

import math

from pydantic import BaseModel, Field, model_validator

GAMMA_W = 9.81  # unit weight of water (kN/m³)


class RetainingWallInput(BaseModel):
    # Geometry
    stem_height_m: float = Field(..., gt=0, description="Stem height above the base (m)")
    base_thickness_m: float = Field(..., gt=0, description="Base slab thickness (m)")
    base_width_m: float = Field(..., gt=0, description="Total base width B (m)")
    toe_length_m: float = Field(..., ge=0, description="Toe length, front edge to stem (m)")
    stem_thickness_m: float = Field(..., gt=0, description="Stem thickness (m)")
    # Backfill
    gamma_backfill_kn_m3: float = Field(..., gt=0, description="Backfill unit weight γ (kN/m³)")
    phi_backfill_deg: float = Field(..., gt=0, lt=50, description="Backfill friction angle φ (°)")
    surcharge_kpa: float = Field(0.0, ge=0, description="Uniform surcharge q (kPa)")
    # Materials / interface
    gamma_concrete_kn_m3: float = Field(24.0, gt=0, description="Concrete unit weight (kN/m³)")
    base_friction_angle_deg: float = Field(
        30.0, gt=0, lt=50, description="Base–soil interface friction angle δ (°)"
    )
    base_adhesion_kpa: float = Field(0.0, ge=0, description="Base adhesion (kPa)")
    # Water
    water_table_height_m: float = Field(
        0.0, ge=0, description="Water-table height above base underside (m); 0 = dry"
    )
    # Capacity / acceptance
    allowable_bearing_kpa: float = Field(..., gt=0, description="Allowable bearing pressure (kPa)")
    fs_ot_min: float = Field(2.0, gt=0, description="Min FS against overturning")
    fs_sl_min: float = Field(1.5, gt=0, description="Min FS against sliding")

    @property
    def total_height_m(self) -> float:
        return self.stem_height_m + self.base_thickness_m

    @property
    def heel_length_m(self) -> float:
        return self.base_width_m - self.toe_length_m - self.stem_thickness_m

    @model_validator(mode="after")
    def _check_geometry(self) -> RetainingWallInput:
        if self.heel_length_m <= 0:
            raise ValueError(
                "toe_length_m + stem_thickness_m must be less than base_width_m "
                "(no heel remains)"
            )
        if self.water_table_height_m > self.total_height_m:
            raise ValueError("water_table_height_m cannot exceed the total wall height")
        return self


class RetainingWallResult(BaseModel):
    ka: float
    vertical_load_kn: float
    horizontal_thrust_kn: float
    overturning_moment_knm: float
    resisting_moment_knm: float
    fs_overturning: float
    fs_sliding: float
    eccentricity_m: float
    within_middle_third: bool
    bearing_pressure_max_kpa: float
    bearing_pressure_min_kpa: float
    allowable_bearing_kpa: float
    ok_overturning: bool
    ok_sliding: bool
    ok_bearing: bool
    adequate: bool
    assumptions: list[str]


def analyze_retaining_wall(x: RetainingWallInput) -> RetainingWallResult:
    H = x.total_height_m
    B = x.base_width_m
    Lh = x.heel_length_m
    Hs = x.stem_height_m
    ka = math.tan(math.radians(45 - x.phi_backfill_deg / 2)) ** 2

    gamma = x.gamma_backfill_kn_m3
    hw = x.water_table_height_m  # above base underside
    gamma_buoy = gamma - GAMMA_W

    # ----- Horizontal driving forces (per m) and their lever arms above base -----
    forces: list[tuple[float, float]] = []  # (force kN/m, arm above base m)
    if hw <= 0:
        forces.append((0.5 * ka * gamma * H**2, H / 3))  # active soil (dry)
    else:
        hd = H - hw  # dry/moist zone (top)
        # Upper triangle (moist soil above water table).
        forces.append((0.5 * ka * gamma * hd**2, hw + hd / 3))
        # Rectangle carried into the submerged zone.
        forces.append((ka * gamma * hd * hw, hw / 2))
        # Lower triangle from buoyant soil.
        forces.append((0.5 * ka * gamma_buoy * hw**2, hw / 3))
        # Hydrostatic water thrust.
        forces.append((0.5 * GAMMA_W * hw**2, hw / 3))
    # Surcharge (constant Ka·q over full height).
    if x.surcharge_kpa > 0:
        forces.append((ka * x.surcharge_kpa * H, H / 2))

    horizontal = sum(f for f, _ in forces)
    overturning_moment = sum(f * arm for f, arm in forces)

    # ----- Vertical loads (per m) and lever arms from the toe (front edge) -----
    weights: list[tuple[float, float]] = []  # (weight kN/m, x from toe m)
    # Base slab.
    weights.append((x.gamma_concrete_kn_m3 * B * x.base_thickness_m, B / 2))
    # Stem (rectangular).
    weights.append(
        (x.gamma_concrete_kn_m3 * x.stem_thickness_m * Hs, x.toe_length_m + x.stem_thickness_m / 2)
    )
    # Soil over the heel (buoyant below the water table).
    heel_x = x.toe_length_m + x.stem_thickness_m + Lh / 2
    hw_soil = min(max(hw - x.base_thickness_m, 0.0), Hs)  # water height within the heel soil
    soil_weight = Lh * (gamma * (Hs - hw_soil) + gamma_buoy * hw_soil)
    weights.append((soil_weight, heel_x))
    # Surcharge over the heel (vertical).
    if x.surcharge_kpa > 0:
        weights.append((x.surcharge_kpa * Lh, heel_x))

    vertical = sum(w for w, _ in weights)
    resisting_moment = sum(w * arm for w, arm in weights)

    # ----- Overturning -----
    fs_ot = resisting_moment / overturning_moment if overturning_moment > 0 else math.inf

    # ----- Sliding -----
    resisting_slide = vertical * math.tan(math.radians(x.base_friction_angle_deg)) + (
        x.base_adhesion_kpa * B
    )
    fs_sl = resisting_slide / horizontal if horizontal > 0 else math.inf

    # ----- Bearing / eccentricity -----
    x_bar = (resisting_moment - overturning_moment) / vertical  # resultant from toe
    e = B / 2 - x_bar
    within_third = abs(e) <= B / 6
    if within_third:
        q_max = vertical / B * (1 + 6 * e / B)
        q_min = vertical / B * (1 - 6 * e / B)
    else:
        # Resultant outside the middle third: triangular pressure, tension ignored.
        q_max = 2 * vertical / (3 * x_bar) if x_bar > 0 else math.inf
        q_min = 0.0

    ok_ot = fs_ot >= x.fs_ot_min
    ok_sl = fs_sl >= x.fs_sl_min
    ok_bearing = q_max <= x.allowable_bearing_kpa and within_third

    return RetainingWallResult(
        ka=round(ka, 4),
        vertical_load_kn=round(vertical, 2),
        horizontal_thrust_kn=round(horizontal, 2),
        overturning_moment_knm=round(overturning_moment, 2),
        resisting_moment_knm=round(resisting_moment, 2),
        fs_overturning=round(fs_ot, 2),
        fs_sliding=round(fs_sl, 2),
        eccentricity_m=round(e, 4),
        within_middle_third=within_third,
        bearing_pressure_max_kpa=round(q_max, 2),
        bearing_pressure_min_kpa=round(q_min, 2),
        allowable_bearing_kpa=x.allowable_bearing_kpa,
        ok_overturning=ok_ot,
        ok_sliding=ok_sl,
        ok_bearing=ok_bearing,
        adequate=ok_ot and ok_sl and ok_bearing,
        assumptions=[
            "Rankine active earth pressure on the vertical plane through the heel; "
            "horizontal backfill, vertical virtual back face.",
            f"Ka = {round(ka, 4)} from φ' = {x.phi_backfill_deg}°.",
            "Passive resistance in front of the toe is conservatively neglected.",
            "Surcharge treated as a uniform vertical pressure over the retained soil.",
            "Water (if any) modelled as hydrostatic with buoyant soil unit weight "
            "below the table; a single backfill unit weight is used throughout.",
            "External stability only: overturning, sliding and bearing/eccentricity.",
            "Seismic action, wall–soil back adhesion, inclined/layered backfill, "
            "global slope stability, settlement and all structural RC design excluded.",
            "Technical draft — every output requires review and sign-off by the "
            "responsible engineer.",
        ],
    )
