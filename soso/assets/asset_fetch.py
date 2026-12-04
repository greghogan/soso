"""Fetch exact build or research originals into the local checksum cache."""
import argparse
import json
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import math
import os
from pathlib import Path
import random
import sys
import tempfile
import time
import urllib.error
from urllib.parse import urlsplit
import urllib.request

from soso.progress import Progress
from . import asset_storage, asset_sync

USER_AGENT = 'SOSO-asset-fetch/1.0'
BACKOFF = (10, 60)
MAX_RETRY_AFTER = 300
RETRYABLE = {408, 429, 500, 502, 503, 504}


def retry_delay(error, attempt):
    value = error.headers.get('Retry-After') if isinstance(error, urllib.error.HTTPError) and error.headers else None
    if value:
        try:
            delay = float(value)
        except ValueError:
            try:
                date = parsedate_to_datetime(value)
                delay = max(0, (date - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                delay = math.nan
        if delay > MAX_RETRY_AFTER:
            return None  # Don't retry before the source allows it.
        if math.isfinite(delay) and delay >= 0:
            return delay
    return BACKOFF[attempt] * random.uniform(0.8, 1.2)


class PublicSources:
    """Pace requests by service and stop hitting a provider that is still throttling."""
    def __init__(self):
        self.last_request = {}
        self.paused = set()

    def download(self, url, candidate):
        host = urlsplit(url).hostname or ''
        service = 'wikimedia.org' if host.endswith('.wikimedia.org') else host
        if service in self.paused:
            raise ValueError(f'{service} paused after rate limiting earlier in this run')
        req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
        for attempt in range(len(BACKOFF) + 1):
            remaining = self.last_request.get(service, -math.inf) + 1 - time.monotonic()
            if remaining > 0:
                time.sleep(remaining)
            self.last_request[service] = time.monotonic()
            try:
                with urllib.request.urlopen(req, timeout=60) as response, candidate.open('wb') as output:
                    if not response.url.startswith('https://'):
                        raise ValueError('Non-HTTPS redirect rejected')
                    size = 0
                    for block in iter(lambda: response.read(1024 * 1024), b''):
                        size += len(block)
                        if size > 256 * 1024 * 1024:
                            raise ValueError('Source exceeds 256 MiB limit')
                        output.write(block)
                return
            except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
                status = error.code if isinstance(error, urllib.error.HTTPError) else None
                if status is not None and status not in RETRYABLE:
                    raise
                if attempt == len(BACKOFF):
                    if status == 429 or (status is not None and error.headers and error.headers.get('Retry-After')):
                        self.paused.add(service)
                    raise
                delay = retry_delay(error, attempt)
                if delay is None:
                    self.paused.add(service)
                    raise
                print(f'{service}: retrying in {delay:.1f}s ({error})', file=sys.stderr)
                time.sleep(delay)


def fetch(record, cache, sources, resolve_backup=None):
    sha = record['sha256']
    target = cache / asset_sync.key(sha)
    if not target.parent.resolve().is_relative_to(cache.resolve()):
        raise ValueError('Refusing cache path that escapes through a symlink')
    if asset_sync.verified(target, sha):
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    errors = []
    with tempfile.TemporaryDirectory(prefix='.fetch-', dir=target.parent) as tmp:
        candidate = Path(tmp) / 'original'
        if sources is not None:
            try:
                sources.download(record['url'], candidate)
                if not asset_sync.verified(candidate, sha):
                    raise ValueError('Public source changed: SHA-256 mismatch')
                candidate.replace(target)
                return target
            except (OSError, ValueError) as exc:
                errors.append(f'public source: {exc}')
        if resolve_backup:
            try:
                backup = resolve_backup()
            except (ValueError, OSError) as exc:
                errors.append(f'backup configuration: {exc}')
                backup = None
        else:
            backup = None
        if backup:
            # Avoid ever accepting bytes left by the preceding public attempt.
            candidate.unlink(missing_ok=True)
            if sources is not None:
                print(f"{record['id']}: trying private backup; request and egress charges may apply.", file=sys.stderr)
            try:
                asset_storage.parse(backup).download(sha,candidate,aws=asset_sync.aws)
                candidate.replace(target)
                return target
            except Exception as exc:
                errors.append(f'backup: {exc}')
    raise RuntimeError(f"{record['id']} ({sha}): " + '; '.join(errors))


def ci_backup_destination(*, manual=False):
    github_event = os.environ.get('GITHUB_EVENT_NAME')
    github = (os.environ.get('GITHUB_ACTIONS') == 'true'
              and os.environ.get('GITHUB_REF') == 'refs/heads/main'
              and (github_event == 'workflow_dispatch' or (not manual and github_event == 'push')))
    if not github and not trusted_gitlab_pipeline(manual=manual):
        if manual:
            raise ValueError('CI backup verification is restricted to manual runs on main.')
        raise ValueError('Private CI asset access is restricted to trusted main builds')
    value = os.environ.get('SOSO_ASSET_BACKUP')
    if not value or asset_storage.parse(value).provider != 's3':
        raise ValueError('Private CI asset access requires a configured S3 destination')
    return value


def trusted_gitlab_pipeline(*, manual=False):
    source = os.environ.get('CI_PIPELINE_SOURCE')
    return (os.environ.get('GITLAB_CI') == 'true'
            and os.environ.get('CI_SERVER_HOST') == 'gitlab.com'
            and os.environ.get('CI_COMMIT_BRANCH') == os.environ.get('CI_DEFAULT_BRANCH') == 'main'
            and os.environ.get('CI_COMMIT_REF_PROTECTED') == 'true'
            and (source == 'web' or (not manual and source == 'push')))


def fetch_research(cache, sources, resolve_backup, selected=None):
    from . import asset_research

    try:
        rows = asset_research.research_records(cache)
        if selected is not None:
            rows=[r for r in rows if r["sha256"] in selected]
    except (ValueError, OSError) as exc:
        return [f'Research catalog: {exc}']
    if not rows:
        return []

    missing = []
    with Progress('Recovering research originals', len(rows)) as progress:
        for row in rows:
            try:
                asset_research.recover_original(row, cache, sources, resolve_backup)
            except (OSError, ValueError) as exc:
                name = ''.join(c if c.isprintable() else '?' for c in row['id'])
                missing.append(f"{name} ({row['sha256']}): {exc}")
            progress.advance(f'{len(missing):,} missing')
    print(f'{len(rows) - len(missing):,} of {len(rows):,} research originals verified.', flush=True)
    return missing


def refresh_library():
    from .asset_library import publish_index

    index, count, missing = publish_index(asset_sync.ROOT, asset_sync.DEFAULT_CACHE, asset_sync.DEFAULT_MANIFEST)
    print(f'Asset library: {index} ({count:,} entries, {missing:,} unavailable).')


def capture_readings(root, cache, downloader):
    """Create first snapshots for explicitly registered citation recipes."""
    import json
    from . import asset_research, research_recipes

    recipes = {}
    for registry in sorted(root.glob('events/*/*/source/*source*.json')):
        if registry.name not in {'source-registry.json', 'thermodynamics-source-registry.json', 'thermodynamics-sources.json'}:
            continue
        data = json.loads(registry.read_text())
        for citation in (data.get('sources', []) if isinstance(data, dict) else data):
            if recipe := citation.get('archive_recipe'):
                url = citation['url']
                research_recipes.validate_recipe(recipe, url)
                recipes[recipe] = url
    known = {(s.get('recipe'), s.get('url')) for row in asset_research.research_records(cache)
             for s in row['sources']}
    captured = 0
    missing = []
    for recipe, url in recipes.items():
        if (recipe, url) in known:
            continue  # Bulk recovery already handles previously catalogued snapshots.
        try:
            with tempfile.TemporaryDirectory(prefix='soso-reading-') as directory:
                name = recipe.rsplit('-v', 1)[0] + '.html'
                path = Path(directory) / name
                research_recipes.make_research_asset(recipe, url, path, downloader)
                asset_research.archive_file(path, cache, source_url=url, recipe=recipe, retain_path=False)
            captured += 1
            print(f'Captured {name}', flush=True)
        except (OSError, ValueError) as exc:
            missing.append(f'{recipe}: {exc}')
    print(f'{captured} new captures; {len(recipes) - captured - len(missing)} already catalogued.')
    return missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--public-only', action='store_true', help='Never read private storage; use local and pinned public sources')
    modes.add_argument('--ci-backup', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--build-only', action='store_true',
                        help='Fetch build inputs only; skip the local research catalog')
    parser.add_argument('--index-only', action='store_true',
                        help='Refresh the private asset library without fetching')
    parser.add_argument('--capture-readings', action='store_true',
                        help='Capture new scripted citations into the private research library')
    parser.add_argument("--event",action="append",default=[])
    parser.add_argument("--year",action="append",default=[])
    parser.add_argument("--generated",action="store_true")
    parser.add_argument("--research",action="store_true")
    args = parser.parse_args()
    if args.generated and args.research or (args.generated or args.research or args.year or args.event) and (args.index_only or args.capture_readings or args.ci_backup):
        parser.error("Choose one local selection")
    if args.research and args.build_only:
        parser.error("Research recovery uses the private catalog")
    selected=None
    readings=None
    if args.research and (args.event or args.year):
        from .resources import research_scope
        readings=research_scope(asset_sync.ROOT,args.year,args.event)
    elif args.event or args.year:
        from .resources import scope
        selected=scope(asset_sync.ROOT,args.year,args.event)
        args.build_only=True
    local_run = not any(os.environ.get(var) == 'true' for var in ('CI','GITHUB_ACTIONS','GITLAB_CI'))
    if args.ci_backup:
        from .inventory import publication_scope
        selected=publication_scope(asset_sync.ROOT)
    if args.capture_readings:
        if not local_run or args.index_only or args.ci_backup or args.build_only or args.public_only:
            parser.error('--capture-readings is a standalone command for a local checkout')
        try:
            failures = capture_readings(asset_sync.ROOT, asset_sync.DEFAULT_CACHE, PublicSources())
            refresh_library()
        except (OSError, ValueError) as exc:
            parser.exit(1, f'Reading capture: {exc}\n')
        if failures:
            parser.exit(1, '\n'.join(failures) + '\n')
        return
    if args.index_only:
        if not local_run or args.ci_backup or args.build_only or args.public_only:
            parser.error('--index-only is a standalone command for a local checkout')
        try:
            refresh_library()
        except (OSError, ValueError) as exc:
            parser.exit(1, f'Asset library: {exc}\n')
        return
    try:
        rows = asset_sync.records(asset_sync.DEFAULT_MANIFEST)
        backup = ci_backup_destination() if args.ci_backup else None
    except (ValueError, OSError) as exc:
        parser.exit(1, f'ERROR: {exc}\n')
    sources = None if args.ci_backup else PublicSources()
    resolve_backup = (lambda: backup) if args.ci_backup else (None if args.public_only else asset_sync.configured_destination)
    from .generated import restore
    if selected:
        # Filter legacy paths before collapsing multiple uses of the same object.
        all_rows=json.loads(asset_sync.DEFAULT_MANIFEST.read_text())["assets"]
        wanted={row["sha256"] for row in all_rows if selected(row["legacy_path"])}
        rows=[r for r in rows if "legacy_path" not in r or r["sha256"] in wanted]
    if args.research or args.generated:
        rows=[]
    if args.generated:args.build_only=True
    generated_failure=[]
    try:
        count = 0 if args.research else restore(asset_sync.ROOT, resolve_backup,selected=selected)
    except (OSError,ValueError,RuntimeError) as exc:
        count=0
        generated_failure.append(f"Generated asset recovery failed: {exc}")
    if count:
        print(f"Verified {count} generated products in the local cache.")
    pending = rows
    if args.ci_backup:
        pending = []
        with Progress('Checking cached originals by SHA-256', len(rows)) as progress:
            for row in rows:
                if not asset_sync.verified(asset_sync.DEFAULT_CACHE / asset_sync.key(row['sha256']), row['sha256']):
                    pending.append(row)
                progress.advance()
        total_bytes = sum(row.get('checksums', {}).get('size', 0) for row in pending)
        print(f'Using {len(rows) - len(pending):,} verified local originals. '
              f'Restoring {len(pending):,} from S3 ({total_bytes / 2**20:,.0f} MiB).', flush=True)
    missing = generated_failure
    received = 0
    label = 'Restoring originals from S3' if args.ci_backup else 'Fetching and verifying originals'
    with Progress(label, len(pending)) as progress:
        for row in pending:
            try:
                # Resolve the saved endpoint only when an original actually needs private fallback.
                path = fetch(row, asset_sync.DEFAULT_CACHE, sources, resolve_backup)
                if args.ci_backup:
                    received += path.stat().st_size
            except (ValueError, RuntimeError, OSError) as exc:
                missing.append(str(exc))
                if args.ci_backup:
                    progress.message(f"Asset restore failed for {row['id']}: {exc}")
            detail = f'{len(missing):,} failed'
            if args.ci_backup:
                detail = f'{received / 2**20:,.0f} MiB verified, {detail}'
            progress.advance(detail)
    if not missing:
        print(f'{len(rows)} build originals verified.')
    if not args.build_only and not args.ci_backup and local_run:
        missing.extend(fetch_research(asset_sync.DEFAULT_CACHE, sources, resolve_backup,readings))
        try:
            refresh_library()
        except (OSError, ValueError) as exc:
            # Successful downloads remain useful even if refreshing the view fails.
            print(f'Asset library could not be refreshed: {exc}', file=sys.stderr)
            if not missing:
                parser.exit(1)

    if missing:
        hint = 'Verify that ./scripts/asset_sync.py uploaded all originals and the CI role can read them.\n' if args.ci_backup else ''
        parser.exit(1, 'Missing verified originals (no placeholders used):\n' +
                    ''.join(f'  {item}\n' for item in missing) + hint)


if __name__ == '__main__':
    main()
