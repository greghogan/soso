#!/usr/bin/env python3
"""Use the release's verified packaging inputs and the same container as the CLI."""

import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from soso.build.installation import lock
from soso.build.release import package


def main():
    root = Path(os.environ.get("BUILD_DIR") or ROOT / "build").resolve()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "collection",
        nargs="?",
        choices=("guides", "worksheets", "workshop", "offline", "all"),
        default="guides",
    )
    p.add_argument("--edition", action="append", default=[])
    p.add_argument("--site", type=Path, default=root / "site")
    p.add_argument("--candidates", type=Path, default=root / "candidates")
    p.add_argument("--output-directory", type=Path, default=root / "collections")
    args = p.parse_args()
    root = args.site.absolute().parent
    if (
        args.site.absolute() != root / "site"
        or args.candidates.absolute() != root / "candidates"
    ):
        p.error("Select site and candidates under the same verified build root")
    try:
        with lock(ROOT):
            return package(
                ROOT,
                root,
                args.output_directory.absolute(),
                args.collection,
                args.edition,
            )
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
