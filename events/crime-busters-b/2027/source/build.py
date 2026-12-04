#!/usr/bin/env python3
"""Render the shared guide and populate the timed case from its lessons."""
from html import escape
import json
import os
from pathlib import Path
import subprocess
import sys

SOURCE = Path(__file__).resolve().parent
EVENT = SOURCE.parent
ROOT = EVENT.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
from build_paths import event_output

STATIONS = (
    ("case-brief", "Case file", 0),
    ("case-solids", "Solids", 28),
    ("case-liquids", "Liquids and metal", 22),
    ("case-trace", "Trace materials", 10),
    ("case-ink", "Ink", 5),
    ("case-impressions", "Impressions", 10),
    ("case-verdict", "Verdict", 25),
)

def table_content(table):
    if not table:
        return ""
    head = "".join(f'<th scope="col">{escape(text)}</th>' for text in table["headers"])
    rows = []
    for first, *rest in table["rows"]:
        cells = "".join(f"<td>{escape(cell)}</td>" for cell in rest)
        rows.append(f'<tr><th scope="row">{escape(first)}</th>{cells}</tr>')
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

def exhibit(row, points):
    title = escape(row["title"])
    ident = row["id"]
    panels = "".join(f'<p><strong>{escape(heading)}.</strong> {escape(body)}</p>'
                     for heading, body in row["panels"])
    figures = "".join(
        f'<figure><div class="exhibit-image" tabindex="0" role="region" aria-label="Evidence image. Scroll horizontally if needed."><img src="../assets/diagrams/{Path(fig["file"]).name}" alt="{escape(fig["alt"], quote=True)}"></div>'
        f'<figcaption>{escape(fig["caption"])}</figcaption></figure>'
        for fig in row.get("figures", ())
    )
    evidence = f'<div>{panels}{table_content(row.get("table"))}{figures}</div>'
    response = (f'<div class="response"><label for="{ident}-answer">{escape(row["question"])}</label>'
                f'<textarea id="{ident}-answer" rows="8"></textarea></div>') if points else ""
    return (f'<section id="{ident}"><h2>{title}</h2><p class="deck">{escape(row["deck"])}</p>'
            f'<div class="{"station-grid" if response else "brief"}">{evidence}{response}</div></section>')

def populate_case(path):
    content = json.loads((SOURCE / "crime-busters-study.json").read_text())["lessons"]
    by_id = {row["id"]: row for row in content}
    nav, sections, keys = [], [], []
    if sum(points for _, _, points in STATIONS) != 100:
        raise ValueError("The case must total 100 points.")
    for key, label, points in STATIONS:
        ident = f"cbb-{key}"
        nav.append(f'<a href="#{ident}">{escape(label)}</a>')
        row = by_id[ident]
        sections.append(exhibit(row, points))
        if not points:
            continue
        rubric = " ".join(body for heading, body in row["panels"] if heading == "Scoring" or "points" in heading)
        keys.append(
            f'<div class="key"><h3 tabindex="-1">{escape(label)} · {points} points</h3>'
            f'<p>{escape(row["answer"])}</p><p class="rubric">{escape(rubric)}</p>'
            f'<label for="{ident}-mark">Points <input id="{ident}-mark" data-points type="number"'
            f' min="0" max="{points}" value="0" step="1"> / {points}</label></div>'
        )
    output = path.read_text()
    for marker, parts in (("STATIONS", nav), ("EXHIBITS", sections), ("KEYS", keys)):
        token = f"@@{marker}@@"
        if output.count(token) != 1:
            raise ValueError(f"Expected one case insertion point: {token}")
        output = output.replace(token, "\n".join(parts))
    path.write_text(output)

if __name__ == "__main__":
    subprocess.run([sys.executable, str(ROOT / "shared/build_thermo.py"), *sys.argv[1:]], check=True,
                   env={**os.environ, "SOSO_EVENT_DIR": str(EVENT)})
    populate_case(event_output(EVENT) / "web/interactives/field-case.html")
