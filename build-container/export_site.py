#!/usr/bin/env python3
"""Prepare a NEW local site directory. No Git or network operations; review required."""

from pathlib import Path
import hashlib, json, os, posixpath, shutil, sys, time
from event_cache import file_hash
from soso.digests import pixels as pixels

LICENSE_FILES = (
    "LICENSE.md",
    "NOTICE",
    "LICENSES/Apache-2.0.txt",
    "LICENSES/CC-BY-4.0.txt",
    "THIRD_PARTY_NOTICES.txt",
)
EXTENSIONS = {
    ".html",
    ".css",
    ".js",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".woff",
    ".woff2",
    ".json",
    ".txt",
    ".pdf",
    ".zip",
}
GITHUB_PAGES_LIMIT_BYTES = 1_000_000_000
IMAGE_EXTENSIONS = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif"}
POLICY_FILE = Path(__file__).with_name("image-policies.json")
POLICIES = json.loads(POLICY_FILE.read_text())
READING_VIEWS = {
    (p["slug"], p["stem"]): (p["max_edge"], p["lossless"]) for p in POLICIES
}
EDITION_VIEWS = {(p["slug"], str(p["year"]), p["stem"]): p for p in POLICIES}


def policy_for(rel):
    return (
        EDITION_VIEWS.get((rel.parts[1], rel.parts[2], rel.stem))
        if len(rel.parts) > 2 and "web" in rel.parts
        else None
    )


from soso.build.derivatives import DerivativeCache
from soso.build.image_links import rewrite_image_links, share_images
from soso.build.image_encoder import optimize_web_image
from soso.build.pdf_encoder import optimize_pdf


def selected(root):
    paths = [
        Path("index.html"),
        Path("shared/reader-navigation.css"),
        Path("catalog-data.json"),
    ]
    report = json.loads((root / "build-report.json").read_text())
    entries = report.get("events")
    if entries is None:
        # Read older successful candidate layouts without assuming an event or year.
        entries = [
            {
                "path": str(p.relative_to(root)),
                "pdfs": [f.name for f in p.glob("*.pdf")],
                "site_assets": [
                    str(f.relative_to(p)) for f in (p / "assets").rglob("*.svg")
                ],
            }
            for p in sorted((root / "events").glob("*/*"))
            if p.is_dir()
        ]
    for event in entries:
        base = Path(event["path"])
        paths.extend(
            base / name
            for name in ["index.html"] + event["pdfs"] + event.get("site_assets", [])
        )
        paths.extend(
            p.relative_to(root)
            for p in sorted((root / base / "web").rglob("*"))
            if p.is_file() and p.name != ".DS_Store"
        )
    paths.extend(Path(name) for name in LICENSE_FILES)
    for rel in paths:
        path = root / rel
        if (
            path.is_symlink()
            or not path.is_file()
            or (path.suffix.lower() not in EXTENSIONS and str(rel) not in LICENSE_FILES)
        ):
            raise ValueError(f"Unsupported or missing site file: {rel}")
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f"File escapes candidate tree: {rel}")
    return list(dict.fromkeys(paths))


def optimize_web_images(
    dest, paths, photo_hashes=(), cache=None, *, rewrite=True, progress=None
):
    """Reader-sized derivatives; full masters stay in the source tree.

    A 1600-pixel long edge retains high-density reading and identification views.
    JPEG/WebP photographs and artwork use quality 90. PNG and transparent
    assets stay lossless. Keep originals when encoding is larger.
    """
    photo_hashes = set(photo_hashes)
    changes = {}
    images = [
        rel
        for rel in paths
        if "web" in rel.parts
        and rel.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    ]
    last_update = time.monotonic()
    for number, rel in enumerate(images, 1):
        path = dest / rel
        webp = rel.with_suffix(".webp")
        collision = webp != rel and (dest / webp).exists()
        source_hash = file_hash(path) if cache else None
        new = cache.restore(dest, rel, webp, source_hash, collision) if cache else None
        if new is None:
            seen = set()
            policy = policy_for(rel)
            view = (
                (policy["max_edge"], policy["lossless"], policy["detail"])
                if policy
                else None
            )
            if view is not None and collision:
                raise ValueError(f"Reading figure conflicts with another asset: {webp}")
            data = (
                optimize_web_image(path, photo_hashes, seen, reading_view=view)
                if view is not None
                else optimize_web_image(path, photo_hashes, seen)
            )
            new = rel
            if data is not None and not collision:
                new = webp
                (dest / new).write_bytes(data)
            if cache:
                cache.remember(rel, new, source_hash, collision, seen)
        if new != rel:
            path.unlink()
            paths[paths.index(rel)] = new
            changes[rel] = new
        now = time.monotonic()
        if progress is not None and (number == len(images) or now - last_update >= 20):
            progress(f"  Checked {number:,}/{len(images):,} reader raster images.")
            last_update = now
    if rewrite:
        rewrite_image_links(dest, paths, changes)
    return changes


