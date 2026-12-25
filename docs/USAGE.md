# Usage

How to run and use the platform. The repository contains **two** things:

- the **web platform** — FastAPI backend + Next.js frontend, at the repo root
  (`backend/`, `frontend/`, `engineering/`, …);
- a separate **desktop app** — `desktop/` (ENGINEER AI, PySide6), which is *not*
  connected to the web platform.

Most users want the web platform.

> ⚠️ **Engineering disclaimer.** Every calculation here is **simplified and
> preliminary** and deliberately omits many mandatory checks. Results must be
> independently verified by a licensed engineer against the governing code
> edition and National Annex. Do not use the outputs as construction-ready
> design approval.

---

## Option A — Everything via Docker (simplest)

Requires Docker + Docker Compose.

```bash
git clone https://github.com/sdj77d7qbc-spec/engineering-ai-platform1
cd engineering-ai-platform1
cp .env.example .env          # optionally edit POSTGRES_PASSWORD, etc.
docker compose up --build
```

This starts PostgreSQL, applies the database migration automatically
(`alembic upgrade head`), then serves:

| Service | URL |
|---------|-----|
| Web app (frontend) | http://localhost:3000 |
| API | http://localhost:8000 |
| Interactive API docs (Swagger) | http://localhost:8000/docs |

Stop with `Ctrl-C`, or `docker compose down` (add `-v` to also drop the database
volume).

---

## Option B — Run locally (two terminals)

Requires Python 3.11+ and Node 20+. PostgreSQL is only needed for the **Projects**
feature — the four engineering calculators work without any database.

### Terminal 1 — backend

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# For the Projects feature, point DATABASE_URL at a PostgreSQL database and
# apply migrations (skip if you only want the calculators):
export DATABASE_URL="postgresql+psycopg://eng:eng@localhost:5432/engineering"
alembic upgrade head

uvicorn backend.app.main:app --reload        # http://localhost:8000/docs
```

### Terminal 2 — frontend

```bash
cd frontend
npm install
npm run dev                                   # http://localhost:3000
```

If the backend is not at `http://localhost:8000`, set `NEXT_PUBLIC_API_URL` to
its address before `npm run dev` (the backend's CORS allowlist is configured via
`CORS_ORIGINS`, default `http://localhost:3000`).

---

## Quick demo (no PostgreSQL)

To try the API and the Projects feature without installing PostgreSQL, run the
backend against a throwaway SQLite database:

```bash
pip install -e ".[dev]"      # once
./scripts/demo.sh            # or: make demo
```

This points `DATABASE_URL` at a local SQLite file (`.demo.sqlite3`, git-ignored),
applies the migration, and serves the API at http://localhost:8000/docs. Data
persists in that file between runs; wipe it with `./scripts/demo.sh --reset`.
Override the file with `DEMO_DB=...` and the port with `PORT=...`. For the web
UI, start the frontend separately (`cd frontend && npm run dev`).

---

## Using the web app

Open **http://localhost:3000**:

- **/engineering** — four calculators. Where offered, pick a design standard
  (ACI 318 / Eurocode 2, AISC 360 / Eurocode 3), fill the fields (they are
  pre-filled with a worked example), and press **Run calculation**. Results show
  PASS/FAIL badges and a collapsible *assumptions & limitations* panel.
- **/projects** — create projects (name / client / description) and delete them.
  This is the data persisted to the database.
- **/dashboard** and **/** — overview and landing pages.

---

## Using the API directly

Explore and try every endpoint interactively at **http://localhost:8000/docs**.
Or with `curl`:

```bash
# RC beam flexural design — sizes required As (standard: ACI318 or EC2)
curl -X POST localhost:8000/api/structural/concrete/beam-flexure \
  -H 'Content-Type: application/json' \
  -d '{"b":300,"d":500,"fc":30,"fy":500,"mu":120,"standard":"ACI318"}'

# Steel tension member — yielding + net-section rupture (AISC360 or EC3)
curl -X POST localhost:8000/api/structural/steel/tension-member \
  -H 'Content-Type: application/json' \
  -d '{"gross_area_mm2":2000,"net_area_mm2":1600,"fy":345,"fu":450,"pu":500,"standard":"AISC360"}'

# Terzaghi strip-footing bearing capacity
curl -X POST localhost:8000/api/geotechnical/soil/bearing-capacity \
  -H 'Content-Type: application/json' \
  -d '{"width_m":2,"embedment_m":1,"gamma_kn_m3":18,"c_effective_kpa":10,"phi_effective_deg":30,"applied_kpa":200}'

# Cantilever retaining-wall external stability
curl -X POST localhost:8000/api/geotechnical/retaining-wall/stability \
  -H 'Content-Type: application/json' \
  -d '{"stem_height_m":5.5,"base_thickness_m":0.5,"base_width_m":4.0,"toe_length_m":1.0,"stem_thickness_m":0.5,"gamma_backfill_kn_m3":18,"phi_backfill_deg":30,"surcharge_kpa":10,"base_friction_angle_deg":30,"allowable_bearing_kpa":200}'

# Projects (requires the database)
curl localhost:8000/api/projects
curl -X POST localhost:8000/api/projects \
  -H 'Content-Type: application/json' \
  -d '{"name":"Riverside Bridge","client":"City DOT"}'
curl -X DELETE localhost:8000/api/projects/1
```

Invalid input returns HTTP **422** with a message (e.g. a beam section too small
for the demand, or a retaining wall with no heel). See
[`docs/api/README.md`](api/README.md) for the full endpoint list.

---

## Database migrations

The schema is owned by Alembic (`backend/migrations/`).

```bash
alembic upgrade head                      # or: make migrate
alembic revision --autogenerate -m "msg"  # or: make migration m="msg"
```

The Docker backend runs `alembic upgrade head` on startup.

---

## Checks (what CI runs)

```bash
pytest                       # backend + engineering-library tests
ruff check .                 # lint
cd frontend && npm run build # frontend production build
```

---

## The desktop app (`desktop/`)

A separate local-first Windows/PySide6 application (ENGINEER AI). It has its own
tooling (`uv`) and is **not** built, tested, or deployed by the web platform.

```bash
cd desktop
uv sync --extra dev
uv run engineer-ai
```

See [`desktop/README.md`](../desktop/README.md) for details and the
Revit / PLAXIS / CSI integration notes.
