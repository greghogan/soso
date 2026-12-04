from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
from tex_compiler import compile_xelatex


class CompilerTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.tex = Path(workspace.name).resolve() / "guide.tex"
        self.tex.write_text("document")
        self.native = self.tex.with_suffix(".log")
        self.native.write_text("ok")
        self.calls = []

    def compile_with(self, outputs, **options):
        def run(command, *, env, stdout, **kwargs):
            self.calls.append(command)
            code, message = next(responses)
            stdout.write(message)
            return subprocess.CompletedProcess(command, code)
        responses = iter(outputs)
        with patch("tex_compiler.subprocess.run", side_effect=run):
            return compile_xelatex(self.tex, **options)

    def cached_format(self):
        cache = self.tex.parent / "tex-cache"
        cache.mkdir()
        (cache / "xelatex.fmt").touch()

    def test_reference_checks_final_transcript_after_two_passes(self):
        pdf = self.compile_with([(0, "undefined references"), (0, "ok")])
        self.assertEqual(pdf, self.tex.with_suffix(".pdf"))
        self.assertTrue(all("-no-shell-escape" in call for call in self.calls))
        self.native.write_text("Overfull line at 52")
        with self.assertRaisesRegex(RuntimeError, "pass 2: Overfull line at 52"):
            self.compile_with([(0, ""), (0, "")])

    def test_failed_pass_preserves_diagnostic_and_stops(self):
        with self.assertRaisesRegex(RuntimeError, r"(?s)pass 1.*build-1.log.*! Undefined control sequence"):
            self.compile_with([(1, "! Undefined control sequence.\nl.42")])
        self.assertIn("l.42", (self.tex.parent / "build-1.log").read_text())
        self.assertEqual(len(self.calls), 1)

    def test_guide_reuses_format_and_waits_for_settled_outlines(self):
        self.cached_format()
        self.compile_with([(0, ""), (0, "Rerun to get outlines right"), (0, "")], guide=True)
        self.assertEqual(len(self.calls), 3)
        self.assertTrue((self.tex.parent / "guide-pass-3.log").is_file())

    def test_guide_fails_after_five_unsettled_passes(self):
        self.cached_format()
        with self.assertRaisesRegex(RuntimeError, "did not stabilize after 5 passes"):
            self.compile_with([(0, "Rerun to get cross-references right")] * 5, guide=True)

    def test_failed_format_can_be_retried(self):
        with self.assertRaisesRegex(RuntimeError, "format initialization failed"):
            self.compile_with([(1, "! format error")], guide=True)
        self.assertFalse((self.tex.parent / "tex-cache/xelatex.fmt").exists())
        self.compile_with([(0, "format ready"), (0, ""), (0, "")], guide=True)
        self.assertEqual([call[0] for call in self.calls], ["xetex", "xetex", "xelatex", "xelatex"])
