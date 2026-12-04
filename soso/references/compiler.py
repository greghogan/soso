"""Compile authored reference documents independently of guide production."""

import json
from pathlib import Path
from pypdf import PdfReader
from shared.build_paths import event_output
from shared.tex_compiler import compile_xelatex
from shared.exam_reference import validate_page_navigation
from soso.site.event_registry import (
    load,
    reference_page_limit,
    validate_reference_page_size,
)


def compile_reference(
    here: Path, *, pages: int, sides=(), system_font_maps=False, index_prefix=None
):
    HERE = here
    EVENT = HERE.parents[1]
    ROOT = EVENT.parents[2]
    out = event_output(EVENT) / "build/exam-reference"
    out.mkdir(parents=True, exist_ok=True)
    text = (
        (HERE / "reference.tex")
        .read_text()
        .replace("@@STYLE@@", (ROOT / "shared/exam-reference-style.tex").read_text())
        .replace("@@NOTICE@@", str(ROOT / "shared/publication-notice.tex"))
    )
    tex = out / "exam-reference.tex"
    tex.write_text(text)
    compile_xelatex(tex, system_font_maps=system_font_maps)
    pdf = out / "exam-reference.pdf"
    reader = PdfReader(pdf)
    if len(reader.pages) != pages:
        raise ValueError(f"Expected {pages} reference pages, inspect overflow.")
    event = next(
        e for e in load(ROOT) if e["path"] == EVENT.relative_to(ROOT).as_posix()
    )
    limit = reference_page_limit(event)
    if not sides and limit is not None and len(reader.pages) > limit:
        raise ValueError("Reference exceeds recorded rules allowance.")
    for page in reader.pages:
        validate_reference_page_size(
            event, float(page.mediabox.width), float(page.mediabox.height)
        )
        if not page.extract_text().strip():
            raise ValueError("Reference contains an empty page.")
    validate_page_navigation(reader, index_only=bool(index_prefix))
    if sides:
        if limit != 2 or event["reference_constraints"]["allocation"] != "participant":
            raise ValueError("The packet assumes one duplex sheet per participant.")
        if len(sides) != pages or [item.title for item in reader.outline] != list(
            sides
        ):
            raise ValueError("The print-side bookmarks are missing or out of order.")
        for page, title in zip(reader.pages, sides):
            if title not in " ".join(page.extract_text().split()):
                raise ValueError(f"Expected reference side: {title}")
        pdf.replace(event_output(EVENT) / "exam-reference.pdf")
        return
    if index_prefix:
        validate_index(reader, index_prefix, pages)
    (out / "layout-check.json").write_text(
        json.dumps(
            {
                "pages": len(reader.pages),
                "page_limit": limit,
                "status": "compiled-and-structurally-checked-not-visual-approval",
            },
            indent=2,
        )
        + "\n"
    )
    print("Built reference candidate:", pdf)


def validate_index(reader, prefix, pages):
    index_targets = {f"{prefix}{n}": n - 1 for n in range(2, pages + 1)}
    links = []
    for ref in reader.pages[0].get("/Annots", ()):
        action = ref.get_object().get("/A", {})
        dest = str(action.get("/D", ""))
        if action.get("/S") == "/GoTo" and dest.startswith(prefix):
            links.append(dest)
    if len(links) != len(index_targets) or set(links) != set(index_targets):
        raise ValueError("Reference topic index links are incorrect.")
    for name, page_no in index_targets.items():
        target = reader.named_destinations.get(name)
        if target is None or reader.get_destination_page_number(target) != page_no:
            raise ValueError(f"Reference topic index destination is incorrect: {name}")
