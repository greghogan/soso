"""Report free space on the output filesystem throughout a build phase."""

import os
import time
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import shutil
import signal
import subprocess
import sys

MIB = 1 << 20


def sample(path):
    free = shutil.disk_usage(path).free // MIB
    label = "Free space"
    print(
        f"{label} on build volume · {free / 1024:.1f} GiB", file=sys.stderr, flush=True
    )
    return free


def measure(path, phase, initial, low, end, elapsed, code):
    target = Path(path) / ".measurements.json"
    records = {}
    if phase != "image" and target.is_file() and not target.is_symlink():
        try:
            records = json.loads(target.read_text())
        except (ValueError, OSError):
            pass
    if not isinstance(records, dict):
        records = {}
    records[phase] = dict(
        start_free_mib=initial,
        min_free_mib=low,
        peak_additional_mib=initial - low,
        end_free_mib=end,
        seconds=round(elapsed, 1),
        exit_code=code,
    )
    with NamedTemporaryFile("w", dir=path, delete=False) as f:
        json.dump(records, f, indent=2)
        f.write("\n")
    os.replace(f.name, target)


def monitor(path, command):
    low = initial = sample(path)
    start = last = time.monotonic()
    with subprocess.Popen(command) as child:
        signal.signal(signal.SIGTERM, lambda *_: child.terminate())
        try:
            while True:
                try:
                    code = child.wait(timeout=4)
                    break
                except subprocess.TimeoutExpired:
                    low = min(low, shutil.disk_usage(path).free // MIB)
                    if time.monotonic() - last >= 60:
                        sample(path)
                        last = time.monotonic()
        except KeyboardInterrupt:
            child.terminate()
            code = 130
    end = sample(path)
    if phase := os.getenv("SOSO_MEASURE_PHASE"):
        try:
            measure(
                path, phase, initial, min(low, end), end, time.monotonic() - start, code
            )
        except OSError as exc:
            print(f"Could not record disk observations. {exc}", file=sys.stderr)
    return code if code >= 0 else 128 - code


if __name__ == "__main__":
    sys.exit(monitor(sys.argv[1], sys.argv[2:]))
