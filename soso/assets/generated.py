"""Content-addressed generated products, with verified recovery from approved snapshots."""

from hashlib import sha256
from functools import lru_cache
from ..digests import digest, fingerprint
import json
from pathlib import Path
import re
import shutil
from tempfile import NamedTemporaryFile

MANIFEST = Path("manifests/generated-assets.json")


def inventory(repo):
    path = repo / MANIFEST
    if not path.exists():
        return []
    return parse(path.read_text())


def parse(source):
    rows = json.loads(source)
    if rows.get("schema") != 1:
        raise ValueError("Unknown generated asset inventory")
    seen = set()
    paths = set()
    for item in rows["assets"]:
        name = item["path"]
        if (
            ".." in Path(name).parts
            or not re.fullmatch(
                r"(?:shared/print-lab/(?:revisions/[a-z0-9][a-z0-9-]{0,63}/)?(?:assemblies|solids|previews)|events/engineering-cad-c/\d{4}/assets/fixtures)/[\w ./-]+\.(?:stl|step|png)",
                name,
            )
            or not re.fullmatch("[0-9a-f]{64}", item["sha256"])
            or name in paths
            or Path(name).as_posix() != name
            or item["id"] in seen
        ):
            raise ValueError(f"Invalid generated product {name}")
        seen.add(item["id"])
        paths.add(name)
    return rows["assets"]


def entry(path, name):
    return dict(
        id="generated/" + name,
        path=name,
        sha256=sha256(path.read_bytes()).hexdigest(),
        checksums=dict(size=path.stat().st_size),
    )


def location(repo, row):
    digest = row["sha256"]
    target = repo / "assets/cache/sha256" / digest[:2] / digest
    if target.resolve() != target.absolute():
        raise ValueError("Unexpected link in generated asset cache")
    return target


def valid(path, item):
    return (
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_size == item["checksums"]["size"]
        and digest(path) == item["sha256"]
    )


def cache_file(repo, path, item):
    target = location(repo, item)
    if valid(target, item):
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, delete=False) as file:
        temp = Path(file.name)
    try:
        shutil.copyfile(path, temp)
        if not valid(temp, item):
            raise ValueError(f"Generated product checksum mismatch for {path}")
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


def restore(repo, resolve_backup=None, *, selected=None):
    rows = [r for r in inventory(repo) if not selected or selected(r["path"])]
    for row in rows:
        if valid(location(repo, row), row):
            continue
        snapshot = repo / row["path"]
        if snapshot.resolve() == snapshot.absolute() and valid(snapshot, row):
            cache_file(repo, snapshot, row)
        elif resolve_backup:
            from .asset_fetch import fetch

            fetch(row, repo / "assets/cache", None, resolve_backup)
        else:
            raise ValueError(f"Missing generated product {row['path']}")
    return len(rows)


def stage_products(repo, stage, roots=None, include=None):
    for row in inventory(repo):
        if include and not include(row["path"]):
            continue
        path = stage / row["path"]
        if (
            roots is not None
            and row["path"].startswith("events/")
            and not any(Path(row["path"]).is_relative_to(base) for base in roots)
        ):
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        cached = location(repo, row)
        if valid(cached, row):
            shutil.copyfile(cached, path)
        elif valid(repo / row["path"], row):
            shutil.copyfile(repo / row["path"], path)
        elif (
            row["path"].startswith("shared/print-lab/")
            and roots is not None
            and not cached.exists()
        ):
            # An event-scoped fetch need not populate unrelated workshops.
            # Every product used by the selected readers is required on access.
            continue
        elif not valid(path, row):
            raise ValueError(f"Run assets fetch to restore {row['path']}")


def cache_candidate(repo, lab):
    files = []
    created = []
    for path in sorted(lab.rglob("*")):
        if path.suffix not in {".step", ".stl", ".png"}:
            continue
        if path.resolve() != path.absolute():
            raise ValueError("Refusing linked workshop output")
        item = entry(path, path.relative_to(lab).as_posix())
        if not location(repo, item).exists():
            created.append(item["sha256"])
        cache_file(repo, path, item)
        files.append(item)
    (lab / "generated-assets.json").write_text(
        json.dumps(dict(schema=1, assets=files), indent=2) + "\n"
    )
    receipts = repo / "assets/receipts/trials"
    if receipts.resolve() != receipts.absolute():
        raise ValueError("Linked trial receipts")
    receipts.mkdir(exist_ok=True, parents=True)
    receipt = json.dumps(
        dict(schema=2, candidate=str(lab.resolve()), assets=files, created=created),
        sort_keys=True,
    )
    (receipts / (sha256(receipt.encode()).hexdigest() + ".json")).write_text(receipt)
    return len(files)


@lru_cache(maxsize=8)
def _by_path(repo, identity):
    return {r["path"]: r for r in inventory(repo)}


def indexed(repo):
    path = repo / MANIFEST
    return _by_path(repo, fingerprint(path.stat())) if path.exists() else {}


def resolve(repo, relative):
    """Resolve a staged product or the verified content-addressed original."""
    name = Path(relative).as_posix()
    if Path(name).is_absolute() or ".." in Path(name).parts:
        raise ValueError("Invalid generated product path")
    path = repo / name
    row = indexed(repo).get(name)
    if (
        path.is_file()
        and path.resolve() == path.absolute()
        and (not row or valid(path, row))
    ):
        return path
    if row and valid(location(repo, row), row):
        return location(repo, row)
    raise FileNotFoundError(
        f"Missing {name}. Run ./scripts/soso assets fetch --generated"
    )


def workshop_paths(repo):
    return {
        r["path"].removeprefix("shared/print-lab/"): r
        for r in inventory(repo)
        if r["path"].startswith("shared/print-lab/")
        and not r["path"].startswith("shared/print-lab/revisions/")
    }


def stage_workshop(repo, destination):
    lab = repo / "shared/print-lab"
    shutil.copytree(
        lab,
        destination,
        ignore=shutil.ignore_patterns(
            "__pycache__", "revisions", "*.step", "*.stl", "*.png"
        ),
    )
    for name, row in workshop_paths(repo).items():
        source = resolve(repo, row["path"])
        if not valid(source, row):
            raise ValueError(f"Workshop baseline mismatch {name}")
        (destination / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination / name)
