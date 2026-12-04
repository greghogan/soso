"""Find content-addressed originals outside the manifests retained by this checkout."""
import json
from pathlib import Path
import re
import subprocess

from .asset_sync import hash_value, key

MANIFEST = "manifests/external-assets.json"


def manifest_hashes(source):
    return {hash_value(row["sha256"]) for row in json.loads(source)["assets"]}


def protected_hashes(root):
    current, protected = retained(root, MANIFEST)
    generated = "manifests/generated-assets.json"
    if (root/generated).is_file():
        active, historic = retained(root,generated)
        current.update(active)
        protected.update(historic)
    return current, protected


def retained(root, manifest_name):
    def git(*args):
        result = subprocess.run(["git", "--no-replace-objects", *args], cwd=root, text=True,
                                capture_output=True)
        if result.returncode:
            raise ValueError(f"Cannot read Git retention history: {result.stderr.strip()}")
        return result.stdout

    if git("rev-parse", "--is-shallow-repository").strip() != "false":
        raise ValueError("Asset cleanup requires a full Git checkout.")
    current = manifest_hashes((root / manifest_name).read_text())
    protected = set(current)
    if git("ls-files", "--", manifest_name).strip():
        protected.update(manifest_hashes(git("show", f":{manifest_name}")))
    worktrees = git("worktree", "list", "--porcelain", "-z").split("\0")
    for row in worktrees:
        if row.startswith("worktree "):
            manifest = Path(row.removeprefix("worktree ")) / manifest_name
            if manifest.is_file():
                protected.update(manifest_hashes(manifest.read_text()))
            elif manifest_name == MANIFEST and manifest.parent.parent.is_dir():
                raise ValueError(f"Cannot establish asset retention in worktree {manifest.parent.parent}")
    # Read every version of the manifest reachable from local refs and reflogs.
    # Listing path-specific objects avoids reading all source and artwork blobs.
    versions = git("rev-list", "--objects", "--all", "--reflog", "--full-history", "HEAD", "--", manifest_name)
    for row in versions.splitlines():
        oid, _, path = row.partition(" ")
        if path == manifest_name:
            protected.update(manifest_hashes(git("cat-file", "blob", oid)))
    return current, protected


def cache_inventory(cache):
    for path in sorted((cache / "sha256").glob("*/*")):
        sha = path.name
        if (re.fullmatch(r"[a-f0-9]{64}", sha) and path == cache / key(sha)
                and path.is_file() and not path.is_symlink()
                and not path.parent.is_symlink() and not path.parent.parent.is_symlink()):
            yield sha, path.stat().st_size


def s3_inventory(storage):
    from botocore.exceptions import BotoCoreError, ClientError
    from . import asset_aws, asset_integrity

    prefix = "/".join(part for part in (storage.prefix, "sha256/") if part)
    try:
        pages = asset_aws.client().get_paginator("list_objects_v2").paginate(
            Bucket=storage.bucket, Prefix=prefix)
        for page in pages:
            for obj in page.get("Contents", []):
                sha = obj["Key"].rsplit("/", 1)[-1]
                if re.fullmatch(r"[a-f0-9]{64}", sha) and storage.object_key(sha) == obj["Key"]:
                    yield sha, obj["Size"]
    except (BotoCoreError, ClientError) as exc:
        raise RuntimeError(asset_integrity.s3_service_error(exc, "s3")) from None


def candidates(inventory, current, protected):
    historical = 0
    unreferenced = {}
    for sha, size in inventory:
        if sha in current:
            continue
        if sha in protected:
            historical += 1
        else:
            unreferenced[sha] = size
    print(f"Retained {historical:,} stored originals referenced only by another manifest or Git revision.")
    print(f"Found {len(unreferenced):,} candidates outside retained manifests "
          f"({sum(unreferenced.values()):,} bytes).")
    for sha, size in sorted(unreferenced.items()):
        print(f"{sha}  {size:,} bytes")
    return unreferenced
