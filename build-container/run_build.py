#!/usr/bin/env python3
"""Build candidates from read-only retained inputs; never promote approved documents."""

from pathlib import Path
import importlib.metadata
import json
import os
import shutil
import sys
import tempfile
import time

SOURCE = Path(os.environ.get("MANUAL_SOURCE", "/source"))
OUTPUT = Path(os.environ.get("MANUAL_OUTPUT", "/output"))
WORK = Path(os.environ.get("MANUAL_WORK", "/work"))
# Both the standalone exporter and the compiler use the same HTML checks.
for directory in (SOURCE, Path(__file__).resolve().parents[1]):
    if (directory / "soso").is_dir() and str(directory) not in sys.path:
        sys.path.insert(0, str(directory))


def registry(root):
    from soso.site.event_registry import load

    return load(root)


from soso.build.products import is_exam
from soso.build.files import copy as copy_product
from soso.digests import digest as sha, pixels


def copy_inputs(source, stage, entries, selected, catalog=None):
    from soso.build.staging import copy_inputs as stage_inputs

    stage_inputs(source, stage, entries, selected, catalog)


from soso.build.assembly import (
    LICENSE_FILES as LICENSE_FILES,
    check_web_dependencies,
    web_manifests,
    copy_licenses,
    promote_candidates,
    retain_tex_logs,
)
from soso.build.workers import (
    build_events,
    progress,
    commands,
    build_jobs as worker_limit,
)


def build_jobs(event_count):
    return worker_limit(event_count, Path)


