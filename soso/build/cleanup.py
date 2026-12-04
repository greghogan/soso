"""One allowlist for size estimates, cleanup previews and deletion."""

import os
import shutil
from pathlib import Path

GROUPS = {
    "candidates": ("candidates", ".product-cache"),
    "previews": ("preview", "public", "web"),
    "packages": ("collections", "standalone", "distributions"),
    "staged": (".next", ".staged.json"),
    "failures": ("failures",),
    "site": ("site", "site-export.json"),
    "intermediates": (
        ".measurements.json",
        "direct",
        "documents",
        "release-verification.json",
        "deployment-files.json",
        "comparison.json",
        "comparison.html",
        "staged-review",
        "page-review",
    ),
}
GROUPS["build"] = tuple(name for group in GROUPS.values() for name in group)
from typing import TYPE_CHECKING

if __package__ or TYPE_CHECKING:
    from .ownership import check, MARKER
else:
    from ownership import check, MARKER


def products(root, target="build"):
    if target not in GROUPS:
        raise ValueError(f"Unknown cleanup target {target}")
    return [
        root / name
        for name in GROUPS[target]
        if name != "web"
        or not (root / name).is_dir()
        or (root / name / ".soso-preview").is_file()
    ]


def plan(repo, root, target):
    venv = repo / ".venv"
    for directory in (venv, root):
        if directory.is_symlink() or directory.exists() and not directory.is_dir():
            raise ValueError(f"Refusing unexpected directory {directory}")
    if venv.exists() and (
        not (venv / "pyvenv.cfg").is_file() or (venv / "pyvenv.cfg").is_symlink()
    ):
        raise ValueError("Unexpected .venv without environment marker")
    if target == "venv":
        return [venv] if venv.exists() else []
    root = root.resolve()
    check(repo, root)
    paths = products(root, target)
    blockers = [*root.glob("retired-downloaded-masters-*")]
    for path in (root, *paths):
        if path.is_symlink():
            raise ValueError(f"Refusing linked output {path}")
        for name in (".previous", ".lock"):
            if (path / name).exists() or (path / name).is_symlink():
                blockers.append(path / name)
    if blockers:
        raise ValueError(f"Resolve {blockers[0]} before cleaning")
    return [p for p in paths if p.exists()]


def main():
    repo = Path(__file__).resolve().parents[2]
    paths = plan(
        repo,
        Path(os.environ.get("BUILD_DIR") or repo / "build"),
        os.getenv("SOSO_CLEAN", "build"),
    )
    dry = os.getenv("DRY_RUN", "0") == "1"
    for path in paths:
        if not dry:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
        print("Would remove" if dry else "Removed", os.path.relpath(path, repo))
    if not paths:
        print("Nothing to clean.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error))
