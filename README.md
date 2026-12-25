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

## Quick start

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
