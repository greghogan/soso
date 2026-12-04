"""Local research originals and opt-in backups, separate from Pages inputs."""
from dataclasses import replace
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import shutil
import tempfile
from urllib.parse import urlsplit

from .asset_sync import digest, hash_value, key, verified


def research_storage(storage):
    return replace(storage, prefix='/'.join(filter(None, (storage.prefix, 'research'))))


def catalog(cache):
    return cache.parent / 'research-catalog.json'


def research_records(cache):
    path = catalog(cache)
    if path.is_symlink():
        raise ValueError('Refusing symlinked research catalog')
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or data.get('schema') != 1 or not isinstance(data.get('assets'), list):
        raise ValueError('Unexpected research catalog format')
    for row in data['assets']:
        if not isinstance(row, dict) or not isinstance(row.get('sha256'), str):
            raise ValueError('Invalid research catalog record')
        hash_value(row['sha256'])
        if (not isinstance(row.get('id'), str) or not isinstance(row.get('checksums'), dict)
                or not isinstance(row.get('sources'), list)
                or any(not isinstance(s, dict) or not isinstance(s.get('backup_approved'), bool)
                       or (s.get('recipe') is not None and not isinstance(s['recipe'], str))
                       for s in row['sources'])):
            raise ValueError('Invalid research catalog provenance')
    return data['assets']


def _save_catalog(cache, rows):
    with tempfile.TemporaryDirectory(dir=cache.parent, prefix='.research-catalog-') as directory:
        path = Path(directory) / 'catalog.json'
        path.write_text(json.dumps({'schema': 1, 'assets': rows}, indent=2, ensure_ascii=False) + '\n')
        path.replace(catalog(cache))


def _cache_root(cache, *, create=False):
    for path in (cache.parent, cache, cache / 'sha256'):
        if path.is_symlink():
            raise ValueError('Refusing symlinked research cache path')
        if create:
            path.mkdir(exist_ok=True)
    return cache / 'sha256'


def _store(temporary, cache, sha):
    target = cache / key(sha)
    if target.parent.is_symlink():
        raise ValueError('Refusing symlinked checksum shard')
    target.parent.mkdir(exist_ok=True)
    try:
        target.hardlink_to(temporary)
    except FileExistsError:
        if not verified(target, sha):
            raise ValueError(f'Corrupt cache original: {sha}')
    return target


def archive_file(path, cache, *, source_url=None, backup_approved=False, recipe=None, retain_path=True):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Not a regular source file: {path}')
    if source_url:
        source = urlsplit(source_url)
        if source.scheme != 'https' or not source.hostname or source.username or source.password:
            raise ValueError('Provide a public HTTPS source URL, not a credential-bearing URL')
    if recipe is not None:
        from .research_recipes import validate_recipe
        validate_recipe(recipe, source_url)
    if backup_approved and not source_url:
        raise ValueError('Supply the public source URL before approving private backup')
    _cache_root(cache, create=True)
    with tempfile.TemporaryDirectory(dir=cache, prefix='.research-') as directory:
        temporary = Path(directory) / 'original'
        shutil.copyfile(path, temporary)
        from .asset_integrity import MAX_BYTES, record
        size = temporary.stat().st_size
        if size > MAX_BYTES:
            if backup_approved:
                raise ValueError('Research file exceeds the single-request backup limit')
            sha, checksums = digest(temporary), {}
        else:
            checksums = record(temporary)
            sha = checksums.pop('sha256')
        _store(temporary, cache, sha)
        lock = cache.parent / '.research-catalog.lock'
        if lock.is_symlink():
            raise ValueError('Refusing symlinked research catalog lock')
        with lock.open('a') as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            rows = research_records(cache)
            row = next((row for row in rows if row['sha256'] == sha), None)
            if row is None:
                row = {'id': path.name, 'sha256': sha, 'size': size, 'checksums': checksums, 'sources': []}
                rows.append(row)
            local_source = str(path.resolve()) if retain_path else None
            source = next((s for s in row['sources'] if s.get('local_source') == local_source and s.get('url') == source_url and s.get('recipe') == recipe), None)
            if source is None:
                source = {'name': path.name, 'local_source': local_source, 'url': source_url,
                          'archived_at': datetime.now(timezone.utc).isoformat(), 'backup_approved': False}
                if recipe:
                    source['recipe'] = recipe
                row['sources'].append(source)
            source['backup_approved'] |= backup_approved
            _save_catalog(cache, rows)
    return sha, size


