# Engineering AI Platform

An AI-assisted platform for **structural** and **geotechnical** engineering: code-based
design calculations (ACI / AISC / Eurocode), CAD & FEA integrations (Revit, PLAXIS,
Robot, AutoCAD, Tekla, Excel), an LLM/agent layer, MCP servers, and automated reporting.

> ⚠️ Early scaffold. Most modules are stubs with defined interfaces. Engineering
> calculations must be independently verified by a licensed engineer before use on any
> real project — nothing here is a substitute for professional judgment.

## Monorepo layout

| Path | What lives here |
|------|-----------------|
| `backend/` | FastAPI service: API, DB, models, schemas, services |
| `frontend/` | Next.js (TypeScript) web app: dashboard, engineering, projects |
| `engineering/` | Pure calculation libraries (structural, geotechnical, standards) |
| `integrations/` | Adapters for Revit, PLAXIS, Robot, AutoCAD, Tekla, Excel |
| `ai/` | LLM providers, agents, prompts, retrieval (RAG) |
| `mcp/` | Model Context Protocol servers & clients |
| `reports/` | Excel / PDF report generation & templates |
| `infrastructure/` | Docker & database provisioning |
| `docs/` | Architecture, API and engineering documentation |
| `scripts/` | Dev & ops helper scripts |
| `desktop/` | **ENGINEER AI v0.2.0** — a separate local-first PySide6 desktop prototype (see note below) |

## Two parallel codebases (direction TBD)

This repository currently holds **two different takes** on the product, kept side by side
pending a decision on direction:

1. **Web platform** (repo root: `backend/`, `frontend/`, `engineering/`, …) — the
   FastAPI + Next.js stack documented in this README.
2. **`desktop/` — ENGINEER AI v0.2.0** — a self-contained, local-first, bilingual
   (EN/Khmer) **PySide6 desktop** app with its own `pyproject.toml`, SQLite store,
   dual-code calculations (ACI *and* Eurocode), and integration adapter scaffolds for
   Revit / PLAXIS / CSI. It is **not** built, tested, or deployed by the web platform's
   tooling or CI. See [`desktop/README.md`](desktop/README.md).

> The two stacks have a richer engineering core in `desktop/` and a fuller web/API/DB
> story at the root. They also differ on some engineering conventions (e.g. the Terzaghi
> Nγ formula and the φ=0 value of Nc). No merge has been performed.

## Quick start

For full instructions (Docker, local dev, the web UI, the API, and the desktop
app) see [`docs/USAGE.md`](docs/USAGE.md).

```bash
# 1. Python backend + engineering libs
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head                         # apply DB migrations (needs DATABASE_URL)
uvicorn backend.app.main:app --reload        # http://localhost:8000/docs

# 2. Frontend
cd frontend && npm install && npm run dev    # http://localhost:3000

# 3. Everything via Docker
docker compose up --build
```

Copy `.env.example` to `.env` and fill in values first.

## Development

```bash
pytest                 # run tests
ruff check .           # lint
ruff format .          # format
mypy backend engineering
```

## License

MIT — see [LICENSE](LICENSE).
