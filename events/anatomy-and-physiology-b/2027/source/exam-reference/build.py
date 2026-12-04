#!/usr/bin/env python3
"""Compile the division's one-sheet Anatomy & Physiology reference."""

import os
from pathlib import Path
import sys

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[5]
EVENT = Path(os.environ.get("SOSO_EVENT_DIR", Path(__file__).resolve().parents[1]))
sys.path[:0] = [str(ROOT), str(ROOT / "shared")]

from build_paths import event_output
from tex_compiler import compile_xelatex
from exam_reference import validate_page_navigation
from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size


def main():
    out = event_output(EVENT) / "build" / "exam-reference"
    out.mkdir(parents=True, exist_ok=True)
    template = (EVENT / "source" / "exam-reference" / "reference.tex").read_text()
    tex = out / "exam-reference.tex"
    tex.write_text(
        template.replace("@@STYLE@@", (ROOT / "shared" / "exam-reference-style.tex").read_text())
        .replace("@@NOTICE@@", str(ROOT / "shared" / "publication-notice.tex"))
    )
    compile_xelatex(tex, system_font_maps=True)

    pdf = out / "exam-reference.pdf"
    reader = PdfReader(pdf)
    path = EVENT.relative_to(ROOT).as_posix()
    record = next(event for event in load(ROOT) if event["path"] == path)
    limit = reference_page_limit(record)
    if len(reader.pages) != 2 or (limit is not None and len(reader.pages) > limit):
        raise ValueError(f"Expected two printable sides. Got {len(reader.pages)}.")
    for page in reader.pages:
        validate_reference_page_size(record, float(page.mediabox.width), float(page.mediabox.height))
        if not page.extract_text().strip():
            raise ValueError("An exam reference page is empty.")
    validate_page_navigation(reader)
    print(f"Built the two-sided reference: {pdf}")


if __name__ == "__main__":
    main()
