"""Regression checks for staged builds, season boundaries, release and recovery."""

import ast
from pathlib import Path
import json, runpy, threading, unittest
from http.server import HTTPServer, SimpleHTTPRequestHandler
from tempfile import TemporaryDirectory
from unittest.mock import patch
from soso.digests import digest
from soso.assets import resources, projection, inventory, library_site
from soso.build import attempt, products, snapshot, planning
from soso.site import preview, verify
from soso.site.event_registry import load
from soso.commands.parser import parser

ROOT = Path(__file__).resolve().parents[1]


class Controls(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def file(self, name, text="data"):
        p = self.root / name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_text(text)
        return p

    def test_import_boundaries(self):
        # Enforce layers for both absolute and package-relative imports.
        import importlib.util

        graph = {}
        for path in sorted((ROOT / "soso").rglob("*.py")):
            module = ".".join(path.relative_to(ROOT).with_suffix("").parts)
            tree = ast.parse(path.read_text())
            graph[module] = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    target = (
                        importlib.util.resolve_name(
                            "." * node.level + (node.module or ""),
                            module.rpartition(".")[0],
                        )
                        if node.level
                        else node.module
                    )
                    names = [target, *[target + "." + n.name for n in node.names]]
                elif isinstance(node, ast.Import):
                    names = [n.name for n in node.names]
                else:
                    continue
                for name in names:
                    if module.startswith("soso.guides."):
                        self.assertFalse(
                            name.startswith(
                                (
                                    "soso.build.",
                                    "soso.assets.",
                                    "soso.commands.",
                                    "soso.cli",
                                )
                            ),
                            (module, name),
                        )
                    if module.startswith(("soso.assets.", "soso.build.", "soso.site.")):
                        self.assertFalse(
                            name.startswith(("soso.cli", "soso.commands.")),
                            (module, name),
                        )
                    if (
                        node in tree.body
                        and name.startswith("soso.")
                        and name != module
                    ):
                        graph[module].add(name)
        from graphlib import TopologicalSorter

        list(TopologicalSorter(graph).static_order())

    def test_asset_usage_and_scope(self):
        sha = "e" * 64
        (item,) = inventory.combine(
            ("external", [dict(sha256=sha, legacy_path="events/x", size=1)]),
            ("research", [dict(sha256=sha, size=1)]),
        )
        self.assertEqual([u.kind for u in item.uses], ["external", "research"])
        selected = resources.scope_entries(
            ROOT, [next(e for e in load(ROOT) if e["slug"] == "thermodynamics-b")]
        )
        self.assertTrue(selected("shared/print-lab/solids/thermo-cup-locator.stl"))
        self.assertFalse(selected("shared/print-lab/solids/wing-tip-pattern.stl"))

    def test_snapshot_ignores_private_and_detects_changed_sources(self):
        self.file("private-resources/notes")
        self.file("soso/.env.secret")
        src = self.file("shared/tool.py")
        folder = self.root / "frozen"
        snapshot.freeze(self.root, folder)
        self.assertEqual(list(snapshot.authored(folder)), [Path("shared/tool.py")])
        src.write_text("changed")
        self.assertEqual((folder / "shared/tool.py").read_text(), "data")
        with self.assertRaises(ValueError):
            snapshot.check(self.root, json.loads((folder / ".source.json").read_text()))

    def test_failed_diagnostics_and_staged_guard(self):
        self.file(".next/candidates/build-logs/example.log")
        attempt.prepare(self.root)
        self.assertEqual(len(list((self.root / "failures").rglob("example.log"))), 1)
        self.file(".staged.json")
        with self.assertRaises(ValueError):
            attempt.prepare(self.root)

    def test_projection_restores_both_on_validation_failure(self):
        self.file("assets/public-selections.json", "original")
        target = self.file("manifests/public-research.json", "public")
        with self.assertRaises(ValueError):
            projection.commit(
                self.root, [], [], lambda: (_ for _ in ()).throw(ValueError("reject"))
            )
        self.assertEqual(target.read_text(), "public")
        self.assertEqual(
            (self.root / "assets/public-selections.json").read_text(), "original"
        )
        self.assertFalse(projection.paths(self.root)[2].exists())

    def test_changes_do_not_invalidate_unrelated_guides(self):
        event = next(e for e in load(ROOT) if e["slug"] == "thermodynamics-b")

        def keys(data):
            return products.signature_map(
                ROOT,
                event,
                dict(
                    shared=[],
                    files=[(event["path"] + "/source/thermodynamics-build.json", data)],
                ),
            )

        a, b = keys("first"), keys("second")
        self.assertEqual({k for k in a if a[k] != b[k]}, {"build", "web"})
        self.assertTrue(
            products.is_exam(
                [
                    "@root/events/test-b/2026/source/exam-reference/build.py",
                    "--division",
                    "C",
                ]
            )
        )
        self.assertFalse(products.is_exam(["source/build.py"]))

    def test_edition_rows_do_not_mix_retired_and_renamed_events(self):
        events = [
            dict(slug=slug, year=year)
            for year, slug in (
                (2026, "old-b"),
                (2027, "new-b"),
                (2026, "same-b"),
                (2027, "same-b"),
            )
        ]
        rows = [dict(events=[e["slug"]], years=[str(e["year"])]) for e in events]
        selected = list(library_site.edition_rows(rows, events, [events[1], events[3]]))
        self.assertEqual(selected, [rows[1], rows[3]])

    def test_missing_previous_preview_and_modified_bytes(self):
        event = dict(path="events/mock-b/2028", documents={"exam": {"pdf": "exam.pdf"}})
        name = event["path"] + "/exam.pdf"
        pdf = self.file("site/" + name)
        self.assertFalse(preview.verified_pdfs(self.root, self.root, [event]))
        data = dict(
            files=[dict(path=name, sha256=digest(pdf))],
            pdf_inputs={event["path"]: dict(exam="signed")},
        )
        self.file("site-export.json", json.dumps(data))

        def current(repo, selected, image, keys):
            keys.update(data["pdf_inputs"])

        with patch("soso.build.event_cache.input_keys", side_effect=current):
            self.assertEqual(
                preview.verified_pdfs(self.root, self.root, [event]), {name}
            )
            pdf.write_text("mutated")
            self.assertFalse(preview.verified_pdfs(self.root, self.root, [event]))

    def test_structured_failed_verification(self):
        self.file("site-export.json", "{}")
        path = self.root / "result.json"
        options = parser().parse_args(["verify", "--evidence", str(path)])
        with self.assertRaises((ValueError, KeyError)):
            verify.verify(ROOT, self.root, options)
        data = json.loads(path.read_text())
        self.assertEqual(data["checks"]["export"], "failed")
        self.assertEqual(data["checks"]["pdf"], "skipped")

    def test_release_verifier_catches_stale_pages(self):
        from soso.build.verification import deployment_files

        def handler(*a, **k):
            return SimpleHTTPRequestHandler(*a, directory=str(self.root), **k)

        site = self.file("index.html", "expected")
        rows = [dict(path="index.html", sha256=digest(site), bytes=site.stat().st_size)]
        validate = runpy.run_path(str(ROOT / "scripts/verify-deployment.py"))["verify"]
        export = [
            *rows,
            dict(path=".nojekyll", bytes=0, sha256=digest(self.file(".nojekyll", ""))),
        ]
        self.assertEqual(deployment_files(export), rows)
        self.assertEqual(len(export), 2)
        (self.root / ".nojekyll").unlink()
        rows = deployment_files(export)
        with HTTPServer(("127.0.0.1", 0), handler) as http:
            worker = threading.Thread(target=http.serve_forever, daemon=True)
            worker.start()
            try:
                base = f"http://127.0.0.1:{http.server_port}/"
                self.assertEqual(validate(base, rows, 1)["status"], "passed")
                site.write_text("stale")
                with self.assertRaises(ValueError):
                    validate(base, rows, 1)
            finally:
                http.shutdown()
                worker.join()

    def test_only_matching_finished_readers_are_restored(self):
        from soso.build.finishing import restore_readers

        bases = ["events/first/2027", "events/second/2027"]
        records = {base: dict(finish_key=base, reused=True) for base in bases}
        files = {}
        for base in bases:
            for suffix in ("index.html", "web/index.html"):
                name = base + "/" + suffix
                files[name] = dict(sha256=digest(self.file("old/" + name, base)))
        report = dict(event_builds=records)
        self.file("old/build-report.json", json.dumps(report))
        records[bases[1]]["finish_key"] = "new"
        restored = restore_readers(
            self.root / "stage", self.root / "old", report, files
        )
        self.assertEqual(restored, [bases[0]])
        self.assertTrue((self.root / "stage" / bases[0] / "web/index.html").is_file())
        self.assertFalse((self.root / "stage" / bases[1]).exists())
        self.file("old/" + bases[0] + "/index.html", "corrupted")
        self.assertFalse(
            restore_readers(self.root / "other", self.root / "old", report, files)
        )

    def test_geometry_review_requires_explanation_and_both_hashes(self):
        from soso.assets.promotion import review_record, require_acceptance

        self.file("before/part.step", "old")
        part = self.file("after/part.step", "new")
        self.file("after/geometry.json", json.dumps(dict(changes=["part.step"])))
        self.file("after/slicing.json", "{}")
        before, after = self.root / "before", self.root / "after"
        record = review_record(before, after)
        with self.assertRaises(ValueError):
            require_acceptance(before, after, None)
        record.update(reviewer="Example")
        record["changes"]["part.step"]["reason"] = "Reviewed revised fit"
        file = self.file("review.json", json.dumps(record))
        require_acceptance(before, after, file)
        part.write_text("another")
        with self.assertRaises(ValueError):
            require_acceptance(before, after, file)

    def test_stale_page_notes_cannot_carry_forward(self):
        from soso.build.review import template, validate_record

        doc = dict(
            candidate_sha256="b" * 64,
            approved_sha256="a" * 64,
            changes=dict(pixels=[3], links=[2, 3]),
            added_pages=[],
            removed_pages=[],
            moved_pages=[],
            bookmarks_changed=False,
            destinations_changed=False,
        )
        comparison = {"guide.pdf": doc}
        record = template(comparison)
        record["reviewer"] = "Example"
        with self.assertRaises(ValueError):
            validate_record(comparison, record)
        record["documents"]["guide.pdf"]["pages"] = {
            "2": "Checked targets",
            "3": "Checked rendering",
        }
        self.assertEqual(validate_record(comparison, record), 2)
        doc["candidate_sha256"] = "c" * 64
        with self.assertRaises(ValueError):
            validate_record(comparison, record)

    def test_storage_without_listing_uses_exact_lookup(self):
        from soso.assets.asset_storage import Storage

        self.assertIsNone(Storage("gs", "bucket").metadata([{"sha256": "a" * 64}]))
        self.assertFalse(Storage("gs", "bucket").capabilities.pinned_versions)

    def test_allocation_counts_inodes_once(self):
        first = self.file("one", "hello")
        second = self.root / "two"
        import os

        os.link(first, second)
        usage = planning.allocation([first, second])
        self.assertEqual(usage["logical_bytes"], 10)
        self.assertEqual(usage["hardlink_aliases"], 1)


if __name__ == "__main__":
    unittest.main()
