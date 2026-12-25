import sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    client TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    design_basis TEXT NOT NULL DEFAULT 'ACI + Eurocode',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS calculation_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    discipline TEXT NOT NULL CHECK(discipline IN ('Structural', 'Geotechnical', 'BIM', 'Other')),
    title TEXT NOT NULL,
    inputs_json TEXT NOT NULL DEFAULT '{}',
    assumptions TEXT NOT NULL DEFAULT '',
    results TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Draft',
    engine_version TEXT NOT NULL DEFAULT '0.1.0',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS audit_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL,
    event_type TEXT NOT NULL,
    details TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_calculations_project ON calculation_records(project_id);
CREATE INDEX IF NOT EXISTS idx_audit_project ON audit_events(project_id);
"""


class Database:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def create_project(self, code: str, name: str, client: str, location: str, basis: str):
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO projects(code,name,client,location,design_basis) VALUES(?,?,?,?,?)",
                (code.strip(), name.strip(), client.strip(), location.strip(), basis),
            )
            project_id = cur.lastrowid
            conn.execute(
                "INSERT INTO audit_events(project_id,event_type,details) VALUES(?,?,?)",
                (project_id, "PROJECT_CREATED", f"Project {code} created"),
            )
            return project_id

    def list_projects(self):
        with self.connect() as conn:
            return conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()

    def add_calculation(self, project_id: int, discipline: str, title: str,
                        inputs_json: str, assumptions: str, results: str):
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO calculation_records(project_id,discipline,title,inputs_json,assumptions,results) "
                "VALUES(?,?,?,?,?,?)",
                (project_id, discipline, title, inputs_json, assumptions, results),
            )
            conn.execute(
                "INSERT INTO audit_events(project_id,event_type,details) VALUES(?,?,?)",
                (project_id, "CALCULATION_SAVED", f"Saved calculation: {title}"),
            )
            return cur.lastrowid

    def list_calculations(self, project_id: int):
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM calculation_records WHERE project_id=? ORDER BY created_at DESC",
                (project_id,),
            ).fetchall()
