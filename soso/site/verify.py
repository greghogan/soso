"""Validate a static site independently of the generator. No network access."""

from .identity import digest
from .pages import Page
import json
import os
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from .event_registry import load, select_editions


def status(repo, root):
    events = load(repo)
    years, editions = select_editions(repo, events)
    catalog = root / "site/catalog-data.json"
    local = json.loads(catalog.read_text())["events"] if catalog.is_file() else []
    usage = sum(
        p.stat().st_size for p in root.rglob("*") if not p.is_symlink() and p.is_file()
    )
    return dict(
        registered_years=sorted({e["year"] for e in events}),
        configured_years=years,
        configured_editions=len(editions),
        local_years=sorted({int(e["year"]) for e in local}),
        local_editions=len(local),
        candidates=(root / "candidates/build-report.json").is_file(),
        build_mib=round(usage / 2**20, 1),
    )


def links(site):
    site = site.resolve()
    pages = {path: Page(path) for path in site.rglob("*.html")}
    count = 0
    for source, page in pages.items():
        for ref in page.links:
            url = urlsplit(ref)
            if url.scheme or url.netloc:
                continue
            target = (
                (source.parent / unquote(url.path)).resolve() if url.path else source
            )
            if not target.is_relative_to(site) or not target.exists():
                raise ValueError(
                    f"Broken link from {source.relative_to(site)} to {ref}"
                )
            if (
                target in pages
                and url.fragment
                and unquote(url.fragment) not in pages[target].ids
            ):
                raise ValueError(
                    f"Missing anchor from {source.relative_to(site)} to {ref}"
                )
            count += 1
    return count


def check_export(root):
    site = root / "site"
    manifest = json.loads((root / "site-export.json").read_text())
    if (
        site.is_symlink()
        or (root / "site-export.json").is_symlink()
        or any(p.is_symlink() for p in site.rglob("*"))
    ):
        raise ValueError("Unexpected link inside site inventory")
    files = manifest["files"]
    paths = {row["path"] for row in files}
    actual = {
        p.relative_to(site).as_posix()
        for p in site.rglob("*")
        if p.is_file() and p.name != ".DS_Store"
    }
    if len(paths) != len(files) or paths != actual or "index.html" not in paths:
        raise ValueError(f"Site inventory mismatch: {sorted(actual ^ paths)[:5]}")
    for row in files:
        path = site / row["path"]
        if (
            path.is_symlink()
            or path.stat().st_size != row["bytes"]
            or digest(path) != row["sha256"]
        ):
            raise ValueError(f"Export mismatch: {path}")
    events = json.loads((site / "catalog-data.json").read_text())["events"]
    years = sorted({int(e["year"]) for e in events}, reverse=True)
    expected = manifest.get(
        "build_years", [manifest["build_year"]] if "build_year" in manifest else years
    )
    if set(years) != set(expected) or len({e["path"] for e in events}) != len(events):
        raise ValueError("Catalog and export seasons disagree")
    for event in events:
        base = event["path"]
        if (
            base != f"events/{event['slug']}/{event['year']}"
            or base + "/index.html" not in paths
        ):
            raise ValueError(f"Invalid event path: {base}")
        for document in event["documents"].values():
            for name in document.values():
                if f"{base}/{name}" not in paths:
                    raise ValueError(f"Missing published document: {base}/{name}")
    return dict(years=years, editions=len(events), verified_files=len(paths))


