"""Reuse verified event outputs from the last successful local build."""

from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re


from soso.build.files import copy
from soso.digests import digest as file_hash
from soso.build.dependencies import consumers, rules, matches


def records(stage, manifest):
    path = stage / "manifests" / manifest
    return json.loads(path.read_text())["assets"] if path.is_file() else []


def input_keys(stage, events, image_id, products=None):
    """Fingerprint the staged inputs under the renderer's source paths."""
    if not image_id or not re.fullmatch(r"sha256:[0-9a-f]{64}", image_id):
        return {}

    @lru_cache(maxsize=None)
    def asset_hash(relative):
        return file_hash(stage / relative)

    def files_under(relative):
        path = stage / relative
        if path.is_file():
            return [relative]
        if path.is_dir():
            return sorted(
                p.relative_to(stage).as_posix()
                for p in path.rglob("*")
                if p.is_file()
                and p.name != ".DS_Store"
                and "__pycache__" not in p.parts
                and not (
                    relative.startswith("events/")
                    and set(p.relative_to(path).parts) & {"web", "build", "research"}
                )
            )
        return []

    shared = [
        *files_under("shared"),
        *files_under("soso"),
        *files_under("LICENSES"),
        *files_under("LICENSE.md"),
        *files_under("NOTICE"),
    ]
    # Asset setup and transfer code produces verified originals before the
    # builder starts. The originals themselves are fingerprinted below.
    # Catalog finishing and workshop insertion run again on every restored event.
    common = [
        (path, asset_hash(path))
        for path in sorted(set(shared))
        if not path.startswith(
            ("soso/assets/", "soso/build/", "soso/site/catalog/", "shared/print-lab/")
        )
        and not (
            path.startswith("soso/site/")
            and path not in {"soso/site/event_registry.py"}
        )
        and not path.startswith("soso/commands/")
        and path
        not in {"soso/site/package_collections.py", "soso/__main__.py", "soso/cli.py"}
    ]
    policy = rules(stage)
    generated = {
        row["path"]: row["sha256"] for row in records(stage, "generated-assets.json")
    }
    externals = records(stage, "external-assets.json")
    rasters = records(stage, "raster-masters.json")
    rights = records(stage, "rights-inventory.json")
    keys = {}
    for event in events:
        roots = [event["path"], *event.get("build_dependencies", [])]
        root_paths = [Path(path) for path in roots] + [Path("shared")]
        dependencies = set(path for root in roots for path in files_under(root))
        for invocation in event["build"]:
            if invocation[0].startswith("@root/"):
                dependencies.update(files_under(invocation[0].removeprefix("@root/")))

        def applies(path):
            return bool(path) and any(
                Path(path).is_relative_to(base) for base in root_paths
            )

        event_external = [row for row in externals if applies(row.get("legacy_path"))]
        originals = []
        for row in event_external:
            key = row["sha256"]
            cached = f"assets/cache/sha256/{key[:2]}/{key}"
            originals.append(
                (cached, asset_hash(cached) if (stage / cached).is_file() else None)
            )

        def used(path):
            return consumers(
                policy, path, event.get("slug", event["path"].split("/")[1])
            )

        dependencies.difference_update(generated)
        payload = {
            "rules": policy,
            "generated": sorted(
                (p, h)
                for p, h in generated.items()
                if p.startswith("events/") and applies(p)
            ),
            "image": image_id,
            "shared": [(p, h) for p, h in common if used(p)],
            "event": event,
            "files": [
                (path, asset_hash(path))
                for path in sorted(dependencies)
                if not path.endswith("/source/production-review.md")
                and not matches(path, policy.get("tests", []))
            ],
            "external": sorted(event_external, key=lambda row: row["legacy_path"]),
            "originals": sorted(originals),
            "raster": sorted(
                (row for row in rasters if applies(row.get("path"))),
                key=lambda row: row["path"],
            ),
            "rights": sorted(
                (row for row in rights if applies(row.get("path"))),
                key=lambda row: row["path"],
            ),
        }
        if products is not None:
            from soso.build.products import signature_map

            products[event["path"]] = signature_map(stage, event, payload)
        keys[event["path"]] = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()
    return keys


def previous_outputs(root):
    if root is None:
        return {}, {}
    try:
        report = json.loads((root / "build-report.json").read_text())
        if report.get("status") != "built-candidates-not-visually-approved":
            return {}, {}
        from soso.site.identity import candidate_inventory

        files = candidate_inventory(root, verify=False)
        return report.get("event_builds", {}), files
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}, {}


