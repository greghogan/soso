import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

from soso.assets import pre_push

HOOK = Path(__file__).resolve().parents[1] / '.githooks/pre-push'
SHA = 'a' * 64
MD5 = 'b' * 32
RECORD = {'id': 'pushed-original', 'sha256': SHA, 'url': 'https://example.org/photo.jpg',
          'checksums': {'md5': MD5, 'size': 123}}
GENERATED = {"id":"generated/fixture", "path":"shared/print-lab/solids/fixture.step","sha256":"c"*64,"checksums":{"size":222}}
def outgoing(args, **kwargs):
    if args[-1].endswith("generated-assets.json"):
        return json.dumps({"schema":1,"assets":[GENERATED]})
    return json.dumps({"assets":[RECORD]})

STORAGE = pre_push.asset_storage.parse('s3://test-bucket/prefix')
KEY = STORAGE.object_key(SHA)


class AssetPrePushTests(unittest.TestCase):
    def test_shell_routes_only_non_deletion_pushes_to_origin_main(self):
        with tempfile.TemporaryDirectory() as folder:
            uv = Path(folder) / 'uv'
            uv.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\nexit 7\n')
            uv.chmod(0o755)
            git = Path(folder) / 'git'
            git.write_text('#!/bin/sh\nprintf "%s\\n" LICENSE.md\n')
            git.chmod(0o755)
            branch = f'refs/heads/work {SHA} refs/heads/topic {SHA}\n'
            main = f'refs/heads/work {SHA} refs/heads/main {SHA}\n'
            delete = f'(delete) {"0" * 64} refs/heads/main {SHA}\n'
            initial_license = f'{SHA} {SHA} refs/heads/main {"0" * 64}\n'
            for remote, refs, status in [
                ('fork', main, 0), ('origin', branch, 0),
                ('origin', delete, 0), ('origin', initial_license, 0), ('origin', branch + main, 7),
            ]:
                with self.subTest(remote=remote, refs=refs):
                    result = subprocess.run(
                        [str(HOOK), remote, 'remote-url'], input=refs, text=True,
                        capture_output=True, env={**os.environ, 'PATH': folder},
                    )
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), (
                        ['run', '--locked', 'python', '-m', 'soso.assets.pre_push', SHA] if status else []
                    ))

    def test_verifies_manifest_from_pushed_commit_and_blocks_missing_objects(self):
        for complete in (True, False):
            with self.subTest(complete=complete), \
                 patch.object(pre_push.subprocess, 'check_output', side_effect=outgoing) as git, \
                 patch.object(pre_push.asset_sync, 'configured_destination', return_value='s3://test-bucket'), \
                 patch.object(pre_push, 'verify_s3', return_value=complete) as verify, \
                 patch('builtins.print') as output:
                self.assertEqual(pre_push.main(SHA), 0 if complete else 1)
                self.assertEqual([c.args[0][-1] for c in git.call_args_list], [f'{SHA}:manifests/{kind}-assets.json' for kind in ('external','generated')])
                verify.assert_called_once_with([RECORD, GENERATED], pre_push.asset_storage.parse('s3://test-bucket'))
                self.assertEqual(any('Run ./scripts/asset_sync.py' in str(call) for call in output.call_args_list),
                                 not complete)

    def test_unconfigured_storage_blocks_without_listing(self):
        with patch.object(pre_push.subprocess, 'check_output', side_effect=outgoing), \
             patch.object(pre_push.asset_sync, 'configured_destination', return_value=None), \
             patch.object(pre_push, 'verify_s3') as verify, \
             patch('builtins.print'):
            self.assertEqual(pre_push.main(SHA), 1)
            verify.assert_not_called()

    def listing(self, sdk, contents):
        sdk.get_paginator.return_value.paginate.return_value = [{'Contents': contents}]

    def head(self, sha=SHA, **overrides):
        return {'ChecksumSHA256': pre_push.asset_integrity.encoded(sha),
                'ChecksumType': 'FULL_OBJECT', 'ContentLength': 123, **overrides}

    def test_matching_list_etag_and_size_does_not_head(self):
        sdk = Mock()
        self.listing(sdk, [{'Key': KEY, 'ETag': f'"{MD5.upper()}"', 'Size': 123}])
        with patch.object(pre_push.asset_aws, 'client', return_value=sdk) as client:
            self.assertTrue(pre_push.verify_s3([RECORD], STORAGE))
        client.assert_called_once_with()
        sdk.get_paginator.return_value.paginate.assert_called_once_with(
            Bucket='test-bucket', Prefix='prefix/sha256/')
        sdk.head_object.assert_not_called()

    def test_list_exceptions_fall_back_to_whole_object_sha256(self):
        for unusual in ({'ETag': '"different"'}, {'ETag': None}, {'Size': 124}, {'ChecksumType': 'COMPOSITE'}):
            with self.subTest(unusual=unusual):
                sdk = Mock()
                self.listing(sdk, [{'Key': KEY, 'ETag': MD5, 'Size': 123, **unusual}])
                sdk.head_object.return_value = self.head()
                with patch.object(pre_push.asset_aws, 'client', return_value=sdk) as client:
                    self.assertTrue(pre_push.verify_s3([RECORD], STORAGE))
                client.assert_called_once_with()
                sdk.head_object.assert_called_once_with(Bucket='test-bucket', Key=KEY, ChecksumMode='ENABLED')

    def test_missing_from_successful_list_blocks_without_head(self):
        sdk = Mock()
        self.listing(sdk, [])
        with patch.object(pre_push.asset_aws, 'client', return_value=sdk), patch('builtins.print') as output:
            self.assertFalse(pre_push.verify_s3([RECORD], STORAGE))
        sdk.head_object.assert_not_called()
        self.assertTrue(any('Missing: pushed-original' in str(call) for call in output.call_args_list))

    def test_denied_list_uses_head_but_does_not_accept_md5_only(self):
        from botocore.exceptions import ClientError
        sdk = Mock()
        sdk.get_paginator.return_value.paginate.side_effect = ClientError(
            {'Error': {'Code': 'AccessDenied'}}, 'ListObjectsV2')
        for head, error in ((self.head(), None),
                            ({'ETag': MD5, 'ContentLength': 123}, 'No whole-object SHA-256'),
                            (self.head(ChecksumType='COMPOSITE'), 'Composite checksum'),
                            (self.head(sha='c' * 64), 'checksum or size mismatch'),
                            (self.head(ContentLength=124), 'checksum or size mismatch')):
            with self.subTest(head=head), patch.object(pre_push.asset_aws, 'client', return_value=sdk) as client:
                sdk.head_object.return_value = head
                if error:
                    with self.assertRaisesRegex(RuntimeError, error):
                        pre_push.verify_s3([RECORD], STORAGE)
                else:
                    self.assertTrue(pre_push.verify_s3([RECORD], STORAGE))
                client.assert_called_once_with()
