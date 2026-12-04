#!/usr/bin/env python3
"""Build a featured-trial reference using one B/C source and a C flow page."""
from pathlib import Path
import json
import re
import sys

from pypdf import PdfReader
from build_paths import event_output
from tex_compiler import compile_xelatex


def build(event, root):
    sys.path.insert(0, str(root))
    from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size
    slug = event.parent.name
    division = {"hydraulics-b": "B", "hydraulics-c": "C"}[slug]
    c = division == "C"
    pages = 4 if c else 3
    common = root / "shared" / "hydraulics-2027"
    lookup = (r"Narrow pipe, velocity change or terminal speed?& \lec{4}{C flow equations}." + r"\\") if c else ""
    entries = {
        "@@DIVISION@@": division,
        "@@SLUG_DIVISION@@": division.lower(),
        "@@PAGES@@": str(pages),
        "@@STYLE@@": (root / "shared" / "exam-reference-style.tex").read_text(),
        "@@NOTICE@@": str(root / "shared" / "publication-notice.tex"),
        "@@FLOW_INDEX@@": lookup,
        "@@FLOW_PAGE@@": (common / "flow-c.tex").read_text() if c else "",
        "@@RULE_PAGES@@": "C67--C69" if c else "B64--B66",
    }
    text = (common / "reference.tex").read_text()
    for token, value in entries.items():
        if text.count(token) != 1 and token != "@@DIVISION@@":
            raise ValueError(f"Bad Hydraulics template token: {token}")
        text = text.replace(token, value)
    if re.search(r"@@[A-Z_]+@@", text):
        raise ValueError("Unexpanded Hydraulics template token")
    out = event_output(event) / "build/exam-reference"
    out.mkdir(parents=True, exist_ok=True)
    tex = out / "exam-reference.tex"
    tex.write_text(text)
    compile_xelatex(tex)
    entry = next(entry for entry in load(root) if entry["path"] == event.relative_to(root).as_posix())
    limit = reference_page_limit(entry)
    reader = PdfReader(out / "exam-reference.pdf")
    if len(reader.pages) != pages or (limit is not None and pages > limit):
        raise ValueError("Hydraulics reference page count does not match the edition.")
    for page in reader.pages:
        validate_reference_page_size(entry, float(page.mediabox.width), float(page.mediabox.height))
        if not page.extract_text().strip():
            raise ValueError("Blank reference page.")
    # The first-page table intentionally links to every later page; those pages link back.
    from collections import Counter
    index = Counter()
    for annotation in reader.pages[0].get("/Annots", ()):
        action = annotation.get_object().get("/A", {})
        dest = str(action.get("/D", ""))
        if action.get("/S") == "/GoTo" and dest.startswith("exam-page-"):
            index[dest] += 1
    expected = Counter({f"exam-page-{i}": 1 for i in range(2, pages + 1)})
    if index != expected:
        raise ValueError("Hydraulics index links missing or duplicated.")
    # Validate later pages without treating the index's forward links as a footer.
    for i, page in enumerate(reader.pages, 1):
        name = f"exam-page-{i}"
        dest = reader.named_destinations.get(name)
        if dest is None or reader.get_destination_page_number(dest) != i - 1:
            raise ValueError(f"Invalid Hydraulics link target: {name}")
        if i > 1:
            refs = [a.get_object().get("/A", {}) for a in page.get("/Annots", ())]
            targets = [str(r.get("/D", "")) for r in refs if r.get("/S") == "/GoTo"]
            if targets != ["exam-page-1"]:
                raise ValueError(f"Missing or invalid return link on Hydraulics p. {i}")
    (out / "layout-check.json").write_text(json.dumps({
        "pages": pages, "page_limit": limit,
        "status": "compiled-and-structurally-checked-not-visual-approval",
    }, indent=2) + "\n")
    print("Built reference candidate:", out / "exam-reference.pdf")

