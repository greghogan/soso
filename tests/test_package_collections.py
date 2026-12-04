"""Exercise collection packaging without a browser, a site or private assets."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from soso.site import package_collections as packages


def catalog_fixture():
    slugs = set(packages.print_lab.LESSONS["2027"])
    return {slug: dict(slug=slug, year=2027, documents={"build": {}} if slug in slugs else {})
            for slug in slugs | {"engineering-cad-c", "protein-modeling-c"}}


class CollectionTests(unittest.TestCase):
    def test_worksheet_index_derives_totals_and_keeps_new_tab_links(self):
        row = dict(kind="build", name="B & C", key="wsc-flight-log", page=7,
                   title="Torque <test>", status="Optional flight bonus", out="build/a/07-test.pdf")
        index = packages.worksheet_index([row]).decode()
        self.assertIn("1 build worksheets and 0 study worksheets", index)
        self.assertIn('data-use="flight"', index)
        self.assertIn("B &amp; C", index)
        self.assertIn("Torque &lt;test&gt;", index)
        self.assertIn('href="build/a/07-test.pdf" target="_blank" rel="noopener"', index)

    def test_streamed_and_in_memory_members_and_no_overwrite(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf = root / "guide.pdf"
            pdf.write_bytes(b"reviewed")
            target = root / "bundle.zip"
            packages.archive(target, {"test/guide.pdf": pdf, "NOTICE": b"terms"})
            with ZipFile(target) as z:
                self.assertEqual(z.read("test/guide.pdf"), b"reviewed")
                self.assertEqual(z.read("NOTICE"), b"terms")
            with self.assertRaises(FileExistsError):
                packages.archive(target, {})

    def test_all_builds_current_guides_and_offline_readers(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "collections"
            with patch.object(packages, "catalog", return_value=catalog_fixture()), \
                    patch.object(packages, "build_guides") as guides, \
                    patch.object(packages, "offline") as offline:
                packages.package(root, root, dest, "all")
            guides.assert_called_once()
            offline.assert_called_once()
            self.assertEqual(list(dest.iterdir()), [])

    def test_failure_leaves_no_partial_collection(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "new"
            with patch.object(packages, "catalog", return_value=catalog_fixture()), \
                    patch.object(packages, "worksheets", side_effect=ValueError("missing form")):
                with self.assertRaisesRegex(ValueError, "missing form"):
                    packages.package(root, root, dest, "worksheets")
            self.assertEqual(list(root.iterdir()), [])
            dest.mkdir()
            with self.assertRaisesRegex(ValueError, "Choose a new directory"):
                packages.package(root, root, dest, "worksheets")
