"""Command routing. Dependencies are provided explicitly for isolated checkouts."""

import os, shlex
from pathlib import Path
from .output import display


def dispatch(args, ROOT, run, select, build):
    SCRIPTS = ROOT / "scripts"
    root = Path(getattr(args, "root", None) or os.getenv("BUILD_DIR") or ROOT / "build")
    if args.action == "install":
        from ..build.attempt import complete

        complete(ROOT, root.absolute(), staged=True)
        if args.json:
            display(
                dict(action="install", status="installed", site=str(root / "site")),
                True,
            )
        return 0
    if args.action == "season":
        from ..site.seasons import run as season_command

        return season_command(ROOT, args)
    if args.action == "workshop":
        from ..build.workshop import run as run_workshop

        return run_workshop(ROOT, args)
    if args.action == "review-index":
        from ..build.review import index

        print(index(ROOT, args.year))
        return 0
    if args.action == "compare":
        from .parser import parser

        return dispatch(
            parser().parse_args(
                [
                    "verify",
                    "--root",
                    str(root),
                    "--visual",
                    str(args.baseline),
                    *(["--json"] if args.json else []),
                ]
            ),
            ROOT,
            run,
            select,
            build,
        )
    if args.action in ("build", "plan", "recover", "clean") and root.is_symlink():
        raise ValueError(f"Refusing symlink build directory: {root}")
    root = root.resolve()
    if args.action in ("storage", "doctor"):
        from ..build.planning import storage, diagnose

        display(
            storage(ROOT, root) if args.action == "storage" else diagnose(ROOT),
            args.json,
        )
        return 0
    if args.action == "recover":
        from ..build.installation import recover, lock

        with lock(ROOT):
            recover(root)
        print("Restored previous outputs in", root)
        return 0
    if args.action == "clean":
        if args.target == "asset-cache" and args.dry_run:
            from ..assets.local_cache import clear

            clear(ROOT, dry_run=True)
            return 0
        if args.target == "asset-cache":
            from ..assets.local_cache import clear
            from ..build.installation import lock

            with lock(ROOT):
                clear(ROOT, dry_run=args.dry_run)
            return 0
        return run(
            [SCRIPTS / "clean.sh"],
            dict(
                os.environ,
                BUILD_DIR=str(root),
                SOSO_CLEAN=args.target or "build",
                DRY_RUN="1" if args.dry_run else "0",
            ),
        )
    if args.action == "assets":
        if args.tool in ("project", "gc", "recovery", "aliases"):
            from ..assets.retention import run as manage_assets

            return manage_assets(ROOT, args.tool, args.options)
        if args.tool in ("library", "verify-links"):
            from ..assets import library_site

            return (
                library_site.main(args.options)
                if args.tool == "library"
                else library_site.check_links(args.options)
            )
        tool = "sync" if args.tool == "verify" else args.tool
        return run(
            [
                SCRIPTS / f"asset_{tool}.py",
                *(["--verify"] if args.tool == "verify" else []),
                *args.options,
            ]
        )
    if args.action in ("status", "verify"):
        from ..site.verify import status, verify

        result = (
            status(ROOT, root) if args.action == "status" else verify(ROOT, root, args)
        )
        display(result, args.json)
        return 0
    if args.action == "package":
        from ..build.release import package, select_release

        entries = select_release(root, args)
        return package(
            ROOT,
            root,
            args.output_directory.absolute()
            if args.output_directory
            else root / "collections",
            args.collection,
            [entry["path"] for entry in entries],
        )
    years, entries = select(args)
    if args.action in ("plan", "build", "explain"):
        return build(args, root, years, entries)
    if args.action == "publish":
        command = ["gh", "workflow", "run", "pages.yml", "--ref", "main"]
        if args.year or args.all_years:
            # Resolve symbolic selections against the manifest on remote main.
            selection = "all" if args.all_years else ",".join(args.year)
            command.extend(["-f", "years=" + selection])
        print("Remote main ·", shlex.join(command), flush=True)
        return 0 if args.dry_run else run(command)
    if args.action == "check":
        env = dict(os.environ)
        if args.events or args.division or args.year or args.all_years:
            env["SOSO_TEST_EDITIONS"] = " ".join(e["path"] for e in entries)
        if args.candidates or args.root:
            env["CANDIDATES"] = str(
                args.candidates.resolve() if args.candidates else root / "candidates"
            )
        return run([SCRIPTS / "check.sh"], env)
