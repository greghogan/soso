import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from soso.assets.asset_cleanup import MANIFEST, candidates, protected_hashes


class AssetRetentionTests(unittest.TestCase):
    def test_manifest_history_protects_an_original_removed_from_current_builds(self):
        first, second, third, orphan = (digit * 64 for digit in "1234")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manifest = root / MANIFEST
            manifest.parent.mkdir()

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                                *args], cwd=root, check=True, capture_output=True)

            def write(sha):
                manifest.write_text(json.dumps({"assets": [{"sha256": sha}]}))

            git("init")
            write(first)
            git("add", MANIFEST)
            git("commit", "-m", "original")
            write(second)
            git("add", MANIFEST)
            write(third)
            current, retained = protected_hashes(root)
            self.assertEqual(current, {third})
            self.assertEqual(retained, {first, second, third})
            self.assertEqual(candidates([(first, 1), (second, 2), (third, 3), (orphan, 4)],
                                        current, retained), {orphan: 4})
