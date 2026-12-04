"""Stage the selected editions and declared dependencies into an isolated workspace."""

import re, shutil, json
from pathlib import Path
from soso.build.files import copy

EXCLUDED = {
    "asset-setup",
    "asset-cache",
    ".asset-setup",
    ".asset-cache",
    ".venv",
    "venv",
    ".aws",
    ".azure",
    ".ssh",
    ".config",
    ".cache",
    "build",
    "__pycache__",
    ".git",
    "transfer-records",
    "releases",
    "qa",
    "qa-final",
    "web",
    "build-container",
    "rules-manuals",
    "downloaded-resources",
    "private-resources",
}


def ignore(directory, names):
    # Host environments contain absolute interpreter symlinks which are invalid
    # inside Docker. Local credential/configuration files are not build inputs.
    return {
        name
        for name in names
        if name in EXCLUDED
        or name == ".env"
        or name.startswith(".env.")
        or name.endswith(".zip")
        or (name.startswith("Science_Olympiad_") and "_Rules_" in name)
    }


def copy_inputs(source, stage, entries, selected, catalog=None):
    manifest = source / "manifests/external-assets.json"
    shards = {}
    roots = {Path(e["path"]) for e in selected}
    roots.update(Path(dep) for e in selected for dep in e.get("build_dependencies", []))
    partial = len(selected) < len(entries)

    def included(path):
        return (
            not partial
            or not path.parts
            or path.parts[0] != "events"
            or any(
                path.is_relative_to(base) or base.is_relative_to(path) for base in roots
            )
        )

    if manifest.is_file():
        for row in json.loads(manifest.read_text())["assets"]:
            if partial and not included(Path(row["legacy_path"])):
                continue
            digest = row["sha256"]
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("Invalid external asset checksum")
            shards.setdefault(digest[:2], set()).add(digest)

    # Stage only the compiler runtime, public inventories, licenses and the
    # explicitly selected source roots. No walker enters private directories.
    from soso.assets.generated import inventory

    generated = {source / row["path"] for row in inventory(source)}

    def omit(directory, names):
        excluded = ignore(directory, names)
        if Path(directory) == source / "soso":
            excluded.discard("build")
        return excluded | {
            name for name in names if Path(directory) / name in generated
        }

    stage.mkdir()
    for name in (
        "shared",
        "soso",
        "manifests",
        "LICENSES",
        "LICENSE.md",
        "NOTICE",
        "THIRD_PARTY_NOTICES.txt",
        "source.json",
        "lesson.json",
    ):
        path = source / name
        if path.is_dir():
            shutil.copytree(path, stage / name, copy_function=copy, ignore=omit)
        elif path.is_file():
            copy(path, stage / name)
    for rel in sorted(roots):
        if not rel.parts or rel.parts[0] != "events":
            continue
        path = source / rel
        if path.is_dir():
            shutil.copytree(
                path, stage / rel, dirs_exist_ok=True, copy_function=copy, ignore=omit
            )
        elif path.is_file():
            (stage / rel).parent.mkdir(parents=True, exist_ok=True)
            copy(path, stage / rel)
    for shard, checksums in shards.items():
        for checksum in checksums:
            rel = Path("assets/cache/sha256") / shard / checksum
            if (source / rel).is_file():
                if (source / rel).resolve() != source.resolve() / rel:
                    raise ValueError("Unexpected linked input blob")
                (stage / rel).parent.mkdir(parents=True, exist_ok=True)
                copy(source / rel, stage / rel)
    for event in entries:
        base = stage / event["path"]
        for name in event["pdfs"]:
            (base / name).unlink(missing_ok=True)
    from soso.assets.generated import stage_products

    from soso.assets.resources import scope_entries
    stage_products(source, stage, roots,scope_entries(source, selected if catalog is None else catalog))

    for event in selected:
        base = stage / event["path"]
        for name in event.get("required_inputs", []):
            if not (base / name).is_file():
                raise FileNotFoundError(
                    f"Missing authored runtime input: {base / name}"
                )
