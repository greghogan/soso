"""Edition metadata, rollover drafts and workshop profile checks."""

from __future__ import annotations
import json
import re
from dataclasses import dataclass
from pathlib import Path
from .event_registry import load


@dataclass(frozen=True, order=True)
class Edition:
    year: int
    slug: str
    name: str
    division: str
    documents: tuple[str, ...]
    trial: bool
    formats: tuple[tuple[str, tuple[str, ...]], ...]
    reference_constraints: str
    reference_companion: str | None

    @property
    def path(self) -> str:
        return f"events/{self.slug}/{self.year}"

    @classmethod
    def from_row(cls, row):
        return cls(
            int(row["year"]),
            row["slug"],
            row["name"],
            row["division"],
            tuple(sorted(row.get("documents", {}))),
            row.get("trial", False),
            tuple(
                sorted(
                    (kind, tuple(sorted(doc)))
                    for kind, doc in row.get("documents", {}).items()
                )
            ),
            json.dumps(row.get("reference_constraints"), sort_keys=True),
            row.get("reference_companion"),
        )


@dataclass(frozen=True)
class SeasonContext:
    """The years, default and per-year edition keys for an already selected release."""

    years: tuple[str, ...]
    primary: str
    by_year: dict

    @classmethod
    def from_events(cls, events, preferred=None):
        groups: dict[str, dict] = {}
        for event in events:
            year = str(event["year"])
            if not re.fullmatch("[0-9]{4}", year):
                raise ValueError(f"Invalid season {year}")
            group = groups.setdefault(year, {})
            if event["slug"] in group:
                raise ValueError(f"Duplicate edition {event['slug']}/{year}")
            group[event["slug"]] = event
        years = tuple(sorted(groups, reverse=True))
        primary = str(preferred) if str(preferred) in groups else next(iter(years), "")
        return cls(years, primary, groups)


@dataclass(frozen=True)
class WorkshopProfile:
    lab: Path
    profile: dict

    @property
    def directory(self):
        key = self.profile.get("revision")
        if key is None:
            return self.lab
        if not isinstance(key, str) or not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", key):
            raise ValueError("Invalid workshop revision")
        folder = self.lab / "revisions" / key
        if (
            not folder.is_dir()
            or folder.resolve() != self.lab.resolve() / "revisions" / key
        ):
            raise ValueError(f"Missing or linked workshop revision {key}")
        return folder

    def plans(self):
        directory = self.directory
        rows = json.loads((directory / "plans.json").read_text())
        catalog = {p["id"]: p for p in rows}
        if len(catalog) != len(rows):
            raise ValueError("Duplicate workshop plan")
        wanted = self.profile.get("plans", list(catalog))
        if len(wanted) != len(set(wanted)) or not set(wanted) <= catalog.keys():
            raise ValueError("Duplicate or unknown workshop plan")
        return [catalog[key] for key in wanted]


@dataclass(frozen=True)
class Season:
    year: int
    editions: tuple[Edition, ...]
    profile: dict
    lessons: dict

    @classmethod
    def read(cls, root, year):
        year = int(year)
        lab = root / "shared/print-lab"

        def section(file):
            path = lab / file
            return (
                json.loads(path.read_text()).get(str(year), {}) if path.exists() else {}
            )

        editions = tuple(
            Edition.from_row(e) for e in load(root) if int(e["year"]) == year
        )
        if not editions:
            raise ValueError(f"Unregistered year {year}")
        return cls(year, editions, section("seasons.json"), section("lessons.json"))

    def validate(self, root):
        catalog = {e.slug: e for e in self.editions}
        builds = {e.slug for e in self.editions if "build" in e.documents}
        if not builds and not self.profile and not self.lessons:
            return
        if builds != set(self.lessons):
            raise ValueError(
                f"Workshop assignments disagree for {sorted(builds ^ set(self.lessons))}"
            )
        context = WorkshopProfile(root / "shared/print-lab", self.profile)
        lab = context.directory
        plans = {p["id"]: p for p in context.plans()}
        choices = self.profile.get("plans", [])
        expected = {slug for key in choices for slug in plans[key]["events"]}
        if expected != builds:
            raise ValueError("Plans do not cover this season's build events")
        for slug in self.profile["study_guides"]:
            if slug not in catalog or "study" not in catalog[slug].documents:
                raise ValueError(f"Unknown companion guide {slug}")
        for slug, files in self.profile["practice"].items():
            if slug not in catalog or any(
                Path(f).name != f or not f.endswith(".zip") for f in files
            ):
                raise ValueError(f"Invalid practice selection {slug}")
        for key in choices:
            for slug, lesson in plans[key]["events"].items():
                if lesson not in self.lessons[slug]:
                    raise ValueError(f"Missing plan lesson {slug}/{lesson}")
                assigned = {
                    part for names in self.lessons[slug].values() for part in names
                }
                if not plans[key]["parts"].keys() <= assigned:
                    raise ValueError(f"Missing workshop parts for {slug}")
        from ..guides.sources import load_guide
        from ..guides.forms import inventory

        worksheets: list[str] = []
        model_keys = json.loads((lab / "solids/inventory.json").read_text()).keys()
        for slug, assignments in self.lessons.items():
            event = root / catalog[slug].path / "source"
            config = json.loads((event / "guide-config.json").read_text())
            if int(config["year"]) != self.year:
                raise ValueError(f"Stale guide configuration {slug}")
            guides = [
                dict(kind=kind, lessons=load_guide(event / file, root=root)[0])
                for kind, file, *_ in config["guides"]
                if kind == "build"
            ]
            ids = {lesson["id"] for g in guides for lesson in g["lessons"]}
            if not assignments.keys() <= ids:
                raise ValueError(f"Missing workshop lessons in {slug}")
            worksheets.extend(row["id"] for row in inventory(slug, guides))
            if any(not set(names) <= model_keys for names in assignments.values()):
                raise ValueError(f"Unexpected workshop models {slug}")
        logs = self.profile.get("flight_logs", [])
        if len(set(logs)) != len(logs) or any(key not in worksheets for key in logs):
            raise ValueError("Unknown or repeated flight log")
        for slug, files in self.profile["practice"].items():
            if slug not in builds or not files or len(files) != len(set(files)):
                raise ValueError(f"Invalid practice inventory {slug}")
            source = root / catalog[slug].path / "source"
            code = "\n".join(p.read_text() for p in source.rglob("*.py"))
            if any(filename not in code for filename in files):
                raise ValueError(f"Unknown practice file for {slug}")


