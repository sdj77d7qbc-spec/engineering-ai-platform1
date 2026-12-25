"""Tests for the structural design endpoints."""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


# --------------------------------------------------------------------------- #
# Concrete beam flexure (ACI 318)
# --------------------------------------------------------------------------- #
def test_beam_flexure_adequate() -> None:
    resp = client.post(
        "/api/structural/concrete/beam-flexure",
        json={"b": 300, "d": 450, "fc": 30, "fy": 420, "as_provided": 1200, "mu": 150},
    )
    assert resp.status_code == 200
    body = resp.json()
    # a = As*fy / (0.85*fc*b); phi*Mn with phi=0.9 default
    assert body["a_mm"] == pytest.approx(65.88, abs=0.05)
    assert body["phi_mn_kn_m"] == pytest.approx(189.18, abs=0.05)
    assert body["adequate"] is True


def test_beam_flexure_inadequate() -> None:
    # Same section but a demand that exceeds capacity.
    resp = client.post(
        "/api/structural/concrete/beam-flexure",
        json={"b": 300, "d": 450, "fc": 30, "fy": 420, "as_provided": 1200, "mu": 250},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"b": -1, "d": 450, "fc": 30, "fy": 420, "as_provided": 1200, "mu": 150},  # b<=0
        {"b": 300, "d": 450, "fc": 30, "fy": 420, "as_provided": 1200},  # missing mu
        {"b": 300, "d": 450, "fc": 30, "fy": 420, "as_provided": 1200, "mu": 150, "phi": 2},
    ],
)
def test_beam_flexure_validation(payload: dict) -> None:
    resp = client.post("/api/structural/concrete/beam-flexure", json=payload)
    assert resp.status_code == 422


# --------------------------------------------------------------------------- #
# Steel tension member (AISC 360)
# --------------------------------------------------------------------------- #
def test_tension_member_adequate() -> None:
    resp = client.post(
        "/api/structural/steel/tension-member",
        json={"ag": 5000, "fy": 350, "pu": 1400},
    )
    assert resp.status_code == 200
    body = resp.json()
    # phi*Pn = 0.9 * 350 * 5000 / 1000 = 1575 kN
    assert body["phi_pn_kn"] == pytest.approx(1575.0)
    assert body["adequate"] is True


def test_tension_member_inadequate() -> None:
    resp = client.post(
        "/api/structural/steel/tension-member",
        json={"ag": 5000, "fy": 350, "pu": 1600},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is False


def test_tension_member_default_pu_is_adequate() -> None:
    # pu defaults to 0 -> any positive capacity is adequate.
    resp = client.post(
        "/api/structural/steel/tension-member",
        json={"ag": 3000, "fy": 250},
    )
    assert resp.status_code == 200
    assert resp.json()["adequate"] is True


@pytest.mark.parametrize(
    "payload",
    [
        {"ag": 0, "fy": 350},  # ag must be > 0
        {"fy": 350},  # missing ag
    ],
)
def test_tension_member_validation(payload: dict) -> None:
    resp = client.post("/api/structural/steel/tension-member", json=payload)
    assert resp.status_code == 422
