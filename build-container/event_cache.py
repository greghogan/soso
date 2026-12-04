"""Compatibility entry point for standalone build scripts."""

import sys
from pathlib import Path

for root in (Path("/source"), Path(__file__).resolve().parents[1]):
    if (root / "soso").is_dir() and str(root) not in sys.path:
        sys.path.insert(0, str(root))
from soso.build.event_cache import (
    file_hash,
    input_keys,
    previous_outputs,
    restore,
    copy_verified,
    decide,
    verified_paths,
    verified_intermediate,
)

__all__ = [
    "file_hash",
    "input_keys",
    "previous_outputs",
    "restore",
    "copy_verified",
    "decide",
    "verified_paths",
    "verified_intermediate",
]
