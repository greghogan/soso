from pathlib import Path
import json, platform, re, shutil, tempfile
from soso.digests import digest as file_hash

GITHUB_PAGES_LIMIT_BYTES = 1_000_000_000


class DerivativeCache:
    """Reuse transformations whose inputs, encoder and allowed photo pixels match."""

    def __init__(self, previous, image_id, photo_hashes, policy_for, recipe):
        self.policy = policy_for
        self.previous = previous.resolve() if previous is not None else None
        self.photo_hashes = frozenset(photo_hashes)
        self.entries = {}
        self.old_entries = {}
        self.old_files = {}
        self.old_photo_hashes = frozenset()
        self.hits = 0
        self.encoder = None
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", image_id or ""):
            return
        self.encoder = [
            image_id,
            platform.machine(),
            recipe,
            *[
                file_hash(Path(__file__).with_name(k + ".py"))
                for k in ("pdf_encoder", "image_encoder", "derivatives")
            ],
        ]
        if self.previous is None:
            return
        try:
            old = json.loads(
                self.previous.with_name(self.previous.name + "-export.json").read_text()
            )
            cache = old["derivative_cache"]
            if (
                not self.previous.is_dir()
                or cache["encoder"] != self.encoder
                or old["status"] != "local-candidate-not-approved-for-publication"
                or old["published_bytes"] > GITHUB_PAGES_LIMIT_BYTES
                or not isinstance(cache["entries"], dict)
            ):
                return
            self.old_files = {row["path"]: row for row in old["files"]}
            self.old_photo_hashes = frozenset(cache["photo_hashes"])
            self.old_entries = cache["entries"]
        except (OSError, ValueError, KeyError, TypeError):
            # An older, incomplete or removed export is a normal cold start.
            return

    def remember(self, rel, output, source_hash, collision, seen):
        self.entries[rel.as_posix()] = {
            "policy": self.policy(rel),
            "output": output.as_posix(),
            "source_sha256": source_hash,
            "collision": collision,
            "image_hashes": sorted(seen),
        }

    def restore(self, dest, rel, webp, source_hash, collision=False):
        record = self.old_entries.get(rel.as_posix())
        if not isinstance(record, dict):
            return None
        try:
            output = record["output"]
            allowed = {rel.as_posix()}
            if not collision and webp is not None:
                allowed.add(webp.as_posix())
            if (
                record.get("policy") != self.policy(rel)
                or record["source_sha256"] != source_hash
                or record["collision"] != collision
                or output not in allowed
            ):
                return None
            images = frozenset(record["image_hashes"])
            if images & self.photo_hashes != images & self.old_photo_hashes:
                return None
            published = record.get("published", output)
            file = self.old_files[published]
            if published != output and not (
                isinstance(published, str)
                and re.fullmatch(
                    r"shared/images/[a-z0-9-]+\.[0-9a-f]{64}\.[a-z]+", published
                )
                and Path(published).suffix == Path(output).suffix
                and Path(published).name.split(".")[1] == file["sha256"]
            ):
                return None
            cached = self.previous / published
            if (
                not cached.is_file()
                or cached.is_symlink()
                or not cached.resolve().is_relative_to(self.previous)
                or cached.stat().st_size != file["bytes"]
            ):
                return None
            target = dest / output
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as pending:
                copy = Path(pending) / target.name
                shutil.copy2(cached, copy)
                if (
                    copy.stat().st_size != file["bytes"]
                    or file_hash(copy) != file["sha256"]
                ):
                    return None
                copy.replace(target)
        except (OSError, KeyError, TypeError, ValueError):
            return None
        self.entries[rel.as_posix()] = record
        self.hits += 1
        return Path(output)

    def audit(self):
        return {
            "encoder": self.encoder,
            "photo_hashes": sorted(self.photo_hashes),
            "entries": self.entries,
            "reused": self.hits,
        }
