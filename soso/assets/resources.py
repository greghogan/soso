"""Explicit links between approved public readings and private representations."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json
from .asset_library import LIBRARY_GROUPS, inventory, https
from ..site.event_registry import load


@dataclass(frozen=True)
class Object:
    sha256: str
    size: int


@dataclass(frozen=True)
class Location:
    url: str
    page: str
    archive: str


@dataclass(frozen=True)
class Representation:
    name: str
    content: Object
    source: Location
    copy_key: str = "0"

    @classmethod
    def from_row(cls, row):
        return cls(
            row["name"],
            Object(row["sha"], row.get("size", 0)),
            Location(*(row.get(k, "") for k in ("url", "page", "archive"))),
            row.get("copy_key", "0"),
        )

    @property
    def id(self):
        return (
            "copy-"
            + sha256(f"{self.content.sha256}/{self.copy_key}".encode()).hexdigest()[:24]
        )

    @property
    def legacy_id(self):
        data = json.dumps(
            [self.content.sha256, self.name, self.source.url], ensure_ascii=False
        )
        return "copy-" + sha256(data.encode()).hexdigest()[:24]


@dataclass(frozen=True)
class Resource:
    id: str
    representations: tuple[str, ...]
    years: tuple[str, ...]


def private_rows(root):
    badges = {e["slug"]: e["name"] for e in load(root)}
    return [
        x
        for x in inventory(
            root,
            root / "assets/cache",
            root / "manifests/external-assets.json",
            {**badges, **LIBRARY_GROUPS},
        )
        if x["kind"] == "Research"
    ]


def matches(row, approved):
    return all(
        (row.get(k) or "") == (approved.get(k) or "")
        for k in ("title", "events", "url", "page", "license")
    )


def bind(rows, approved, selections=None):
    # Multiple files may implement one public resource, e.g. test and answer key.
    by_id = {}
    for row in rows:
        rep = Representation.from_row(row)
        if rep.id in by_id:
            raise ValueError("Duplicate research representation")
        by_id[rep.id] = row
    links = {}
    aliases = {
        Representation.from_row(row).legacy_id: key for key, row in by_id.items()
    }
    for item in approved:
        if selections is None:
            ids = tuple(sorted(key for key, row in by_id.items() if matches(row, item)))
        else:
            ids = tuple(
                sorted(aliases.get(key, key) for key in selections.get(item["id"], []))
            )
            if not ids or not all(
                key in by_id and matches(by_id[key], item) for key in ids
            ):
                raise ValueError(f"Private representation disagrees with {item['id']}")
        resource = Resource(item["id"], ids, tuple(item["years"]))
        for key in ids:
            if key in links:
                raise ValueError("Ambiguous public research mapping")
            links[key] = resource
    for key, row in by_id.items():
        row["id"] = key
        if key in links:
            row.update(resource_id=links[key].id, years=list(links[key].years))
    return links


def project(root, write=False):
    from .library_site import PUBLIC_FIELDS, PRIVATE, public_rows

    source = root / "assets/public-selections.json"
    if source.resolve() != source.absolute():
        raise ValueError("Refusing linked private selection file")
    target = root / "manifests/public-research.json"
    from .projection import paths

    if paths(root)[2].exists():
        raise ValueError("Interrupted projection. Use assets project --recover")
    rows = private_rows(root)
    if not source.exists():
        approved = json.loads(target.read_text())
        links = bind(rows, approved)
        choices = [
            {
                "fields": item,
                "copies": list(
                    next(
                        v.representations for v in links.values() if v.id == item["id"]
                    )
                ),
            }
            for item in approved
            if any(v.id == item["id"] for v in links.values())
        ]
        if len(choices) != len(approved):
            raise ValueError("Missing private representations for public selections")
    else:
        choices = json.loads(source.read_text())
    local = {Representation.from_row(row).id: row for row in rows}
    legacy = {Representation.from_row(row).legacy_id: key for key, row in local.items()}
    for choice in choices:
        choice["copies"] = [legacy.get(k, k) for k in choice["copies"]]
    output = []
    seen = set()
    import re

    for choice in choices:
        item = choice["fields"]
        if (
            item.keys() - PUBLIC_FIELDS
            or PRIVATE.search(json.dumps(item))
            or item["id"] in seen
            or not re.fullmatch(r"reading-[0-9a-f]{16}", item["id"])
            or not item["years"]
            or any(not re.fullmatch(r"\d{4}", year) for year in item["years"])
            or not (item.get("page") or item.get("url"))
            or any(
                item.get(k) and not https(item[k]) for k in ("url", "page", "archive")
            )
        ):
            raise ValueError("Unsafe public selection")
        seen.add(item["id"])
        if not choice["copies"] or any(
            k not in local or not matches(local[k], item) for k in choice["copies"]
        ):
            raise ValueError(f"Stale or unknown selection for {item['id']}")
        output.append(item)
    if write:
        from .projection import commit

        commit(root, choices, output, lambda: list(public_rows(root, {})))
    elif output != json.loads(target.read_text()):
        raise ValueError("Public projection is stale")
    list(public_rows(root, {}))
    print(
        f"{len(output)} approved resources, {sum(len(c['copies']) for c in choices)} representations, {len(rows)} local files"
    )


def scope(root, years, events):
    from ..site.event_registry import select_editions

    _, entries = select_editions(
        root, load(root), ",".join(years) or "all", slugs=events
    )
    return scope_entries(root, entries, bool(events or years))


def scope_entries(root, entries, limited=True):
    paths = {Path(e["path"]) for e in entries}
    paths.update(Path(p) for e in entries for p in e.get("build_dependencies", []))

    lab = root / "shared/print-lab"
    generated: set[str] = set()
    if limited and (lab / "lessons.json").is_file():
        assignments = json.loads((lab / "lessons.json").read_text())
        from ..site.seasons import WorkshopProfile

        registry = lab / "seasons.json"
        profiles = json.loads(registry.read_text()) if registry.exists() else {}
        for edition in entries:
            slug = edition["slug"]
            lessons = assignments.get(str(edition["year"]), {}).get(slug, {})
            if not lessons:
                continue
            context = WorkshopProfile(lab, profiles.get(str(edition["year"]), {}))
            plans = context.plans()
            prefix = context.directory.relative_to(lab)
            models = {part for names in lessons.values() for part in names}
            for name, parts in {
                "pin-fit": {"cross-pin", "bore-ladder"},
                "track-joint": {"coaster-joint-saddle", "coaster-track-coupon"},
            }.items():
                if models.intersection(parts):
                    generated.add(f"{prefix}/assemblies/{name}.step")
            for model in models:
                generated.update(
                    (
                        f"{prefix}/solids/{model}.step",
                        f"{prefix}/solids/{model}.stl",
                        f"{prefix}/previews/{model}.png",
                    )
                )
            for group in plans:
                if slug in group["events"] and group.get("pieces"):
                    name = group["id"]
                    preview = group.get("preview_id", name)
                    generated.update(
                        (
                            f"{prefix}/assemblies/{name}.step",
                            f"{prefix}/assemblies/{preview}-fit.png",
                            f"{prefix}/assemblies/{preview}-open.png",
                        )
                    )

    generated = {str(Path(name)) for name in generated}

    def selected(path):
        p = Path(path)
        if limited and str(path).startswith("shared/print-lab/"):
            return str(path).removeprefix("shared/print-lab/") in generated
        return p.parts[0] != "events" or any(p.is_relative_to(v) for v in paths)

    return selected


def research_scope(root, years, events):
    """Resolve editions first, then select exact research originals by content."""
    from ..site.event_registry import select_editions

    _, entries = select_editions(
        root, load(root), ",".join(years) or "all", slugs=events
    )
    chosen = {(e["slug"], str(e["year"])) for e in entries}
    from .projection import paths

    if paths(root)[2].exists():
        raise ValueError("Interrupted projection. Use assets project --recover")
    rows = private_rows(root)
    public = json.loads((root / "manifests/public-research.json").read_text())
    path = root / "assets/public-selections.json"
    selections = (
        {r["fields"]["id"]: r["copies"] for r in json.loads(path.read_text())}
        if path.exists()
        else None
    )
    bind(rows, public, selections)
    return {
        r["sha"]
        for r in rows
        if any(
            slug in r["events"] and (not r.get("years") or year in r["years"])
            for slug, year in chosen
        )
    }
