"""Compile one registered PDF in the isolated document toolchain."""

import os
from .products import is_exam
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from .installation import lock
from ..site.event_registry import command


def compile_pdf(repo, root, event, args):
    name = event["documents"][args.document]["pdf"]
    target = (
        args.output or root / "documents" / event["path"] / args.document
    ).absolute()
    if (
        target.resolve() != target
        or target.exists()
        or target.is_symlink()
        or target.is_relative_to(repo)
        and not target.is_relative_to(repo / "build")
        or any(
            target.is_relative_to(base / x)
            for base in (root, repo / "build")
            for x in ("site", "candidates", ".previous", ".next")
        )
    ):
        raise ValueError(
            "Choose a new document directory under build/documents or outside the project"
        )
    if args.action != "build" or args.dry_run:
        if getattr(args, "json", False):
            import json

            print(
                json.dumps(
                    dict(
                        edition=event["path"],
                        document=args.document,
                        output=str(target / name),
                    )
                )
            )
        else:
            print(target / name)
        return 0
    env = dict(
        os.environ,
        SOSO_DOCUMENT=args.document,
        SOSO_BUILD_EVENTS=event["slug"],
        SOSO_BUILD_YEAR=str(event["year"]),
        SOSO_BUILD_DIVISION="",
        SOSO_EXAM_ONLY="0",
        SOSO_REBUILD_ALL="1",
    )
    with lock(repo, "document"):
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as temp:
            dest = Path(temp) / "result"
            from .snapshot import freeze

            snapshot = Path(temp) / "source"
            freeze(repo, snapshot, env)
            for step in (
                [snapshot / "build-container/build-image.sh", "development"],
                [
                    snapshot / "build-container/run.sh",
                    snapshot,
                    dest,
                    env.get("IMAGE_TAG", "soso-builder:development"),
                ],
            ):
                subprocess.run(
                    [sys.executable, repo / "scripts/monitor_build.py", temp, *step],
                    env=env,
                    stdout=sys.stderr if getattr(args, "json", False) else None,
                    check=True,
                )
            if not (dest / name).is_file():
                raise ValueError("Missing document")
            dest.rename(target)
    if getattr(args, "json", False):
        import json

        print(
            json.dumps(
                dict(
                    action="build",
                    status="document-for-review",
                    output=str(target / name),
                )
            )
        )
    else:
        print(target / name)
    return 0


def render(stage, output, event, kind, env, run):
    base = stage / event["path"]
    name = event["documents"][kind]["pdf"]
    if kind == "exam":
        commands = [v for v in event["build"] if is_exam(v)]
    elif (base / "source/guide-config.json").is_file():
        commands = [["@root/soso/guides/render.py"]]
    else:
        commands = [v for v in event["build"] if v[0] == "source/build_" + kind + ".py"]
    if len(commands) != 1:
        raise ValueError(f"No independent compiler for {event['path']}/{kind}")
    run(
        "document",
        command(stage, event, commands[0], sys.executable),
        command_env=dict(env, SOSO_EVENT_DIR=str(base)),
    )
    source = next(
        (src for src, dst in event.get("promote", {}).items() if dst == name), name
    )
    import shutil

    shutil.copy2(base / source, output / name)
