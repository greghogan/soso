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
        shutil.copy2(REPO / 'Makefile', self.root)

    def write(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('fixture')
        return path

    def run_clean(self, *args):
        env = {k: v for k, v in os.environ.items() if k not in ('MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES', 'DRY_RUN')}
        return subprocess.run(['make', 'clean', *args], cwd=self.root, env=env,
                              text=True, capture_output=True, timeout=10)

    def test_preview_and_clean_remove_every_build_output_but_keep_inputs(self):
        generated = [self.write(name) for name in (
            'build/candidates/guide.pdf', 'build/old-qa/site/index.html',
            'build/.next/failed.log', '.venv/pyvenv.cfg')]
        kept = [self.write(name) for name in (
            'assets/cache/master.jpg', 'assets/setup/storage.json',
            'private-resources/rules.pdf', 'events/source.tex')]
        preview = self.run_clean('DRY_RUN=1')
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn('Would remove build', preview.stdout)
        self.assertIn('Would remove .venv', preview.stdout)
        self.assertTrue(all(path.is_file() for path in generated + kept))
        clean = self.run_clean()
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertFalse((self.root / 'build').exists())
        self.assertFalse((self.root / '.venv').exists())
        self.assertTrue(all(path.is_file() for path in kept))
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
