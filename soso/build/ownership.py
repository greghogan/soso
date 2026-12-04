"""Shared directory markers and lock diagnostics for CLI and Make callers."""

from datetime import datetime, timezone
from pathlib import Path
import json
import os
import socket
import sys

MARKER = "SOSO generated build output v1"
LOCK = ".soso-build.lock"


def check(repo, root, *, create=False, preview=False):
    if root.is_symlink() or root.exists() and not root.is_dir():
        raise ValueError(f"Refusing symlink or invalid build directory: {root}")
    root = root.resolve()
    marker = root / ".soso-build-output"
    if marker.is_symlink():
        raise ValueError(f"Refusing symlink build marker: {marker}")
    if not root.exists():
        if not create:
            return
        root.mkdir(parents=True)
        marker.write_text(MARKER + "\n")
    elif not marker.is_file() or marker.read_text().strip() != MARKER:
        if root != repo / "build" and not preview:
            raise ValueError(f"Refusing unmarked build directory: {root}")
        if create and not preview:
            if marker.exists() or any(
                (root / n).exists() or (root / n).is_symlink()
                for n in (
                    ".next",
                    ".previous",
                    "site",
                    "candidates",
                    "site-export.json",
                )
            ):
                raise ValueError(f"Refusing unmarked build output: {root}")
            marker.write_text(MARKER + "\n")
    if create and not preview:
        for n in (
            ".lock",
            ".previous",
            ".next",
            "candidates",
            "site",
            "site-export.json",
        ):
            p = root / n
            if p.is_symlink() or (n in (".lock", ".previous") and p.exists()):
                raise ValueError(f"Resolve {p} before rebuilding.")


def owner(repo):
    path = repo / LOCK
    if not path.exists() and not path.is_symlink():
        return None
    try:
        if path.is_symlink() or (path / "owner.json").is_symlink():
            raise ValueError()
        data = json.loads((path / "owner.json").read_text())
        if data["host"] == socket.gethostname():
            try:
                os.kill(int(data["pid"]), 0)
                data["state"] = "active"
            except ProcessLookupError:
                data["state"] = "stale"
        else:
            data["state"] = "other host"
        return data
    except (KeyError, ValueError, TypeError, OSError):
        return dict(state="unknown")


def acquire(repo, pid, operation):
    path = repo / LOCK
    if (
        repo / "build/.workshop-promotion"
    ).exists() and operation != "workshop promotion":
        raise ValueError(
            "Interrupted promotion. Run ./scripts/soso assets promote --recover"
        )
    try:
        path.mkdir()
    except FileExistsError:
        raise ValueError(
            f"Another build, check or cleanup holds {path}: {owner(repo)}"
        ) from None
    try:
        (path / "owner.json").write_text(
            json.dumps(
                dict(
                    pid=pid,
                    host=socket.gethostname(),
                    operation=operation,
                    started=datetime.now(timezone.utc).isoformat(),
                )
            )
        )
    except BaseException:
        (path / "owner.json").unlink(missing_ok=True)
        path.rmdir()
        raise


def release(repo, pid):
    data = owner(repo)
    if not data or data.get("pid") != pid or data.get("host") != socket.gethostname():
        raise ValueError("Lock ownership changed")
    (repo / LOCK / "owner.json").unlink()
    (repo / LOCK).rmdir()


if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[2]
    action, arg, *args = sys.argv[1:]
    try:
        if action == "check":
            check(repo, Path(arg), create=True)
        elif action == "acquire":
            acquire(repo, int(arg), args[0])
        elif action == "release":
            release(repo, int(arg))
        else:
            raise ValueError("Unknown operation")
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
