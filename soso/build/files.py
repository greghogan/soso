"""Prefer independent copy-on-write files where the volume supports them."""

import os
import shutil
import sys


def copy(source, destination):
    from pathlib import Path
    from soso.digests import fingerprint, remember_copy

    before = fingerprint(Path(source).stat())
    result = _copy(source, destination)
    remember_copy(before, source, result)
    return result


def _copy(source, destination):
    if sys.platform == "darwin":
        if _clone(os.fsencode(source), os.fsencode(destination), 0) == 0:
            return destination
    elif sys.platform == "linux":
        import fcntl

        try:
            with open(source, "rb") as original, open(destination, "xb") as target:
                try:
                    fcntl.ioctl(target, 0x40049409, original.fileno())  # FICLONE
                except OSError:
                    shutil.copyfileobj(original, target, 1024 * 1024)
            shutil.copystat(source, destination)
            return destination
        except FileExistsError:
            pass
    return shutil.copy2(source, destination)


if sys.platform == "darwin":
    import ctypes

    _clone = ctypes.CDLL(None).clonefile