def check_metadata(root):
    from .lessons import LessonParser

    site = root / "site"
    checked = 0
    builds = json.loads((root / "candidates/build-report.json").read_text()).get(
        "event_builds", {}
    )
    for event in json.loads((site / "catalog-data.json").read_text())["events"]:
        base = event["path"]
        record = root / "candidates/build-logs" / base / "render-manifest.json"
        required = builds.get(base, {}).get("metadata_required", False)
        if not record.is_file():
            if required:
                raise ValueError(f"Missing render metadata for {base}")
            continue
        guides = json.loads(record.read_text()).get("guides", [])
        if required:
            expected = {
                k for k, v in event["documents"].items() if v.get("interactive")
            }
            actual = [g["kind"] for g in guides if "lessons" in g]
            if set(actual) != expected or len(actual) != len(expected):
                raise ValueError(f"Incomplete guide metadata for {base}")
        for guide in guides:
            if "lessons" not in guide:
                continue
            info = event["documents"][guide["kind"]]
            page = site / base / info["interactive"]
            content = page.read_text()
            ids = [lesson["id"] for lesson in guide["lessons"]]
            if ids != guide["ids"] or ids != list(LessonParser(content).lessons):
                raise ValueError(f"Lesson order differs from render metadata in {page}")
            from ..guides.forms import inventory

            forms = inventory(event["slug"], guides)
            if "worksheets" in event and event["worksheets"] != forms:
                raise ValueError(f"Worksheet metadata differs for {base}")
            sheets = [item["href"] for item in forms if item["kind"] == guide["kind"]]
            linked = [
                ref
                for ref in Page(page).links
                if ref.startswith("worksheets/") and ref.endswith(".pdf")
            ]
            if sheets != linked:
                raise ValueError(
                    f"Worksheet list differs from render metadata in {page}"
                )
            checked += 1
    return checked


def verify(repo, root, args):
    checks = {
        k: "skipped"
        for k in (
            "export",
            "candidates",
            "local_assets",
            "public",
            "browser",
            "workshop",
            "worksheets",
            "links",
            "pdf",
            "visual",
            "review_record",
        )
    }
    result = {}
    try:
        if getattr(args, "review_record", None) and not getattr(args, "visual", None):
            raise ValueError("Use --review-record with --visual BASELINE")
        _run(repo, root, args, checks, result)
    except Exception as exc:
        for key, value in checks.items():
            if value == "running":
                checks[key] = (
                    "unavailable" if isinstance(exc, FileNotFoundError) else "failed"
                )
        result["error"] = str(exc)
        raise
    finally:
        result["checks"] = checks
        if path := getattr(args, "evidence", None):
            if path.is_symlink() or path.resolve().is_relative_to(
                (root / "site").resolve()
            ):
                raise ValueError("Save evidence outside the site")
            with path.open("x") as f:
                json.dump(result, f, indent=2)
    return result


