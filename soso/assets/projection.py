"""Recoverable two-file update. Only the fixed private and public paths are writable."""

import json, os
from pathlib import Path
from tempfile import NamedTemporaryFile
from hashlib import sha256


def paths(root):
    paths = (
        root / "assets/public-selections.json",
        root / "manifests/public-research.json",
        root / "assets/.projection.json",
    )
    if any(p.resolve() != p.absolute() for p in paths):
        raise ValueError("Linked projection path")
    return paths


def replace(path, data):
    with NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        Path(f.name).replace(path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def checksum(text):
    return sha256(text.encode()).hexdigest() if text is not None else None


def recover(root):
    source, target, journal = paths(root)
    changes = json.loads(journal.read_text())
    if len(changes) != 2:
        raise ValueError("Invalid projection journal")
    files = list(zip((source, target), changes))
    for path, row in files:
        current = path.read_text() if path.exists() else None
        if current != row["before"] and checksum(current) != row["after"]:
            raise ValueError("Projection edited since interruption")
    for path, row in files:
        if row["before"] is None:
            path.unlink(missing_ok=True)
        else:
            replace(path, row["before"])
    journal.unlink()


def commit(root, choices, output, validate):
    source, target, journal = paths(root)
    if journal.exists():
        raise ValueError("Interrupted projection. Use assets project --recover")
    changes = []
    texts = []
    for path, rows in ((source, choices), (target, output)):
        data = json.dumps(rows, indent=2, ensure_ascii=False) + "\n"
        texts.append(data)
        changes.append(
            dict(
                before=path.read_text() if path.exists() else None, after=checksum(data)
            )
        )
    replace(journal, json.dumps(changes))
    try:
        for path, text in zip((source, target), texts):
            replace(path, text)
        validate()
        journal.unlink()
    except BaseException:
        recover(root)
        raise
