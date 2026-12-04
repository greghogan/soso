"""Create offline editions or seasonal workshop, guide and worksheet collections."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from shutil import copyfileobj
from string import Template
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from . import print_lab
from .identity import check_pair
from .build_standalone import write as write_standalone, license_files
from .package_distributions import write_runtime

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = Path(__file__).with_name("catalog")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def catalog(site, paths=None):
    index = site / "catalog-data.json"
    require(index.is_file(), f"Missing {index}. Run a complete build first.")
    events = {}
    for event in json.loads(index.read_text())["events"]:
        slug, year, path = event["slug"], str(event["year"]), event["path"]
        require(re.fullmatch(r"[a-z0-9-]+", slug) and re.fullmatch(r"[0-9]{4}", year)
                and path == f"events/{slug}/{year}" and path not in events, f"Invalid edition: {path}")
        if not paths or path in paths:
            events[path] = event
    if paths:
        require(set(events) == set(paths), f"Missing editions in {site}: {sorted(set(paths) - set(events))}")
    return events


def worksheet_rows(site, events):
    """Read current labels and destinations. Never infer folios from a title search."""
    from bs4 import BeautifulSoup
    import pymupdf

    rows = []
    for slug, event in events.items():
        base = site / event["path"]
        found = set()
        for kind in ("study", "build"):
            doc = event["documents"].get(kind, {})
            if "interactive" not in doc:
                continue
            guide = base / doc["interactive"]
            if not guide.is_file():
                continue
            text = guide.read_text()
            inventory=[item for item in event.get("worksheets",[]) if item["kind"]==kind]
            if "printable-worksheet" not in text and not inventory:
                continue
            sections = BeautifulSoup(text, "html.parser").select("section.printable-worksheet")
            if "worksheets" in event:
                require([s["id"] for s in sections]==["worksheet-"+r["id"] for r in inventory],f"Stale inventory for {slug}")
            with pymupdf.open(base / doc["pdf"]) as doc:
                destinations = doc.resolve_names()
                for number,section in enumerate(sections):
                    key = section["id"].removeprefix("worksheet-")
                    require(re.fullmatch(r"[a-zA-Z0-9_-]+", key), f"Bad worksheet ID in {guide}")
                    link = section.select_one("a.sheet-file")["href"]
                    require(link == f"worksheets/{slug}-{key}.pdf", f"Unexpected link in {guide}: {link}")
                    path = guide.parent / link
                    require(path not in found and path.is_file(), f"Missing or duplicate sheet: {path}")
                    found.add(path)
                    row=inventory[number] if inventory else dict(title=section.h3.get_text(strip=True),status=section.select_one(".sheet-tools strong").get_text(strip=True),destination="worksheet:"+key,href=link)
                    require(row["href"]==link,f"Unexpected sheet {link}")
                    page = destinations[row["destination"]]["page"] + 1
                    require(1 <= page <= len(doc), f"Invalid page for {path}")
                    with pymupdf.open(path) as sheet:
                        require(len(sheet) == 1 and sheet[0].rect == doc[page-1].rect,
                                f"Check worksheet length and size: {path}")
                    rows.append(dict(kind=kind, name=event["name"], key=key, page=page,
                                     title=row["title"], status=row["status"],
                                     path=path, out=f"{kind}/{slug}/{page:02}-{key}.pdf"))
        require(found == set((base / "web/worksheets").glob("*.pdf")), f"Unlinked sheet for {slug}")
    require(rows, "No worksheet links found. Run a complete season build first.")
    return sorted(rows, key=lambda row: (row["kind"], row["name"], row["page"]))


def worksheet_index(rows, year=print_lab.DEFAULT_YEAR):
    items = []
    counts = Counter(row["kind"] for row in rows)
    for row in rows:
        label = row["status"].split(" · ")[0].replace("Practice sheet", "Practice")
        tag = "flight" if row["key"] in print_lab.SEASONS.get(str(year),{}).get("flight_logs",[]) else "draft" if label == "Draft only" else ""
        kind = row["kind"]
        items.append(
            f'<li data-kind="{kind}" data-use="{tag}"><div><strong>{escape(row["name"])}</strong>'
            f'<small>{kind.capitalize()} guide</small></div><a href="{escape(row["out"])}" '
            f'target="_blank" rel="noopener">{escape(row["title"])}<span class="ext"> PDF ↗</span></a>'
            f'<span class="status {tag}">{escape(label)}</span></li>')
    template=TEMPLATES / f"worksheets-{year}.html"
    return Template((template if template.exists() else TEMPLATES/"worksheets.html").read_text()).substitute(year=year,
        rows="\n".join(items), total=len(rows), build_count=counts["build"], study_count=counts["study"]
    ).encode()


def archive(target, files):
    """Stream the PDFs and verify each archive member against its source."""
    with ZipFile(target, "x", ZIP_DEFLATED) as z:
        for key, source in sorted(files.items()):
            info = ZipInfo(key)
            info.compress_type = ZIP_DEFLATED
            if isinstance(source, bytes):
                z.writestr(info, source)
            else:
                with source.open("rb") as src, z.open(info, "w") as dst:
                    copyfileobj(src, dst)
    with ZipFile(target) as z:
        require(sorted(z.namelist()) == sorted(files), f"Archive inventory mismatch: {target}")
        for key, source in files.items():
            with z.open(key) as f:
                digest = file_hash(f)
            if isinstance(source, bytes):
                expected = sha256(source).digest()
            else:
                with source.open("rb") as f:
                    expected = file_hash(f)
            require(digest == expected, f"Archive mismatch: {key}")


def file_hash(stream):
    digest = sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.digest()


def worksheets(site, events, out, year=print_lab.DEFAULT_YEAR):
    rows = worksheet_rows(site, events)
    files = {row["out"]: row["path"] for row in rows}
    files.update(license_files(site))
    files["index.html"] = worksheet_index(rows, year)
    target = out / f"{year}-printable-worksheets.zip"
    archive(target, files)
    with ZipFile(target) as z:
        z.extractall(out / "worksheets")
    return target, len(rows)


def workshop(out, year=print_lab.DEFAULT_YEAR):
    """Render the portable plan pages with their own local assets in a fresh directory."""
    from playwright.sync_api import sync_playwright
    import pymupdf

    with TemporaryDirectory(dir=out) as scratch:
        folder = Path(scratch)
        subprocess.run([sys.executable, str(print_lab.ROOT / "catalog.py"),
                        "--output", str(folder), "--year", year], check=True)
        models = out / "workshop-models.zip"
        (folder / models.name).rename(models)
        (folder / "bench-log.csv").rename(out / "bench-log.csv")
        booklet = out / f"{year}-workshop.pdf"
        with sync_playwright() as pl:
            import os
            browser = pl.chromium.launch(executable_path=os.getenv("SOSO_CHROMIUM"))
            page = browser.new_page(offline=True)
            page.goto((folder / "gallery/plans.html").as_uri())
            page.emulate_media(media="print")
            page.evaluate("async () => Promise.all([...document.images].map(i => i.decode()))")
            page.pdf(path=booklet, print_background=True, prefer_css_page_size=True, tagged=True)
            browser.close()
        plans = sorted(print_lab.plans_for(year), key=lambda plan: plan["id"])
        with pymupdf.open(booklet) as pdf:
            require(len(pdf) == len(plans), "Expected one workshop page per plan")
            for sheet, plan in zip(pdf, plans):
                text = " ".join(sheet.get_text().split())
                require(plan["name"] in text and "Bench notes" in text and
                        sheet.rect == pymupdf.Rect(0, 0, 612, 792), f"Check layout: {plan['id']}")
    return models, booklet


def build_guides(site, events, out, year=print_lab.DEFAULT_YEAR):
    profile = print_lab.SEASONS[year]
    sheets, count = worksheets(site, events, out, year)
    models, booklet = workshop(out, year)
    files = license_files(site)
    files.update({path.name: path for path in (models, booklet, sheets)})
    listing = []
    for slug, event in sorted(events.items()):
        if "build" in event["documents"]:
            name = f"{slug}/build-guide.pdf"
            files[name] = site / event["path"] / "build-guide.pdf"
            listing.append(f"{event['name']}   {name}")
    for slug in profile["study_guides"]:
        files[f"{slug}/study-guide.pdf"] = site / events[slug]["path"] / "study-guide.pdf"
    for slug, names in profile["practice"].items():
        for name in names:
            files[f"{slug}/{name}"] = site / events[slug]["path"] / "web/interactives" / name
    intro = f"""SOSO · {year} build guides

