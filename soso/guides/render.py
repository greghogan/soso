#!/usr/bin/env python3
"""Render a registered event in a private guide context."""

import os
from pathlib import Path
import sys

# A script invocation must not shadow the standard library html package.
if sys.path and Path(sys.path[0]).resolve() == Path(__file__).resolve().parent:
    sys.path.pop(0)

SHARED = Path(__file__).resolve().parents[2] / "shared"
sys.path.insert(0, str(SHARED.parent))
sys.path.insert(0, str(SHARED))
from soso.guides.engine import Renderer
from web_figures import dimensions as dimensions


from soso.guides.sources import load_guide as load_guide, source_rows as source_rows


def renderer(event=None):
    selected = event or os.environ.get("SOSO_EVENT_DIR")
    if not selected:
        raise ValueError(
            "Choose an explicit edition with python -m soso.guides render SLUG YEAR"
        )
    return Renderer(Path(selected))


if __name__ == "__main__":
    renderer().main()
