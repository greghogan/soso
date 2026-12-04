import contextlib
import io
import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from soso.assets import asset_pages, asset_setup


class PagesTests(unittest.TestCase):
    def test_detects_exact_host_and_preserves_nested_gitlab_namespace(self):
        self.assertEqual(asset_pages.parse_origin('git@github.com:OWNER/project.git'),
                         ('github.com', 'OWNER/project'))
        for url in ('https://gitlab.com/group/sub/project.git',
                    'git@gitlab.com:group/sub/project',
                    'ssh://git@gitlab.com/group/sub/project.git/'):
            self.assertEqual(asset_pages.parse_origin(url), ('gitlab.com', 'group/sub/project'))
        for url in ('https://gitlab.com.attacker.example/group/project', 'https://gitlab.com:group/project',
                    'https://gitlab.com/group/../project', 'ssh://git@github.com/group/sub/project'):
            self.assertIsNone(asset_pages.parse_origin(url))

    def test_github_pages_source_and_unavailable_permissions(self):
        for value, expected, message in (
                ('workflow', True, 'source is GitHub Actions'),
                ('legacy', False, 'publishes from a branch'),
                (None, False, 'UNVERIFIED')):
            with self.subTest(value=value), contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertIs(asset_pages.github_pages(
                    'team/project', lambda _: json.dumps({'build_type': value})), expected)
                self.assertIn(message, output.getvalue())

    def test_github_wizard_rechecks_after_yes_and_defaults_to_no(self):
        legacy = json.dumps({'build_type': 'legacy'})
        workflow = json.dumps({'build_type': 'workflow'})
        for answers, responses, expected in (
                (['y'], [legacy, workflow], True),
                (['yes', 'n'], [legacy, legacy], False),
                ([''], [legacy], False)):
            with self.subTest(answers=answers), contextlib.redirect_stdout(io.StringIO()) as output:
                discover = Mock(side_effect=responses)
                ask = Mock(side_effect=answers)
                self.assertIs(asset_pages.github_pages('team/project', discover, ask=ask), expected)
                self.assertEqual(discover.call_count, len(responses))
                self.assertIn('select GitHub Actions under Build and deployment → Source', output.getvalue())
                self.assertIn('https://github.com/team/project/settings/pages', output.getvalue())
                self.assertEqual(ask.call_args.args, ('Recheck GitHub Pages now? [y/N]: ',))
                self.assertEqual('Finishing setup with GitHub Pages unconfirmed.' in output.getvalue(), not expected)

    def test_gitlab_distinguishes_configured_job_from_deployment_and_pages_access(self):
        project = 'projects/team%2Fsub%2Fproject'
        repo = {'path_with_namespace': 'team/sub/project', 'default_branch': 'main', 'pages_access_level': 'public'}
        pipeline = (Path(__file__).resolve().parents[1] / '.gitlab-ci.yml').read_text()
        lint = f'{project}/ci/lint?content_ref=main'
        pages = f'{project}/pages'
        responses = {project: repo, lint: {'valid': True, 'merged_yaml': pipeline}, pages: {'deployments': []}}
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertTrue(asset_pages.gitlab_pages('team/sub/project', responses.__getitem__))
            self.assertIn('publish-soso', output.getvalue())
            self.assertIn('no active deployment', output.getvalue())
            responses[lint]['merged_yaml'] = 'test:\n  script: make check\n'
            self.assertFalse(asset_pages.gitlab_pages('team/sub/project', responses.__getitem__))
            self.assertIn('no Pages job', output.getvalue())
            repo['pages_access_level'] = 'disabled'
            self.assertFalse(asset_pages.gitlab_pages('team/sub/project', responses.__getitem__))
            self.assertIn('Pages is disabled', output.getvalue())

    def test_check_pages_cli_needs_no_storage_state(self):
        with patch.object(asset_setup, 'check_pages', side_effect=[True, False]), \
                patch.object(asset_setup, 'load_storage_config') as load:
            self.assertEqual(asset_setup.main(['--check-pages']), 0)
            self.assertEqual(asset_setup.main(['--check-pages']), 1)
            load.assert_not_called()

    def test_storage_wizard_routes_from_gitlab_origin(self):
        with patch.object(asset_setup, 'gitlab_access', return_value=0) as gitlab:
            discover = lambda _: 'git@gitlab.com:group/sub/project.git'
            ask = lambda _: self.fail('unexpected GitHub prompt')
            self.assertEqual(asset_setup.github_access({}, Path('.'), ask=ask, discover=discover), 0)
            gitlab.assert_called_once_with({}, 'group/sub/project', ask, False)
