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
# Retaining-wall stability (unchanged by the port)
# --------------------------------------------------------------------------- #
def test_retaining_wall_stable() -> None:
    resp = client.post(
        "/api/geotechnical/retaining-wall/stability",
        json={"resisting_moment": 420, "overturning_moment": 180,
              "resisting_force": 95, "driving_force": 55},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["fs_overturning"] == pytest.approx(2.33, abs=0.01)
    assert body["fs_sliding"] == pytest.approx(1.73, abs=0.01)
    assert body["adequate"] is True


def test_retaining_wall_fails_sliding() -> None:
    resp = client.post(
        "/api/geotechnical/retaining-wall/stability",
        json={"resisting_moment": 420, "overturning_moment": 180,
              "resisting_force": 60, "driving_force": 55},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok_sliding"] is False
    assert body["adequate"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"resisting_moment": 0, "overturning_moment": 180,
         "resisting_force": 95, "driving_force": 55},  # <= 0
        {"resisting_moment": 420, "overturning_moment": 180,
         "resisting_force": 95},  # missing driving_force
    ],
)
def test_retaining_wall_validation(payload: dict) -> None:
    resp = client.post("/api/geotechnical/retaining-wall/stability", json=payload)
    assert resp.status_code == 422
