import tempfile
import unittest
from pathlib import Path

from audit_web_assets import audit


class WebAssetAuditTests(unittest.TestCase):
    def test_static_references_and_packaging_inventory(self):
        with tempfile.TemporaryDirectory() as folder:
            site = Path(folder)
            (site / "images").mkdir()
            paths = ["image space.svg", "retina.webp", "type.woff2", "spare.svg"]
            for name in paths:
                (site / "images" / name).write_bytes(b"asset")
            (site / "index.html").write_text(
                '<img srcset="images/image%20space.svg 1x, images/retina.webp 2x">'
                '<a href="https://external.example/images/spare.svg">External image</a>')
            (site / "style.css").write_text('@font-face{src:url(images/type.woff2)}')
            (site / "MANIFEST.json").write_text('{"images/spare.svg":"some-hash"}')
            self.assertEqual(audit(site), {
                "assets": 4, "referenced": 3,
                "unreferenced": [{"path": "images/spare.svg", "bytes": 5}],
            })
