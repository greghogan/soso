#!/usr/bin/env -S uv run --locked
"""Run the SOSO asset setup command."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from soso.assets.asset_setup import main

from soso.build.installation import lock

if __name__ == "__main__":
    with lock(Path(__file__).resolve().parents[1]):
        raise SystemExit(main())
