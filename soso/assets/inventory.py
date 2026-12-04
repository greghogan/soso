"""Typed storage identities. Preserve source metadata through every transport."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
from pathlib import Path
from collections.abc import Iterable
import re


@dataclass(frozen=True)
class Asset:
    kind: Literal["external", "generated", "research"]
    sha256: str
    size: int | None
    record: dict
    uses: tuple[Usage, ...] = ()

    @classmethod
    def parse(cls, kind, row):
        sha = row["sha256"]
        size = row.get("checksums", {}).get("size", row.get("size"))
        if (
            not re.fullmatch("[a-f0-9]{64}", sha)
            or size is not None
            and (type(size) is not int or size < 0)
        ):
            raise ValueError(f"Invalid {kind} object identity")
        return cls(kind, sha, size, row, (Usage(kind, row),))


@dataclass(frozen=True)
class Usage:
    kind: str
    record: dict

    @property
    def path(self):
        return self.record.get("legacy_path") or self.record.get("path")


def publication_scope(repo):
    import os
    from .resources import scope_entries
    from ..site.event_registry import select_editions, load

    _, entries = select_editions(repo, load(repo), os.getenv("SOSO_BUILD_YEAR"))
    return scope_entries(repo, entries)


def combine(*groups: tuple[str, Iterable[dict]]) -> list[Asset]:
    unique: dict[str, Asset] = {}
    for kind, rows in groups:
        for row in rows:
            item = Asset.parse(kind, row)
            previous = unique.setdefault(item.sha256, item)
            if (
                previous.size is not None
                and item.size is not None
                and previous.size != item.size
            ):
                raise ValueError(f"Conflicting sizes for {item.sha256}")
            if item is not previous:
                unique[item.sha256] = Asset(
                    previous.kind,
                    previous.sha256,
                    previous.size if previous.size is not None else item.size,
                    previous.record,
                    previous.uses + item.uses,
                )
    return list(unique.values())


def objects(repo: Path, *, read=None, selected=None, research=()):
    import json
    from . import asset_sync, generated

    get = read or (lambda name: (repo / name).read_text())
    raw = get("manifests/external-assets.json")
    records = (
        asset_sync.parse_records(raw)
        if read
        else asset_sync.records(repo / "manifests/external-assets.json")
    )
    permitted = {item["sha256"] for item in records}
    originals = [row for row in json.loads(raw)["assets"] if row["sha256"] in permitted]
    models = generated.parse(get(generated.MANIFEST.as_posix()))
    if selected:
        originals = [row for row in originals if selected(row["legacy_path"])]
        models = [row for row in models if selected(row["path"])]
    return combine(
        ("external", originals), ("generated", models), ("research", research)
    )


def release(repo: Path, *, read=None, selected=None):
    return [item.record for item in objects(repo, read=read, selected=selected)]
