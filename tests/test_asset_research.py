import contextlib
from hashlib import sha256
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from soso.assets import asset_fetch, asset_research, asset_storage, asset_sync


class ResearchArchiveTests(unittest.TestCase):
    def setUp(self):
        self.library = self.enterContext(patch.object(asset_fetch, 'refresh_library'))
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cache = self.root / 'assets/cache'
        self.cache.parent.mkdir()
        self.source = self.root / 'example.pdf'
        self.original = b'%PDF-1.7\nsource bytes'
        self.source.write_bytes(self.original)
        self.sha = sha256(self.original).hexdigest()
        self.url = 'https://publisher.example/source.pdf'

    def test_preserve_original_and_separate_selected_backup(self):
        with patch.object(asset_sync, 'configured_destination') as config:
            args = ['soso', '--archive', str(self.source), '--source-url', self.url]
            with contextlib.redirect_stdout(io.StringIO()), patch('sys.argv', args), patch.object(
                asset_sync, 'DEFAULT_CACHE', self.cache
            ):
                asset_sync.main()
            config.assert_not_called()
        self.assertEqual((self.cache / asset_sync.key(self.sha)).read_bytes(), self.original)
        self.assertEqual(asset_research.backup_records(self.cache), [])
        second = self.root / 'also.pdf'
        second.write_bytes(self.original)
        asset_research.archive_file(second, self.cache, source_url=self.url, backup_approved=True)
        rows = asset_research.backup_records(self.cache)
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0]['sources']), 2)
        self.assertEqual(rows[0]['checksums']['size'], len(self.original))
        self.assertEqual(len(list((self.cache / 'sha256').glob('*/*'))), 1)

    def test_main_research_verify_picks_only_research_namespace(self):
        asset_research.archive_file(self.source, self.cache, source_url=self.url, backup_approved=True)
        with contextlib.redirect_stdout(io.StringIO()), (
            patch('sys.argv', ['soso', '--research', '--verify'])
        ), patch.object(asset_sync, 'DEFAULT_CACHE', self.cache), patch.object(
            asset_sync, 'configured_destination', return_value='s3://my-bucket/site'
        ), patch.object(asset_sync, 'records') as release_records, patch.object(
            asset_sync, 'list_manifest_metadata', return_value={}
        ) as list_metadata, patch.object(asset_sync, 'verify_assets', return_value=True) as verify:
            asset_sync.main()
        release_records.assert_not_called()
        self.assertEqual(list_metadata.call_args.args[0].object_key(self.sha),
                         f'site/research/sha256/{self.sha[:2]}/{self.sha}')
        self.assertEqual(verify.call_args.args[0][0]['sha256'], self.sha)

    def test_upload_only_uploads_explicitly_approved_originals(self):
        asset_research.archive_file(self.source, self.cache, source_url=self.url, backup_approved=True)
        local_only = self.root / 'local-only.pdf'
        local_only.write_bytes(b'not approved')
        asset_research.archive_file(local_only, self.cache)
        with contextlib.redirect_stdout(io.StringIO()), patch('sys.argv', ['soso', '--research']), patch.object(
            asset_sync, 'DEFAULT_CACHE', self.cache
        ), patch.object(asset_sync, 'configured_destination', return_value='s3://my-bucket/site'), patch.object(
            asset_sync, 'list_manifest_metadata', return_value={}
        ), patch.object(asset_sync, 'upload', return_value={'uri': 'test-uri', 'uploaded': True}) as upload:
            asset_sync.main()
        upload.assert_called_once()
        path, sha, destination = upload.call_args.args
        self.assertEqual(path.read_bytes(), self.original)
        self.assertEqual(sha, self.sha)
        self.assertEqual(destination.prefix, 'site/research')

    def test_default_fetch_recovers_cache_from_named_original(self):
        asset_research.archive_file(self.source, self.cache, source_url=self.url)
        target = self.cache / asset_sync.key(self.sha)
        target.unlink()
        with patch('sys.argv', ['asset_fetch']), patch.dict(asset_fetch.os.environ, {}, clear=True), (
            patch.object(asset_sync, 'DEFAULT_CACHE', self.cache)
        ), patch.object(asset_sync, 'records', return_value=[]) as build_records, (
            patch.object(asset_fetch.PublicSources, 'download')
        ) as public, patch.object(asset_sync, 'configured_destination') as backup:
            asset_fetch.main()
        build_records.assert_called_once()
        self.library.assert_called_once()
        public.assert_not_called()
        backup.assert_not_called()
        self.assertEqual(target.read_bytes(), self.original)

    def test_build_only_never_reads_the_research_catalog(self):
        for args, env in ((['--build-only'], {}), ([], {'GITHUB_ACTIONS': 'true'}),
                          ([], {'GITLAB_CI': 'true'}), ([], {})):
            with self.subTest(args=args, env=env), patch('sys.argv', ['asset_fetch', *args]), (
                patch.dict(asset_fetch.os.environ, env, clear=True)
            ), patch.object(asset_sync, 'DEFAULT_CACHE', self.cache), (
                patch.object(asset_sync, 'records', return_value=[])
            ), patch.object(asset_research, 'research_records', return_value=[]) as catalog:
                asset_fetch.main()
                if args or env:
                    catalog.assert_not_called()
                else:
                    catalog.assert_called_once_with(self.cache)

    def test_bulk_reports_missing_and_keeps_other_successes(self):
        asset_research.archive_file(self.source, self.cache, source_url=self.url)
        target = self.cache / asset_sync.key(self.sha)
        target.unlink()
        self.source.unlink()
        second = self.root / 'missing.pdf'
        second.write_bytes(b'other original')
        second_sha, _ = asset_research.archive_file(second, self.cache)
        (self.cache / asset_sync.key(second_sha)).unlink()
        second.unlink()
        with patch('sys.argv', ['asset_fetch', '--public-only']), (
            patch.dict(asset_fetch.os.environ, {}, clear=True)
        ), patch.object(asset_sync, 'DEFAULT_CACHE', self.cache), patch.object(
            asset_sync, 'records', return_value=[]
        ), patch.object(asset_fetch.PublicSources, 'download', side_effect=lambda u, p: p.write_bytes(self.original)), (
            patch.object(asset_sync, 'configured_destination')
        ) as backup, contextlib.redirect_stderr(io.StringIO()) as errors:
            with self.assertRaises(SystemExit) as status:
                asset_fetch.main()
        self.assertEqual(status.exception.code, 1)
        self.assertIn('missing.pdf', errors.getvalue())
        self.library.assert_called_once()
        backup.assert_not_called()
        self.assertEqual(target.read_bytes(), self.original)

    def test_bulk_private_fallback_requires_approval_and_exact_bytes(self):
        asset_research.archive_file(self.source, self.cache, source_url=self.url)
        target = self.cache / asset_sync.key(self.sha)
        target.unlink()
        self.source.write_bytes(b'changed local original')
        sources = asset_fetch.PublicSources()
        with patch.object(sources, 'download', side_effect=lambda u, p: p.write_bytes(b'changed web original')), (
            patch.object(asset_storage, 'transfer', side_effect=lambda *a: a[3].write_bytes(self.original))
        ) as transfer:
            row, = asset_research.research_records(self.cache)
            backup = lambda: 's3://my-bucket/site'
            with self.assertRaisesRegex(ValueError, 'no approved private fallback'):
                asset_research.recover_original(row, self.cache, sources, backup)
            self.assertFalse(target.exists())
            transfer.assert_not_called()
            row['sources'][0]['backup_approved'] = True
            self.assertEqual(asset_research.recover_original(row, self.cache, sources, backup), target)
        self.assertEqual(transfer.call_args.args[0].prefix, 'site/research')
        self.assertEqual(target.read_bytes(), self.original)
        self.assertEqual(self.source.read_bytes(), b'changed local original')

    def test_restore_rejects_mismatched_object_before_populating_cache(self):
        storage = asset_storage.parse('s3://my-bucket')
        def transfer(target, operation, sha, path):
            self.assertEqual(target.prefix, 'research')
            self.assertEqual(operation, 'get')
            self.assertEqual(sha, self.sha)
            path.write_bytes(b'wrong')
        with patch.object(asset_storage, 'transfer', side_effect=transfer):
            with self.assertRaisesRegex(ValueError, 'did not match'):
                asset_research.restore_original(self.cache, storage, self.sha)
        self.assertFalse((self.cache / asset_sync.key(self.sha)).exists())

    def test_restore_verified_exact_bytes_with_no_catalog(self):
        storage = asset_storage.parse('s3://my-bucket')
        with patch.object(asset_storage, 'transfer', side_effect=lambda *args: args[3].write_bytes(self.original)) as get:
            path = asset_research.restore_original(self.cache, storage, self.sha)
            self.assertEqual(path.read_bytes(), self.original)
            self.assertEqual(asset_research.restore_original(self.cache, storage, self.sha), path)
        get.assert_called_once()

    def test_explicit_delete_preserves_locally_archived_originals(self):
        asset_research.archive_file(self.source, self.cache)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), (
            patch('sys.argv', ['soso', '--delete', self.sha])
        ), patch.object(asset_sync, 'DEFAULT_CACHE', self.cache), patch.object(
            asset_sync, 'configured_destination', return_value='s3://my-bucket/site'
        ), patch.object(asset_sync, 'records', return_value=[]), patch.object(asset_storage, 'transfer') as transfer:
            with self.assertRaises(SystemExit):
                asset_sync.main()
        transfer.assert_not_called()


if __name__ == '__main__':
    unittest.main()
