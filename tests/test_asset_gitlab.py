import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import yaml

from soso.assets import asset_fetch, asset_gitlab_ci, asset_setup, asset_sync, asset_sync_ci
from soso.assets.asset_gitlab import GitLab


GITLAB_MAIN = dict(GITLAB_CI='true', CI_SERVER_HOST='gitlab.com', CI_COMMIT_BRANCH='main',
                   CI_DEFAULT_BRANCH='main', CI_COMMIT_REF_PROTECTED='true',
                   CI_PIPELINE_SOURCE='push', SOSO_ASSET_BACKUP='bucket')


class GitLabTests(unittest.TestCase):
    def setUp(self):
        self.forge = GitLab('group/sub/project')
        self.project = {'path_with_namespace': self.forge.repo, 'id': 42, 'namespace': {'id': 12},
                        'default_branch': 'main', 'ci_id_token_sub_claim_components': ['project_path', 'ref_type', 'ref']}
        self.branch = {'name': 'main', 'protected': True}
        self.storage = {'account': '123456789012', 'bucket': 'bucket', 'prefix': '', 'backup': 'bucket',
                        'region': 'us-east-1', 'initialized': True}

    def test_role_pins_project_namespace_and_protected_main_pipeline_sources(self):
        with patch.object(self.forge, 'read', side_effect=[self.project, self.branch,
                                                          {**self.project, 'id': 43}, self.branch]):
            c, docs = self.forge.binding(self.storage)
            trust = docs['trust.json']['Statement'][0]
            self.assertTrue(trust['Principal']['Federated'].endswith('oidc-provider/gitlab.com'))
            self.assertEqual(trust['Condition']['StringEquals'], {
                'gitlab.com:aud': 'sts.amazonaws.com',
                'gitlab.com:sub': 'project_path:group/sub/project:ref_type:branch:ref:main',
                'gitlab.com:project_id': '42', 'gitlab.com:namespace_id': '12',
                'gitlab.com:ref_protected': 'true', 'gitlab.com:pipeline_source': ['push', 'web'],
            })
            self.assertEqual(docs['read.json']['Statement'][0]['Action'], ['s3:GetObject'])
            self.assertEqual(docs['read.json']['Statement'][0]['Resource'], ['arn:aws:s3:::bucket/sha256/*'])
            self.assertRegex(c['role'], r'^soso-asset-read-[0-9a-f]{16}$')
            with self.assertRaisesRegex(ValueError, 'project identity changed'):
                self.forge.verify_identity()

    def test_rejects_custom_subjects_and_unprotected_branch(self):
        with patch.object(self.forge, 'read', return_value={**self.project, 'ci_id_token_sub_claim_components': []}):
            with self.assertRaisesRegex(ValueError, 'subject format'):
                self.forge.main_identity()
        with patch.object(self.forge, 'read', side_effect=[self.project, {**self.branch, 'protected': False}]):
            with self.assertRaisesRegex(ValueError, 'Protect main'):
                self.forge.main_identity()

    def test_license_bootstrap_then_configures_once(self):
        seed = ('a' * 40, None)
        with (patch('soso.assets.asset_gitlab.GitLab', return_value=self.forge),
              patch.object(self.forge, 'project', return_value=self.project),
              patch.object(self.forge, 'binding', return_value=(self.storage, {'trust.json': {}, 'read.json': {}})),
              patch.object(self.forge, 'setup_cache') as cache,
              patch('soso.assets.asset_diagnostic_git.license_bootstrap', return_value=seed),
              patch('soso.assets.asset_diagnostic_git.publish_license', return_value=True) as push,
              patch('soso.assets.asset_iam_setup.configure', return_value=True) as configure,
              contextlib.redirect_stdout(io.StringIO())):
            self.assertEqual(asset_setup.gitlab_access(self.storage, self.forge.repo, lambda _: '', False), 0)
            self.assertEqual(push.call_args.args[1:3], (self.forge.repo, seed))
            self.assertIs(configure.call_args.kwargs['forge'], self.forge)
            cache.assert_called_once()

    def test_variable_create_does_not_pass_secret_as_an_argument_and_pins_project_id(self):
        self.forge.identity = ('subject', 42, 12)
        with patch.object(self.forge, 'api') as api:
            self.forge.create_variable('SOSO_ASSET_CACHE_KEY', 'secret-value', secret=True)
            self.assertEqual(api.call_args.args, ('projects/42/variables', '--method', 'POST', '--input', '-'))
            self.assertEqual(api.call_args.kwargs['data']['value'], 'secret-value')
            self.assertTrue(api.call_args.kwargs['data']['protected'])
            self.assertTrue(api.call_args.kwargs['data']['masked_and_hidden'])
            api.return_value = json.dumps({'key': 'SOSO_ASSET_BACKUP', 'environment_scope': 'production'})
            with self.assertRaisesRegex(ValueError, 'unique, protected'):
                self.forge.variable_records()

    def test_private_asset_fetch_refuses_forks_merge_requests_and_unprotected_refs(self):
        with patch.dict(asset_fetch.os.environ, GITLAB_MAIN, clear=True):
            self.assertEqual(asset_fetch.ci_backup_destination(), 'bucket')
        for update in ({'CI_COMMIT_REF_PROTECTED': 'false'}, {'CI_COMMIT_BRANCH': 'some-branch'},
                       {'CI_PIPELINE_SOURCE': 'merge_request_event'}, {'CI_SERVER_HOST': 'gitlab.example.org'}):
            with (self.subTest(update=update), patch.dict(asset_fetch.os.environ, {**GITLAB_MAIN, **update}, clear=True),
                  self.assertRaisesRegex(ValueError, 'trusted main')):
                asset_fetch.ci_backup_destination()

    def test_gitlab_metadata_verification_is_web_only(self):
        with (patch.dict(asset_fetch.os.environ, GITLAB_MAIN, clear=True),
              patch.object(asset_sync, 'records', return_value=[]),
              patch.object(asset_sync, 'verify_assets', return_value=True) as verify,
              contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())):
            self.assertEqual(asset_sync_ci.main(), 1)
            verify.assert_not_called()
            asset_fetch.os.environ['CI_PIPELINE_SOURCE'] = 'web'
            self.assertEqual(asset_sync_ci.main(), 0)
            verify.assert_called_once()

    def test_credential_subprocess_receives_only_temporary_aws_keys(self):
        with (patch.dict(asset_gitlab_ci.os.environ, {**GITLAB_MAIN, 'AWS_PROFILE': 'ambient',
                         'SOSO_GITLAB_OIDC_TOKEN': 'oidc', 'SOSO_ASSET_CACHE_KEY': 'key'}, clear=True),
              patch.object(asset_gitlab_ci.boto3, 'client') as boto,
              patch.object(asset_gitlab_ci.subprocess, 'run') as execute,
              contextlib.redirect_stdout(io.StringIO())):
            sts = boto.return_value
            sts.assume_role_with_web_identity.return_value = {'Credentials': {
                'AccessKeyId': 'temporary', 'SecretAccessKey': 'temporary-secret', 'SessionToken': 'session'}}
            role = 'arn:aws:iam::123456789012:role/soso-asset-read-' + '1' * 16
            asset_gitlab_ci.with_aws_credentials(role, 'us-east-1', 'oidc', 'soso.assets.asset_fetch', '--ci-backup')
            self.assertEqual(sts.assume_role_with_web_identity.call_args.kwargs['DurationSeconds'], 900)
            env = execute.call_args.kwargs['env']
            self.assertEqual(env['AWS_ACCESS_KEY_ID'], 'temporary')
            self.assertTrue({'AWS_PROFILE', 'SOSO_GITLAB_OIDC_TOKEN', 'SOSO_ASSET_CACHE_KEY'}.isdisjoint(env))

    def test_runner_caches_ciphertext_in_build_outside_pages_artifact(self):
        root = Path(__file__).resolve().parents[1]
        publish = yaml.safe_load((root / '.gitlab-ci.yml').read_text())['publish-soso']
        self.assertEqual(publish['cache']['paths'], [asset_gitlab_ci.ENCRYPTED.as_posix() + '/'])
        self.assertTrue(asset_gitlab_ci.ENCRYPTED.is_relative_to('build'))
        self.assertFalse(asset_gitlab_ci.ENCRYPTED.is_relative_to(publish['pages']['publish']))