def draft(root, source, year, dest):
    if (
        not re.fullmatch(r"[0-9]{4}", str(year))
        or dest.is_symlink()
        or dest.exists()
        or int(year) in {int(e["year"]) for e in load(root)}
    ):
        raise ValueError("Choose an unused competition year and a new draft file")
    if dest.absolute() != dest.resolve():
        raise ValueError("Choose a draft path without symlinks")
    base = Season.read(root, source)
    data = {
        "schema": 1,
        "draft": True,
        "year": int(year),
        "based_on": base.year,
        "events": [
            dict(
                slug=e.slug,
                name=e.name,
                division=e.division,
                previous_documents=e.documents,
                source=e.path,
                eligibility=None,
                trial=None,
                reference_constraints=None,
                reviewed=False,
            )
            for e in base.editions
        ],
        "workshop": {
            "plans": [],
            "study_guides": [],
            "practice": {},
            "flight_logs": [],
            "instructions": "",
        },
        "assignments": {},
    }
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")
    return str(dest)


def diff(a, b):
    left = {e.slug: e for e in a.editions}
    right = {e.slug: e for e in b.editions}
    fields = (
        "name",
        "division",
        "trial",
        "documents",
        "formats",
        "reference_constraints",
        "reference_companion",
    )
    changed = {}
    for slug in sorted(left.keys() & right.keys()):
        altered = [
            field
            for field in fields
            if getattr(left[slug], field) != getattr(right[slug], field)
        ]
        if altered:
            changed[slug] = altered
    return dict(
        added=sorted(right.keys() - left.keys()),
        removed=sorted(left.keys() - right.keys()),
        changed=changed,
        profile_changed=sorted(
            k
            for k in a.profile.keys() | b.profile.keys()
            if a.profile.get(k) != b.profile.get(k)
        ),
        assignments_changed=sorted(
            k
            for k in a.lessons.keys() | b.lessons.keys()
            if a.lessons.get(k) != b.lessons.get(k)
        ),
    )


def snapshot(root, season, output):
    """Propose an isolated workshop revision. Leave all active manifests untouched."""
    import shutil
    from ..assets.generated import inventory
    from tempfile import TemporaryDirectory

    lab = root / "shared/print-lab"
    if season.profile.get("revision") or not season.lessons:
        raise ValueError("Select a season using current designs")
    if output.resolve() != output.absolute() or output.exists() or output.is_symlink():
        raise ValueError("Choose a new, unlinked revision draft directory")
    if output.resolve().is_relative_to(root) and not output.resolve().is_relative_to(
        root / "build"
    ):
        raise ValueError(
            "Choose a draft directory under build/ or outside this project"
        )
    key = f"season-{season.year}"
    if (lab / "revisions" / key).exists():
        raise ValueError("Revision already exists")
    prefix = "shared/print-lab/"
    rows = []
    for row in inventory(root):
        name = row["path"]
        if name.startswith(prefix) and not name.startswith(prefix + "revisions/"):
            new = prefix + "revisions/" + key + "/" + name[len(prefix) :]
            rows.append(dict(row, id="generated/" + new, path=new))
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        draft = Path(tmp) / "draft"
        dest = draft / "revisions" / key
        for name in (
            "README.md",
            "models",
            "plans.json",
            "bills.json",
            "slicing.json",
            "solids/inventory.json",
            "assemblies/checksums.json",
            "pla.ini",
            "verified.json",
            "product-keys.json",
        ):
            src = lab / name
            if src.is_dir():
                shutil.copytree(
                    src,
                    dest / name,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
                )
            else:
                (dest / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest / name)
        for name, obj in (
            ("generated-assets", dict(schema=1, assets=rows)),
            ("seasons", {str(season.year): dict(season.profile, revision=key)}),
        ):
            (draft / (name + ".json")).write_text(json.dumps(obj, indent=2) + "\n")
        draft.rename(output)
    return output


def run(root, args):
    if args.operation == "create":
        if not args.source:
            raise ValueError("Use --from YEAR for an unpublished rollover draft")
        print(
            draft(
                root,
                args.source,
                args.year,
                args.output or root / f"manifests/drafts/{args.year}.json",
            )
        )
        return 0
    current = Season.read(root, args.year)
    if args.operation == "snapshot":
        current.validate(root)
        print(
            snapshot(
                root, current, args.output or root / f"build/revisions/{args.year}"
            )
        )
        return 0
    if args.operation == "diff":
        if not args.source:
            raise ValueError("Use --from YEAR for comparison")
        print(json.dumps(diff(Season.read(root, args.source), current), indent=2))
    else:
        current.validate(root)
        print(
            f"{args.year} • {len(current.editions)} editions • {len(current.lessons)} workshop assignments"
        )
    return 0
