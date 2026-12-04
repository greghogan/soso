#!/usr/bin/env python3
"""Compile the Division C physics reference from its common core and local appendix."""
from pathlib import Path
import json
import sys

from pypdf import PdfReader

from physics_c_source import make_reference
from build_paths import event_output
from tex_compiler import compile_xelatex
from exam_reference import validate_page_navigation


def build(event, root):
    sys.path.insert(0, str(root))
    from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size

    slug = event.parent.name
    count = {"circuit-lab-c": 9, "thermodynamics-c": 7}[slug]
    circuit = slug == "circuit-lab-c"
    out = event_output(event) / "build/exam-reference"
    out.mkdir(parents=True, exist_ok=True)
    source = make_reference(root, slug, event / "source/exam-reference/appendix.tex")
    source = source.replace("@@STYLE@@", (root / "shared/exam-reference-style.tex").read_text())
    source = source.replace("@@NOTICE@@", str(root / "shared/publication-notice.tex"))
    tex = out / "exam-reference.tex"
    tex.write_text(source)
    compile_xelatex(tex)
    reader = PdfReader(out / "exam-reference.pdf")
    if len(reader.pages) != count:
        raise ValueError(f"Expected {count} authored reference pages, not {len(reader.pages)}.")
    entry = next(entry for entry in load(root) if entry["path"] == event.relative_to(root).as_posix())
    limit = reference_page_limit(entry)
    if limit is not None and count > limit:
        raise ValueError("Reference exceeds recorded allowance.")
    for page in reader.pages:
        validate_reference_page_size(entry, float(page.mediabox.width), float(page.mediabox.height))
        if not page.extract_text().strip():
            raise ValueError("Reference contains an empty page.")
    validate_page_navigation(reader, index_only=circuit)
    page_targets = {f"{'circuit-tab-' if circuit else 'p'}{i}": i - 1 for i in range(2, count + 1)}
    links = set()
    for annotation in reader.pages[0].get("/Annots", ()):
        action = annotation.get_object().get("/A", {})
        name = str(action.get("/D", ""))
        if action.get("/S") == "/GoTo" and name in page_targets:
            links.add(name)
    if links != page_targets.keys():
        raise ValueError(f"Topic index missing these targets: {page_targets.keys() - links}")
    for name, i in page_targets.items():
        dest = reader.named_destinations.get(name)
        if dest is None or reader.get_destination_page_number(dest) != i:
            raise ValueError(f"Topic index destination not on expected page: {name}")
    (out / "layout-check.json").write_text(json.dumps({
        "pages": count, "page_limit": limit,
        "status": "compiled-and-structurally-checked-not-visual-approval",
    }, indent=2) + "\n")
    print("Built reference candidate:", out / "exam-reference.pdf")

