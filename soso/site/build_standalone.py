"""Build one offline, asset-embedded event HTML without changing editable sources."""
from __future__ import annotations
import argparse
import base64
from io import BytesIO
from .build_catalog import discover
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from .dependencies import Compiler as Compiler, BuildError as BuildError, TOKEN as TOKEN

LICENSE_FILES = ("LICENSE.md", "NOTICE", "THIRD_PARTY_NOTICES.txt", "LICENSES/Apache-2.0.txt", "LICENSES/CC-BY-4.0.txt")

def license_files(project_root):
    root = Path(project_root)
    return {name: (root / name).read_bytes() for name in LICENSE_FILES}

def licensing_section(project_root):
    parts = ['<details class="licensing"><summary>Licensing and exceptions</summary>']
    for name, data in license_files(project_root).items():
        parts.append('<h2>' + html.escape(name) + '</h2><pre style="white-space:pre-wrap;overflow-wrap:anywhere">' + html.escape(data.decode('utf-8')) + '</pre>')
    return ''.join(parts) + '</details>'

def edition_year(project_root, slug, year=None):
    if year is not None:
        return str(year)
    available = {e['year'] for e in discover(project_root) if e['slug'] == slug}
    if len(available) != 1:
        raise BuildError(f'Choose --year for {slug}. Available seasons: {sorted(available)}')
    return available.pop()


def build(project_root, event, year=None, include_pdfs=False):
    output = BytesIO()
    stats, bundle = write(output, project_root, event, year, include_pdfs, materialize=True)
    return output.getvalue(), stats, bundle


def payload_chunks(value, identity=None):
    """Yield canonical JSON, checking each deferred binary against its compiled ID."""
    if isinstance(value, Path):
        key, mime = identity
        checksum = hashlib.sha256(mime.encode("ascii")+b"\0")
        yield b'"'
        with value.open("rb") as stream:
            while data := stream.read(3 * 65536):
                checksum.update(data)
                yield base64.b64encode(data)
        if checksum.hexdigest()!=key:
            raise BuildError("Asset changed during packaging")
        yield b'"'
    elif isinstance(value, dict):
        yield b"{"
        for index, (k,v) in enumerate(sorted(value.items())):
            if index:
                yield b","
            yield from payload_chunks(k)
            yield b":"
            context = (k,v["mime"]) if isinstance(v,dict) and isinstance(v.get("base64"),Path) else identity
            yield from payload_chunks(v,context)
        yield b"}"
    else:
        data = json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))
        yield data.replace("<","\\u003c").replace("\u2028","\\u2028").replace("\u2029","\\u2029").encode()


def write(stream, project_root, event, year=None, include_pdfs=False, *, materialize=False):
    year = edition_year(project_root, event, year)
    record = next((e for e in discover(project_root) if e["slug"] == event and e["year"] == str(year)), None)
    if record is None:
        raise BuildError("Unknown event or year")
    compiler = Compiler(Path(project_root) / "events" / event / str(year), include_pdfs, stream=not materialize)
    bundle = compiler.compile()
    entry = bundle["pages"][bundle["entry"]]
    entry["html"] = entry["html"].replace("</body>", licensing_section(project_root) + "</body>", 1)
    bundle["title"] = str(year) + " " + record["name"]
    title = html.escape(bundle["title"])
    support = Path(__file__).parent / "standalone"
    shell = (support / "shell.html").read_text()
    host = (support / "reader.js").read_text()
    before, after = shell.replace("__TITLE__", title).replace("__DISPLAY_TITLE__", html.escape(record["name"])).replace("__HOST_SCRIPT__", host).split("__PAYLOAD__")
    checksum = hashlib.sha256()
    size = 0
    def emit(chunk):
        nonlocal size
        stream.write(chunk)
        checksum.update(chunk)
        size += len(chunk)
    emit(before.encode())
    for chunk in payload_chunks(bundle):
        emit(chunk)
    emit(after.encode())
    stats = {"event": event, "year": str(year), "html_pages": len(bundle["pages"]), "unique_embedded_assets": len(bundle["assets"]),
             "source_files": len(bundle["sources"]), "source_bytes": sum(item["bytes"] for item in bundle["sources"].values()),
             "included_pdfs": len(bundle["pdfs"]), "output_bytes": size, "sha256": checksum.hexdigest()}
    return stats, bundle


ROOT = Path(__file__).resolve().parents[2]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", help="Event slug from manifests/events.json")
    parser.add_argument("--year", help="Required if this event has multiple seasons")
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument("--output", type=Path, help="New HTML path (default: build/standalone); existing files are never overwritten")
    destination.add_argument("--stdout", action="store_true", help="Write only HTML bytes to standard output")
    parser.add_argument("--include-pdfs", action="store_true", help="Embed registry-declared print PDFs too (excluded by default)")
    parser.add_argument("--project-root", type=Path, default=ROOT/"build/candidates",
                        help="Generated candidate tree (default: build/candidates)")
    args = parser.parse_args(argv)
    root = args.project_root.resolve()
    try:
        args.year = edition_year(root, args.event, args.year)
        if not args.stdout and args.output is None:
            # Never turn raw CLI selectors into an unchecked output path.
            if not re.fullmatch(r"[a-z0-9-]+", args.event) or not re.fullmatch(r"[0-9]{4}", args.year):
                raise BuildError("Expected a registered event slug and four-digit year")
            args.output = ROOT/"build"/"standalone"/f"{args.event}-{args.year}-standalone.html"
            args.output.parent.mkdir(parents=True, exist_ok=True)
        if args.output:
            target = args.output.expanduser().resolve()
            if target.is_relative_to(ROOT) and not target.is_relative_to(ROOT/"build"):
                raise BuildError("Choose an output under build/ or outside the source project")
            try:
                target.relative_to(root)
                if not target.name.endswith("-standalone.html"):
                    raise BuildError("Inside the input tree, use a *-standalone.html name or choose a separate output path")
            except ValueError as error:
                if isinstance(error, BuildError): raise
            if target.exists():
                raise BuildError("Output already exists; choose a new path: " + str(target))
            if not target.parent.is_dir():
                raise BuildError("Output parent directory does not exist: " + str(target.parent))
        selection = (root, args.event, args.year, args.include_pdfs)
        if args.stdout:
            stats, _ = write(sys.stdout.buffer,*selection)
        else:
            # A private sibling and no-clobber link make installation atomic.
            name = None
            try:
                with tempfile.NamedTemporaryFile(prefix="." + target.name + ".", dir=target.parent, delete=False) as stream:
                    name = Path(stream.name)
                    stats, _ = write(stream,*selection)
                os.link(name, target)
            finally:
                if name is not None: name.unlink(missing_ok=True)
        print(json.dumps(stats, sort_keys=True), file=sys.stderr)
    except (BuildError, OSError, UnicodeError) as error:
        parser.exit(1, "Standalone build failed: " + str(error) + "\n")


if __name__ == "__main__":
    main()

