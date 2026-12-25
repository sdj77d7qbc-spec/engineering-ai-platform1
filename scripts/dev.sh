#!/usr/bin/env bash
# Start backend (and optionally frontend) for local development.
set -euo pipefail
cd "$(dirname "$0")/.."
uvicorn backend.app.main:app --reload
