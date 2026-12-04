"""Capture only authored sources and verified objects used by the chosen editions."""

from __future__ import annotations
import hashlib, json, os, subprocess, sys
from pathlib import Path
from .files import copy
from .context import BuildContext
from ..digests import digest
from ..site.event_registry import load

INPUTS = (
    "soso",
    "shared",
    "events",
    "manifests",
    "build-container",
    "scripts",
    "LICENSES",
    "LICENSE.md",
    "NOTICE",
    "THIRD_PARTY_NOTICES.txt",
    "requirements.txt",
    "pyproject.toml",
    "uv.lock",
)
PRIVATE = {
    "private-resources",
    "rules-manuals",
    "downloaded-resources",
    ".git",
    "__pycache__",
    ".venv",
    ".aws",
    ".ssh",
    ".azure",
    ".config",
    "transfer-records",
    "research",
}


def authored(root):
    if (root / ".git").exists():
        raw = subprocess.check_output(
            [
                "git",
                "ls-files",
                "--cached",
                "--others",
                "--exclude-standard",
                "-z",
                "--",
                *INPUTS,
            ],
            cwd=root,
        )
        paths = (Path(os.fsdecode(p)) for p in raw.split(b"\0") if p)
    else:
        paths = (
            p.relative_to(root)
            for key in INPUTS
            for p in (
                (root / key).rglob("*") if (root / key).is_dir() else [root / key]
            )
        )
    for name in sorted(set(paths)):
        if (
            PRIVATE.intersection(name.parts)
            or any(p.startswith(".env") for p in name.parts)
            or name.name == ".DS_Store"
        ):
            continue
        path = root / name
        if path.resolve() != path:
            raise ValueError(f"Linked source input {name}")
        if path.is_file():
            yield name


def recipe(root):
    names = ("build-container/Dockerfile", "build-container/requirements.txt")
    files = {name: digest(root / name) for name in names if (root / name).is_file()}
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def identity(root, dest=None):
    sources = {}
    for name in authored(root):
        p = root / name
        if dest:
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            copy(p, target)
            p = target
        sources[str(name)] = digest(p)

    def sha(prefixes):
        return hashlib.sha256(
            json.dumps(
                {k: v for k, v in sources.items() if k.startswith(prefixes)},
                sort_keys=True,
            ).encode()
        ).hexdigest()

    return dict(
        authored_sha256=sha(""),
        orchestration_sha256=sha(
            (
                "scripts/",
                "soso/build/",
                "soso/commands/",
                "build-container/",
                "soso/cli.py",
            )
        ),
        recipe_sha256=recipe(dest or root),
    )


def freeze(root, dest, env=os.environ):
    from ..assets.resources import scope_entries
    from ..assets.generated import inventory, location

    dest.mkdir()
    record = identity(root, dest)
    if (root / ".git").exists():
        record["revision"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip()
        record["modified"] = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain", "--", *INPUTS], cwd=root
            )
        )
    objects = set()
    if (dest / "manifests/events.json").exists():
        _, selected = BuildContext.read(dest, dest, env).select(load(dest))
        include = scope_entries(dest, selected)
        originals = json.loads((dest / "manifests/external-assets.json").read_text())[
            "assets"
        ]
        for row in [*originals, *inventory(dest)]:
            name = row.get("legacy_path") or row["path"]
            if not include(name):
                continue
            path = location(root, row)
            target = dest / path.relative_to(root)
            if not path.is_file():
                if (dest / name).is_file() and digest(dest / name) == row["sha256"]:
                    continue
                raise ValueError(f"Missing asset for {name}. Run assets fetch.")
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                copy(path, target)
            if digest(target) != row["sha256"]:
                raise ValueError(f"Changed asset for {name}")
            objects.add(row["sha256"])
    record["objects_sha256"] = hashlib.sha256(
        json.dumps(sorted(objects)).encode()
    ).hexdigest()
    record["objects"] = len(objects)
    (dest / ".source.json").write_text(json.dumps(record, indent=2) + "\n")
    check(root, record)


def check(root, record):
    if identity(root)["authored_sha256"] != record["authored_sha256"]:
        raise ValueError(
            "Source changed since staging. The installed site is unchanged."
        )


if __name__ == "__main__":
    freeze(Path.cwd().resolve(), Path(sys.argv[1]).resolve())
