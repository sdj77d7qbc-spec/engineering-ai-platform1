import pytest
from engineer_ai.engineering.structural.rc_beam import RCBeamInput, design_rectangular_beam
from engineer_ai.engineering.structural.steel_tension import SteelTensionInput, design_tension_member
from engineer_ai.engineering.geotechnical.bearing_capacity import StripFootingInput, terzaghi_strip_footing


def test_aci_rc_beam_returns_sufficient_flexural_capacity():
    r=design_rectangular_beam(RCBeamInput(300,500,30,500,120,"ACI318"))
    assert r.provided_as_mm2 >= r.required_as_mm2
    assert r.design_moment_knm == pytest.approx(120, abs=1e-8)
    assert r.status == "PASS"


def test_ec2_rc_beam_returns_sufficient_flexural_capacity():
    r=design_rectangular_beam(RCBeamInput(300,500,30,500,120,"EC2"))
    assert r.provided_as_mm2 >= r.required_as_mm2
    assert r.design_moment_knm == pytest.approx(120, abs=1e-8)
    assert r.status == "PASS"


def test_rc_rejects_unknown_standard():
    with pytest.raises(ValueError):
        design_rectangular_beam(RCBeamInput(300,500,30,500,120,"UNKNOWN"))


def test_steel_tension_governing_capacity():
    r=design_tension_member(SteelTensionInput(2000,1600,345,450,"AISC360"))
    assert r["design_resistance_kN"] == min(r["gross_yield_kN"],r["net_rupture_kN"])


def test_geotechnical_bearing_phi_zero():
    r=terzaghi_strip_footing(StripFootingInput(2,1,18,10,0,3))
    assert r["Nc"] == pytest.approx(5.7)
    assert r["Nq"] == pytest.approx(1.0)
    assert r["Ngamma"] == pytest.approx(0.0)
    assert r["allowable_gross_kpa"] > 0


def test_bearing_rejects_negative_friction_angle():
    with pytest.raises(ValueError):
        terzaghi_strip_footing(StripFootingInput(2,1,18,10,-2))
