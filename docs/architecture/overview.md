# Architecture Overview

```
frontend (Next.js) ──HTTP──► backend (FastAPI) ──► engineering/ (pure calc libs)
                                   │                integrations/ (CAD/FEA/Excel)
                                   │                ai/ (LLM, agents, RAG)
                                   └──► PostgreSQL
mcp/ servers expose engineering.* tools to LLM clients.
reports/ render Excel & PDF calc notes.
```

## Principles
- `engineering/` is pure, dependency-light and unit-tested — the source of truth for calcs.
- The backend is a thin orchestration layer; the frontend never computes.
- Every calculation cites a governing code clause and requires human verification.