def verified_paths(root, event, key, prior, files):
    """Check every reused file before copying any of the previous output."""
    base = event["path"]
    if not key or not isinstance(prior, dict) or not isinstance(prior.get(base), dict):
        return False
    if prior[base].get("input_sha256") != key:
        return False
    required = {
        base + "/" + name for name in event["pdfs"] + event.get("site_assets", [])
    }
    required.add(base + "/web/index.html")
    paths = required | {name for name in files if name.startswith(base + "/web/")}
    meta = "build-logs/" + base + "/render-manifest.json"
    if prior[base].get("metadata_required") or meta in files:
        paths.add(meta)
    parts = prior[base].get("intermediates", {})
    paths.update(name for names in parts.values() for name in names)
    root_path = root.resolve()
    for name in sorted(paths):
        path = Path(name)
        if (
            not name.startswith((base + "/", "build-logs/" + base + "/"))
            or ".." in path.parts
            or path.as_posix() != name
        ):
            return False
        record = files.get(name, {})
        original = root / name
        if (
            not original.is_file()
            or original.is_symlink()
            or not original.resolve().is_relative_to(root_path)
            or original.stat().st_size != record.get("bytes")
            or file_hash(original) != record.get("sha256")
        ):
            return False
    return paths


def decide(root, event, key, per_product, prior, files, archive=None):
    from soso.build.cache import snapshots
    from soso.build.products import product_decisions

    base = event["path"]
    for candidate in (root, *snapshots(archive, base, key)):
        if not candidate:
            continue
        entries, inventory = (
            (prior, files) if candidate == root else previous_outputs(candidate)
        )
        paths = verified_paths(candidate, event, key, entries, inventory)
        if paths:
            return candidate, paths, list(per_product), {}, entries[base]
    reasons = {"web": "inputs changed" if base in prior else "no previous edition"}
    if key and prior.get(base, {}).get("input_sha256") == key:
        reasons["web"] = "missing or changed output"
    hits = []
    paths = set()
    record = prior.get(base, {})
    for kind, names in record.get("intermediates", {}).items():
        if (
            not names
            or kind not in ("diagrams", "worksheets", "web")
            or not per_product.get(kind)
            or record.get("products", {}).get(kind) != per_product[kind]
        ):
            continue
        if not all(verified_intermediate(root, base, name, files) for name in names):
            continue
        hits.append(kind)
        paths.update(names)
        if kind == "web":
            reasons.pop("web", None)

    for kind, path, reason in product_decisions(
        root, event, per_product, prior, files, file_hash
    ):
        if reason:
            reasons[kind] = reason
        else:
            hits.append(kind)
            paths.add(path)
    if event.get("site_assets"):
        reasons["web"] = "associated site assets"
    if not reasons and not paths:
        reasons["web"] = "missing or changed output"
    return root, paths, hits, reasons, {}


def verified_intermediate(root, base, name, files):
    if (
        not root
        or not name.startswith(("build-logs/" + base + "/", base + "/web/"))
        or ".." in Path(name).parts
    ):
        return False
    path = root / name
    return (
        path.is_file()
        and path.resolve() == path.absolute()
        and path.stat().st_size == files.get(name, {}).get("bytes")
        and file_hash(path) == files[name].get("sha256")
    )


def copy_verified(root, stage, event, paths):
    base = event["path"]
    for name in sorted(paths):
        if name.startswith(base + "/web/workshop/"):
            continue
        prefix = "build-logs/" + base + "/"
        target = stage / name
        if name.startswith(prefix + "raw/"):
            target = stage / base / "web" / name[len(prefix + "raw/") :]
        elif name.startswith(prefix + "build/"):
            target = stage / base / "source" / name[len(prefix) :]
        elif (
            name.startswith(base + "/web/")
            and prefix + "raw/" + name[len(base + "/web/") :] in paths
        ):
            continue
        if name == "build-logs/" + base + "/render-manifest.json":
            target = stage / base / "research/render-manifest.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        copy(root / name, target)


def restore(root, stage, event, key, prior, files):
    paths = verified_paths(root, event, key, prior, files)
    if paths:
        copy_verified(root, stage, event, paths)
    return bool(paths)
