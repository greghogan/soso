"""Verify and back up SOSO build originals or explicitly selected research originals."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import unquote, urlsplit

from soso.progress import Progress
from . import asset_storage

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = ROOT / 'manifests/external-assets.json'
DEFAULT_CACHE = ROOT / 'assets/cache'
DEFAULT_SETUP = ROOT / 'assets/setup'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def destination(value):
    value = value.removeprefix('s3://').rstrip('/')
    bucket, _, prefix = value.partition('/')
    if not re.fullmatch(r'[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]', bucket) or '..' in bucket or re.fullmatch(r'[0-9.]+', bucket):
        raise ValueError('Use a valid S3 bucket name, optionally followed by /prefix')
    if prefix and (not re.fullmatch(r'[A-Za-z0-9/_-]+', prefix) or any(x in ('', '.', '..') for x in prefix.split('/'))):
        raise ValueError('Prefix must contain simple nonempty slash-separated letters, numbers, underscores or hyphens')
    return bucket, prefix


def hash_value(value):
    if not re.fullmatch(r'[0-9a-f]{64}', value):
        raise ValueError('Expected a lowercase SHA-256 digest')
    return value


def key(sha):
    hash_value(sha)
    return f'sha256/{sha[:2]}/{sha}'


def s3_key(prefix, sha):
    return '/'.join(x for x in (prefix, key(sha)) if x)


def aws(*args):
    from .asset_aws import request
    return json.dumps(request(*args), default=str)


def records(path):
    return parse_records(path.read_text())


def parse_records(source):
    data = json.loads(source)['assets']
    if not isinstance(data, list):
        raise ValueError('Expected an asset list in the manifest')
    objects = {}
    for record in data:
        sha = hash_value(record['sha256'])
        url = record['url']
        if not url.startswith('https://'):
            raise ValueError('Asset source must be HTTPS')
        # Multiple logical guide assets can share one cached original.
        original = objects.setdefault(sha, record)
        if (url != original['url'] or record.get('checksums') != original.get('checksums')):
            raise ValueError(f'Conflicting source or checksums for shared asset {sha}')
    return list(objects.values())


def verified(path, sha):
    return path.is_file() and not path.is_symlink() and digest(path) == sha


def configured_destination(explicit=None):
    """Explicit destinations override saved defaults, not a saved endpoint binding."""
    target = asset_storage.parse(explicit) if explicit else None
    bindings = {'r2': 'SOSO_R2_ACCOUNT_ID', 'b2': 'SOSO_B2_REGION'}
    if target and target.provider not in bindings:
        return explicit
    from .asset_setup import load_storage_config
    saved = load_storage_config(DEFAULT_SETUP)
    if not saved:
        return explicit
    value = saved['backup']
    saved_target = asset_storage.parse(value)
    if target and target != saved_target:
        return explicit
    variable = bindings.get(saved_target.provider)
    if variable:
        endpoint = saved.get('endpoint_identity')
        if not endpoint or os.environ.get(variable) != endpoint:
            raise ValueError(f'Saved {saved_target.provider.upper()} destination {value} is not bound to the current '
                             f'{variable}. Restore the saved endpoint or verify setup before retrying.')
    return explicit or value


def upload(path, sha, backup):
    """Create-only upload followed by metadata checksum verification, never GET."""
    return _storage(backup).upload(path,sha)


def _storage(backup):
    return backup if isinstance(backup, asset_storage.Storage) else asset_storage.parse(backup)


def verify_backup(record, cache, backup, *, listed=None):
    """Compare service checksums without retrieving any object body."""
    from . import asset_integrity
    path = cache / key(record['sha256'])
    if path.exists() or path.is_symlink():
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Corrupt local cache entry: {record['id']}")
        expected = asset_integrity.record(path)
        if expected['sha256'] != record['sha256']:
            raise ValueError(f"Corrupt local cache entry: {record['id']}")
    else:
        if not isinstance(record.get('checksums'), dict):
            raise ValueError(f"Missing local checksums for {record['id']}; no backup download attempted")
        expected = {**record['checksums'], 'sha256': record['sha256']}
    storage = _storage(backup)
    sha = record['sha256']
    return storage.verify(sha,expected,listed)


def save_verifications(cache, reports):
    """Keep nonsecret service checksum evidence in the ignored local cache."""
    if not reports:
        return
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / 'verification.json'
    if target.is_symlink():
        raise ValueError('Refusing symlinked verification report')
    records = json.loads(target.read_text()) if target.exists() else {}
    if not isinstance(records, dict):
        raise ValueError('Invalid local verification report')
    records.update((report['uri'], report) for report in reports)
    with tempfile.TemporaryDirectory(dir=cache, prefix='.verification-') as directory:
        temporary = Path(directory) / target.name
        with temporary.open('w') as stream:
            json.dump(records, stream, indent=2)
            stream.write('\n')
        temporary.replace(target)


@contextmanager
def verification_reports(cache):
    reports = []
    try:
        yield reports
    finally:
        save_verifications(cache, reports)


def prune(hashes, active, backup, *, recheck=None):
    """Explicit known-key deletion only, never list or infer old objects are disposable."""
    storage = asset_storage.parse(backup)
    bucket = storage.bucket
    hashes = sorted(set(hash_value(x) for x in hashes))
    if set(hashes) & active:
        raise ValueError('Refusing deletion of currently referenced originals')
    if not hashes:
        raise ValueError('Specify at least one SHA-256')
    print('WARNING: These objects may be required by historical commits. This can break historical rebuilds.')
    print('No local files are deleted. Cloud versioning/soft deletion may retain older versions; this is not a storage purge.')
    for sha in hashes:
        print(storage.uri(sha))
    phrase = f'DELETE {len(hashes)} HISTORICAL OBJECTS FROM {bucket}'
    if not os.isatty(0) or input(f'Type exactly "{phrase}" to proceed: ') != phrase:
        raise ValueError('Deletion cancelled; interactive confirmation required')
    if recheck is not None:
        recheck(hashes)
    for sha in hashes:
        asset_storage.transfer(storage, 'delete', sha, aws=aws)
        print(f'Deletion requested: {sha} (historical versions not purged)')


def list_manifest_metadata(storage, assets, *, sdk=None):
    return storage.metadata(assets,sdk=sdk)


def verify_assets(assets, cache, backup, *, listed=None, verbose=False):
    """Check metadata, report status, and return whether every object verified."""
    from .asset_integrity import BackupObjectMissing
    storage = _storage(backup)
    missing = 0
    with Progress('Verifying backup checksums', len(assets)) as progress, verification_reports(cache) as reports:
        for record in assets:
            try:
                object_key = storage.object_key(record['sha256'])
                if listed is not None and object_key not in listed:
                    raise BackupObjectMissing()
                report = verify_backup(record, cache, backup, listed=listed[object_key] if listed is not None else None)
            except BackupObjectMissing:
                missing += 1
                if verbose:
                    progress.message(f"MISSING {record['id']} {record['sha256']}")
            except (ValueError, RuntimeError) as exc:
                raise RuntimeError(f'{record["id"]}: {exc}') from None
            else:
                reports.append(report)
                if verbose:
                    progress.message(f"VERIFIED {record['id']} {record['sha256']}")
            progress.advance(f'{missing:,} missing')
    print(f'Backup status: {len(assets) - missing}/{len(assets)} verified; {missing} not found.')
    return missing == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--verify', action='store_true', help='Check backup checksum metadata without downloading')
    mode.add_argument('--delete', metavar='SHA256', action='append',
                      help='Preview and confirm deletion of an exact historical object (repeatable)')
    mode.add_argument('--audit-cache', action='store_true',
                      help='Report local originals outside retained Git history')
    mode.add_argument('--prune-unused', action='store_true',
                      help='Preview S3 objects outside retained Git history')
    mode.add_argument('--archive', metavar='FILE', type=Path, nargs='+',
                      help='Preserve exact local research files without adding Pages dependencies')
    mode.add_argument('--restore-research', metavar='SHA256',
                      help='Restore one research backup to the local checksum cache')
    parser.add_argument('--source-url', metavar='HTTPS_URL', help='Source for a single archived file')
    parser.add_argument('--recipe', help='Trusted recipe for regenerating one derived research asset')
    parser.add_argument('--backup-approved', action='store_true',
                        help='Mark a single source file eligible for private backup after rights review')
    parser.add_argument('--generated',action='store_true',help='Sync or verify only the approved generated products')
    parser.add_argument('--research', action='store_true',
                        help='Sync or verify only explicitly approved research files')
    parser.add_argument('--apply', action='store_true',
                        help='Confirm and delete recoverable objects found by --prune-unused')
    parser.add_argument('-v', '--verbose', action='store_true', help='Show per-asset backup details')
    args = parser.parse_args()
    if args.generated and (args.research or args.archive or args.restore_research or args.delete or args.audit_cache or args.prune_unused):
        parser.error('--generated is only for sync or --verify')
    if args.apply and not args.prune_unused:
        parser.error('--apply requires --prune-unused')
    if (args.source_url or args.backup_approved or args.recipe) and (not args.archive or len(args.archive) != 1):
        parser.error('--source-url, --backup-approved and --recipe require one --archive file')
    if args.research and (args.archive or args.restore_research or args.delete or args.audit_cache or args.prune_unused):
        parser.error('--research is only for sync or --verify')
    try:
        from . import asset_research
        if args.archive:
            for path in args.archive:
                sha, size = asset_research.archive_file(path, DEFAULT_CACHE, source_url=args.source_url,
                                                        backup_approved=args.backup_approved, recipe=args.recipe)
                print(f'Archived {path.name} ({size:,} bytes): {sha}', flush=True)
            return
        if args.audit_cache:
            from .asset_cleanup import cache_inventory, candidates, protected_hashes
            current, protected = protected_hashes(ROOT)
            protected.update(row['sha256'] for row in asset_research.research_records(DEFAULT_CACHE))
            candidates(cache_inventory(DEFAULT_CACHE), current, protected)
            return
        assets = [] if args.restore_research else (
            asset_research.backup_records(DEFAULT_CACHE) if args.research else records(DEFAULT_MANIFEST)
        )
        from .generated import inventory
        if args.generated:
            assets = list({row['sha256']:row for row in inventory(ROOT)}.values())
        if args.research and not assets:
            print('No research originals approved for backup.')
            return
        backup = configured_destination()
        if not backup:
            raise ValueError('No backup configured. Run ./scripts/asset_setup.py first.')
        if args.restore_research:
            sha = hash_value(args.restore_research)
            path = asset_research.restore_original(DEFAULT_CACHE, _storage(backup), sha)
            print(f'Research original available locally: {path}')
            return
        print(f'Storage destination: {backup}' + (' (research prefix)' if args.research else ''), flush=True)
        if args.delete:
            protected = {x['sha256'] for x in assets + inventory(ROOT)}
            protected.update(row['sha256'] for row in asset_research.research_records(DEFAULT_CACHE))
            prune(args.delete, protected, backup)
            return
        storage = _storage(backup)
        if args.research:
            storage = backup = asset_research.research_storage(storage)
        if args.prune_unused:
            from .asset_cleanup import candidates, protected_hashes, s3_inventory
            if storage.provider != 's3':
                raise ValueError('Batch cleanup requires an AWS S3 backup.')
            current, protected = protected_hashes(ROOT)
            unused = candidates(s3_inventory(storage), current, protected)
            if args.apply and unused:
                recoverable = [sha for sha in unused if verified(DEFAULT_CACHE / key(sha), sha)]
                if len(recoverable) != len(unused):
                    print(f'Keeping {len(unused) - len(recoverable)} objects without a verified local original.')
                if recoverable:
                    def recheck(hashes):
                        _, retained = protected_hashes(ROOT)
                        if retained.intersection(hashes) or any(
                            not verified(DEFAULT_CACHE / key(sha), sha) for sha in hashes
                        ):
                            raise ValueError('Retained manifests or local originals changed; rerun the preview.')
                    prune(recoverable, protected, backup, recheck=recheck)
            return
        if args.verify:
            listed = list_manifest_metadata(storage,assets)
            if not verify_assets(assets, DEFAULT_CACHE, backup, listed=listed, verbose=args.verbose):
                raise SystemExit(1)
            return
        missing = []
        with Progress('Checking local originals by SHA-256', len(assets)) as progress:
            for record in assets:
                sha = record['sha256']
                if not verified(DEFAULT_CACHE / key(sha), sha):
                    missing.append(record['id'])
                progress.advance()
        if missing:
            repair = 'Restore or rearchive the research originals.' if args.research else 'Run ./scripts/asset_fetch.py --build-only first.'
            raise ValueError(f'{len(missing)} local originals are missing or corrupt. {repair}'
                             + (' Assets: ' + ', '.join(missing) if args.verbose else ''))
        listed = list_manifest_metadata(storage,assets)
        checked = uploaded = verified_by_listing = 0
        with (Progress('Checking and syncing backup originals', len(assets)) as progress,
              verification_reports(DEFAULT_CACHE) as reports):
            for record in assets:
                sha = record['sha256']
                object_key = storage.object_key(sha)
                if listed is not None and object_key in listed:
                    report = verify_backup(record, DEFAULT_CACHE, backup, listed=listed[object_key])
                    checked += 1
                    from_listing = report.get('metadata_source') == 'list-objects-v2'
                    verified_by_listing += from_listing
                    if args.verbose:
                        method = 'LIST' if from_listing else 'HEAD'
                        progress.message(f"ALREADY PRESENT {record['id']} {sha} ({method})")
                else:
                    path = DEFAULT_CACHE / key(sha)
                    filename = record['id'] if args.research else (
                        unquote(urlsplit(record.get('url', '')).path.rsplit('/', 1)[-1]) or record['id']
                    )
                    filename = ''.join(c if c.isprintable() else '?' for c in filename)
                    action = 'Uploading' if listed is not None else 'Checking or uploading'
                    progress.message(f'{action} {filename} ({path.stat().st_size:,} bytes)')
                    report = upload(path, sha, backup)
                    if report['uploaded']:
                        uploaded += 1
                    else:
                        checked += 1
                    if args.verbose:
                        outcome = 'UPLOADED' if report['uploaded'] else 'ALREADY PRESENT'
                        progress.message(f"{outcome} {record['id']} {sha}")
                reports.append(report)
                progress.advance(f'{checked:,} existing ({verified_by_listing:,} via LIST), '
                                 f'{uploaded:,} uploaded')
        print(f'Backup status: {len(assets)}/{len(assets)} verified. No unreferenced files deleted.')
    except (ValueError, RuntimeError, OSError) as exc:
        parser.exit(1, f'ERROR: {exc}\n')


if __name__ == '__main__':
    main()
