"""Manage attempts independently from publication or manual visual approval."""

from __future__ import annotations
import json, shutil, sys, tempfile, subprocess
from pathlib import Path
from .context import BuildContext
from .files import copy
from .installation import install, move_product
from .ownership import check
from .snapshot import check as unchanged
from ..digests import digest


def prepare(root):
    stage = root / ".next"
    if (root / ".staged.json").exists() or (root / ".staged.json").is_symlink():
        raise ValueError(
            "A verified stage is waiting. Use soso install or clean --staged."
        )
    if stage.is_symlink() or (root / "failures").is_symlink():
        raise ValueError("Unexpected linked stage or failure archive")
    if stage.exists():
        failures = root / "failures"
        failures.mkdir(exist_ok=True)
        dest = None
        for p in stage.rglob("*"):
            if (
                p.is_file()
                and p.resolve() == p.absolute()
                and (
                    p.suffix in (".log", ".txt")
                    or p.name
                    in {
                        "site-export.json",
                        "build-report.json",
                        "output-manifest.json",
                        "render-manifest.json",
                        "verification.json",
                    }
                )
            ):
                dest = dest or Path(tempfile.mkdtemp(dir=failures, prefix="attempt-"))
                target = dest / p.relative_to(stage)
                target.parent.mkdir(parents=True, exist_ok=True)
                copy(p, target)
        shutil.rmtree(stage)
    stage.mkdir()


def make_compact(stage, source):
    export = stage / "site-export.json"
    # Keep source and compiler provenance alongside the site even after stripping candidates.
    data = json.loads(export.read_text())
    data["build"] = {
        k: source[k]
        for k in (
            "source",
            "platform_image_id",
            "image_id",
            "events",
            "build_years",
            "status",
        )
        if k in source
    }
    tmp = stage / ".site-export.tmp"
    with tmp.open("x") as f:
        json.dump(data, f, indent=2)
    tmp.replace(export)


def complete(repo, root, *, staged=False):
    check(repo, root)
    context = BuildContext.read(repo, root)
    stage = root / ".next"
    receipt = root / ".staged.json"
    export = stage / "site-export.json"
    report = stage / "candidates/build-report.json"
    if (
        receipt.is_symlink()
        or stage.is_symlink()
        or export.is_symlink()
        or report.is_symlink()
    ):
        raise ValueError("Linked build record")
    source = json.loads(report.read_text()) if report.exists() else {}
    if source.get("source"):
        unchanged(repo, source["source"])
    elif staged:
        raise ValueError("Missing staged source provenance")
    site_only = context.site_only
    if site_only and not staged:
        make_compact(stage, source)
    if staged:
        from ..site.verify import verify
        from types import SimpleNamespace

        data = json.loads(receipt.read_text())
        if (
            data["export"] != digest(export)
            or not report.is_file()
            or data["report"] != digest(report)
        ):
            raise ValueError("Staged files have changed")
        site_only = data["site_only"]
        library = json.loads(export.read_text()).get("library")
        verify(
            repo,
            stage,
            SimpleNamespace(
                links=True,
                public=library == "public",
                local_assets=library == "local",
                browser=False,
                pdf=False,
                visual=None,
                workshop=False,
                worksheets=False,
            ),
        )
    elif context.stage_only:
        with receipt.open("x") as f:
            json.dump(
                dict(report=digest(report), export=digest(export), site_only=site_only),
                f,
            )
        print(f"Verified products staged at {stage}")
        return
    install(root, move=move_product)
    if staged:
        receipt.unlink()
    if site_only:
        shutil.rmtree(root / "candidates")


if __name__ == "__main__":
    try:
        root = Path(sys.argv[2])
        if sys.argv[1] == "prepare":
            prepare(root)
        else:
            complete(Path.cwd(), root)
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
    except (OSError, RuntimeError, ValueError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(2)
