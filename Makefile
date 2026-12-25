.PHONY: install dev test lint fmt type up down

install:
	pip install -e ".[dev,ai,reports,mcp]"

dev:
	uvicorn backend.app.main:app --reload

test:
	pytest

lint:
	ruff check .

fmt:
	ruff format .

type:
	mypy backend engineering

up:
	docker compose up --build

down:
	docker compose down
