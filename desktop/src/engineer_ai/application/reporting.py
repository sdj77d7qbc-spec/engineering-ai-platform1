from html import escape
from pathlib import Path
from datetime import datetime


def export_project_html(project, calculations, destination: Path):
    rows = []
    for calc in calculations:
        rows.append(
            "<section><h2>{}</h2><p><b>Discipline:</b> {} | <b>Status:</b> {}</p>"
            "<h3>Inputs</h3><pre>{}</pre><h3>Assumptions</h3><pre>{}</pre>"
            "<h3>Results / notes</h3><pre>{}</pre></section>".format(
                escape(calc["title"]), escape(calc["discipline"]), escape(calc["status"]),
                escape(calc["inputs_json"]), escape(calc["assumptions"]), escape(calc["results"])
            )
        )
    html = """<!doctype html><html><head><meta charset='utf-8'><title>ENGINEER AI report</title>
    <style>body{font:15px Arial;max-width:900px;margin:40px auto;color:#1e293b}h1{color:#17456b}
    section{border-top:1px solid #ccd5df;padding:16px 0}pre{white-space:pre-wrap;background:#f3f6f9;padding:12px}</style>
    </head><body><h1>ENGINEER AI — Project Record</h1><h2>{code} · {name}</h2>
    <p>Client: {client} | Location: {location} | Design basis: {basis}</p>
    <p>Generated: {generated}</p>{records}</body></html>""".format(
        code=escape(project["code"]), name=escape(project["name"]), client=escape(project["client"]),
        location=escape(project["location"]), basis=escape(project["design_basis"]),
        generated=datetime.now().astimezone().isoformat(timespec="minutes"), records="\n".join(rows)
    )
    destination.write_text(html, encoding="utf-8")
    return destination
