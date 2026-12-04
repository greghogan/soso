import hashlib
from pathlib import Path
import tempfile
import unittest

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from soso.assets import asset_ci_cache, asset_sync


class EncryptedCacheTests(unittest.TestCase):
    def test_round_trip_partial_restore_and_corrupt_ciphertext(self):
        cipher = AESGCM(AESGCM.generate_key(bit_length=256))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            originals, encrypted, restored = (root / name for name in ("raw", "cache", "restored"))
            rows = []
            for data in (b"First verified original", b"Second verified original"):
                digest = hashlib.sha256(data).hexdigest()
                rows.append({"sha256": digest, "checksums": {"size": len(data)}})
                original = originals / asset_sync.key(digest)
                original.parent.mkdir(parents=True)
                original.write_bytes(data)
            first, second = (row["sha256"] for row in rows)
            self.assertEqual(asset_ci_cache.restore(cipher, rows, restored, encrypted), (0, 0))
            asset_ci_cache.seal(cipher, rows, originals, encrypted)
            self.assertEqual({path.name for path in encrypted.iterdir()}, {first, second})
            for row in rows:
                digest = row["sha256"]
                self.assertNotIn((originals / asset_sync.key(digest)).read_bytes(), (encrypted / digest).read_bytes())
            other_key = AESGCM(AESGCM.generate_key(bit_length=256))
            self.assertEqual(asset_ci_cache.restore(other_key, rows, restored, encrypted), (0, 2))
            self.assertFalse(restored.exists())
            self.assertEqual(asset_ci_cache.restore(cipher, rows, restored, encrypted), (2, 0))
            for row in rows:
                digest = row["sha256"]
                self.assertTrue(asset_sync.verified(restored / asset_sync.key(digest), digest))
            blob = encrypted / second
            blob.write_bytes(blob.read_bytes()[:-1] + bytes([blob.read_bytes()[-1] ^ 1]))
            partial = root / "partial"
            self.assertEqual(asset_ci_cache.restore(cipher, rows, partial, encrypted), (1, 1))
            self.assertFalse((partial / asset_sync.key(second)).exists())

    def test_failed_seal_keeps_previous_ciphertext(self):
        cipher = AESGCM(AESGCM.generate_key(bit_length=256))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = b"Original bytes"
            digest = hashlib.sha256(data).hexdigest()
            row = {"sha256": digest, "checksums": {"size": len(data)}}
            original = root / asset_sync.key(digest)
            original.parent.mkdir(parents=True)
            original.write_bytes(data)
            encrypted = root / "encrypted"
            asset_ci_cache.seal(cipher, [row], root, encrypted)
            prior = (encrypted / digest).read_bytes()
            original.write_bytes(b"Different data")
            with self.assertRaisesRegex(ValueError, "unverified original"):
                asset_ci_cache.seal(cipher, [row], root, encrypted)
            self.assertEqual((encrypted / digest).read_bytes(), prior)
