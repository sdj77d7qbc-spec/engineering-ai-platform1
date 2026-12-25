"""Tests for the project CRUD endpoints (in-memory store)."""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def _create(name: str = "Test Project", **extra: str) -> dict:
    resp = client.post("/api/projects", json={"name": name, **extra})
    assert resp.status_code == 201
    return resp.json()


def test_list_returns_json_array() -> None:
    resp = client.get("/api/projects")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_create_then_fetch_and_delete() -> None:
    created = _create("Riverside Bridge", client="City DOT", description="Two-span girder")
    pid = created["id"]
    assert created["name"] == "Riverside Bridge"
    assert created["client"] == "City DOT"

    # It appears in the list.
    listing = client.get("/api/projects").json()
    assert any(p["id"] == pid for p in listing)

    # It can be fetched by id.
    got = client.get(f"/api/projects/{pid}")
    assert got.status_code == 200
    assert got.json() == created

    # Delete returns 204 and removes it.
    deleted = client.delete(f"/api/projects/{pid}")
    assert deleted.status_code == 204
    assert client.get(f"/api/projects/{pid}").status_code == 404
    assert all(p["id"] != pid for p in client.get("/api/projects").json())


def test_create_assigns_distinct_ids() -> None:
    first = _create("First")
    second = _create("Second")
    assert first["id"] != second["id"]
    assert isinstance(first["id"], int) and first["id"] > 0
    client.delete(f"/api/projects/{first['id']}")
    client.delete(f"/api/projects/{second['id']}")


def test_create_defaults_optional_fields() -> None:
    created = _create("Minimal")
    assert created["client"] == ""
    assert created["description"] == ""
    client.delete(f"/api/projects/{created['id']}")


@pytest.mark.parametrize(
    "payload",
    [
        {},  # missing name
        {"name": ""},  # empty name
        {"client": "ACME"},  # name omitted
    ],
)
def test_create_validation(payload: dict) -> None:
    assert client.post("/api/projects", json=payload).status_code == 422


def test_get_missing_returns_404() -> None:
    assert client.get("/api/projects/999999").status_code == 404


def test_delete_missing_returns_404() -> None:
    assert client.delete("/api/projects/999999").status_code == 404
