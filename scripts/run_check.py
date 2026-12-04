"""Report start, elapsed time and status for a long-running test command."""
import subprocess
import sys
import time


def main(label, command):
    print(f"Starting {label}.", flush=True)
    started = time.monotonic()
    with subprocess.Popen(command) as check:
        while True:
            try:
                code = check.wait(timeout=30)
                break
            except subprocess.TimeoutExpired:
                # unittest writes a test name before its result, often without a newline.
                print(f"\nStill checking {label} ({time.monotonic() - started:.0f}s elapsed).", flush=True)
            except BaseException:
                check.kill()
                raise
    elapsed = time.monotonic() - started
    if code:
        print(f"Failed {label} ({elapsed:.1f}s, exit {code}).", flush=True)
    else:
        print(f"Passed {label} ({elapsed:.1f}s).", flush=True)
    return code if code >= 0 else 128 - code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2:]))
