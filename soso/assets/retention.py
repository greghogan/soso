"""Local recovery evidence and conservative, explicit trial cleanup."""

import argparse, json
from pathlib import Path
from .asset_sync import key
from .asset_research import research_records
from .generated import inventory
from ..digests import digest


def evidence(root):
    for path in (
        root / "assets/receipts/verification.json",
        root / "assets/cache/verification.json",
    ):
        if path.is_file() and not path.is_symlink():
            yield from json.loads(path.read_text()).values()


def inventory_report(root):
    cache = root / "assets/cache"
    from .asset_setup import load_storage_config
    from .asset_storage import parse

    saved = load_storage_config(root / "assets/setup")
    storage = parse(saved["backup"]) if saved else None
    receipts: dict[str, list] = {}
    confirmed = set()
    for entry in evidence(root):
        sha = entry.get("sha256")
        if not sha or not entry.get("verification"):
            continue
        receipts.setdefault(sha, []).append(entry)
        if (
            storage
            and entry.get("destination") == storage.endpoint()
            and entry.get("verified_at")
            and entry.get("uri") == storage.uri(sha)
            and entry.get("checksum")
            and entry.get("checksum_algorithm")
            and (not storage.capabilities.pinned_versions or entry.get("version"))
            and (
                storage.provider not in ("b2", "r2")
                or storage.endpoint()["endpoint"]
                and storage.endpoint()["endpoint"] == saved.get("endpoint_identity")
            )
        ):
            confirmed.add(sha)
    external = root / "manifests/external-assets.json"
    originals = json.loads(external.read_text())["assets"] if external.exists() else []
    from .asset_cleanup import cache_inventory

    rows: dict[str, dict] = {}

    def include(kind, row, public, recipe=False):
        from .inventory import Asset

        info = Asset.parse("external" if kind == "original" else kind, row)
        sha = info.sha256
        previous = rows.get(sha, {})
        public = public or previous.get("online")
        recipe = recipe or previous.get("recipe")
        state = (
            "backup evidence"
            if sha in confirmed
            else "historical backup evidence"
            if receipts.get(sha)
            else "rebuild recipe"
            if recipe
            else "online source"
            if public
            else "local only"
        )
        file = cache / key(sha)
        rows[sha] = {
            "kind": previous.get("kind", kind),
            "uses": previous.get("uses", [])
            + [{"kind": kind, "path": info.uses[0].path}],
            "historical_evidence": bool(receipts.get(sha)) and sha not in confirmed,
            "receipts": receipts.get(sha, []),
            "size": info.size,
            "backup_evidence": sha in confirmed,
            "online": bool(public),
            "recipe": bool(recipe),
            "recovery": state,
            "cached": file.is_file() and not file.is_symlink() and digest(file) == sha,
        }

    for row in originals:
        include("original", row, row.get("url"))
    for row in inventory(root):
        include("generated", row, False)
    for row in research_records(cache):
        include(
            "research",
            row,
            any(s.get("url") for s in row["sources"]),
            any(s.get("recipe") for s in row["sources"]),
        )
    trials = {
        item["sha256"]
        for receipt in (root / "assets/receipts/trials").glob("*.json")
        for item in json.loads(receipt.read_text())["assets"]
    }
    for sha, _ in cache_inventory(cache):
        if sha not in rows:
            kind = "workshop trial" if sha in trials else "unclassified"
            include(kind, {"sha256": sha}, False)
    return rows


def summary(rows):
    from collections import Counter

    return dict(
        Counter(
            f"{v['kind']} · {v['recovery']} · {'cached' if v['cached'] else 'missing or corrupt'}"
            for v in rows.values()
        )
    )


def garbage(root, apply=False):
    from .asset_cleanup import cache_inventory, protected_hashes

    cache = root / "assets/cache"
    if cache.resolve() != cache:
        raise ValueError("Refusing linked cache")
    _, retained = protected_hashes(root)
    protected = set(retained)
    protected.update(row["sha256"] for row in research_records(cache))
    # Unknown objects may be original research. Only known trial products qualify.
    trials = set()
    for receipt in (root / "assets/receipts/trials").glob("*.json"):
        record = json.loads(receipt.read_text())
        target = Path(record["candidate"])
        hashes = {item["sha256"] for item in record["assets"]}
        if target.exists():
            protected.update(hashes)
        else:
            trials.update(hashes.intersection(record.get("created", ())))
    found = []
    for sha, size in cache_inventory(cache):
        path = cache / key(sha)
        if (
            sha in trials - protected
            and path.stat().st_nlink == 1
            and digest(path) == sha
        ):
            found.append((path, size))
    print(f"{len(found)} expired trial objects, {sum(n for _, n in found)} bytes")
    for path, _ in found:
        print("Removing" if apply else "Would remove", path.name)
        if apply:
            path.unlink()


def run(root, tool, argv):
    p = argparse.ArgumentParser(prog="soso assets " + tool)
    if tool == "project":
        from .resources import project

        group = p.add_mutually_exclusive_group()
        group.add_argument("--write", action="store_true")
        group.add_argument("--recover", action="store_true")
        args = p.parse_args(argv)
        if args.recover:
            from .projection import recover

            recover(root)
        else:
            project(root, args.write)
    elif tool == "aliases":
        from .local_cache import reconcile

        p.add_argument("--apply", action="store_true")
        reconcile(root, p.parse_args(argv).apply)
    elif tool == "gc":
        p.add_argument("--apply", action="store_true")
        garbage(root, p.parse_args(argv).apply)
    elif tool == "recovery":
        p.add_argument("--json", action="store_true")
        rows = inventory_report(root)
        print(json.dumps(rows if p.parse_args(argv).json else summary(rows), indent=2))
    return 0
