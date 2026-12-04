#!/usr/bin/env python3
"""Compile the division's one-sheet Anatomy & Physiology reference."""

import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[5]
EVENT = Path(os.environ.get("SOSO_EVENT_DIR", Path(__file__).resolve().parents[1]))
sys.path[:0] = [str(ROOT), str(ROOT / "shared")]

from soso.references.compiler import compile_reference


def main():
    compile_reference(EVENT / "source/exam-reference", pages=2, system_font_maps=True)


if __name__ == "__main__":
    main()