def main():
    if not (SOURCE / "manifests/events.json").is_file():
        raise SystemExit("Mount the complete manual source tree at /source.")
    if any(OUTPUT.iterdir()):
        raise SystemExit("Output directory must be empty; no replacement is performed.")
    registered = registry(SOURCE)
    from soso.progress import Progress
    from soso.site.event_registry import command
    from soso.build.context import BuildContext

    context = BuildContext.read(SOURCE, OUTPUT)
    slugs, division, exam = list(context.slugs), context.division, context.exam
    years, entries = context.select(registered)
    stage = WORK / "project"
    cache = WORK / "cache"
    cache.mkdir(parents=True)
    env = os.environ.copy()
    # Debian installs generated Type 1 font maps in the system variable tree.
    env.update(
        SOSO_STAGE_OUTPUTS="1",
        HOME=str(cache),
        XDG_CACHE_HOME=str(cache),
        XDG_CONFIG_HOME=str(cache),
        TEXMF="{/usr/share/texlive/texmf-dist,/usr/share/texmf,/var/lib/texmf}",
        TEXMFVAR=str(cache),
        TEXMFCACHE=str(cache),
        TEXFORMATS=str(cache) + ":",
    )
    logs = OUTPUT / "build-logs"
    logs.mkdir()
    image_id = env.get("MANUAL_BUILDER_IMAGE_ID")
    platform_id = env.get("MANUAL_BUILDER_PLATFORM_ID")
    previous = (
        Path(env["MANUAL_PREVIOUS_CANDIDATES"])
        if "MANUAL_PREVIOUS_CANDIDATES" in env
        else None
    )
    report = {
        "schema": 2,
        "status": "running",
        "build_years": years,
        "events": entries,
        **({"build_year": years[0]} if len(years) == 1 else {}),
        "selection": {"events": slugs, "division": division, "exam": exam},
        "commands": [],
        "image_requested": env.get("MANUAL_BUILDER_IMAGE"),
        "image_id": image_id,
        "platform_image_id": platform_id,
        "source": context.provenance,
        "python": sys.version,
        "packages": {
            name: importlib.metadata.version(name)
            for name in ("reportlab", "Pillow", "PyMuPDF", "pypdf")
        },
        "limitations": [
            "Retained input assets are used; this is not complete regeneration of all artwork.",
            "No visual approval or promotion is implied by a successful build.",
            "PDF timestamps/IDs can vary; byte reproducibility is not guaranteed.",
        ],
    }
    started = time.monotonic()
    run = commands(stage, report, logs, env)
    try:
        from soso.build.event_cache import copy_verified

        document = env.get("SOSO_DOCUMENT")
        if document:
            if len(entries) != 1:
                raise ValueError("Document build requires one edition")
            from soso.build.document import render

            copy_inputs(SOURCE, stage, registered, entries)
            copy_licenses(SOURCE, stage)
            run(
                "tex-format",
                [
                    "xetex",
                    "--ini",
                    "--etex",
                    "--interaction=nonstopmode",
                    "--halt-on-error",
                    "--jobname=xelatex",
                    "--progname=xelatex",
                    r"\input xelatex.ini",
                ],
                cache,
            )
            render(stage, OUTPUT, entries[0], document, env, run)
            report["typesetting_warnings"] = retain_tex_logs(stage, logs)
            if report["typesetting_warnings"]:
                raise ValueError("Typesetting diagnostics in document build")
            report["status"] = "document-for-review"
            report["document"] = document
            return
        from soso.build import event_cache as engine
        from soso.build.plan import BuildPlan

        progress(
            f"Staging {len(entries)} event editions for {years}. "
            f"{shutil.disk_usage(WORK).free / 2**30:.1f} GiB available in the compiler workspace."
        )
        progress("Hashing build inputs and verifying cached event outputs.")
        archive = Path(env["MANUAL_ARCHIVE"]) if "MANUAL_ARCHIVE" in env else None
        plan = BuildPlan.resolve(
            engine, SOURCE, entries, platform_id, previous, archive
        )
        keys, outputs = plan.keys, plan.files
        report["event_builds"] = {}
        pending = []
        copies = plan.copies()
        for decision in plan.decisions:
            event = decision.event
            path = event["path"]
            key = keys.get(path)
            signatures = plan.products.get(path, {})
            hits, reasons, cached = decision.hits, decision.reasons, decision.cached
            record = report["event_builds"][path] = dict(
                input_sha256=key,
                reused=not reasons,
                products=signatures,
                reused_products=hits,
                rebuild_reasons=reasons,
                metadata_required=(
                    SOURCE / path / "source/guide-config.json"
                ).is_file(),
            )
            if reasons:
                pending.append(event)
            elif "photo_pixel_hashes" in cached:
                record["photo_pixel_hashes"] = cached["photo_pixel_hashes"]
        from soso.build.finishing import capture, finish_key, reuse_finished

        report["finish_key"] = finish_key(
            SOURCE, keys, years, platform_id, entries, report["event_builds"]
        )
        if (
            not pending
            and not env.get("SOSO_KEEP_LOGS")
            and reuse_finished(previous, OUTPUT, report, outputs)
        ):
            progress("Verified and reused complete catalog.")
            return
        progress(f"Copying authored inputs for {len(pending)} editions.")
        copy_inputs(SOURCE, stage, registered, pending, entries)
        copy_licenses(SOURCE, stage)
        for origin, event, paths in copies:
            copy_verified(origin, stage, event, paths)
        report["jobs"] = build_jobs(len(pending)) if pending else 0
        progress(
            f"Rebuilding {len(pending)} events with {report['jobs']} workers. "
            f"Reusing verified outputs for {len(entries) - len(pending)} events."
        )

        def build_event(event):
            event_cache = cache / f"{event['slug']}-{event['year']}"
            event_cache.mkdir()
            copy_product(cache / "xelatex.fmt", event_cache / "xelatex.fmt")
            event_env = dict(
                env,
                SOSO_EVENT_DIR=str(stage / event["path"]),
                HOME=str(event_cache),
                XDG_CACHE_HOME=str(event_cache),
                XDG_CONFIG_HOME=str(event_cache),
                TEXMFVAR=str(event_cache),
                TEXMFCACHE=str(event_cache),
                TEXFORMATS=str(event_cache) + ":",
            )
            reused = report["event_builds"][event["path"]]["reused_products"]
            event_env["SOSO_REUSE_GUIDES"] = " ".join(reused)
            for index, args in enumerate(event["build"]):
                if (
                    not is_exam(args)
                    and "web" in reused
                    and all(
                        k in reused
                        for k in ("study", "build")
                        if k in event.get("documents", {})
                    )
                    and not event.get("site_assets")
                ):
                    continue
                if is_exam(args) and "exam" in reused:
                    continue
                script = " ".join(args).removeprefix("@root/")
                label = f"{event['name']} {event['year']} ({script})"
                run(
                    f"{event['slug']}-{event['year']}-{index}",
                    command(stage, event, args, sys.executable),
                    command_env=event_env,
                    label=label,
                )
            promote_candidates(stage, event, reused)

        if pending:
            # The exam builder does not initialize its own format in restricted environments.
            run(
                "tex-format",
                [
                    "xetex",
                    "--ini",
                    "--etex",
                    "--interaction=nonstopmode",
                    "--halt-on-error",
                    "--jobname=xelatex",
                    "--progname=xelatex",
                    r"\input xelatex.ini",
                ],
                cache,
            )
            with Progress("Compiling event guides", len(pending)) as progress_bar:

                def compile_event(event):
                    build_event(event)
                    progress_bar.advance()

                build_events(pending, compile_event, report["jobs"])
        progress("Collecting TeX diagnostics.")
        report["typesetting_warnings"] = retain_tex_logs(stage, logs)
        if report["typesetting_warnings"]:
            raise RuntimeError(
                "Missing glyph/font/mapping diagnostics; inspect retained TeX logs."
            )
        for event in entries:
            report["event_builds"][event["path"]]["intermediates"] = capture(
                stage, OUTPUT, event
            )
        run(
            "source-notices",
            [sys.executable, "shared/provenance.py"],
            command_env=dict(env, SOSO_CREDIT_SOURCE=str(SOURCE)),
        )
        catalog = [
            sys.executable,
            "-m",
            "soso.site.build_catalog",
            "--project-root",
            ".",
            "--default-year",
            str(years[0]),
        ]
        for event in entries:
            catalog.extend(["--edition", event["path"]])
        from soso.build.finishing import restore_readers

        report["restored_readers"] = restore_readers(stage, previous, report, outputs)
        env["SOSO_FINISHED"] = " ".join(report["restored_readers"])
        run("catalog-build", catalog)
        report["web_dependencies"] = check_web_dependencies(stage)
        web_manifests(stage)
        run("catalog-check", [*catalog, "--check"])
        run(
            "typography-check",
            [
                sys.executable,
                "-m",
                "soso.site.audit_pdf_typography",
                "--root",
                ".",
                "--catalog",
            ],
        )
        progress("Assembling candidate PDFs and readers.")
        for event in entries:
            base = Path(event["path"])
            for name in event["pdfs"] + ["index.html"] + event.get("site_assets", []):
                relative = base / name
                dest = OUTPUT / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                copy_product(stage / relative, dest)
            shutil.copytree(
                stage / base / "web", OUTPUT / base / "web", copy_function=copy_product
            )
            metadata = stage / base / "research/render-manifest.json"
            if metadata.is_file():
                dest = logs / base / "render-manifest.json"
                dest.parent.mkdir(parents=True, exist_ok=True)
                copy_product(metadata, dest)
            elif report["event_builds"][event["path"]]["metadata_required"]:
                raise RuntimeError(f"Missing renderer metadata for {base}")
        for name in ("index.html", "shared/reader-navigation.css", "catalog-data.json"):
            dest = OUTPUT / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            copy_product(stage / name, dest)
        copy_licenses(stage, OUTPUT)
        report["output_web_dependencies"] = check_web_dependencies(OUTPUT)
        # Private raster identity allows selective PDF photo encoding without
        # mistaking rendered vector diagrams or transparent art for photographs.
        from PIL import Image

        sys.path.insert(0, str(SOURCE / "shared"))
        from raster_assets import decoded_asset, external_masters

        photo_hashes = set()
        external = tuple(SOURCE / path for path in external_masters(SOURCE))
        progress("Checking source image pixel hashes for PDF export.")
        for number, event in enumerate(entries, 1):
            record = report["event_builds"][event["path"]]
            if "photo_pixel_hashes" in record:
                photo_hashes.update(record["photo_pixel_hashes"])
                continue
            event_photos = set()
            assets = {
                asset
                for pattern in event.get("photo_asset_globs", [])
                for asset in (SOURCE / event["path"]).glob(pattern)
            }
            base = SOURCE / event["path"]
            assets.update(
                asset
                for asset in external
                if asset.is_relative_to(base)
                and any(
                    asset.relative_to(base).match(pattern)
                    for pattern in event.get("photo_asset_globs", [])
                )
            )
            for asset in assets:
                if asset.suffix.lower() not in {
                    ".jpg",
                    ".jpeg",
                    ".png",
                    ".webp",
                    ".jxl",
                }:
                    continue
                # The exporter only needs the hash. Don't retain another full
                # decoded photo collection on top of the event build inputs.
                with tempfile.TemporaryDirectory(
                    prefix="soso-photo-identity-"
                ) as scratch:
                    with Image.open(decoded_asset(asset, scratch)) as image:
                        if getattr(image, "is_animated", False):
                            continue
                        event_photos.add(pixels(image))
            record["photo_pixel_hashes"] = sorted(event_photos)
            photo_hashes.update(event_photos)
            if number % 10 == 0 or number == len(entries):
                progress(f"Checked image inputs for {number}/{len(entries)} events.")
        report["photo_pixel_hashes"] = sorted(photo_hashes)
        from soso.build.reporting import pdf_inventory

        report["pdfs"] = pdf_inventory(OUTPUT)
        if env.get("SOSO_KEEP_LOGS") != "1":
            for path in logs.rglob("*.log"):
                path.unlink()
        report["status"] = "built-candidates-not-visually-approved"
    except Exception as error:
        report["status"] = "failed"
        report["error"] = str(error)
        raise
    finally:
        report["seconds"] = round(time.monotonic() - started, 3)
        report["commands"].sort(key=lambda record: record["name"])
        if stage.exists() and "typesetting_warnings" not in report:
            retain_tex_logs(stage, logs)
        for name in ("python-installed.txt", "debian-installed.txt"):
            p = Path("/opt/manual-builder") / name
            if p.exists():
                copy_product(p, logs / name)
        (OUTPUT / "build-report.json").write_text(json.dumps(report, indent=2) + "\n")
        files = [
            {
                "path": str(p.relative_to(OUTPUT)),
                "bytes": p.stat().st_size,
                "sha256": sha(p),
            }
            for p in sorted(OUTPUT.rglob("*"))
            if p.is_file() and p.name != "output-manifest.json"
        ]
        (OUTPUT / "output-manifest.json").write_text(
            json.dumps({"schema": 2, "files": files}, indent=2) + "\n"
        )
        progress(
            f"Candidate build {report['status']} in {report['seconds']:.1f}s. "
            "See build-report.json and build-logs/."
        )


if __name__ == "__main__":
    main()
