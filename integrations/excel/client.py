"""Excel read/write integration using openpyxl."""
from __future__ import annotations

from pathlib import Path


def write_results(path: str | Path, rows: list[dict[str, object]]) -> None:
    """Write a list of result dicts to a .xlsx workbook (requires openpyxl)."""
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    if rows:
        headers = list(rows[0].keys())
        ws.append(headers)
        for r in rows:
            ws.append([r.get(h) for h in headers])
    wb.save(str(path))
