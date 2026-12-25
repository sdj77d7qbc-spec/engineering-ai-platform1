"""Generate PDF calculation reports (reportlab)."""
from __future__ import annotations

from pathlib import Path


def generate(path: str | Path, title: str, body: str) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 760, title)
    c.setFont("Helvetica", 11)
    text = c.beginText(72, 730)
    for line in body.splitlines():
        text.textLine(line)
    c.drawText(text)
    c.showPage()
    c.save()
