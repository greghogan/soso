#!/usr/bin/env python3
"""Build the two separately printable, one-sheet exam references."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / "shared"), str(ROOT)]
from soso.references.compiler import compile_reference

SIDES = (
    "Chemistry and traces sheet · Front",
    "Chemistry and traces sheet · Back",
    "Instruments and case sheet · Front",
    "Instruments and case sheet · Back",
)

def main():
    compile_reference(HERE, pages=4, sides=SIDES)

if __name__ == "__main__":
    main()
