"""Compare or explicitly adopt a reviewed, sliced workshop trial. Never uploads."""

import argparse
from pathlib import Path
import json
import shutil
from tempfile import TemporaryDirectory
from . import generated
from ..site.workshop import measurements
from ..digests import digest


def review_record(lab, candidate):
    from .generated import resolve

    def source(name):
        path = lab / name
        if not path.exists():
            path = resolve(lab.parents[1], Path("shared/print-lab") / name)
        return digest(path)

    changes = json.loads((candidate / "geometry.json").read_text())["changes"]
    return dict(
        geometry=digest(candidate / "geometry.json"),
        slicing=digest(candidate / "slicing.json")
        if (candidate / "slicing.json").exists()
        else None,
        changes={
            name: dict(before=source(name), after=digest(candidate / name), reason="")
            for name in changes
        },
        reviewer="",
        physical_tests=None,
    )


def require_acceptance(lab, candidate, approval):
    if not approval:
        raise ValueError("Unresolved geometry review")
    expected = review_record(lab, candidate)
    data = json.loads(approval.read_text())
    if not data.get("reviewer", "").strip():
        raise ValueError("Expected reviewer")
    for path, record in expected["changes"].items():
        reason = data.get("changes", {}).get(path, {}).get("reason", "").strip()
        if not reason:
            raise ValueError(f"Document the change to {path}")
        record["reason"] = reason
    if any(data.get(k) != expected[k] for k in ("changes", "geometry", "slicing")):
        raise ValueError("Stale workshop approval")


def plan(repo, candidate, approval=None):
    lab = repo / "shared/print-lab"
    if (
        not candidate.is_relative_to(repo / "build")
        or candidate.resolve() != candidate
        or not candidate.is_dir()
    ):
        raise ValueError("Expected an unlinked trial under build/")
    if any(p.is_symlink() for p in candidate.rglob("*")):
        raise ValueError("Linked trial input")
    comparison = json.loads((candidate / "geometry.json").read_text())
    if not isinstance(comparison.get("changes"), list) or not comparison.get("deltas"):
        raise ValueError("Unresolved geometry review")
    if comparison["changes"]:
        require_acceptance(lab, candidate, approval)
    for path in lab.rglob("*"):
        if (
            not path.is_file()
            or "revisions" in path.relative_to(lab).parts
            or "__pycache__" in path.parts
            or path.suffix not in {".py", ".ini", ".json", ".md"}
        ):
            continue
        name = path.relative_to(lab)
        if str(name) in (
            "catalog.py",
            "slicing.json",
            "product-keys.json",
            "verified.json",
            "solids/inventory.json",
            "assemblies/checksums.json",
        ):
            continue
        if digest(path) != digest(candidate / name):
            raise ValueError(f"Changed authoring input {name}")
    baseline = generated.workshop_paths(repo)
    checks = json.loads((candidate / "generated-assets.json").read_text())["assets"]
    records = {item["path"]: item for item in checks}
    if len(records) != len(checks) or not baseline.keys() <= records.keys():
        raise ValueError("Trial is missing required products")
    if {name for name in baseline if name.endswith(".step")} != set(
        comparison["deltas"]
    ):
        raise ValueError("Incomplete solid comparisons")
    for name in baseline:
        row = records[name]
        if not generated.valid(candidate / name, row) or not generated.valid(
            generated.location(repo, row), row
        ):
            raise ValueError(f"Missing or stale trial file {name}")
    keys = json.loads((candidate / "product-keys.json").read_text())
    outputs = {k: v for job in keys.values() for k, v in job["outputs"].items()}
    slices = json.loads((candidate / "slicing.json").read_text())
    for part, result in slices.items():
        name = f"slices/{part}.json"
        if (
            digest(candidate / name) != outputs.get(name)
            or json.loads((candidate / name).read_text()) != result
        ):
            raise ValueError(f"Stale slicing result {part}")
    if any(outputs.get(name) != records[name]["sha256"] for name in baseline):
        raise ValueError("Trial product keys are stale")
    return records, measurements(candidate)


