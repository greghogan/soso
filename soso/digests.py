"""Streaming identities. Cache only for the lifetime of a command."""

from hashlib import sha256
from pathlib import Path


def fingerprint(stat):
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


# The identity includes the device, inode, size, modification and change times.
# Paths alone would defeat reuse for linked outputs.
_cache: dict[tuple,str] = {}


def remember_copy(before, source, destination):
    if before in _cache and fingerprint(Path(source).stat()) == before:
        current = fingerprint(Path(destination).stat())
        if current[2] == before[2]:
            _remember(current, _cache[before])


def _remember(identity, value):
    if len(_cache) >= 32768:
        _cache.clear()
    _cache[identity] = value
    return value


def _read(path, expected):
    if expected in _cache:
        return _cache[expected]
    result = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    if fingerprint(path.stat()) != expected:
        raise ValueError(f"Input changed while hashing {path}")
    return _remember(expected, result.hexdigest())


def digest(path):
    path = Path(path).absolute()
    return _read(path, fingerprint(path.stat()))


def pixels(image):
    """Distinguish rasters with the same bytes but different scanline boundaries."""
    rgb = image.convert("RGB")
    result = sha256(f"{rgb.mode}/{rgb.width}/{rgb.height}\n".encode("ascii"))
    result.update(rgb.tobytes())
    return result.hexdigest()