def export(root, dest, previous=None, *, image_id=None, minify=None, progress=None):
    announce = progress or (lambda message: None)
    if dest.exists() or dest.with_name(dest.name + "-export.json").exists():
        raise FileExistsError(
            "Site destination and adjacent export report must not exist; existing files are never replaced."
        )
    report = json.loads((root / "build-report.json").read_text())
    if report["status"] != "built-candidates-not-visually-approved":
        raise ValueError("Successful candidate build required.")
    year = report.get("build_year")
    years = report.get("build_years", [year] if year is not None else None)
    if years is not None:
        catalog = json.loads((root / "catalog-data.json").read_text())["events"]
        events = {entry["path"] for entry in report["events"]}
        if (
            not events
            or not years
            or len(set(years)) != len(years)
            or (year is not None and years != [year])
            or len(events) != len(catalog)
            or len(events) != len(report["events"])
            or events != {entry["path"] for entry in catalog}
            or {Path(path).name for path in events} != {str(y) for y in years}
            or any(str(entry["year"]) != Path(entry["path"]).name for entry in catalog)
            or any(
                str(entry.get("year", Path(entry["path"]).name))
                != Path(entry["path"]).name
                for entry in report["events"]
            )
        ):
            raise ValueError(
                f"Catalog and build report must agree on competition seasons {years}"
            )
    paths = selected(root)
    photo_hashes = report.get("photo_pixel_hashes", [])
    reuse = DerivativeCache(
        previous,
        image_id,
        photo_hashes,
        policy_for,
        [file_hash(Path(__file__)), file_hash(POLICY_FILE)],
    )
    cache = reuse if reuse.encoder else None
    source_bytes = sum((root / rel).stat().st_size for rel in paths)
    dest.mkdir(parents=True)
    announce(f"Preparing {len(paths):,} release files (PDF optimization and copies)...")
    last_update = time.monotonic()
    for i, rel in enumerate(paths, 1):
        now = time.monotonic()
        if i % 250 == 0 or now - last_update >= 20:
            announce(
                f"  Prepared {i - 1:,}/{len(paths):,} files. Next: {rel.as_posix()}"
            )
            last_update = now
        source = root / rel
        pdf = rel.suffix == ".pdf"
        if pdf and cache:
            source_hash = file_hash(source)
            if cache.restore(dest, rel, None, source_hash):
                continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        if pdf and cache:
            seen = set()
            optimize_pdf(target, photo_hashes, seen)
            cache.remember(rel, rel, source_hash, False, seen)
        elif pdf:
            optimize_pdf(target, photo_hashes)
    announce("Finished PDF optimization and file copies. Optimizing web images...")
    conversions = optimize_web_images(
        dest, paths, photo_hashes, cache, rewrite=False, progress=announce
    )
    announce(
        f"Completed {len(conversions):,} web image conversions. Sharing duplicate images..."
    )
    shared, duplicate_bytes = share_images(dest, paths)
    moves = shared | {old: shared[new] for old, new in conversions.items()}
    rewrite_image_links(dest, paths, moves)
    if cache:
        for record in cache.entries.values():
            output = Path(record["output"])
            if output in shared:
                record["published"] = shared[output].as_posix()
    if minify is not None:
        announce("Minifying release CSS and JavaScript...")
    minified = minify(dest, paths) if minify else 0
    # Check the transformed reader, not only the full-resolution candidate.
    announce("Checking local links and hashing the release files...")
    from soso.build.assembly import check_web_dependencies

    check_web_dependencies(dest.resolve())
    for rel in paths:
        if rel.name == "MANIFEST.json" and "web" in rel.parts:
            folder = rel.parent
            files = {p for p in paths if p.is_relative_to(folder) and p != rel}
            files.update(shared[old] for old in shared if old.is_relative_to(folder))
            entries = {
                posixpath.relpath(p.as_posix(), folder.as_posix()): file_hash(dest / p)
                for p in sorted(files)
            }
            (dest / rel).write_text(json.dumps(entries, indent=2) + "\n")
    (dest / ".nojekyll").write_bytes(b"")
    paths.append(Path(".nojekyll"))
    manifest = []
    for rel in paths:
        path = dest / rel
        manifest.append(
            {"path": str(rel), "bytes": path.stat().st_size, "sha256": file_hash(path)}
        )
    published_bytes = sum(entry["bytes"] for entry in manifest)
    pdf_bytes = sum(
        entry["bytes"]
        for entry in manifest
        if Path(entry["path"]).suffix.lower() == ".pdf"
    )
    # Audit stays alongside destination, never inside the public site.
    audit = {
        "schema": 2,
        "status": "local-candidate-not-approved-for-publication",
        "source_bytes": source_bytes,
        "published_bytes": published_bytes,
        "pdf_bytes": pdf_bytes,
        "shared_images": len(set(shared.values())),
        "duplicate_image_bytes_removed": duplicate_bytes,
        "minified_css_js_files": minified,
        "github_pages_limit_bytes": GITHUB_PAGES_LIMIT_BYTES,
        "image_policy": {
            "web_long_edge_px": 1600,
            "web_encoding": "WebP quality 90, method 6 for opaque photos/art; lossless for PNG/transparency; only when smaller",
            "pdf_photo_encoding": "JPEG quality 90, 4:4:4; suitable existing JPEGs unchanged",
            "pdf_target_ppi": 300,
            "pdf_resize_threshold_ppi": 360,
        },
        "files": manifest,
        "pdf_inputs": {
            base: record.get("products", {})
            for base, record in report.get("event_builds", {}).items()
        },
        "platform_image_id": report.get("platform_image_id"),
        "source": report.get("source", {}),
    }
    if year is not None:
        audit["build_year"] = year
    if years is not None:
        audit["build_years"] = years
    if (root / "output-manifest.json").is_file():
        audit["candidate_manifest_sha256"] = hashlib.sha256(
            (root / "output-manifest.json").read_bytes()
        ).hexdigest()
    if cache:
        audit["derivative_cache"] = cache.audit()
    audit_path = dest.with_name(dest.name + "-export.json")
    audit_path.write_text(json.dumps(audit, indent=2) + "\n")
    if published_bytes > GITHUB_PAGES_LIMIT_BYTES:
        raise ValueError(
            f"Site export is {published_bytes:,} bytes, above the GitHub Pages limit of "
            f"{GITHUB_PAGES_LIMIT_BYTES:,} bytes. Size report: {audit_path}"
        )
    return manifest


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit(
            "Usage: export_site.py CANDIDATE_OUTPUT NEW_SITE_DIRECTORY [PREVIOUS_SITE_DIRECTORY]"
        )
    previous = Path(sys.argv[3]) if len(sys.argv) == 4 else None
    dest = Path(sys.argv[2])
    image_id = os.environ.get("SOSO_EXPORTER_IMAGE_ID")
    from minify_web import minify_web_assets

    files = export(
        Path(sys.argv[1]),
        dest,
        previous,
        image_id=image_id,
        minify=minify_web_assets,
        progress=lambda line: print(line, flush=True),
    )
    if image_id:
        report = json.loads(dest.with_name(dest.name + "-export.json").read_text())
        reused = report.get("derivative_cache", {}).get("reused", 0)
        print(f"Reused {reused} verified PDF or image exports.")
    print(
        f"Prepared {len(files)} files totaling {sum(entry['bytes'] for entry in files):,} bytes."
    )
