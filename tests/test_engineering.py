"""Smoke tests for the engineering calculation library (ported dual-code core)."""
import pytest

from engineering.geotechnical.retaining_wall.stability import (
    RetainingWallInput,
    analyze_retaining_wall,
)
from engineering.geotechnical.soil.bearing_capacity import (
    StripFootingInput,
    terzaghi_strip_footing,
)
from engineering.structural.concrete.beam import BeamFlexureInput, design_beam_flexure
from engineering.structural.concrete.retaining_wall import (
    RetainingWallRCInput,
    design_retaining_wall_rc,
)
from engineering.structural.steel.tension_member import (
    SteelTensionInput,
    design_tension_member,
)


def test_beam_aci_sizes_reinforcement() -> None:
    r = design_beam_flexure(
        BeamFlexureInput(b=300, d=500, fc=30, fy=500, mu=120, standard="ACI318")
    )
    assert r.standard.startswith("ACI")
    assert r.provided_as_mm2 >= r.required_as_mm2 > 0
    assert r.design_moment_knm >= 120 - 1e-6
    assert r.status == "PASS"


def test_beam_ec2_sizes_reinforcement() -> None:
    r = design_beam_flexure(
        BeamFlexureInput(b=300, d=500, fc=30, fy=500, mu=120, standard="EC2")
    )
    assert r.standard.startswith("EN 1992")
    assert r.provided_as_mm2 >= r.required_as_mm2 > 0
    assert r.tensile_strain is None
    assert r.status == "PASS"


def test_beam_demand_exceeds_capacity_raises() -> None:
    with pytest.raises(ValueError):
        design_beam_flexure(
            BeamFlexureInput(b=200, d=300, fc=25, fy=500, mu=900, standard="ACI318")
        )


def test_steel_tension_governing_rupture_aisc() -> None:
    r = design_tension_member(
        SteelTensionInput(gross_area_mm2=2000, net_area_mm2=1600, fy=345, fu=450, pu=500)
    )
    # yield = 0.90*345*2000/1000 = 621 kN; rupture = 0.75*450*1600*1.0/1000 = 540 kN
    assert r.gross_yield_kn == pytest.approx(621.0)
    assert r.net_rupture_kn == pytest.approx(540.0)
    assert r.design_resistance_kn == pytest.approx(540.0)
    assert r.governing_mode == "net-section rupture"
    assert r.adequate is True


def test_steel_tension_ec3_formula() -> None:
    r = design_tension_member(
        SteelTensionInput(
            gross_area_mm2=2000, net_area_mm2=1600, fy=345, fu=450, standard="EC3"
        )
    )
    # yield = 345*2000/1.0/1000 = 690; rupture = 0.9*450*1600/1.25/1000 = 518.4
    assert r.gross_yield_kn == pytest.approx(690.0)
    assert r.net_rupture_kn == pytest.approx(518.4)
    assert r.utilization is None  # pu defaults to 0


def test_bearing_phi_zero_uses_terzaghi_nc() -> None:
    r = terzaghi_strip_footing(
        StripFootingInput(
            width_m=2, embedment_m=1, gamma_kn_m3=18, c_effective_kpa=10, phi_effective_deg=0
        )
    )
    assert r.nc == pytest.approx(5.7)
    assert r.nq == pytest.approx(1.0)
    assert r.ngamma == pytest.approx(0.0)
    assert r.allowable_gross_kpa > 0


def test_bearing_phi_30_factors() -> None:
    r = terzaghi_strip_footing(
        StripFootingInput(
            width_m=2, embedment_m=1, gamma_kn_m3=18, c_effective_kpa=10, phi_effective_deg=30
        )
    )
    assert r.nq == pytest.approx(18.401, abs=0.01)
    assert r.ngamma == pytest.approx(15.07, abs=0.01)
    assert r.adequate is True


def test_retaining_wall_overturning_and_bearing() -> None:
    r = analyze_retaining_wall(
        RetainingWallInput(
            stem_height_m=5.5, base_thickness_m=0.5, base_width_m=4.0, toe_length_m=1.0,
            stem_thickness_m=0.5, gamma_backfill_kn_m3=18, phi_backfill_deg=30,
            surcharge_kpa=10, base_friction_angle_deg=30, allowable_bearing_kpa=200,
        )
    )
    assert r.ka == pytest.approx(0.3333, abs=1e-3)
    assert r.fs_overturning == pytest.approx(3.36, abs=0.02)
    assert r.fs_sliding == pytest.approx(1.74, abs=0.02)
    assert r.within_middle_third is True
    assert r.adequate is True


def test_retaining_wall_rc_design() -> None:
    r = design_retaining_wall_rc(
        RetainingWallRCInput(
            stem_height_m=5.5, base_thickness_m=0.5, base_width_m=4.0, toe_length_m=1.0,
            stem_thickness_m=0.5, gamma_backfill_kn_m3=18, phi_backfill_deg=30,
            surcharge_kpa=10, base_friction_angle_deg=30, allowable_bearing_kpa=200,
            fck_mpa=30, fy_mpa=500, design_standard="ACI318", load_factor=1.6,
        )
    )
    # Design moment = service × load_factor; stem ≈ 216.8 × 1.6 ≈ 347 kN·m/m.
    assert r.stem.design_moment_knm_per_m == pytest.approx(346.8, abs=1.0)
    assert r.heel.design_moment_knm_per_m == pytest.approx(254.4, abs=2.0)
    for el in (r.stem, r.toe, r.heel):
        assert el.required_as_mm2_per_m and el.required_as_mm2_per_m > 0
        assert el.shear_ok is True
    assert r.adequate is True


def test_retaining_wall_rc_thin_stem_flags_failure() -> None:
    # A very thin stem under a tall retained height cannot carry the moment.
    r = design_retaining_wall_rc(
        RetainingWallRCInput(
            stem_height_m=7.0, base_thickness_m=0.3, base_width_m=4.0, toe_length_m=1.0,
            stem_thickness_m=0.2, gamma_backfill_kn_m3=18, phi_backfill_deg=30,
            allowable_bearing_kpa=400, fck_mpa=25, fy_mpa=500, load_factor=1.6,
        )
    )
    assert r.adequate is False
