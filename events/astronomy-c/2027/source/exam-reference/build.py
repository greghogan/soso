#!/usr/bin/env python3
"""Build the Astronomy C team binder with immutable cached source photographs."""
import json
from pathlib import Path
import re
import sys

from PIL import Image
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
EVENT = HERE.parents[1]
ROOT = EVENT.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
from build_paths import event_output
from tex_compiler import compile_xelatex
from exam_reference import validate_page_navigation
from provenance import source_index
from raster_assets import decoded_asset, tex_photo
sys.path.insert(0, str(ROOT))
from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size

ESCAPES = dict(zip("\\{}&%#$", (
    r"\textbackslash{}", r"\{", r"\}", r"\&", r"\%", r"\#", r"\$")))

def tex(s):
    return "".join(ESCAPES.get(ch, ch) for ch in s)

def main():
    out = event_output(EVENT) / "build/exam-reference"
    out.mkdir(parents=True, exist_ok=True)
    event = next(e for e in load(ROOT) if e["path"] == EVENT.relative_to(ROOT).as_posix())
    if reference_page_limit(event) is not None:
        raise ValueError("Expected a verified unlimited team binder")
    objects = json.loads((HERE / "objects.json").read_text())
    license_records = source_index(ROOT)
    def figure(key):
        row = license_records["astro-c-" + key]
        return tex_photo(decoded_asset(ROOT / row["path"], out / "decoded-assets"), out / "tex-assets")

    # Display only Fig. 5(a). Preserve the exact full source JPEG in the
    # verified cache; create a disposable, lossless panel crop for this PDF.
    power = figure("m82-xray-pulsation")
    panel = out / "m82-power-a.png"
    with Image.open(power) as image:
        if image.size != (2100, 795):
            raise ValueError("Unexpected M82 power-spectrum source dimensions")
        cropped = image.crop((0, 0, 1063, 795))
        options = {k: image.info[k] for k in ("icc_profile",) if image.info.get(k)}
        cropped.save(panel, **options)
    evidence = {
        "@@M82_LOCATION@@": figure("m82-xray-localization").as_posix(),
        "@@M82_POWER@@": panel.as_posix(),
        "@@SN2014J_ECHO@@": figure("sn2014j-light-echo").as_posix(),
    }
    flat = (HERE / "reference.tex").read_text()
    destinations = {}
    header_count = 1
    for command, key in re.findall(r"^\\(bpage|bpart)\{([a-z][a-z0-9-]*)\}", flat, re.MULTILINE):
        if key in destinations:
            raise ValueError(f"Repeated reference destination: {key}")
        if command == "bpage":
            header_count += 1
        destinations[key] = header_count

    index_links = []
    pages = []
    for n, obj in enumerate(objects, header_count + 1):
        key = "object-" + obj["id"]
        if not re.fullmatch(r"object-[a-z0-9]+", key) or key in destinations:
            raise ValueError(f"Invalid repeated object id: {key}")
        name = tex(obj["name"])
        destinations[key] = n
        index_links.append(rf"\bentry{{{key}}}{{{name}}}")
        row = license_records["astro-c-" + obj["img"]]
        source = figure(obj["img"])
        if not source.is_file():
            raise FileNotFoundError(source)
        github_safe = str(source).replace("\\", "/")
        pages.append(
            rf"\bpage{{{key}}}{{{name}}}{{Roster object · identifying features and observations}}" + "\n"
            + rf"\begin{{plate}}\includegraphics[width=.98\linewidth,height=.48\textheight,keepaspectratio]{{{github_safe}}}\end{{plate}}" + "\n"
            + rf"\platecredit{{\href{{{row['source_url']}}}{{{tex(row['creator'])}}} · \href{{{row['license_url']}}}{{{tex(row['license'])}}}.}}" + "\n"
            + "\n".join(rf"\cue{{{label}}}{{{tex(obj[field])}}}" for label, field in
                        (("Identifying features", "see"), ("Diagnostic evidence", "reason"), ("Limits", "trap"))))
        if obj["id"] == "ngc4536":
            pages[-1] += "\n" + (HERE / "ngc4536-distance.tex").read_text()
        if obj["id"] == "gw":
            pages[-1] += "\n" + (HERE / "gw170817-hubble.tex").read_text()
    endings = [r"\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X@{}}"]
    endings += [left + " & " + right + r"\\" for left, right in zip(index_links[::2], index_links[1::2] + [""])]
    endings.append(r"\end{tabularx}")
    num_pages = header_count + len(objects)
    source = (flat.replace("@@NOTICE@@", str(ROOT / "shared/publication-notice.tex"))
              .replace("@@STYLE@@", (ROOT / "shared/exam-reference-style.tex").read_text())
              .replace("@@COUNT@@", str(num_pages)).replace("@@INDEX@@", "\n".join(endings))
              .replace("@@DOSSIERS@@", "\n".join(pages)))
    for token, path in evidence.items():
        source = source.replace(token, path)
    texfile = out / "exam-reference.tex"
    texfile.write_text(source)
    compile_xelatex(texfile)
    reader = PdfReader(out / "exam-reference.pdf")
    if len(reader.pages) != num_pages:
        raise ValueError(f"Expected {num_pages} pages, got {len(reader.pages)}")
    for pg in reader.pages:
        validate_reference_page_size(event, pg.mediabox.width, pg.mediabox.height)
        if (float(pg.mediabox.width), float(pg.mediabox.height)) != (612.0, 792.0):
            raise ValueError("Reference inserts must be US Letter")
        if not pg.extract_text().strip():
            raise ValueError("Empty reference page")
    index_links = []
    for annotation in reader.pages[0].get("/Annots", ()):
        action = annotation.get_object().get("/A", {})
        key = str(action.get("/D", ""))
        if action.get("/S") == "/GoTo" and key in destinations:
            index_links.append(key)
    if len(index_links) != len(destinations) or set(index_links) != set(destinations):
        raise ValueError("Reference index must link once to every topic and roster destination")
    for key, n in destinations.items():
        if reader.get_destination_page_number(reader.named_destinations[key]) != n - 1:
            raise ValueError(f"Wrong printed index position: {key}")
    validate_page_navigation(reader, index_only=True)
    print(f"Built {num_pages} Astronomy C binder pages: {out}/exam-reference.pdf")

if __name__ == "__main__":
    main()

