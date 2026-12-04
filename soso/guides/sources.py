"""Canonical guide and citation input, independent of rendering."""

import json
from .model import Lesson


def source_rows(path):
    raw = json.loads(path.read_text())
    rows = raw.get("sources", raw) if isinstance(raw, dict) else raw
    if isinstance(rows, dict):
        rows = [dict(value, id=key) for key, value in rows.items()]
    indexed = {}
    for row in rows:
        if not isinstance(row, dict) or not row.get("id"):
            raise ValueError(f"{path}: citation record needs an id")
        sid = row["id"]
        if sid in indexed:
            raise ValueError(f"{path}: duplicate citation id {sid}")
        indexed[sid] = row
    return indexed


def load_guide(path, *, root=None):
    raw = json.loads(path.read_text())
    if isinstance(raw, list):
        rows = raw
        meta = {}
    else:
        meta = {k: v for k, v in raw.items() if k not in ["lessons", "sections"]}
        rows = raw.get("lessons", raw.get("sections", []))
    imports = {}
    for alias, source in meta.get("lesson_imports", {}).items():
        source_path = (root or path.resolve().parents[4]) / source
        shared = json.loads(source_path.read_text())
        shared = (
            shared
            if isinstance(shared, list)
            else shared.get("lessons", shared.get("sections", []))
        )
        imports[alias] = (
            source_path.parent.parent,
            {row["id"]: row for row in shared},
        )
    seen = set()
    lessons = []
    for n, d in enumerate(rows):
        if not isinstance(d, dict):
            raise ValueError(f"{path}: lesson {n} must be an object")
        if "include" in d:
            asset_event, shared = imports[d["include"]]
            if set(d) - {"include", "id", "chapter", "print_page_start"}:
                raise ValueError(
                    f"{path}: imported lesson {d['id']} can only override its chapter or page break"
                )
            if "print_page_start" in d and type(d["print_page_start"]) is not bool:
                raise ValueError(
                    f"{path}: imported lesson {d['id']} page break must be a boolean"
                )
            d = {**shared[d["id"]], **d, "_asset_event": asset_event}
        d.setdefault("id", f"lesson-{n + 1}")
        d.setdefault("title", d["id"])
        d.setdefault("chapter", "Learn and apply")
        d.setdefault("deck", "")
        if d["id"] in seen:
            raise ValueError(f"Duplicate lesson id {d['id']}")
        seen.add(d["id"])
        lessons.append(Lesson(d))
    return lessons, meta
