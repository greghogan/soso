#!/usr/bin/env python3
"""Build the independently authored Circuit Lab retrieval reference."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / "shared"), str(ROOT)]
from soso.references.compiler import compile_reference

def main():
    compile_reference(HERE, pages=5, index_prefix="circuit-tab-")

if __name__ == "__main__":
    main()
