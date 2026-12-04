#!/usr/bin/env python3
"""Build a Meteorology B binder candidate from approved, hash-pinned sources."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
EVENT = HERE.parents[1]
ROOT = Path(os.environ["SOSO_MET_PROOF_ROOT"]) if "SOSO_MET_PROOF_ROOT" in os.environ else EVENT.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
from build_paths import event_output
from tex_compiler import compile_xelatex
from exam_reference import validate_page_navigation

PAGES = 12


def main():
    out = event_output(EVENT) / "build/exam-reference"
    out.mkdir(parents=True, exist_ok=True)
    proof_originals = os.environ.get("SOSO_MET_PROOF_ORIGINALS")
    assets = {}
    for record in json.loads((HERE / "assets.json").read_text())["included"]:
        asset_hash = record["sha256"]
        source = (Path(proof_originals) / record["file"] if proof_originals else
                  ROOT / "assets/cache/sha256" / asset_hash[:2] / asset_hash)
        if not source.is_file() or sha256(source.read_bytes()).hexdigest() != asset_hash:
            raise ValueError(f"Missing or changed official original: {record['id']}")
        asset = out / record["file"]
        if source.resolve() != asset.resolve():
            shutil.copyfile(source, asset)
        assets[record["id"]] = asset

    svg = out / "us-states.svg"
    states = out / "us-states.pdf"
    subprocess.run([sys.executable, str(HERE / "render-state-map.py"), str(assets["met-census-boundaries"]), str(svg)], check=True)
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(states), str(svg)], check=True)

    storm_svg, storm = out / "helene-track.svg", out / "helene-track.pdf"
    subprocess.run([sys.executable, str(HERE / "render-helene.py"), str(assets["met-census-boundaries"]),
                    str(HERE / "helene-positions.csv"), str(storm_svg)], check=True)
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(storm), str(storm_svg)], check=True)

    radar = out / "newton-radar.pdf"
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(radar),
                    str(EVENT / "assets/diagrams/newton-radar.svg")], check=True)

    values = {
        "STYLE": ROOT / "shared/exam-reference-style.tex",
        "NOTICE": ROOT / "shared/publication-notice.tex",
        "SURFACE": assets["met-nws-iowa-front"],
        "HELENE": storm,
        "STATE_MAP": states,
        "NEWTON_RADAR": radar,
    }
    text = (HERE / "reference.tex").read_text()
    for key, value in values.items():
        text = text.replace("@@" + key + "@@", str(value))
    if "@@" in text:
        raise ValueError("Unresolved source placeholder")
    tex = out / "exam-reference.tex"
    tex.write_text(text)
    compile_xelatex(tex)
    pdf = out / "exam-reference.pdf"
    reader = PdfReader(pdf)
    if len(reader.pages) != PAGES:
        raise ValueError(f"Expected {PAGES} pages; got {len(reader.pages)}.")
    if any((int(p.mediabox.width), int(p.mediabox.height)) != (612, 792) for p in reader.pages):
        raise ValueError("Expected US Letter reference")
    validate_page_navigation(reader, index_only=True)
    for page in range(2, PAGES + 1):
        nav = f"met-page-{page}"
        if reader.get_destination_page_number(reader.named_destinations[nav]) != page - 1:
            raise ValueError(f"Incorrect index destination: {nav}")
    print(f"Built and checked {PAGES} pages: {pdf}")


if __name__ == "__main__":
    main()
