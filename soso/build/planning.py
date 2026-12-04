"""Read-only planning against the current compiler image and verified candidates."""

import json
from collections import Counter
import shutil


def volume_free(root):
    while not root.exists() and root != root.parent:
        root = root.parent
    return shutil.disk_usage(root).free // 2**20


def size(folder):
    return sum(
        p.stat().st_size
        for p in folder.rglob("*")
        if not p.is_symlink() and p.is_file()
    )


def reclaimable(paths):
    counts = Counter()
    files = {}
    for path in paths:
        if path.is_symlink():
            continue
        for item in path.rglob("*") if path.is_dir() else [path]:
            if item.is_file() and not item.is_symlink():
                info = item.stat()
                key = info.st_dev, info.st_ino
                counts[key] += 1
                files[key] = info
    return sum(
        info.st_blocks * 512
        for key, info in files.items()
        if info.st_nlink <= counts[key]
    )


def observations(root):
    path = root / ".measurements.json"
    if path.is_file() and not path.is_symlink():
        try:
            data = json.loads(path.read_text())
            if isinstance(data, dict):
                return data
        except (OSError, ValueError):
            pass
    return {}


def docker_storage():
    import subprocess

    try:
        data = subprocess.check_output(
            ["docker", "system", "df", "--format", "{{json .}}"],
            text=True,
            timeout=7,
            stderr=subprocess.DEVNULL,
        )
        return [json.loads(row) for row in data.splitlines()]
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def allocation(paths):
    seen = set()
    logical = blocks = aliases = 0
    for base in paths:
        if base.is_symlink():
            continue
        for path in base.rglob("*") if base.is_dir() else [base]:
            if path.is_symlink() or not path.is_file():
                continue
            st = path.stat()
            logical += st.st_size
            key = st.st_dev, st.st_ino
            if key in seen:
                aliases += 1
            else:
                blocks += st.st_blocks * 512
                seen.add(key)
    return dict(logical_bytes=logical, allocated_bytes=blocks, hardlink_aliases=aliases)


def storage(repo, root):
    paths = {"originals": repo / "assets/cache", "environment": repo / ".venv"}
    if root.exists():
        paths.update(
            {p.name: p for p in root.iterdir() if p.is_dir() and not p.is_symlink()}
        )
    from ..assets.local_cache import aliases

    from .cleanup import products

    disposable = products(root)
    return {
        "docker_system": docker_storage(),
        "allocation": {k: allocation([v]) for k, v in paths.items()},
        "combined": allocation(paths.values()),
        "scratch": allocation(root.glob(".next/.soso-work.*")),
        "allocation_note": "Hard links counted once. Copy-on-write sharing may reduce space reclaimed.",
        "last_build_phases": observations(root),
        "build_reclaimable_mib": round(reclaimable(disposable) / 2**20, 1),
        "asset_cache_reclaimable_mib": round(
            reclaimable([repo / "assets/cache", *aliases(repo)]) / 2**20, 1
        ),
        **{k + "_mib": round(size(path) / 2**20, 1) for k, path in paths.items()},
        "free_mib": volume_free(root),
    }


def diagnose(repo):
    from .ownership import owner

    return {
        **{
            k: shutil.which(k) or "missing"
            for k in ("python3", "docker", "uv", "node", "gh", "prusa-slicer")
        },
        "project_lock": owner(repo),
        "free_mib": shutil.disk_usage(repo).free // 2**20,
    }


def predict(repo, output, events, force):
    prior = output / "candidates"
    from . import event_cache as cache
    from .toolchain import resolve
    import subprocess

    try:
        _, image = resolve()
    except (OSError, ValueError, subprocess.SubprocessError):
        image = None
    if image and (prior / "build-report.json").is_file():
        from .snapshot import recipe

        try:
            record = json.loads((prior / "build-report.json").read_text()).get(
                "source", {}
            )
            if record.get("recipe_sha256") != recipe(repo):
                image = None
        except (OSError, ValueError, AttributeError):
            image = None
    from .plan import BuildPlan

    plan = BuildPlan.resolve(
        cache, repo, events, image, prior, output / ".product-cache", force
    )
    files = plan.files
    reasons = []
    reused = 0
    selected = set()
    hits = []
    for decision in plan.decisions:
        e = decision.event
        base = e["path"]
        selected.update([base, *e.get("build_dependencies", [])])
        products_hit, misses = decision.hits, decision.reasons
        if not misses:
            hits.append(base)
        reused += len(products_hit)
        reasons.extend(
            f"{base} {kind} ({'forced' if force else why})"
            for kind, why in misses.items()
        )
    pending = {
        name
        for e in events
        if e["path"] not in hits
        for name in (e["path"], *e.get("build_dependencies", []))
    }
    originals = {
        row["sha256"]: row.get("checksums", {}).get("size", 0)
        for row in json.loads((repo / "manifests/external-assets.json").read_text())[
            "assets"
        ]
        if pending and row["legacy_path"].startswith(tuple(pending | {"shared/"}))
    }
    previous_site = output / "site-export.json"
    published = None
    if previous_site.is_file():
        manifest = json.loads(previous_site.read_text())
        editions = {e["path"] + "/" for e in events}
        published = sum(
            row["bytes"]
            for row in manifest["files"]
            if not row["path"].startswith("events/")
            or row["path"].startswith(tuple(editions))
        )
    edition_bytes = sum(
        x["bytes"] for path, x in files.items() if path.startswith(tuple(selected))
    )
    source_bytes = sum(size(repo / path) for path in pending)
    # Separate writable stage, candidate tree and compressed site. A cold estimate
    # uses the existing site ratio as a rough upper estimate of candidate sizes.
    # When no outputs exist, approximate a full-resolution copy and rendered derivatives.
    cold = source_bytes + sum(originals.values())
    projection = edition_bytes or (published or 0) * 4 or cold
    peak = cold + 2 * projection + (published or projection // 4)
    return dict(
        compiler=image,
        prediction="resolved local image"
        if image
        else "uncertain until the compiler is built",
        last_build_phases=observations(output),
        estimated_peak_additional_mib=round(peak / 2**20, 1),
        peak_basis="prior outputs"
        if published or edition_bytes
        else "source size heuristic",
        staged_source_mib=round(source_bytes / 2**20, 1),
        free_mib=volume_free(output),
        prior_site_selection_mib=None
        if published is None
        else round(published / 2**20, 1),
        verified_editions=hits,
        rebuild=reasons,
        reusable_products=reused,
        staged_originals_mib=round(sum(originals.values()) / 2**20, 1),
        previous_output_mib=round(
            sum(
                x["bytes"]
                for path, x in files.items()
                if path.startswith(tuple(selected))
            )
            / 2**20,
            1,
        ),
        assumption="The builder validates the compiler identity and every restored file at execution time.",
    )