def _run(repo, root, args, checks, result):
    checks["export"] = "running"
    result.update(check_export(root))
    checks["export"] = "passed"
    if (root / "candidates").exists() and not (
        root / "candidates/build-report.json"
    ).is_file():
        checks["candidates"] = "failed"
        raise ValueError("Incomplete candidate inventory")
    if (root / "candidates/build-report.json").exists():
        checks["candidates"] = "running"
        from .identity import check_pair

        check_pair(root / "site", root / "candidates", verify_files=True)
        result["guides_with_metadata"] = check_metadata(root)
        checks["candidates"] = "passed"
    if getattr(args, "local_assets", False):
        checks["local_assets"] = "running"
        from ..assets.local_cache import inspect_aliases

        orphaned = inspect_aliases(repo)
        if orphaned:
            raise ValueError(
                f"Unrecognized or stale local asset aliases: {orphaned[:5]}"
            )
        from ..assets.local_cache import aliases

        owned = {p.as_uri() for p in aliases(repo)}
        import re

        page = (root / "site/assets/index.html").read_text()
        local_links = set(re.findall(r'href="(file:///[^"]+)"', page))
        if not local_links or not local_links <= owned:
            raise ValueError(
                "No verified cache aliases or unresolved local asset links"
            )
        result["verified_local_links"] = len(local_links)
        checks["local_assets"] = "passed"
    if args.public:
        checks["public"] = "running"
        from ..assets.library_site import library

        report = json.loads((root / "site-export.json").read_text())
        expected, _ = library(
            repo,
            True,
            json.loads((root / "site/catalog-data.json").read_text())["events"],
        )
        if (
            report.get("library") != "public"
            or (root / "site/assets/index.html").read_text() != expected
        ):
            raise ValueError("Site does not contain the public-only library")
        for page in (root / "site").rglob("*.html"):
            if any(
                mark in page.read_text()
                for mark in ("private-resources/", "file:///", "assets/cache/sha256/")
            ):
                raise ValueError("Private path in " + str(page))
        result["library"] = "public"
        checks["public"] = "passed"
    if not (root / "candidates/build-report.json").is_file():
        checks["candidates"] = "unavailable"
    monitor = [sys.executable, repo / "scripts/monitor_build.py", root]
    if args.browser:
        checks["browser"] = "running"
        subprocess.run(
            [*monitor, repo / "scripts/check-browser.sh", root],
            check=True,
            stdout=sys.stderr,
        )
        result["browser"] = "passed"
        checks["browser"] = "passed"
    if args.workshop:
        checks["workshop"] = "running"
        from .workshop import verify_workshop

        result["workshop"] = verify_workshop(repo / "shared/print-lab")
        checks["workshop"] = "passed"
    if args.worksheets:
        checks["worksheets"] = "running"
        result["worksheets"] = subprocess.check_output(
            [
                *monitor,
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "--read-only",
                "-v",
                f"{repo}:/source:ro",
                "-v",
                f"{root}/site:/site:ro",
                "--workdir",
                "/source",
                "--entrypoint",
                "python",
                os.environ.get("IMAGE_TAG", "soso-builder:development"),
                "-B",
                "-m",
                "soso.site.check_sheets",
                "/site",
            ],
            text=True,
        ).strip()
        checks["worksheets"] = "passed"
    if args.links:
        checks["links"] = "running"
        result["local_links"] = links(root / "site")
        checks["links"] = "passed"
    if args.pdf or args.visual:
        image = os.environ.get("IMAGE_TAG", "soso-builder:development")
        docker = [
            *monitor,
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--read-only",
            "--cap-drop",
            "ALL",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "-v",
            f"{repo}:/source:ro",
            "-v",
            f"{root}/site:/site:ro",
            "--entrypoint",
            "python",
        ]
        if args.pdf:
            checks["pdf"] = "running"
            result["citations"] = subprocess.check_output(
                docker + [image, "/source/build-container/check_citations.py", "/site"],
                text=True,
            ).strip()
            checks["pdf"] = "passed"
        if args.visual:
            checks["visual"] = "running"
            if not (args.visual / "events").is_dir():
                raise ValueError(
                    "Visual comparison needs a baseline site containing events/"
                )
            results = root.parent / "staged-review" if root.name == ".next" else root
            if results.is_symlink():
                raise ValueError("Refusing linked comparison directory")
            results.mkdir(exist_ok=True)
            report = results / "comparison.json"
            subprocess.run(
                docker
                + [
                    "-v",
                    f"{args.visual.resolve()}:/baseline:ro",
                    "-v",
                    f"{results}:/results",
                    image,
                    "/source/build-container/compare_outputs.py",
                    "--candidates",
                    "/site",
                    "--approved-source",
                    "/baseline",
                    "--report",
                    "/results/comparison.json",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            result["comparison_for_review"] = str(report)
            from ..build.review import template, validate_record

            comparison = json.loads(report.read_text())
            record = template(comparison)
            (results / "page-review/review-template.json").write_text(
                json.dumps(record, indent=2) + "\n"
            )
            result["changed_documents"] = len(record["documents"])
            checks["visual"] = "passed"
            if review := getattr(args, "review_record", None):
                checks["review_record"] = "running"
                result["review_notes"] = validate_record(
                    comparison, json.loads(review.read_text())
                )
                checks["review_record"] = "passed"
