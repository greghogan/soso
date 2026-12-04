"""Check the cleanup command on a disposable project, never the real checkout."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class CleanTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        scripts = self.root / 'scripts'
        scripts.mkdir()
        for name in ('clean.sh', 'project-lock.sh'):
            shutil.copy2(REPO / 'scripts' / name, scripts)
        (self.root/"soso/build").mkdir(parents=True)
        for module in ("cleanup.py", "ownership.py"):
            shutil.copy2(REPO/"soso/build"/module,self.root/"soso/build")
        shutil.copy2(REPO / 'Makefile', self.root)

    def write(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('fixture')
        return path

    def run_clean(self, *args):
        env = {k: v for k, v in os.environ.items() if k not in ('BUILD_DIR', 'MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES', 'DRY_RUN')}
        return subprocess.run(['make', 'clean', *args], cwd=self.root, env=env,
                              text=True, capture_output=True, timeout=10)

    def test_preview_and_clean_remove_site_and_keep_private_material(self):
        generated = [self.write(name) for name in (
            'build/direct/render.log', 'build/candidates/guide.pdf', 'build/site/index.html', 'build/site/.nojekyll',
            'build/.next/failed.log', 'build/site-export.json')]
        kept = [self.write(name) for name in (
            'build/interactive-qa/notes.md', 'build/old-qa/site/index.html', '.venv/pyvenv.cfg',
            'build/site-old/index.html', 'build/.soso-build-output',
            'private-resources/review-proofs/2027/review.md',
            'assets/cache/master.jpg', 'assets/setup/storage.json',
            'private-resources/rules.pdf', 'events/source.tex')]
        preview = self.run_clean('DRY_RUN=1')
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn('Would remove build/candidates', preview.stdout)
        self.assertIn('Would remove build/site', preview.stdout.splitlines())
        self.assertIn('Would remove build/site-export.json', preview.stdout)
        self.assertNotIn('Would remove .venv', preview.stdout)
        self.assertTrue(all(path.is_file() for path in generated + kept))
        clean = self.run_clean()
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertTrue(all(not path.exists() for path in generated))
        self.assertTrue(all(path.read_text() == 'fixture' for path in kept))
        self.assertIn('Nothing to clean.', self.run_clean().stdout)

    def test_blockers_never_partially_clean(self):
        kept = self.write('build/candidates/guide.pdf')
        venv = self.write('.venv/pyvenv.cfg')
        for name in ('.soso-build.lock', 'build/.lock', 'build/.previous', 'build/retired-downloaded-masters-old'):
            with self.subTest(name=name):
                blocker = self.root / name
                blocker.mkdir()
                self.assertNotEqual(self.run_clean().returncode, 0)
                self.assertTrue(blocker.is_dir())
                self.assertTrue(kept.is_file())
                self.assertTrue(venv.is_file())
                blocker.rmdir()

    def test_symlinked_environment_never_deletes_build_or_external_data(self):
        kept = self.write('build/candidates/guide.pdf')
        outside = self.write('private-resources/data')
        (self.root / '.venv').symlink_to(outside.parent, target_is_directory=True)
        self.assertNotEqual(self.run_clean().returncode, 0)
        self.assertTrue(kept.is_file())
        self.assertTrue(outside.is_file())

    def test_alternate_root_has_a_marker_and_own_preview(self):
        kept=self.write("build/site/index.html")
        target=self.write("scratch/site/index.html")
        self.assertNotEqual(self.run_clean("BUILD_DIR=scratch").returncode,0)
        self.write("scratch/.soso-build-output").write_text("SOSO generated build output v1")
        self.assertIn("Would remove scratch/site",self.run_clean("BUILD_DIR=scratch","DRY_RUN=1").stdout)
        self.assertTrue(target.exists())
        self.assertEqual(self.run_clean("BUILD_DIR=scratch").returncode,0)
        self.assertTrue(kept.exists())
        self.assertFalse(target.exists())
