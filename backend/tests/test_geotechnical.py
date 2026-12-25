"""Tests for the geotechnical design endpoints."""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


# --------------------------------------------------------------------------- #
# Terzaghi strip-footing bearing capacity
# --------------------------------------------------------------------------- #
def test_bearing_phi_30() -> None:
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"width_m": 2, "embedment_m": 1, "gamma_kn_m3": 18, "c_effective_kpa": 10,
              "phi_effective_deg": 30, "factor_of_safety": 3, "applied_kpa": 200},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["nq"] == pytest.approx(18.401, abs=0.01)
    assert body["ngamma"] == pytest.approx(15.07, abs=0.01)
    assert body["ultimate_gross_kpa"] == pytest.approx(903.87, abs=0.5)
    assert body["allowable_gross_kpa"] == pytest.approx(301.29, abs=0.5)
    assert body["adequate"] is True


def test_bearing_phi_zero_terzaghi_nc() -> None:
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"width_m": 2, "embedment_m": 1, "gamma_kn_m3": 18, "c_effective_kpa": 10,
              "phi_effective_deg": 0},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["nc"] == pytest.approx(5.7)
    assert body["nq"] == pytest.approx(1.0)
    assert body["ngamma"] == pytest.approx(0.0)


def test_bearing_inadequate() -> None:
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"width_m": 2, "embedment_m": 1, "gamma_kn_m3": 18, "c_effective_kpa": 10,
              "phi_effective_deg": 30, "factor_of_safety": 3, "applied_kpa": 500},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is False


def test_bearing_no_load_adequate() -> None:
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"width_m": 2, "embedment_m": 1, "gamma_kn_m3": 18, "c_effective_kpa": 10,
              "phi_effective_deg": 30},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is True


@pytest.mark.parametrize(
    "payload",
    [
        {"width_m": 0, "gamma_kn_m3": 18, "phi_effective_deg": 30},  # width <= 0
        {"width_m": 2, "gamma_kn_m3": 18, "phi_effective_deg": 50},  # phi not < 50
        {"width_m": 2, "phi_effective_deg": 30},  # missing gamma
    ],
)
def test_bearing_validation(payload: dict) -> None:
    assert client.post("/api/geotechnical/soil/bearing-capacity", json=payload).status_code == 422


# --------------------------------------------------------------------------- #
# Cantilever retaining-wall external stability
# --------------------------------------------------------------------------- #
_WALL = {
    "stem_height_m": 5.5, "base_thickness_m": 0.5, "base_width_m": 4.0,
    "toe_length_m": 1.0, "stem_thickness_m": 0.5, "gamma_backfill_kn_m3": 18,
    "phi_backfill_deg": 30, "surcharge_kpa": 10, "base_friction_angle_deg": 30,
    "allowable_bearing_kpa": 200,
}


def test_retaining_wall_dry_passes() -> None:
    resp = client.post("/api/geotechnical/retaining-wall/stability", json=_WALL)
    assert resp.status_code == 200
    body = resp.json()
    assert body["ka"] == pytest.approx(0.3333, abs=1e-3)
    assert body["fs_overturning"] == pytest.approx(3.36, abs=0.02)
    assert body["fs_sliding"] == pytest.approx(1.74, abs=0.02)
    assert body["within_middle_third"] is True
    assert body["bearing_pressure_max_kpa"] <= body["allowable_bearing_kpa"]
    assert body["adequate"] is True


def test_retaining_wall_water_reduces_sliding() -> None:
    resp = client.post(
        "/api/geotechnical/retaining-wall/stability",
        json={**_WALL, "water_table_height_m": 3.0},
    )
    assert resp.status_code == 200
    body = resp.json()
    # Water raises thrust and lowers effective weight -> sliding fails.
    assert body["horizontal_thrust_kn"] > 128.0
    assert body["ok_sliding"] is False
    assert body["adequate"] is False


def test_retaining_wall_low_allowable_fails_bearing() -> None:
    resp = client.post(
        "/api/geotechnical/retaining-wall/stability",
        json={**_WALL, "allowable_bearing_kpa": 100},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok_bearing"] is False
    assert body["adequate"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {**_WALL, "base_width_m": 1.2},  # toe + stem leave no heel
        {**_WALL, "water_table_height_m": 99.0},  # water above wall height
        {k: v for k, v in _WALL.items() if k != "allowable_bearing_kpa"},  # missing required
    ],
)
def test_retaining_wall_validation(payload: dict) -> None:
    resp = client.post("/api/geotechnical/retaining-wall/stability", json=payload)
    assert resp.status_code == 422
