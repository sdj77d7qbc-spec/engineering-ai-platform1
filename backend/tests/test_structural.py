"""Tests for the structural design endpoints (ported dual-code core)."""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


# --------------------------------------------------------------------------- #
# RC beam flexural design (ACI 318 / EN 1992-1-1)
# --------------------------------------------------------------------------- #
def test_beam_aci_design() -> None:
    resp = client.post(
        "/api/structural/concrete/beam-flexure",
        json={"b": 300, "d": 500, "fc": 30, "fy": 500, "mu": 120, "standard": "ACI318"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["standard"].startswith("ACI")
    assert body["required_as_mm2"] == pytest.approx(553.35, abs=1.0)
    assert body["provided_as_mm2"] >= body["required_as_mm2"]
    assert body["design_moment_knm"] >= 120 - 1e-6
    assert body["status"] == "PASS"
    assert isinstance(body["assumptions"], list) and body["assumptions"]


def test_beam_ec2_design() -> None:
    resp = client.post(
        "/api/structural/concrete/beam-flexure",
        json={"b": 300, "d": 500, "fc": 30, "fy": 500, "mu": 120, "standard": "EC2"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["standard"].startswith("EN 1992")
    assert body["tensile_strain"] is None
    assert body["status"] == "PASS"


def test_beam_demand_exceeds_returns_422() -> None:
    resp = client.post(
        "/api/structural/concrete/beam-flexure",
        json={"b": 200, "d": 300, "fc": 25, "fy": 500, "mu": 900, "standard": "ACI318"},
    )
    assert resp.status_code == 422
    assert "increase section" in resp.json()["detail"].lower()


@pytest.mark.parametrize(
    "payload",
    [
        {"b": -1, "d": 500, "fc": 30, "fy": 500, "mu": 120},  # b <= 0
        {"b": 300, "d": 500, "fc": 30, "fy": 500},  # missing mu
        {"b": 300, "d": 500, "fc": 30, "fy": 500, "mu": 120, "standard": "XYZ"},  # bad standard
    ],
)
def test_beam_validation(payload: dict) -> None:
    assert client.post("/api/structural/concrete/beam-flexure", json=payload).status_code == 422


# --------------------------------------------------------------------------- #
# Steel tension member (AISC 360 / EN 1993-1-1)
# --------------------------------------------------------------------------- #
def test_steel_aisc_governing_rupture() -> None:
    resp = client.post(
        "/api/structural/steel/tension-member",
        json={"gross_area_mm2": 2000, "net_area_mm2": 1600, "fy": 345, "fu": 450, "pu": 500},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["gross_yield_kn"] == pytest.approx(621.0)
    assert body["net_rupture_kn"] == pytest.approx(540.0)
    assert body["design_resistance_kn"] == pytest.approx(540.0)
    assert body["governing_mode"] == "net-section rupture"
    assert body["adequate"] is True


def test_steel_inadequate() -> None:
    resp = client.post(
        "/api/structural/steel/tension-member",
        json={"gross_area_mm2": 2000, "net_area_mm2": 1600, "fy": 345, "fu": 450, "pu": 700},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is False


def test_steel_ec3() -> None:
    resp = client.post(
        "/api/structural/steel/tension-member",
        json={"gross_area_mm2": 2000, "net_area_mm2": 1600, "fy": 345, "fu": 450,
              "standard": "EC3"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["standard"].startswith("EN 1993")
    assert body["utilization"] is None  # no demand supplied


@pytest.mark.parametrize(
    "payload",
    [
        {"gross_area_mm2": 2000, "net_area_mm2": 2500, "fy": 345, "fu": 450},  # net > gross
        {"gross_area_mm2": 0, "net_area_mm2": 0, "fy": 345, "fu": 450},  # areas <= 0
        {"net_area_mm2": 1600, "fy": 345, "fu": 450},  # missing gross
    ],
)
def test_steel_validation(payload: dict) -> None:
    assert client.post("/api/structural/steel/tension-member", json=payload).status_code == 422


# --------------------------------------------------------------------------- #
# Retaining-wall RC design (stem / toe / heel)
# --------------------------------------------------------------------------- #
_WALL_RC = {
    "stem_height_m": 5.5, "base_thickness_m": 0.5, "base_width_m": 4.0, "toe_length_m": 1.0,
    "stem_thickness_m": 0.5, "gamma_backfill_kn_m3": 18, "phi_backfill_deg": 30,
    "surcharge_kpa": 10, "base_friction_angle_deg": 30, "allowable_bearing_kpa": 200,
    "fck_mpa": 30, "fy_mpa": 500, "design_standard": "ACI318", "load_factor": 1.6,
}


def test_retaining_wall_rc_design() -> None:
    resp = client.post("/api/structural/retaining-wall/rc-design", json=_WALL_RC)
    assert resp.status_code == 200
    body = resp.json()
    assert body["design_standard"] == "ACI 318"
    assert body["stem"]["design_moment_knm_per_m"] == pytest.approx(346.8, abs=1.0)
    assert body["heel"]["design_moment_knm_per_m"] == pytest.approx(254.4, abs=2.0)
    for el in ("stem", "toe", "heel"):
        assert body[el]["required_as_mm2_per_m"] > 0
        assert body[el]["shear_ok"] is True
    assert body["adequate"] is True


def test_retaining_wall_rc_ec2() -> None:
    resp = client.post(
        "/api/structural/retaining-wall/rc-design",
        json={**_WALL_RC, "design_standard": "EC2"},
    )
    assert resp.status_code == 200
    assert resp.json()["design_standard"] == "EN 1992-1-1"


def test_retaining_wall_rc_bad_geometry_422() -> None:
    resp = client.post(
        "/api/structural/retaining-wall/rc-design",
        json={**_WALL_RC, "base_width_m": 1.2},  # no heel
    )
    assert resp.status_code == 422
