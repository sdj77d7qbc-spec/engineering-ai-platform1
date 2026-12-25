"""Smoke tests for the engineering calculation library."""
from engineering.geotechnical.soil.bearing_capacity import bearing_factors_phi, terzaghi_qult
from engineering.structural.concrete.beam import BeamFlexureInput, design_beam_flexure
from engineering.structural.steel.tension_member import design_tensile_strength_yielding


def test_beam_flexure_adequate() -> None:
    i = BeamFlexureInput(b=300, d=450, fc=30, fy=420, as_provided=1200, mu=150)
    r = design_beam_flexure(i)
    assert r.phi_mn > 0
    assert isinstance(r.adequate, bool)


def test_steel_tension_yielding() -> None:
    # 5000 mm^2, fy=350 MPa -> Pn=1750 kN, φPn=1575 kN
    phi_pn = design_tensile_strength_yielding(5000, 350)
    assert abs(phi_pn - 1575.0) < 1e-6


def test_bearing_capacity_positive() -> None:
    nq, nc, ngamma = bearing_factors_phi(30)
    qult = terzaghi_qult(c=10, q=20, gamma=18, b=2.0, nc=nc, nq=nq, ngamma=ngamma)
    assert qult > 0
