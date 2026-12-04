"""Immutable options shared by command, snapshot and compiler."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from ..site.event_registry import select_editions
import json, os


@dataclass(frozen=True)
class BuildContext:
    source: Path
    output: Path
    years: str | None
    slugs: tuple[str, ...]
    division: str | None
    exam: bool
    image: str
    rebuild: bool
    stage_only: bool
    site_only: bool

    @classmethod
    def read(cls, source, output, env=os.environ):
        return cls(
            Path(source).resolve(),
            Path(output).resolve(),
            env.get("SOSO_BUILD_YEAR"),
            tuple(env.get("SOSO_BUILD_EVENTS", "").split()),
            env.get("SOSO_BUILD_DIVISION"),
            env.get("SOSO_EXAM_ONLY") == "1",
            env.get("IMAGE_TAG", "soso-builder:development"),
            env.get("SOSO_REBUILD_ALL") == "1",
            env.get("SOSO_STAGE_ONLY") == "1",
            env.get("SOSO_SITE_ONLY") == "1",
        )

    @property
    def provenance(self):
        path = self.source / ".source.json"
        return json.loads(path.read_text()) if path.is_file() else {}

    def select(self, registered):
        years, entries = select_editions(
            self.source,
            registered,
            self.years,
            slugs=self.slugs,
            division=self.division,
        )
        if self.exam:
            entries = [e for e in entries if "exam" in e.get("documents", {})]
            if not entries:
                raise ValueError("No exam references in selection")
            years = [y for y in years if any(e["year"] == y for e in entries)]
        return years, entries