Extract this archive. Each event folder contains its build guide.
{profile["instructions"]}
Use {year}-workshop.pdf for the three methods and bench notes. Extract
{year}-printable-worksheets.zip to browse all {count} sheets from index.html.
Extract workshop-models.zip and open its index.html for the model gallery,
editable source files, STEP and STL examples, and practice log.

These guides are independent rehearsal materials. Confirm the rules and trial
format with your organizer. Model dimensions and print estimates need physical
checks. The guides do not establish actual device performance or contest approval.

"""
    files["README.txt"] = (intro + "\n".join(listing) + "\n").encode()
    archive(out / f"{year}-build-guides.zip", files)
    print(f"Verified {len(listing)} build guides, {count} worksheets and {len(print_lab.plans_for(year))} plans.")


def offline(candidates, events, out):
    """Package one event at a time, even when no old batch manifest exists."""
    for folder in ("distributions", "standalone"):
        dest = out / folder
        dest.mkdir()
        records = []
        for event in sorted(events.values(), key=lambda e: e["path"]):
            slug, year = event["slug"], str(event["year"])
            if folder == "standalone":
                with (dest / f"{slug}-{year}.html").open("xb") as stream:
                    record,_ = write_standalone(stream,candidates,slug,year=year)
            else:
                target = dest / f"{slug}-{year}-offline.zip"
                record = write_runtime(target,candidates,event)
            records.append(record)
        (dest / "MANIFEST.json").write_text(json.dumps(records, indent=2) + "\n")
        print(f"Packaged {len(records)} events in {folder}.")


def package(site, candidates, output, collection, paths=None):
    require(not output.exists() and not output.is_symlink(), f"Choose a new directory: {output}")
    require(not output.is_relative_to(ROOT) or output.is_relative_to(ROOT / "build"),
            "Choose a directory under build/ or outside the repository")
    events = catalog(site, paths)
    seasons = {}
    if collection != "offline":
        from .seasons import SeasonContext
        seasons = SeasonContext.from_events(events.values()).by_year
        for year, selected in seasons.items():
            if collection in ("guides", "workshop", "all"):
                require(year in print_lab.SEASONS, f"Missing authored collection profile for {year}")
                builds = {slug for slug, e in selected.items() if "build" in e["documents"]}
                require(builds == set(print_lab.LESSONS[year]), f"Select the complete {year} workshop season")
                profile = print_lab.SEASONS[year]
                if collection != "workshop":
                    needed = set(profile["study_guides"]) | set(profile["practice"])
                    require(needed <= selected.keys(), f"Missing companion editions for {year}")
    if collection in ("all", "offline"):
        require(catalog(candidates, paths) == events, "Site and candidate catalogs differ")
        check_pair(site, candidates,verify_files=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".collections-", dir=output.parent) as staging:
        work = Path(staging) / "output"
        work.mkdir()
        for year, current in seasons.items():
            directory = work if len(seasons) == 1 else work / year
            directory.mkdir(exist_ok=True)
            if collection == "workshop":
                workshop(directory, year)
            if collection == "worksheets":
                _, count = worksheets(site, current, directory, year)
                print(f"Verified {count} worksheets for {year}.")
            if collection in ("all", "guides"):
                build_guides(site, current, directory, year)
        if collection in ("all", "offline"):
            offline(candidates, events, work)
        work.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", nargs="?", default="guides",
                        choices=("guides", "worksheets", "workshop", "offline", "all"))
    parser.add_argument("--edition", action="append", help="Registered edition path, repeatable")
    parser.add_argument("--site", type=Path, default=ROOT / "build/site")
    parser.add_argument("--candidates", type=Path, default=ROOT / "build/candidates")
    parser.add_argument("--output-directory", type=Path, default=ROOT / "build/collections")
    args = parser.parse_args()
    try:
        package(args.site.resolve(), args.candidates.resolve(), args.output_directory.resolve(),
                args.collection, args.edition)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Collections written to {args.output_directory}")


if __name__ == "__main__":
    main()
