#!/usr/bin/env bash
# One-command demo: run the backend against a throwaway SQLite database so you
# can try the API and the Projects feature without setting up PostgreSQL.
#
#   ./scripts/demo.sh            start the API (http://localhost:8000/docs)
#   ./scripts/demo.sh --reset    delete the demo database first, then start
#
# Env overrides: DEMO_DB (db file path), PORT (default 8000).
set -euo pipefail

cd "$(dirname "$0")/.."

DB_FILE="${DEMO_DB:-$PWD/.demo.sqlite3}"

if [[ "${1:-}" == "--reset" ]]; then
  rm -f "$DB_FILE"
  echo "==> Reset: removed $DB_FILE"
fi

export DATABASE_URL="sqlite:///${DB_FILE}"
export CORS_ORIGINS="${CORS_ORIGINS:-http://localhost:3000}"

if ! command -v uvicorn >/dev/null 2>&1; then
  echo "error: uvicorn not found. Install the backend first:" >&2
  echo "       python -m venv .venv && source .venv/bin/activate && pip install -e \".[dev]\"" >&2
  exit 1
fi

echo "==> Demo database: $DB_FILE (SQLite)"
echo "==> Applying migrations (alembic upgrade head)"
alembic upgrade head

echo
echo "==> API:  http://localhost:${PORT:-8000}"
echo "==> Docs: http://localhost:${PORT:-8000}/docs"
echo "    Data persists in $DB_FILE — rerun with --reset to wipe it."
echo "    Web UI (optional, separate terminal):  cd frontend && npm install && npm run dev"
echo
exec uvicorn backend.app.main:app --reload --port "${PORT:-8000}"
