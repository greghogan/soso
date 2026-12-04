#!/usr/bin/env python3
from pathlib import Path
import sys

EVENT = Path(__file__).resolve().parents[2]
ROOT = EVENT.parents[2]
sys.path.insert(0, str(ROOT / 'shared'))
from build_hydraulics_binder import build

if __name__ == '__main__':
    if sys.argv[1:] != ['--web-only']:
        build(EVENT, ROOT)
