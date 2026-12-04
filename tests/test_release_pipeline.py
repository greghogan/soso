"""Verify reader portability and recovery with independent temporary outputs."""

from pathlib import Path
import json
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from hashlib import sha256
from types import SimpleNamespace

from soso.assets import promotion
from soso.build.files import copy
from soso.build.plan import BuildPlan
from soso.guides.forms import inventory
from soso.site.build_standalone import payload_chunks, BuildError
from soso.site.navigation import portable_navigation, pdf_labels
from soso.site.preview import preview_sheets
from soso.site.seasons import WorkshopProfile, SeasonContext
from soso.site.workshop import method_estimates


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def test_interrupted_workshop_journal(self):
        paths = promotion.targets(self.root)
        updates = {}
        for i, p in enumerate(paths):
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_text(str(i))
            updates[p] = b"changed"
        (self.root / "build").mkdir()
        replace = Path.replace

        def crash(source, target):
            if source.name == "2.new":
                raise OSError("interrupted")
            return replace(source, target)

        with patch.object(Path, "replace", crash), patch.object(promotion, "recover"):
            with self.assertRaisesRegex(OSError, "interrupted"):
                promotion.commit_updates(self.root, updates)
        self.assertEqual(paths[0].read_bytes(), b"changed")
        promotion.recover(self.root)
        self.assertEqual(
            [p.read_text() for p in paths], list(map(str, range(len(paths))))
        )
        promotion.commit_updates(self.root, updates)
        self.assertTrue(all(p.read_bytes() == b"changed" for p in paths))
        self.assertFalse((self.root / "build/.workshop-promotion").exists())

    def test_partial_products_from_two_revisions(self):
        event = dict(
            path="events/sample-b/2027",
            documents={"study": {"pdf": "s.pdf"}, "build": {"pdf": "b.pdf"}},
        )
        base = event["path"]
        recent = self.root / "latest"
        archive = self.root / "old"
        archived = archive / ("a" * 64)
        archived.mkdir(parents=True)
        (archived / ".edition").touch()

        def keys(repo, events, image, products):
            products[base] = {"study": "old", "build": "new"}
            return {base: "key"}

        def decide(root, *_):
            if root == recent:
                return root, {base + "/b.pdf"}, ["build"], {"study": "changed"}, {}
            return root, {base + "/s.pdf"}, ["study"], {"build": "changed"}, {}

        cache = SimpleNamespace(
            input_keys=keys, decide=decide, previous_outputs=lambda _: ({base: {}}, {})
        )
        plan = BuildPlan.resolve(cache, self.root, [event], "image", recent, archive)
        self.assertFalse(plan.decisions[0].reasons)
        self.assertEqual([item[0] for item in plan.copies()], [recent, archived])

    def test_repeated_packaging_inventory_excludes_itself(self):
        from soso.build.release import record_inputs
        (self.root/"recipe").write_text("fixed")
        record_inputs(self.root)
        manifest = self.root/"release-inputs.json"
        original = manifest.read_bytes()
        record_inputs(self.root)
        self.assertEqual(original, manifest.read_bytes())
        self.assertEqual(list(json.loads(original)),["recipe"])

    def test_independent_copy(self):
        first = self.root / "a"
        first.write_bytes(b"original")
        second = self.root / "b"
        copy(first, second)
        second.write_bytes(b"modified")
        self.assertEqual(first.read_bytes(), b"original")
        self.assertFalse(first.samefile(second))

    def test_reader_routes_do_not_rewrite_embedded_script(self):
        script = (
            """<script>const example='<a href="old" data-soso-home>old</a>';</script>"""
        )
        text = (
            script
            + """<a href='old' title='x' data-soso-year='2027'><b>Year</b></a>
            <a href='https://github.com/greghogan/soso' class='site-source'><svg/></a>
            <a href='exam-reference.pdf#page=2' data-a>Old</a>"""
        )
        html = pdf_labels(
            portable_navigation(text), [("exam-reference.pdf", "Reference")]
        )
        self.assertIn(script, html)
        self.assertIn("#year-2027", html)
        self.assertIn("<b>Year</b>", html)
        self.assertNotIn("site-source", html)
        self.assertIn("data-a>Reference</a>", html)

    def test_streaming_matches_json_and_detects_changes(self):
        import base64

        path = self.root / "picture"
        data = bytes(range(256)) * 1234
        path.write_bytes(data)
        key = sha256(b"image/png\0" + data).hexdigest()
        value = {key: dict(mime="image/png", base64=path), "text": "</script>\u2029"}
        encoded = b"".join(payload_chunks(value))
        self.assertNotIn(b"</script>", encoded)
        self.assertEqual(base64.b64decode(json.loads(encoded)[key]["base64"]), data)
        path.write_bytes(b"stale")
        with self.assertRaises(BuildError):
            list(payload_chunks(value))

    def test_preview_only_uses_matching_worksheet(self):
        path = "events/sample-b/2027"
        event = dict(
            path=path,
            slug="sample-b",
            documents={"build": {"interactive": "web/index.html"}},
        )
        guide = [
            dict(
                kind="build",
                lessons=[dict(id="sample", worksheet=dict(id="log", title="Log"))],
            )
        ]
        sheets = inventory(event["slug"], guide)
        output = self.root / "preview"
        meta = output / path / "research/render-manifest.json"
        meta.parent.mkdir(parents=True)
        index = output / path / "web/index.html"
        index.parent.mkdir()
        site = self.root / "site"
        target = Path(path) / "web" / sheets[0]["href"]
        (site / target).parent.mkdir(parents=True)
        (site / target).write_bytes(b"test")
        (site / "catalog-data.json").write_text(
            json.dumps(dict(events=[dict(event, worksheets=sheets)]))
        )
        rows = [
            dict(path=str(p), sha256=sha256((site / p).read_bytes()).hexdigest())
            for p in ("catalog-data.json", target)
        ]
        (self.root / "site-export.json").write_text(json.dumps(dict(files=rows)))
        for title, expected in [("Edited", False), ("Log", True)]:
            guide[0]["lessons"][0]["worksheet"]["title"] = title
            meta.write_text(json.dumps(dict(guides=guide)))
            index.write_text("<!--sheet:log-->")
            preview_sheets(self.root, output, event)
            self.assertEqual((output / target).is_file(), expected)
            self.assertEqual('target="_blank"' in index.read_text(), expected)

    def test_season_model_revision_and_default(self):
        events = [dict(year=year, slug="same") for year in (2026, 2027)]
        self.assertEqual(SeasonContext.from_events(events, 2026).primary, "2026")
        pinned = self.root / "revisions/old"
        pinned.mkdir(parents=True)
        for folder, key in ((pinned, "old"), (self.root, "current")):
            (folder / "plans.json").write_text(json.dumps([dict(id=key)]))
        self.assertEqual(
            WorkshopProfile(self.root, dict(revision="old")).plans()[0]["id"], "old"
        )
        self.assertEqual(WorkshopProfile(self.root, {}).plans()[0]["id"], "current")
        with self.assertRaises(ValueError):
            WorkshopProfile(self.root, dict(revision="../escape")).plans()

    def test_comparisons_preserve_unmeasured_values(self):
        plan = dict(
            parts={"sample": 3}, first_print=dict(part="sample", test="try"), minutes=8
        )
        choices = method_estimates(
            plan,
            {"sample": dict(g=1.5, seconds=120)},
            dict(hybrid={"sample": 2}, assembly="glue"),
            20,
        )
        self.assertEqual(choices["hybrid"]["filament_cost"], 0.06)
        self.assertEqual(choices["intensive"]["seconds"], 360)
        self.assertIsNone(choices["conventional"]["purchased_materials_cost"])
