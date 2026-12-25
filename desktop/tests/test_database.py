from pathlib import Path
from engineer_ai.infrastructure.database import Database


def test_project_and_calculation_roundtrip(tmp_path: Path):
    db = Database(tmp_path / "test.sqlite3")
    pid = db.create_project("P-001", "Test raft", "Client", "Phnom Penh", "ACI + Eurocode")
    assert db.list_projects()[0]["id"] == pid
    db.add_calculation(pid, "Geotechnical", "Bearing check", '{"q":150}', "Assume drained", "Draft only")
    records = db.list_calculations(pid)
    assert len(records) == 1
    assert records[0]["title"] == "Bearing check"
