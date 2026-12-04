"""Regression coverage for installation, cleanup, workshop accounting and reader finishing."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from soso.assets import generated, local_cache, library_site
from soso.build import cache
from soso.site import markup, workshop
from soso.site.identity import check_pair

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.repo = Path(work.name).resolve()

    def test_snapshot_is_checked_and_bounded(self):
        old = self.repo / "old"
        new = self.repo / "new"
        snapshots = self.repo / "cache"
        base = "events/example/2027"
        path = base + "/web/index.html"
        output = old / path
        output.parent.mkdir(parents=True)
        new.mkdir()
        output.write_text("hello")
        key = "a" * 64
        report = dict(
            schema=2,
            status="built-candidates-not-visually-approved",
            event_builds={base: dict(input_sha256=key)},
        )
        (old / "build-report.json").write_text(json.dumps(report))
        (old / "output-manifest.json").write_text(
            json.dumps(
                dict(
                    files=[
                        dict(path=path, bytes=5, sha256=sha256(b"hello").hexdigest())
                    ]
                )
            )
        )
        (new / "build-report.json").write_text('{"event_builds":{}}')
        cache.remember(old, new, snapshots, 5)
        (stored,) = cache.snapshots(snapshots, base, key)
        self.assertTrue((stored / path).samefile(output))
        cache.remember(old, new, snapshots, 0)
        self.assertFalse(stored.exists())
        self.assertEqual(output.read_text(), "hello")

    def test_approved_product_restore_and_separate_eviction(self):
        relative = "shared/print-lab/solids/example.step"
        source = self.repo / relative
        source.parent.mkdir(parents=True)
        source.write_bytes(b"example")
        row = generated.entry(source, relative)
        inventory = self.repo / generated.MANIFEST
        inventory.parent.mkdir()
        inventory.write_text(json.dumps(dict(schema=1, assets=[row])))
        self.assertEqual(generated.restore(self.repo), 1)
        target = generated.location(self.repo, row)
        stage = self.repo / "stage"
        (stage / relative).parent.mkdir(parents=True)
        generated.stage_products(self.repo, stage)
        self.assertEqual((stage / relative).read_bytes(), b"example")
        base = self.repo / "private-resources/asset-library"
        alias = base / "files" / row["sha256"] / "example.step"
        alias.parent.mkdir(parents=True)
        import os

        os.link(target, alias)
        stat = alias.stat()
        notes = base / "review.md"
        notes.write_text("keep")
        config = self.repo / "assets/setup.json"
        config.write_text("keep")
        (base / "hardlinks.json").write_text(
            json.dumps({alias.relative_to(base).as_posix(): [stat.st_dev, stat.st_ino]})
        )
        self.assertEqual(local_cache.inspect_aliases(self.repo), [])
        local_cache.clear(self.repo, dry_run=True)
        self.assertTrue(target.is_file())
        local_cache.clear(self.repo, dry_run=False)
        self.assertFalse(target.exists())
        self.assertFalse(alias.exists())
        self.assertTrue(notes.is_file() and source.is_file() and config.is_file())
        source.write_text("changed")
        with self.assertRaises(ValueError):
            generated.restore(self.repo)

    def test_mismatched_library_file_survives(self):
        base = self.repo / "private-resources/asset-library"
        path = base / "files" / ("a" * 64) / "manual.pdf"
        path.parent.mkdir(parents=True)
        path.write_text("authored")
        (base / "hardlinks.json").write_text(
            json.dumps({str(path.relative_to(base)): [0, 0]})
        )
        self.assertEqual(local_cache.inspect_aliases(self.repo), [path])
        local_cache.clear(self.repo, dry_run=False)
        self.assertEqual(path.read_text(), "authored")

    def test_versioned_manifest_catches_changed_bytes(self):
        candidates = self.repo / "candidates"
        candidates.mkdir()
        output = candidates / "item"
        output.write_text("x")
        manifest = candidates / "output-manifest.json"
        manifest.write_text(
            json.dumps(
                dict(
                    schema=2,
                    files=[dict(path="item", bytes=1, sha256=sha256(b"x").hexdigest())],
                )
            )
        )
        (self.repo / "site-export.json").write_text(
            json.dumps(
                dict(
                    schema=2,
                    candidate_manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
                )
            )
        )
        check_pair(self.repo / "site", candidates, verify_files=True)
        output.write_text("y")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            check_pair(self.repo / "site", candidates, verify_files=True)

    def test_structured_navigation_leaves_scripts_and_nested_markup_intact(self):
        literal = """<script>let sample='<nav class="toplinks">code</nav>';</script>"""
        original = (
            '<body><header><nav class="toplinks">old</nav></header>'
            + literal
            + '<div class="reading-links"><div>old</div></div></body>'
        )
        updated = markup.header(original, "<nav>new</nav>", "<a>source</a>", False)
        self.assertEqual(
            markup.guide_actions(updated, "new links"),
            "<body><header><nav>new</nav><a>source</a></header>"
            + literal
            + "new links</body>",
        )

    def test_public_link_checks_resume_without_network(self):
        rows = [dict(url="https://example.org/test", page="", archive="")]
        with (
            patch.object(library_site, "ROOT", self.repo),
            patch.object(library_site, "public_rows", return_value=rows),
            patch.object(library_site, "urlopen") as opener,
        ):
            opener.return_value.__enter__.return_value.status = 200
            self.assertEqual(library_site.check_links([]), 0)
            self.assertEqual(library_site.check_links([]), 0)
            self.assertEqual(opener.call_count, 1)

    def test_print_costs(self):
        for plan in workshop.estimates(ROOT / "shared/print-lab", 20)["plans"].values():
            self.assertEqual(plan["conventional"]["g"], 0)
            self.assertGreater(plan["hybrid"]["g"], 0)
            self.assertGreaterEqual(plan["intensive"]["g"], plan["hybrid"]["g"])
            self.assertIsNone(plan["intensive"]["purchased_materials_cost"])
            self.assertEqual(
                plan["intensive"]["filament_cost"],
                round(plan["intensive"]["g"] * 20 / 1000, 2),
            )
