"""Tests for the geotechnical design endpoints."""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


# --------------------------------------------------------------------------- #
# Shallow-foundation bearing capacity (Terzaghi)
# --------------------------------------------------------------------------- #
def test_bearing_capacity_adequate() -> None:
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"c": 10, "surcharge": 20, "gamma": 18, "b": 2, "phi_deg": 30, "fs": 3,
              "applied": 250},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["nq"] == pytest.approx(18.40, abs=0.05)
    assert body["nc"] == pytest.approx(30.14, abs=0.05)
    assert body["ngamma"] == pytest.approx(22.40, abs=0.05)
    assert body["q_ult_kpa"] == pytest.approx(1072.7, abs=0.5)
    assert body["q_allow_kpa"] == pytest.approx(357.6, abs=0.5)
    assert body["adequate"] is True  # 250 <= 357.6


def test_bearing_capacity_inadequate() -> None:
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"c": 10, "surcharge": 20, "gamma": 18, "b": 2, "phi_deg": 30, "fs": 3,
              "applied": 500},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is False  # 500 > 357.6


def test_bearing_capacity_cohesive_phi_zero() -> None:
    # phi = 0 uses the Nc = 5.14 branch and gives finite factors.
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"c": 50, "surcharge": 0, "gamma": 18, "b": 2, "phi_deg": 0},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["nc"] == pytest.approx(5.14, abs=0.01)
    assert body["nq"] == pytest.approx(1.0, abs=0.01)
    assert body["adequate"] is True  # no applied load -> adequate


def test_bearing_capacity_no_load_is_adequate() -> None:
    resp = client.post(
        "/api/geotechnical/soil/bearing-capacity",
        json={"c": 10, "surcharge": 20, "gamma": 18, "b": 2, "phi_deg": 30},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is True


@pytest.mark.parametrize(
    "payload",
    [
        {"c": 10, "surcharge": 20, "gamma": 18, "b": 0, "phi_deg": 30},  # b <= 0
        {"c": 10, "surcharge": 20, "gamma": 18, "b": 2, "phi_deg": 60},  # phi > 50
        {"c": 10, "surcharge": 20, "gamma": 18, "phi_deg": 30},  # missing b
    ],
)
def test_bearing_capacity_validation(payload: dict) -> None:
    resp = client.post("/api/geotechnical/soil/bearing-capacity", json=payload)
    assert resp.status_code == 422


# --------------------------------------------------------------------------- #
# Retaining-wall stability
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
    assert body["ok_overturning"] is True
    assert body["ok_sliding"] is True
    assert body["adequate"] is True


def test_retaining_wall_fails_sliding() -> None:
    # Low resisting force -> sliding FS below the 1.5 minimum.
    resp = client.post(
        "/api/geotechnical/retaining-wall/stability",
        json={"resisting_moment": 420, "overturning_moment": 180,
              "resisting_force": 60, "driving_force": 55},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok_sliding"] is False
    assert body["adequate"] is False


def test_retaining_wall_fails_overturning() -> None:
    resp = client.post(
        "/api/geotechnical/retaining-wall/stability",
        json={"resisting_moment": 300, "overturning_moment": 180,
              "resisting_force": 95, "driving_force": 55},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["fs_overturning"] == pytest.approx(1.67, abs=0.01)
    assert body["ok_overturning"] is False
    assert body["adequate"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"resisting_moment": 0, "overturning_moment": 180,
         "resisting_force": 95, "driving_force": 55},  # resisting_moment <= 0
        {"resisting_moment": 420, "overturning_moment": 180,
         "resisting_force": 95},  # missing driving_force
    ],
)
def test_retaining_wall_validation(payload: dict) -> None:
    resp = client.post("/api/geotechnical/retaining-wall/stability", json=payload)
    assert resp.status_code == 422
