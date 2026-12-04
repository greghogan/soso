#!/usr/bin/env python3
"""Build the two separately printable, one-sheet exam references."""
from pathlib import Path
import subprocess
import sys

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
EVENT = HERE.parents[1]
ROOT = EVENT.parents[2]
sys.path[:0] = [str(ROOT / "shared"), str(ROOT)]

from build_paths import event_output
from tex_compiler import compile_xelatex
from exam_reference import validate_page_navigation
from raster_assets import decoded_asset
from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size

SIDES = (
    "Chemistry sheet · Front",
    "Chemistry sheet · Back",
    "Trace-evidence sheet · Front",
    "Trace-evidence sheet · Back",
)

def main():
    output = event_output(EVENT)
    out = output / "build/exam-reference"
    out.mkdir(parents=True, exist_ok=True)
    photo = decoded_asset(EVENT / "source/photos/human-hair.jpg", out / "decoded")
    prints = out / "fingerprint-classes.pdf"
    subprocess.run(["rsvg-convert", "--format=pdf", f"--output={prints}",
                    str(EVENT / "source/figures/fingerprint-classes.svg")], check=True)
    text = (HERE / "reference.tex").read_text()
    for token, value in {
        "STYLE": (ROOT / "shared/exam-reference-style.tex").read_text(),
        "NOTICE": ROOT / "shared/publication-notice.tex",
        "HUMAN": photo,
        "PRINTS": prints,
    }.items():
        text = text.replace(f"@@{token}@@", str(value))
    tex = out / "exam-reference.tex"
    tex.write_text(text)
    compile_xelatex(tex)

    record = next(e for e in load(ROOT) if e["path"] == EVENT.relative_to(ROOT).as_posix())
    pdf = out / "exam-reference.pdf"
    reader = PdfReader(pdf)
    per_participant = reference_page_limit(record)
    if per_participant != 2 or record["reference_constraints"]["allocation"] != "participant":
        raise ValueError("The packet assumes one duplex sheet per participant.")
    if len(reader.pages) != len(SIDES):
        raise ValueError("Expected four pages, in two printable sheets.")
    for page, title in zip(reader.pages, SIDES):
        validate_reference_page_size(record, page.mediabox.width, page.mediabox.height)
        if title not in " ".join(page.extract_text().split()):
            raise ValueError(f"Expected reference side: {title}")
    if [item.title for item in reader.outline] != list(SIDES):
        raise ValueError("The four print-side bookmarks are missing or out of order.")
    validate_page_navigation(reader)
    pdf.replace(output / "exam-reference.pdf")

if __name__ == "__main__":
    main()
