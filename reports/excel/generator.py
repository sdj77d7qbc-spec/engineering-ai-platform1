"""Generate Excel calculation reports."""
from __future__ import annotations

from pathlib import Path


def generate(path: str | Path, title: str, rows: list[dict[str, object]]) -> None:
    from integrations.excel.client import write_results

    write_results(path, rows)