def backup_records(cache):
    return [row for row in research_records(cache)
            if any(source['backup_approved'] for source in row['sources'])]


def recover_original(row, cache, public_sources, resolve_backup=None):
    """Recover catalogued bytes without modifying names, provenance or storage."""
    sha = row['sha256']
    _cache_root(cache, create=True)
    target = cache / key(sha)
    if target.parent.is_symlink() or target.is_symlink():
        raise ValueError('Refusing symlinked research cache entry')
    if verified(target, sha):
        return target
    if target.exists():
        raise ValueError('Corrupt cache entry; move it aside before retrying')

    failures = []
    with tempfile.TemporaryDirectory(dir=cache, prefix='.research-') as directory:
        candidate = Path(directory) / 'original'
        local_paths = dict.fromkeys(source.get('local_source') for source in row['sources']
                                    if isinstance(source.get('local_source'), str))
        for source_path in local_paths:
            source = Path(source_path)
            try:
                if not source.is_absolute() or source.is_symlink() or not source.is_file():
                    continue
                shutil.copyfile(source, candidate)
                if verified(candidate, sha):
                    return _store(candidate, cache, sha)
                failures.append('local original has different bytes')
            except OSError:
                failures.append('local original could not be read')
        sources = dict.fromkeys((source['url'], source.get('recipe')) for source in row['sources']
                                if isinstance(source.get('url'), str) and source['url'])
        for url, recipe in sources:
            try:
                parts = urlsplit(url)
                if parts.scheme != 'https' or not parts.hostname or parts.username or parts.password:
                    failures.append('invalid public HTTPS source')
                    continue
                candidate.unlink(missing_ok=True)
                if recipe is None:
                    public_sources.download(url, candidate)
                else:
                    from .research_recipes import make_research_asset
                    make_research_asset(recipe, url, candidate, public_sources)
                if verified(candidate, sha):
                    return _store(candidate, cache, sha)
                failures.append('recipe output has different bytes' if recipe else 'public source has different bytes')
            except (OSError, ValueError) as exc:
                code = getattr(exc, 'code', None)
                if recipe:
                    failures.append('research recipe could not run on the current source')
                else:
                    failures.append(f'public source returned HTTP {code}' if code else 'public source unavailable')

    if resolve_backup and any(s['backup_approved'] for s in row['sources']):
        from . import asset_storage
        try:
            if destination := resolve_backup():
                return restore_original(cache, asset_storage.parse(destination), sha)
            failures.append('private backup not configured')
        except Exception:
            failures.append('private backup unavailable or did not match SHA-256')
    else:
        failures.append('no approved private fallback in this run')
    raise ValueError('; '.join(dict.fromkeys(failures)))


def restore_original(cache, storage, sha):
    from . import asset_storage
    _cache_root(cache, create=True)
    target = cache / key(sha)
    if target.parent.is_symlink():
        raise ValueError('Refusing symlinked checksum shard')
    if verified(target, sha):
        return target
    if target.exists() or target.is_symlink():
        raise ValueError(f'Corrupt cache original: {sha}')
    with tempfile.TemporaryDirectory(dir=cache, prefix='.research-') as directory:
        temporary = Path(directory) / 'original'
        research_storage(storage).download(sha,temporary)
        return _store(temporary, cache, sha)
