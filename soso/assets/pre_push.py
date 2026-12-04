"""Verify the exact asset manifest being pushed to origin/main."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

from soso.progress import Progress
from . import asset_aws, asset_integrity, asset_storage, asset_sync


def verify_s3(assets, storage):
    """Check listed MD5s for our single-part SSE-S3 uploads; HEAD only exceptions."""
    from botocore.exceptions import BotoCoreError, ClientError

    print('Verifying stored originals...', flush=True)
    sdk = asset_aws.client() if assets else None
    listed = asset_sync.list_manifest_metadata(storage, assets, sdk=sdk)
    missing = []
    fallback = []
    for asset in assets:
        sha = asset['sha256']
        expected = asset.get('checksums', {})
        size = expected.get('size') if isinstance(expected, dict) else None
        if type(size) is not int or not 0 <= size <= asset_integrity.MAX_BYTES:
            raise ValueError(f"{asset['id']}: invalid manifest size")
        key = storage.object_key(sha)
        if listed is not None and key not in listed:
            missing.append(asset['id'])
            continue
        entry = listed[key] if listed is not None else None
        if asset_integrity.s3_listed_verification(storage, sha, expected, entry) is not None:
            continue
        fallback.append((asset['id'], sha, size))

    def verify_checksum(item):
        name, sha, size = item
        try:
            asset_integrity.s3_verify(storage, sha, {'sha256': sha, 'size': size}, sdk, require_sha256=True)
        except ClientError as exc:
            if exc.response.get('Error', {}).get('Code') in {'NoSuchKey', 'NotFound', '404'}:
                return name
            raise RuntimeError(f'{name}: {asset_integrity.s3_service_error(exc, "s3")}') from None
        except BotoCoreError as exc:
            raise RuntimeError(f'{name}: {asset_integrity.s3_service_error(exc, "s3")}') from None
        except ValueError as exc:
            raise RuntimeError(f'{name}: {exc}') from None
        return None

    if fallback:
        with (Progress('Checking S3 object checksums', len(fallback)) as progress,
              ThreadPoolExecutor(max_workers=min(8, len(fallback))) as pool):
            missing.extend(name for name in progress.track(pool.map(verify_checksum, fallback)) if name is not None)
    print(f'Backup status: {len(assets) - len(missing)}/{len(assets)} verified; {len(missing)} not found.')
    if missing:
        print('Missing: ' + ', '.join(missing), file=sys.stderr)
    return not missing


def main(commit):
    try:
        from .inventory import release
        def read(path):
            return subprocess.check_output(['git', 'show', f'{commit}:{path}'], text=True)
        assets = release(asset_sync.ROOT, read=read)
        backup = asset_sync.configured_destination()
        if not backup:
            raise ValueError('No storage configured. Run ./scripts/asset_setup.py first.')
        print(f'Checking assets for origin/main ({commit[:12]}) in {backup}.', flush=True)
        storage = asset_storage.parse(backup)
        complete = (verify_s3(assets, storage) if storage.provider == 's3'
                    else asset_sync.verify_assets(assets, asset_sync.DEFAULT_CACHE, backup))
        if complete:
            return 0
        print('Push blocked: originals are missing. Run ./scripts/asset_sync.py for originals or ./scripts/soso assets sync --generated for approved exports in this commit, then retry.',
              file=sys.stderr)
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError, RuntimeError, OSError) as exc:
        print(f'Push blocked: could not verify release assets: {exc}', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
