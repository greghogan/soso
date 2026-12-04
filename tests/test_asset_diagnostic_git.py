import contextlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from soso.assets import asset_diagnostic_git as diagnostic
from soso.assets.asset_setup import generated_oidc_probe, oidc_probe_template


class DiagnosticGitTests(unittest.TestCase):
    def test_license_only_bootstrap_allows_fast_forward_and_keeps_fork_diagnostic(self):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
                   GIT_AUTHOR_NAME='Tester', GIT_AUTHOR_EMAIL='test@example.com',
                   GIT_COMMITTER_NAME='Tester', GIT_COMMITTER_EMAIL='test@example.com')
        with (tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, env),
              patch.object(diagnostic, 'github_origin'), contextlib.redirect_stdout(io.StringIO())):
            root = Path(folder)
            remote, local = root / 'remote', root / 'local'
            git = diagnostic.git
            git(root, 'init', '--bare', '--initial-branch=main', str(remote))
            git(root, 'init', '--initial-branch=main', str(local))
            (local / 'LICENSE.md').write_text('License')
            git(local, 'add', 'LICENSE.md')
            git(local, 'commit', '-m', 'License')
            license_commit = git(local, 'rev-parse', 'main').decode().strip()
            (local / 'tracked').write_text('Committed source')
            git(local, 'add', 'tracked')
            git(local, 'commit', '-m', 'base')
            git(local, 'remote', 'add', 'origin', str(remote))
            hook = local / '.git/hooks/pre-push'
            hook.write_bytes((Path(__file__).resolve().parents[1] / '.githooks/pre-push').read_bytes())
            hook.chmod(0o755)
            local_tools = root / 'bin'
            local_tools.mkdir()
            uv = local_tools / 'uv'
            uv.write_text('#!/bin/sh\nexit 20\n')
            uv.chmod(0o755)
            os.environ['PATH'] = f'{local_tools}:{os.environ["PATH"]}'
            base = git(local, 'rev-parse', 'main')
            (local / 'uncommitted').write_text('Do not publish this')
            git(local, 'add', 'uncommitted')
            staged = git(local, 'write-tree')
            probe = root / 'probe.yml'
            probe.write_text(oidc_probe_template('owner/upstream'))

            repo = 'owner/upstream'
            bootstrap = diagnostic.license_bootstrap(local, repo)
            self.assertEqual(bootstrap, (license_commit, None))
            self.assertFalse(diagnostic.publish_license(local, repo, bootstrap, lambda _: ''))
            self.assertIsNone(diagnostic.remote_main(local))
            with self.assertRaisesRegex(ValueError, 'license-only setup'):
                diagnostic.publish(local, repo, probe, lambda _: self.fail('unexpected prompt'))
            self.assertTrue(diagnostic.publish_license(local, repo, bootstrap, lambda _: 'y'))
            self.assertEqual(diagnostic.remote_main(local), license_commit)
            self.assertEqual(git(remote, 'ls-tree', '--name-only', 'main'), b'LICENSE.md\n')
            resumed = diagnostic.license_bootstrap(local, repo)
            self.assertEqual(resumed, (license_commit, license_commit))
            self.assertTrue(diagnostic.publish_license(local, repo, resumed, lambda _: self.fail('unexpected prompt')))
            with self.assertRaisesRegex(ValueError, 'only LICENSE.md'):
                diagnostic.publish(local, repo, probe, lambda _: self.fail('unexpected prompt'))
            with self.assertRaisesRegex(ValueError, 'Git push failed'):
                git(local, 'push', 'origin', 'main')
            self.assertEqual(diagnostic.remote_main(local), license_commit)
            uv.write_text('#!/bin/sh\nexit 0\n')
            git(local, 'push', 'origin', 'main')
            self.assertEqual(git(remote, 'rev-parse', 'main'), base)
            self.assertIsNone(diagnostic.license_bootstrap(local, repo))
            uv.write_text('#!/bin/sh\nexit 20\n')

            first = diagnostic.publish(local, repo, probe, lambda _: 'y')
            self.assertEqual(git(remote, 'rev-parse', 'main^'), base)
            self.assertEqual(git(remote, 'rev-parse', 'main'), (first + '\n').encode())
            self.assertEqual(b'Add GitHub workflow identity diagnostic', git(remote, 'log', '-1', '--format=%s').strip())
            self.assertNotIn(b'uncommitted', git(remote, 'ls-tree', '-r', 'main'))
            self.assertEqual(git(local, 'write-tree'), staged)
            self.assertEqual(git(local, 'rev-parse', 'main'), base)

            fork = 'other/fork'
            probe.write_text(oidc_probe_template(fork))
            with self.assertRaisesRegex(ValueError, 'custom diagnostic'):
                diagnostic.publish(local, fork, probe, lambda _: 'y')
            second = diagnostic.publish(local, fork, probe, lambda _: 'y', generated_probe=generated_oidc_probe)
            self.assertEqual(git(remote, 'rev-parse', f'{second}^'), (first + '\n').encode())
            self.assertEqual(git(remote, 'show', f'{second}:{diagnostic.WORKFLOW}'), probe.read_bytes())
            custom = probe.read_bytes() + b'\n# local customization\n'
            self.assertFalse(generated_oidc_probe(custom))

    def test_publish_leaves_diverged_local_branch_and_index_untouched(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as output:
            root = Path(folder)
            remote, local = root / 'remote', root / 'local'
            env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
                       GIT_AUTHOR_NAME='Tester', GIT_AUTHOR_EMAIL='test@example.com',
                       GIT_COMMITTER_NAME='Tester', GIT_COMMITTER_EMAIL='test@example.com')
            def git(path, *args):
                return subprocess.check_output(['git', '-C', str(path), *args], env=env,
                                               stderr=subprocess.PIPE).strip()
            git(root, 'init', '--bare', '--initial-branch=main', str(remote))
            git(root, 'init', '--initial-branch=main', str(local))
            git(local, 'commit', '--allow-empty', '-m', 'base')
            git(local, 'remote', 'add', 'origin', str(remote))
            git(local, 'push', 'origin', 'main')
            base = git(remote, 'rev-parse', 'main')
            git(local, 'commit', '--allow-empty', '-m', 'local-only')
            local_head = git(local, 'rev-parse', 'HEAD')
            (local / 'other').write_text('user work')
            git(local, 'add', 'other')
            staged = git(local, 'write-tree')
            probe = root / 'probe.yml'
            probe.write_text('name: Diagnostic\n')
            with patch.dict(os.environ, env), patch.object(diagnostic, 'github_origin'):
                self.assertFalse(diagnostic.publish(local, 'example/test', probe, lambda _: ''))
                self.assertEqual(git(remote, 'rev-parse', 'main'), base)
                published = diagnostic.publish(local, 'example/test', probe, lambda _: 'y')
                self.assertEqual(git(remote, 'rev-parse', 'main'), published.encode())
                self.assertEqual(diagnostic.publish(local, 'example/test', probe, lambda _: 'y'), published)
            self.assertEqual(git(local, 'rev-parse', 'HEAD'), local_head)
            self.assertEqual(git(local, 'write-tree'), staged)
            self.assertEqual(git(remote, 'rev-parse', 'main^'), base)
            self.assertEqual(git(remote, 'diff-tree', '--no-commit-id', '--name-only', '-r', 'main'), diagnostic.WORKFLOW.encode())
            self.assertIn('publish only the diagnostic to example/test main', output.getvalue())
            self.assertEqual(b'Add GitHub workflow identity diagnostic', git(remote, 'log', '-1', '--format=%s').strip())
            self.assertNotIn('name: Diagnostic', output.getvalue())
