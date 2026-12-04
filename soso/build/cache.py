"""Retain superseded edition outputs by input digest within a configurable byte budget."""

import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory


def snapshots(cache, base, key):
    if not cache or not key or not re.fullmatch("[0-9a-f]{64}", key):
        return
    path = cache / key
    if path.is_dir() and not path.is_symlink() and (path / ".edition").is_file():
        yield path


def remember(old, current, cache, limit):
    if cache.is_symlink():
        raise ValueError("Refusing a linked product cache")
    if not (old / "build-report.json").is_file():
        return
    prior = json.loads((old / "build-report.json").read_text())
    if prior.get("schema") != 2:
        return
    new = json.loads((current / "build-report.json").read_text())["event_builds"]
    records = json.loads((old / "output-manifest.json").read_text())["files"]
    cache.mkdir(exist_ok=True)
    for base, event in prior["event_builds"].items():
        key = event.get("input_sha256")
        if (
            not key
            or not re.fullmatch("[0-9a-f]{64}", key)
            or new.get(base, {}).get("input_sha256") == key
            or (cache / key).exists()
        ):
            continue
        paths = [
            x
            for x in records
            if x["path"].startswith(base + "/")
            or x["path"].startswith("build-logs/" + base + "/")
        ]
        total = sum(x["bytes"] for x in paths)
        if not paths or total > limit:
            continue
        with TemporaryDirectory(dir=cache) as work:
            folder = Path(work) / "edition"
            for row in paths:
                name = row["path"]
                source = old / name
                if (
                    not source.resolve().is_relative_to(old.resolve())
                    or ".." in Path(name).parts
                    or Path(name).is_absolute()
                    or source.is_symlink()
                ):
                    raise ValueError("Unsafe previous output")
                dest = folder / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.link(source, dest)
            (folder / "build-report.json").write_text(
                json.dumps(
                    dict(schema=2, status=prior["status"], event_builds={base: event})
                )
            )
            (folder / ".edition").write_text(str(total))
            from ..digests import digest

            for name in ("build-report.json", ".edition"):
                path = folder / name
                paths.append(
                    dict(path=name, bytes=path.stat().st_size, sha256=digest(path))
                )
            (folder / "output-manifest.json").write_text(
                json.dumps(dict(schema=2, files=paths))
            )
            folder.rename(cache / key)
    total = 0
    for entry in sorted(
        cache.iterdir(), key=lambda p: p.lstat().st_mtime_ns, reverse=True
    ):
        if (
            entry.is_symlink()
            or not re.fullmatch("[0-9a-f]{64}", entry.name)
            or not (entry / ".edition").is_file()
        ):
            continue
        size = int((entry / ".edition").read_text())
        if total + size > limit:
            shutil.rmtree(entry)
        else:
            total += size
