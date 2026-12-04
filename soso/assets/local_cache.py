"""Explicit local cache eviction. Storage settings and source catalogs live outside it."""

import json
from pathlib import Path
import re
import shutil


def aliases(repo):
    base = repo / "private-resources/asset-library"
    ledger = base / "hardlinks.json"
    if ledger.is_symlink() or base.resolve() != base:
        raise ValueError("Unexpected linked library location")
    if not ledger.exists():
        return
    for name, identity in json.loads(ledger.read_text()).items():
        path = base / name
        if (
            not re.fullmatch(r"files/[0-9a-f]{64}/[^/]+", name)
            or path.resolve() != path
        ):
            raise ValueError("Unexpected alias path in asset library")
        if path.is_file():
            stat = path.stat()
            if [stat.st_dev, stat.st_ino] == identity:
                yield path


def inspect_aliases(repo):
    base = repo / "private-resources/asset-library"
    from ..digests import digest

    owned = set(aliases(repo))
    verified = set()
    orphaned = []
    for path in (base / "files").glob("*/*"):
        if path not in owned:
            orphaned.append(path)
            continue
        sha = path.parent.name
        target = repo / "assets/cache/sha256" / sha[:2] / sha
        if not target.is_file() or target.is_symlink() or not path.samefile(target):
            orphaned.append(path)
        elif sha not in verified:
            if digest(target) != sha:
                raise ValueError(f"Corrupt cache object {sha}")
            verified.add(sha)
    return sorted(orphaned)


def clear(repo, *, dry_run):
    repo = repo.resolve()
    cache = repo / "assets/cache"
    if (
        cache.resolve() != cache
        or cache.is_symlink()
        or (cache.exists() and not cache.is_dir())
    ):
        raise ValueError("Unsafe local cache path")
    from .retention import inventory_report, summary

    for label, count in summary(inventory_report(repo)).items():
        print(label, count)
    owned = list(aliases(repo))
    verb = "Would remove" if dry_run else "Removing"
    print(f"{verb} assets/cache and {len(owned)} recorded hard links.")
    print(
        "Preserving research catalogs and storage settings. Local-only originals require a separate backup."
    )
    if dry_run:
        return
    report = cache / "verification.json"
    if report.is_file() and not report.is_symlink():
        from .asset_sync import save_verifications

        save_verifications(
            repo / "assets/receipts", list(json.loads(report.read_text()).values())
        )
    for path in owned:
        path.unlink()
        if not any(path.parent.iterdir()):
            path.parent.rmdir()
    base = repo / "private-resources/asset-library"
    (base / "hardlinks.json").unlink(missing_ok=True)
    if cache.exists():
        shutil.rmtree(cache)
    index = base / "index.html"
    if (
        index.is_file()
        and not index.is_symlink()
        and "<title>SOSO · Asset Library</title>" in index.read_text()
    ):
        index.unlink()
    print(
        "Run ./scripts/soso assets fetch to restore available originals and refresh local links."
    )


def reconcile(repo, apply=False):
    """Retire obsolete generated links by recorded identity. Unknown files survive."""
    from .asset_library import inventory, safe_filename, LIBRARY_GROUPS
    from tempfile import NamedTemporaryFile
    from .asset_research import catalog

    base = repo / "private-resources/asset-library"
    ledger = base / "hardlinks.json"
    owned = list(aliases(repo))
    if not ledger.is_file():
        return
    if not catalog(repo / "assets/cache").is_file():
        raise ValueError(
            "Restore the private research catalog before reconciling links"
        )
    events = json.loads((repo / "manifests/events.json").read_text())["events"]
    rows = inventory(
        repo,
        repo / "assets/cache",
        repo / "manifests/external-assets.json",
        {**{e["slug"]: e["name"] for e in events}, **LIBRARY_GROUPS},
    )
    keep = {base / "files" / row["sha"] / safe_filename(row["name"]) for row in rows}
    obsolete = set(owned) - keep
    records = json.loads(ledger.read_text())
    for path in sorted(obsolete):
        name = path.relative_to(base).as_posix()
        print("Remove" if apply else "Would remove", name)
        if apply:
            info = path.stat()
            if (
                path.is_symlink()
                or [info.st_dev, info.st_ino] != records[name]
                or info.st_nlink < 2
            ):
                raise ValueError("Changed alias or last surviving copy")
            path.unlink()
            del records[name]
    if apply and obsolete:
        with NamedTemporaryFile("w", dir=base, delete=False) as temp:
            json.dump(records, temp, indent=2)
            temp.write("\n")
        Path(temp.name).replace(ledger)
    print(len(obsolete), "obsolete generated links")