def promote(repo, candidate, apply=False, approval=None):
    records, baseline = plan(repo, candidate, approval)
    lab = repo / "shared/print-lab"
    current = generated.workshop_paths(repo)
    changes = [k for k, row in current.items() if row["sha256"] != records[k]["sha256"]]
    print(f"{len(changes)} of {len(current)} products would change")
    if not apply:
        return 0
    from .asset_integrity import record

    manifest = repo / generated.MANIFEST
    data = json.loads(manifest.read_text())
    for row in data["assets"]:
        name = row["path"].removeprefix("shared/print-lab/")
        if name in changes:
            info = record(candidate / name)
            row.update(sha256=info.pop("sha256"), checksums=info)
    updates = {
        lab / name: (candidate / name).read_bytes()
        for name in (
            "solids/inventory.json",
            "assemblies/checksums.json",
            "product-keys.json",
            "slicing.json",
        )
    }
    for path, content in ((lab / "verified.json", baseline), (manifest, data)):
        updates[path] = (
            json.dumps(content, indent=2, ensure_ascii=False) + "\n"
        ).encode()
    commit_updates(repo, updates)
    print(
        "Updated the approved inventory locally. Run assets sync --generated to back it up."
    )
    return 0


def targets(repo):
    folder = repo / "shared/print-lab"
    return [
        folder / name
        for name in (
            "solids/inventory.json",
            "assemblies/checksums.json",
            "product-keys.json",
            "slicing.json",
            "verified.json",
        )
    ] + [repo / generated.MANIFEST]


def recover(repo):
    folder = repo / "build/.workshop-promotion"
    if not folder.is_dir() or folder.resolve() != folder:
        raise ValueError("Expected a workshop recovery journal")
    marker = folder / "journal.json"
    if marker.is_symlink():
        raise ValueError("Linked journal")
    state = json.loads(marker.read_text())
    if state.get("schema") != 1 or len(state["entries"]) != len(targets(repo)):
        raise ValueError("Invalid workshop recovery inventory")
    committed = (folder / "committed").is_file()
    restored = []
    for i, (path, row) in enumerate(zip(targets(repo), state["entries"])):
        old = folder / f"{i}.old"
        if path.resolve() != path or digest(path) not in (row["before"], row["after"]):
            raise ValueError(f"Unexpected metadata during recovery {path}")
        if committed:
            if digest(path) != row["after"]:
                raise ValueError("Incomplete committed approval")
        elif old.resolve() != old or digest(old) != row["before"]:
            raise ValueError("Invalid workshop recovery copy")
        else:
            restored.append((path, old))
    for path, old in restored:
        with TemporaryDirectory(dir=folder) as stage:
            new = Path(stage) / "restore"
            shutil.copy2(old, new)
            new.replace(path)
    # Atomically retire the journal before disposing its contents.
    with TemporaryDirectory(dir=folder.parent) as retired:
        folder.rename(Path(retired) / "done")


def commit_updates(repo, updates):
    folder = repo / "build/.workshop-promotion"
    if folder.resolve() != folder or folder.exists() or list(updates) != targets(repo):
        raise ValueError(
            "Resolve the existing workshop journal or check metadata paths"
        )
    with TemporaryDirectory(dir=folder.parent) as stage:
        backup = Path(stage)
        entries = []
        for i, (path, data) in enumerate(updates.items()):
            if path.resolve() != path:
                raise ValueError("Linked approval metadata")
            old, new = backup / f"{i}.old", backup / f"{i}.new"
            shutil.copy2(path, old)
            new.write_bytes(data)
            entries.append(dict(before=digest(old), after=digest(new)))
        (backup / "journal.json").write_text(
            json.dumps(dict(schema=1, entries=entries))
        )
        backup.rename(folder)
    try:
        for i, path in enumerate(updates):
            (folder / f"{i}.new").replace(path)
        (folder / "committed").touch()
    finally:
        recover(repo)


def main(argv=None):
    from ..build.installation import lock

    root = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser()
    p.add_argument("candidate", type=Path, nargs="?")
    p.add_argument("--approval", type=Path)
    p.add_argument("--recover", action="store_true")
    p.add_argument(
        "--reviewed",
        action="store_true",
        help="Apply after reviewing geometry, dimensions, previews and slicer deltas",
    )
    args = p.parse_args(argv)
    with lock(root, "workshop promotion"):
        if args.recover:
            if args.candidate or args.reviewed:
                p.error("Use --recover alone")
            recover(root)
            return 0
        if not args.candidate:
            p.error("A workshop trial directory is required")
        return promote(root, args.candidate.absolute(), args.reviewed, args.approval)
