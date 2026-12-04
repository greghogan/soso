"""Store authenticated ciphertext for Pages originals in the GitHub Actions cache."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import tempfile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from soso.progress import Progress
from . import asset_sync

NONCE_SIZE = 12
TAG_SIZE = 16
CONTEXT = b"soso-original-cache-v1\0"


def key_bytes(value):
    if not re.fullmatch(r"[0-9a-fA-F]{64}", value):
        raise ValueError("SOSO_ASSET_CACHE_KEY must contain 32 random bytes encoded as 64 hex digits.")
    return bytes.fromhex(value)


def seal(cipher, rows, originals, encrypted):
    encrypted.parent.mkdir(parents=True, exist_ok=True)
    with (Progress("Encrypting originals for CI cache", len(rows)) as progress,
          tempfile.TemporaryDirectory(dir=encrypted.parent) as directory):
        staged = Path(directory) / "originals"
        staged.mkdir()
        for row in progress.track(rows):
            digest = row["sha256"]
            path = originals / asset_sync.key(digest)
            data = path.read_bytes()
            if len(data) != row["checksums"]["size"] or sha256(data).hexdigest() != digest:
                raise ValueError(f"Cannot cache unverified original {digest}.")
            nonce = os.urandom(NONCE_SIZE)
            (staged / digest).write_bytes(nonce + cipher.encrypt(nonce, data, CONTEXT + bytes.fromhex(digest)))
        if encrypted.exists():
            shutil.rmtree(encrypted)
        staged.replace(encrypted)


def restore(cipher, rows, originals, encrypted):
    restored = rejected = 0
    with Progress("Checking encrypted CI cache", len(rows)) as progress:
        for row in progress.track(rows):
            digest = row["sha256"]
            blob = encrypted / digest
            if not blob.is_file() or blob.is_symlink():
                continue
            size = row["checksums"]["size"]
            if blob.stat().st_size != size + NONCE_SIZE + TAG_SIZE:
                rejected += 1
                continue
            payload = blob.read_bytes()
            try:
                data = cipher.decrypt(payload[:NONCE_SIZE], payload[NONCE_SIZE:], CONTEXT + bytes.fromhex(digest))
            except InvalidTag:
                rejected += 1
                continue
            if sha256(data).hexdigest() != digest:
                rejected += 1
                continue
            target = originals / asset_sync.key(digest)
            if not target.parent.resolve().is_relative_to(originals.resolve()):
                raise ValueError("Original cache path escapes its directory.")
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as directory:
                pending = Path(directory) / "original"
                pending.write_bytes(data)
                pending.replace(target)
            restored += 1
    return restored, rejected


def output(name, value):
    with Path(os.environ["GITHUB_OUTPUT"]).open("a") as stream:
        print(f"{name}={value}", file=stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("identify", "restore", "seal"))
    args = parser.parse_args()
    try:
        value = os.environ.get("SOSO_ASSET_CACHE_KEY", "")
        if args.operation == "identify" and not value:
            print("Asset cache key is unset. This run will use S3.")
            return
        key = key_bytes(value)
        if args.operation == "identify":
            # Key rotations use a new cache namespace. Print only to the step output file.
            output("key-id", sha256(CONTEXT + key).hexdigest()[:24])
            return
        runner_temp = os.environ.get("RUNNER_TEMP")
        if not runner_temp or not Path(runner_temp).is_absolute():
            raise ValueError("Encrypted caching requires the Actions runner temporary directory.")
        encrypted = Path(runner_temp) / "soso-encrypted-originals"
        if encrypted.is_symlink():
            raise ValueError("Encrypted cache directory must not be a symlink.")
        cipher = AESGCM(key)
        originals = asset_sync.DEFAULT_CACHE
        from .inventory import release, publication_scope
        rows = release(asset_sync.ROOT,selected=publication_scope(asset_sync.ROOT))
        if args.operation == "restore":
            restored, rejected = restore(cipher, rows, originals, encrypted)
            output("complete", str(restored == len(rows)).lower())
            print(f"Asset cache restored {restored:,}/{len(rows):,} originals. "
                  f"{rejected:,} cached objects failed verification. "
                  f"{len(rows) - restored:,} originals remain for S3.")
        else:
            seal(cipher, rows, originals, encrypted)
            print("Encrypted asset cache is ready to save.")
    except (ValueError, OSError) as error:
        parser.exit(1, f"ERROR: {error}\n")


if __name__ == "__main__":
    main()
