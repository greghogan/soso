"""Build, check and package the SOSO library. Use publish to dispatch a GitHub Pages deployment."""

from __future__ import annotations

import os, sys
from pathlib import Path
import subprocess

from .site.event_registry import load

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


from .commands.parser import parser
from .commands.output import display, failure
from .commands.actions import dispatch as route


def select(args):
    override = "all" if args.all_years else ",".join(args.year or [])
    if args.year and not override:
        raise ValueError("Provide a competition year")
    if not override and args.action != "publish":
        override = os.environ.get("SOSO_BUILD_YEAR", "")
    from .build.context import BuildContext

    selection = BuildContext.read(
        ROOT,
        ROOT / "build",
        dict(
            SOSO_BUILD_YEAR=override,
            SOSO_BUILD_EVENTS=" ".join(getattr(args, "events", ())),
            SOSO_BUILD_DIVISION=getattr(args, "division", None),
        ),
    )
    years, entries = selection.select(load(ROOT))
    if getattr(args, "document", None):
        if len(entries) != 1 or "pdf" not in entries[0]["documents"].get(
            args.document, {}
        ):
            raise ValueError("Select one event and year with the requested PDF")
    if getattr(args, "exam", False):
        excluded = set(args.events) - {
            e["slug"] for e in entries if "exam" in e.get("documents", {})
        }
        if excluded:
            raise ValueError("No exam reference for " + ", ".join(sorted(excluded)))
        entries = [e for e in entries if "exam" in e.get("documents", {})]
        if not entries:
            raise ValueError("No exam references in this selection")
        years = [y for y in years if any(e["year"] == y for e in entries)]
    return years, entries


def run(command, env=None):
    return subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        stdout=sys.stderr if env and env.get("SOSO_JSON") == "1" else None,
    ).returncode


def build(args, root, years, entries):
    preview = (
        args.preview
        or args.events
        or args.division
        or args.web
        or args.pdf
        or args.exam
    )
    output = args.output or (root / "preview" if preview else root)
    if args.action == "explain" and args.output is None and not args.web:
        output = root
        preview = False
    if output.is_symlink():
        raise ValueError(f"Refusing symlink build directory: {output}")
    output = output.resolve()
    if output.is_relative_to(ROOT / "build/site") or output.is_relative_to(
        root / "site"
    ):
        raise ValueError("Never write a build inside the local site")
    if preview and (output == ROOT / "build" or output == root):
        raise ValueError("Use a separate output directory for a preview")
    paths = [e["path"] for e in entries]
    if (args.stage_only or args.site_only) and (
        args.document or args.web or args.exam or args.pdf
    ):
        raise ValueError("Use staging and site retention options with a website build")
    if args.document:
        from .build.document import compile_pdf

        return compile_pdf(ROOT, root, entries[0], args)
    if args.action in ("plan", "explain") or args.dry_run:
        from .build.planning import predict

        prediction = {} if args.web else predict(ROOT, output, entries, args.force)
        display(
            dict(
                **prediction,
                years=years,
                edition_count=len(entries),
                editions=paths,
                output=str(
                    (output / ".next" if args.stage_only else output)
                    / ("web" if args.web else "site")
                    / "index.html"
                ),
                retain_candidates=not args.site_only,
                stage_only=args.stage_only,
                mode="web preview"
                if args.web
                else "preview"
                if preview
                else "local library",
                cache="disabled"
                if args.force
                else "verify previous candidates"
                if (output / "candidates/build-report.json").is_file()
                else "cold build",
            ),
            getattr(args, "json", False),
        )
        return 0
    if args.web:
        from .site.preview import render

        render(ROOT, output, entries, years[0], as_json=args.json)
        return 0
    env = dict(
        os.environ,
        SOSO_JSON="1" if args.json else "0",
        SOSO_EXAM_ONLY="0",
        BUILD_DIR=str(output),
        SOSO_BUILD_YEAR=",".join(map(str, years)),
        SOSO_BUILD_EVENTS=" ".join(sorted({e["slug"] for e in entries}))
        if args.exam
        else " ".join(args.events),
        SOSO_BUILD_DIVISION=args.division or "",
    )
    if args.exam:
        env["SOSO_EXAM_ONLY"] = "1"
    if args.stage_only:
        env["SOSO_STAGE_ONLY"] = "1"
    if args.site_only:
        env["SOSO_SITE_ONLY"] = "1"
    if args.force:
        env["SOSO_REBUILD_ALL"] = "1"
    if len(years) > 1:
        env.setdefault("SOSO_BUILD_WORK_DISK", "1")
    code = run([SCRIPTS / "build.sh"], env)
    if args.json:
        folder = output / ".next" if args.stage_only else output
        display(
            dict(
                action="build",
                status="failed"
                if code
                else "staged"
                if args.stage_only
                else "installed",
                exit_code=code,
                output=str(folder),
                editions=paths,
                retained_candidates=not code and (folder / "candidates").is_dir(),
            ),
            True,
        )
    elif not code and (args.exam or args.pdf):
        for event in entries:
            for kind, doc in event["documents"].items():
                if "pdf" in doc and (not args.exam or kind == "exam"):
                    print(output / "candidates" / event["path"] / doc["pdf"])
    return code


def execute(args):
    from .build.installation import lock

    # Full builds, recovery, clean and library refresh have dedicated entry locks.
    writer = (
        args.action in ("install", "package", "review-index", "compare", "workshop")
        or (args.action == "season" and args.operation in ("create", "snapshot"))
        or (args.action == "verify" and args.visual)
        or (args.action == "build" and args.web and not args.dry_run)
        or (
            args.action == "assets"
            and args.tool in ("verify-links", "project", "gc", "aliases")
        )
    )
    if writer:
        with lock(ROOT):
            return dispatch(args)
    return dispatch(args)


def dispatch(args):
    return route(args, ROOT, run, select, build)


def main(argv=None):
    cli = parser()
    args = cli.parse_args(argv)
    try:
        return execute(args)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        if getattr(args, "json", False):
            return failure(args.action, exc)
        cli.error(str(exc))
