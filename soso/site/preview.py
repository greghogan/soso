"""Render web previews into an isolated output tree with the offline builder."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from .build_catalog import generated, as_bytes
from .build_standalone import LICENSE_FILES
from .event_registry import command, load


def render(repo, output, entries, primary, *, as_json=False):
    if output.is_relative_to(repo) and not output.is_relative_to(repo / "build"):
        raise ValueError("Use a directory under build/ or outside the repository")
    from ..build.ownership import check

    check(repo, output, create=True, preview=True)
    destination = output / "web"
    if destination.is_symlink() or (
        destination.exists() and not (destination / ".soso-preview").is_file()
    ):
        raise ValueError(f"Unrecognized preview directory: {destination}")
    with TemporaryDirectory(dir=output) as tmp:
        work = Path(tmp)
        from ..build.snapshot import freeze
        from ..build.toolchain import resolve

        source = work / "snapshot"
        freeze(
            repo,
            source,
            dict(
                os.environ,
                SOSO_BUILD_YEAR=",".join(sorted({str(e["year"]) for e in entries})),
                SOSO_BUILD_EVENTS=" ".join(sorted({e["slug"] for e in entries})),
                SOSO_BUILD_DIVISION="",
                SOSO_EXAM_ONLY="0",
            ),
        )
        image, _ = resolve()
        subprocess.run(
            [
                sys.executable,
                repo / "scripts/monitor_build.py",
                output,
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "--read-only",
                "--user",
                f"{os.getuid()}:{os.getgid()}",
                "--cap-drop",
                "ALL",
                "--tmpfs",
                "/tmp:rw,nosuid,nodev,size=512m",
                "-v",
                f"{source}:/source:ro",
                "-v",
                f"{output}:/previous:ro",
                "-v",
                f"{work}:/preview",
                "-w",
                "/source",
                "-e",
                "HOME=/tmp",
                "-e",
                "PYTHONDONTWRITEBYTECODE=1",
                "--entrypoint",
                "python",
                image,
                "-m",
                "soso.site.preview",
                str(primary),
                *[e["path"] for e in entries],
            ],
            check=True,
            stdout=sys.stderr if as_json else None,
        )
        previous = work / "previous"
        if destination.exists():
            destination.rename(previous)
        try:
            (work / "site").rename(destination)
        except OSError:
            if previous.exists():
                previous.rename(destination)
            raise
    print(
        json.dumps(
            dict(
                action="build", status="preview", output=str(destination / "index.html")
            )
        )
        if as_json
        else destination / "index.html"
    )


def verified_pdfs(repo, previous, selected):
    from ..build.event_cache import input_keys
    from ..digests import digest

    report = previous / "site-export.json"
    if not report.is_file() or report.is_symlink():
        return set()
    data = json.loads(report.read_text())
    products = {}
    input_keys(repo, selected, data.get("platform_image_id"), products)
    hashes = {row["path"]: row["sha256"] for row in data["files"]}
    safe = set()
    for event in selected:
        base = event["path"]
        old = data.get("pdf_inputs", {}).get(base, {})
        for kind, doc in event.get("documents", {}).items():
            if (
                "pdf" not in doc
                or not old.get(kind)
                or old[kind] != products.get(base, {}).get(kind)
            ):
                continue
            name = base + "/" + doc["pdf"]
            p = previous / "site" / name
            if (
                p.is_file()
                and p.resolve() == p.absolute()
                and digest(p) == hashes.get(name)
            ):
                safe.add(name)
    return safe


def render_inside(repo, output, paths, primary, previous=None):
    previous = previous or repo / "build"
    from ..build.staging import copy_inputs

    entries = load(repo)
    selected = [e for e in entries if e["path"] in paths]
    stage = output.parent / "sources"
    copy_inputs(repo, stage, entries, selected)
    output.mkdir()
    safe = verified_pdfs(repo, previous, selected)
    for event in selected:
        target = output / event["path"]
        target.mkdir(parents=True, exist_ok=True)
        for name in event.get("pdfs", []):
            if event["path"] + "/" + name in safe:
                shutil.copy2(previous / "site" / event["path"] / name, target / name)
        if event.get("web_landing") and not event.get("web_build"):
            (target / "web").mkdir(exist_ok=True)
            continue
        if not event.get("web_build"):
            raise ValueError(f"No interactive guide for {event['path']}")
        env = dict(
            os.environ,
            SOSO_EVENT_DIR=str(stage / event["path"]),
            SOSO_EVENT_OUTPUT_DIR=str(output / event["path"]),
        )
        subprocess.run(
            command(stage, event, event["web_build"], sys.executable),
            env=env,
            check=True,
        )
        # The original site can supply existing PDFs for preview links without running TeX.
        preview_sheets(previous, output, event)
    for name in LICENSE_FILES:
        (output / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo / name, output / name)
    for name, data in generated(
        output, repo, paths=paths, default_year=primary, web_preview=True
    ).items():
        dest = output / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(as_bytes(data))
    (output / ".soso-preview").write_text(json.dumps(paths) + "\n")


def preview_sheets(root, output, event):
    """Reuse only unchanged worksheet definitions from a verified prior export."""
    from ..guides.forms import inventory, link
    from ..digests import digest

    path = event["path"]
    meta = output / path / "research/render-manifest.json"
    if not meta.exists():
        return
    current = inventory(event["slug"], json.loads(meta.read_text())["guides"])
    previous = root / "site/catalog-data.json"
    report = root / "site-export.json"
    if not current or not report.is_file() or not previous.is_file():
        return
    files = {r["path"]: r["sha256"] for r in json.loads(report.read_text())["files"]}
    if digest(previous) != files.get("catalog-data.json"):
        return
    old = next(
        (
            e.get("worksheets", [])
            for e in json.loads(previous.read_text())["events"]
            if e["path"] == path
        ),
        [],
    )
    for row in current:
        if row not in old:
            continue
        guide = output / path / event["documents"][row["kind"]]["interactive"]
        target = guide.parent / row["href"]
        name = target.relative_to(output).as_posix()
        source = root / "site" / name
        if (
            source.resolve() != source.absolute()
            or not source.is_file()
            or digest(source) != files.get(name)
        ):
            continue
        target.parent.mkdir(exist_ok=True)
        shutil.copy2(source, target)
        guide.write_text(
            guide.read_text().replace("<!--sheet:" + row["id"] + "-->", link(row))
        )


if __name__ == "__main__":
    render_inside(
        Path("/source"),
        Path("/preview/site"),
        sys.argv[2:],
        int(sys.argv[1]),
        Path("/previous") if Path("/previous/site").exists() else None,
    )
