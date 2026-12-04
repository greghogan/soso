"""Exercise publication boundaries, reuse decisions and recoverable installs."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from soso.assets.library_site import library
from soso.build import installation, products, review
from soso.site.identity import check_pair
from soso.site.lessons import LessonParser

ROOT = Path(__file__).resolve().parents[1]


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()

    def test_public_link_allowlist_without_private_directory(self):
        folder = self.root / "manifests"
        folder.mkdir()
        for name, contents in [
            ("events", {"events": []}),
            ("external-assets", {"assets": []}),
        ]:
            (folder / (name + ".json")).write_text(json.dumps(contents))
        research = folder / "public-research.json"
        record = dict(
            id="reading-" + "1" * 16,
            years=["2027"],
            title="Photo",
            type="JPG",
            url="https://example.org/photo.jpg",
        )
        research.write_text(json.dumps([record]))
        page, _ = library(self.root, True)
        self.assertIn('href="https://example.org/photo.jpg"', page)
        self.assertNotIn("data-status=", page)
        self.assertFalse((self.root / "private-resources").exists())
        for fresh in [
            dict(url="file:///tmp/file"),
            dict(notes="private"),
            dict(url="https://example.org/?token=1"),
        ]:
            research.write_text(json.dumps([dict(record, **fresh)]))
            with self.assertRaises(ValueError):
                library(self.root, True)

    def test_review_index_keeps_handwritten_notes(self):
        directory = self.root / "private-resources/review-proofs/2027"
        directory.mkdir(parents=True)
        notes = directory / "Test notes.md"
        notes.write_text("unpublished")
        index = review.index(self.root, 2027)
        self.assertIn("Test%20notes.md", index.read_text())
        self.assertNotIn("unpublished", index.read_text())
        index.write_text("my notes")
        with self.assertRaises(ValueError):
            review.index(self.root, 2027)
        self.assertEqual(index.read_text(), "my notes")

    def test_wrong_build_is_rejected(self):
        site = self.root / "site"
        (self.root / "site-export.json").write_text(
            json.dumps(dict(candidate_manifest_sha256="wrong"))
        )
        (self.root / "output-manifest.json").write_text("{}")
        with self.assertRaises(ValueError):
            check_pair(site, self.root)

    def test_interrupted_between_directory_and_manifest(self):
        backup = self.root / ".previous"
        stage = self.root / ".next"
        backup.mkdir()
        stage.mkdir()
        (backup / "installing").write_text("site\nsite-export.json\n")
        (backup / "site").mkdir()
        (backup / "site/index.html").write_text("old")
        (self.root / "site").mkdir()
        (self.root / "site/index.html").write_text("new")
        (self.root / "site-export.json").write_text("old")
        (stage / "site-export.json").write_text("new")
        installation.recover(self.root)
        self.assertEqual((self.root / "site/index.html").read_text(), "old")
        self.assertEqual((stage / "site/index.html").read_text(), "new")
        self.assertEqual((self.root / "site-export.json").read_text(), "old")
        self.assertFalse(backup.exists())

    def test_guide_changes_and_cache_corruption(self):
        base = "events/example-b/2027"
        event = dict(
            path=base,
            build=[["@root/soso/guides/render.py"]],
            documents={"study": {"pdf": "study.pdf"}, "exam": {"pdf": "exam.pdf"}},
        )
        payload = dict(
            shared=[],
            files=[
                ("shared/style.css", "v1"),
                (base + "/source/exam-reference/reference.tex", "A"),
            ],
        )
        before = products.signature_map(self.root, event, payload)
        payload["files"][0] = ("shared/style.css", "v2")
        now = products.signature_map(self.root, event, payload)
        self.assertEqual(before["study"], now["study"])
        self.assertNotEqual(before["web"], now["web"])
        payload["files"][1] = (base + "/source/exam-reference/reference.tex", "B")
        after = products.signature_map(self.root, event, payload)
        self.assertNotEqual(before["exam"], after["exam"])
        self.assertEqual(before["study"], after["study"])
        name = base + "/study.pdf"
        original = self.root / name
        original.parent.mkdir(parents=True)
        original.write_bytes(b"AB")
        digest = lambda p: sha256(p.read_bytes()).hexdigest()
        record = {name: dict(bytes=2, sha256=digest(original))}

        def restore():
            return products.restore_products(
                self.root,
                self.root / "new",
                event,
                after,
                {base: dict(products=before)},
                record,
                digest,
            )

        self.assertEqual(restore(), ["study"])
        self.assertEqual((self.root / "new" / name).read_bytes(), b"AB")
        original.write_bytes(b"CD")
        self.assertEqual(restore(), [])

    def test_lesson_parser_uses_class_tokens_and_markup(self):
        text = '<article id="a" class="large lesson"><h3>Test &amp; <em>measure</em></h3><details class="sources"></details></article>'
        lesson = LessonParser(text).lessons["a"]
        self.assertEqual(lesson.title, "Test & measure")
        self.assertTrue(text[lesson.insert_at :].startswith("<details"))
        with self.assertRaises(ValueError):
            LessonParser(text + text)

    def test_real_guide_inputs_invalidate_dependent_pdfs(self):
        from soso.site.event_registry import load

        for slug, path, changed in [
            (
                "remote-sensing-b",
                "events/remote-sensing-b/2027/source/remote-sensing-study.json",
                ["exam", "study"],
            ),
            ("thermodynamics-b", "soso/guides/html.py", ["web"]),
        ]:
            event = next(
                x for x in load(ROOT) if x["slug"] == slug and x["year"] == 2027
            )

            def keys(version):
                return products.signature_map(
                    ROOT, event, dict(shared=[], files=[(path, version)])
                )

            for kind in changed:
                self.assertNotEqual(keys("a")[kind], keys("b")[kind], (slug, kind))
