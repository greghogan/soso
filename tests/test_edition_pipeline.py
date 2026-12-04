"""Exercise the build and recovery boundaries on disposable trees."""

from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import unittest
import shutil

from soso import digests, cli
from soso.assets import generated, resources, retention
from soso.build import cleanup, installation, dependencies, finishing, products
from soso.site import identity, seasons, workshop
from soso.guides.model import Lesson, Worksheet

ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def file(self, path, text="example"):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)
        return dest

    def test_reject_unexpected_staged_products_before_swapping(self):
        live = self.file("site/a", "old")
        self.file(".next/site/a", "candidate")
        self.file(".next/site-export.json")
        self.file(".next/unknown")
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            installation.install_site(self.root)
        self.assertEqual(live.read_text(), "old")
        self.assertFalse((self.root / ".previous").exists())

    def test_commit_marker_preserves_installed_site(self):
        self.file(".previous/committed", "site\nsite-export.json\n")
        self.file(".previous/site/a", "old")
        updated = self.file("site/a", "new")
        self.file("site-export.json")
        installation.recover(self.root)
        self.assertEqual(updated.read_text(), "new")
        self.assertFalse((self.root / ".previous").exists())

    def test_dirty_nested_preview_blocks_every_group(self):
        self.file("candidates/a")
        self.file("build/preview/.lock")
        with self.assertRaisesRegex(ValueError, "Resolve"):
            cleanup.plan(self.root, self.root / "build", "build")

    def test_visual_comparison_obeys_project_lock(self):
        opts = cli.parser().parse_args(["verify", "--visual", "other"])
        with patch.object(cli, "ROOT", self.root), installation.lock(self.root):
            with self.assertRaisesRegex(ValueError, "holds"):
                cli.execute(opts)

    def test_extra_and_duplicate_files_fail_candidate_verification(self):
        part = self.file("candidates/item")
        item = dict(
            path=part.name, sha256=digests.digest(part), bytes=part.stat().st_size
        )
        for rows in ([item, item], [item]):
            path = self.file(
                "candidates/output-manifest.json", json.dumps({"files": rows})
            )
            self.file(
                "site-export.json",
                json.dumps({"candidate_manifest_sha256": digests.digest(path)}),
            )
            if len(rows) == 1:
                self.file("candidates/extra")
            with self.assertRaises(ValueError):
                identity.check_pair(self.root / "site", part.parent, verify_files=True)

    def test_dependency_closure_is_unique_and_acyclic(self):
        entries = [
            dict(path="A", build_dependencies=["B", "C"]),
            dict(path="B", build_dependencies=["C"]),
            dict(path="C"),
        ]
        dependencies.expand(entries)
        self.assertEqual(entries[0]["build_dependencies"], ["B", "C"])
        entries[-1]["build_dependencies"] = ["A"]
        with self.assertRaisesRegex(ValueError, "Circular"):
            dependencies.expand(entries)

    def test_content_digest_refreshes_after_in_place_edit(self):
        f = self.file("part", "a")
        first = digests.digest(f)
        f.write_text("b")
        self.assertNotEqual(digests.digest(f), first)

    def test_pixel_identity_includes_scanline_width(self):
        def raster(width, height):
            return SimpleNamespace(
                convert=lambda mode: SimpleNamespace(
                    mode=mode, width=width, height=height, tobytes=lambda: b"x" * 6
                )
            )

        self.assertNotEqual(digests.pixels(raster(1, 2)), digests.pixels(raster(2, 1)))

    def test_readonly_records_and_validation(self):
        lesson = Lesson({"id": "intro", "title": "Opening"})
        self.assertEqual(lesson.id, "intro")
        with self.assertRaises(TypeError):
            lesson["id"] = "renamed"
        with self.assertRaises(ValueError):
            Worksheet({"id": "worksheet"})

    def test_scope_includes_cross_division_dependencies(self):
        include = resources.scope(ROOT, ["2027"], ["water-quality-c"])
        self.assertTrue(include("events/water-quality-b/2027/image.png"))
        self.assertTrue(include("shared/file.svg"))
        self.assertFalse(include("events/thermodynamics-c/2027/figure.png"))

    def test_project_shared_page_and_several_representations(self):
        page = "https://example.org/"
        local = [
            dict(title=t, name=n, sha=sha256(n.encode()).hexdigest(), page=page)
            for t, n in [
                ("B", "questions"),
                ("B", "answers"),
                ("C", "test"),
                ("Extra", "notes"),
            ]
        ]
        approved = [
            dict(title=key, id=key, page=page, years=["2027"]) for key in ("B", "C")
        ]
        mappings = resources.bind(local, approved)
        self.assertEqual(len(mappings), 3)
        self.assertEqual(len({r["id"] for r in local}), 4)
        self.assertEqual([r.get("resource_id") for r in local], ["B", "B", "C", None])
        self.assertEqual(
            mappings, resources.bind(list(reversed(local)), list(reversed(approved)))
        )

    def test_manifest_without_tracked_view_stages_valid_bytes(self):
        name = "shared/print-lab/solids/example.stl"
        source = self.file("trial/file.stl")
        row = generated.entry(source, name)
        self.file(generated.MANIFEST, json.dumps({"assets": [row], "schema": 1}))
        generated.cache_file(self.root, source, row)
        stage = self.root / "work"
        generated.stage_products(self.root, stage, set())
        self.assertEqual((stage / name).read_bytes(), source.read_bytes())
        self.assertFalse((self.root / name).exists())
        self.assertTrue(
            generated.resolve(self.root, name).samefile(
                generated.location(self.root, row)
            )
        )
        generated.location(self.root, row).write_bytes(b"bad")
        with self.assertRaises(ValueError):
            generated.stage_products(self.root, self.root / "other", set())

    def test_gc_limits_deletion_to_expired_generated_trials(self):
        fixture = self.file("candidate/example.step")
        generated.cache_candidate(self.root, fixture.parent)
        entry = generated.entry(fixture, fixture.name)
        cached = generated.location(self.root, entry)
        other = self.file("assets/cache/sha256/aa/" + "a" * 64)
        report = retention.inventory_report(self.root)
        self.assertEqual(report[entry["sha256"]]["kind"], "workshop trial")
        self.assertEqual(report["a" * 64]["kind"], "unclassified")
        with patch(
            "soso.assets.asset_cleanup.protected_hashes", return_value=(set(), set())
        ):
            retention.garbage(self.root, True)
            self.assertTrue(cached.is_file())
            shutil.rmtree(fixture.parent)
            retention.garbage(self.root)
            self.assertTrue(cached.is_file())
            retention.garbage(self.root, True)
            self.assertFalse(cached.exists())
            self.assertTrue(other.exists())

    def test_partial_build_preserves_raw_guide(self):
        stage = self.root / "stage"
        event = {"path": "events/demo-b/2027"}
        page = self.file("stage/events/demo-b/2027/web/study-guide.html", "original")
        items = finishing.capture(stage, self.root / "output", event)
        page.write_text("finished")
        self.assertEqual(
            (self.root / "output" / items["web"][0]).read_text(), "original"
        )

    def test_unknown_files_remain_inputs_to_every_product(self):
        event = dict(
            path="events/demo-b/2027", documents={"study": {"pdf": "study.pdf"}}
        )

        def keys(name, value):
            return products.signature_map(
                ROOT, event, dict(shared=[], files=[(name, value)])
            )

        for k, v in keys("unknown.dat", "a").items():
            self.assertNotEqual(keys("unknown.dat", "b")[k], v)
        old, new = keys("soso/guides/html.py", "a"), keys("soso/guides/html.py", "b")
        self.assertEqual({k for k in old if old[k] != new[k]}, {"web"})

    def test_year_draft_stays_out_of_publication(self):
        source = ROOT / "manifests/events.json"
        initial = digests.digest(source)
        target = self.root / "draft.json"
        seasons.draft(ROOT, 2027, 2090, target)
        data = json.loads(target.read_text())
        self.assertTrue(data["draft"])
        self.assertTrue(
            all(
                row["eligibility"] is None and row["reference_constraints"] is None
                for row in data["events"]
            )
        )
        self.assertEqual(digests.digest(source), initial)
        with self.assertRaises(ValueError):
            seasons.draft(ROOT, 2027, 2090, target)

    def test_registered_season_and_bills(self):
        current = seasons.Season.read(ROOT, 2027)
        current.validate(ROOT)
        self.assertFalse(any(seasons.diff(current, current).values()))
        plans = workshop.estimates(ROOT / "shared/print-lab")["plans"]
        self.assertEqual(len(plans), len(current.profile["plans"]))
        thermo = plans["thermodynamics"]
        self.assertEqual(thermo["trial"]["printed_parts"], {"thermo-slope-block": 1})
        self.assertEqual(thermo["hybrid"]["printed_parts"]["thermo-slope-block"], 2)
        self.assertIn("thermo-throat-square", thermo["hybrid"]["printed_parts"])
        self.assertIsNone(thermo["hybrid"]["waste_g"])

    def test_two_header_insertions_keep_declared_order(self):
        from soso.site.markup import header

        original = '<body><header class="model-header"></header></body>'
        nav = '<nav class="soso-nav">Edition</nav>'
        link = '<a class="site-source">Source</a>'
        finished = header(original, nav, link, True)
        self.assertIn(nav + link, finished)
        self.assertEqual(header(finished, nav, link, True), finished)

    def test_cached_original_that_matches_trial_is_protected(self):
        fixture = self.file("candidate/example.step")
        row = generated.entry(fixture, fixture.name)
        generated.cache_file(self.root, fixture, row)
        generated.cache_candidate(self.root, fixture.parent)
        shutil.rmtree(fixture.parent)
        with patch(
            "soso.assets.asset_cleanup.protected_hashes", return_value=(set(), set())
        ):
            retention.garbage(self.root, True)
        self.assertTrue(generated.location(self.root, row).exists())

    def test_scoped_workshop_includes_assemblies(self):
        selected = resources.scope(ROOT, ["2027"], ["engineering-cad-c"])
        self.assertTrue(selected("shared/print-lab/assemblies/engineering-cad-c.step"))
        self.assertFalse(selected("shared/print-lab/assemblies/thermodynamics.step"))
        self.assertTrue(selected("shared/print-lab/solids/station-pad.step"))

    def test_corrupt_finished_catalog_denies_fast_reuse(self):
        prior = self.root / "prior"
        report = {
            "events": [],
            "finish_key": "ok",
            "event_builds": {},
            "status": "complete",
            "typesetting_warnings": [],
            "web_dependencies": [],
            "output_web_dependencies": [],
            "photo_pixel_hashes": [],
            "pdfs": [],
        }
        names = (
            "index.html",
            "catalog-data.json",
            "shared/reader-navigation.css",
            "build-report.json",
        )
        files = {}
        for name in names:
            path = self.file("prior/" + name, json.dumps(report))
            files[name] = dict(bytes=path.stat().st_size, sha256=digests.digest(path))
        self.assertTrue(
            finishing.reuse_finished(prior, self.root / "result", report, files)
        )
        self.file("prior/index.html", "tampered")
        self.assertFalse(
            finishing.reuse_finished(prior, self.root / "reject", report, files)
        )
        self.assertFalse((self.root / "reject").exists())

    def test_render_intermediates_round_trip_to_the_source_build_directory(self):
        from importlib.util import spec_from_file_location, module_from_spec

        spec = spec_from_file_location(
            "event_cache_roundtrip", ROOT / "build-container/event_cache.py"
        )
        cache = module_from_spec(spec)
        spec.loader.exec_module(cache)
        event = {"path": "events/demo-b/2027"}
        stage = self.root / "stage"
        build = event["path"] + "/source/build/"
        for name in ("study-worksheets.pdf", "generated-diagrams/axis.svg"):
            self.file("stage/" + build + name)
        output = self.root / "prior"
        available = finishing.capture(stage, output, event)
        self.assertEqual(set(available), {"diagrams", "worksheets"})
        restored = self.root / "next"
        cache.copy_verified(
            output, restored, event, [f for files in available.values() for f in files]
        )
        for name in ("study-worksheets.pdf", "generated-diagrams/axis.svg"):
            self.assertEqual((restored / build / name).read_text(), "example")

    def test_release_selects_the_built_catalog(self):
        from soso.build.release import select_release

        events = [
            dict(slug="test-b", year=year, path=f"events/test-b/{year}", division="B")
            for year in (2026, 2027)
        ]
        self.file(
            "site/catalog-data.json",
            json.dumps({"default_year": 2026, "events": events}),
        )
        opts = cli.parser().parse_args(["package", "offline", "--year", "current"])
        self.assertEqual(select_release(self.root, opts), events[:1])
        opts = cli.parser().parse_args(["package", "offline", "--all-years"])
        self.assertEqual(select_release(self.root, opts), events)
