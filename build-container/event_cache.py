"""Reuse verified event outputs from the last successful local build."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import shutil


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def records(stage, manifest):
    path = stage / 'manifests' / manifest
    return json.loads(path.read_text())['assets'] if path.is_file() else []


def input_keys(stage, events, image_id):
    """Fingerprint the staged inputs under the renderer's source paths."""
    if not image_id or not re.fullmatch(r'sha256:[0-9a-f]{64}', image_id):
        return {}

    @lru_cache(maxsize=None)
    def asset_hash(relative):
        return file_hash(stage / relative)

    def files_under(relative):
        path = stage / relative
        if path.is_file():
            return [relative]
        if path.is_dir():
            return sorted(p.relative_to(stage).as_posix() for p in path.rglob('*')
                          if p.is_file() and p.name != '.DS_Store' and '__pycache__' not in p.parts)
        return []

    shared = [*files_under('shared'), *files_under('soso'), *files_under('LICENSES'),
              *files_under('LICENSE.md'), *files_under('NOTICE')]
    # Asset setup and transfer code produces verified originals before the
    # builder starts. The originals themselves are fingerprinted below.
    common = [(path, asset_hash(path)) for path in sorted(set(shared))
              if not path.startswith('soso/assets/')]
    externals = records(stage, 'external-assets.json')
    rasters = records(stage, 'raster-masters.json')
    rights = records(stage, 'rights-inventory.json')
    keys = {}
    for event in events:
        roots = [event['path'], *event.get('build_dependencies', [])]
        root_paths = [Path(path) for path in roots] + [Path('shared')]
        dependencies = set(path for root in roots for path in files_under(root))
        for invocation in event['build']:
            if invocation[0].startswith('@root/'):
                dependencies.update(files_under(invocation[0].removeprefix('@root/')))

        def applies(path):
            return bool(path) and any(Path(path).is_relative_to(base) for base in root_paths)

        event_external = [row for row in externals if applies(row.get('legacy_path'))]
        originals = []
        for row in event_external:
            key = row['sha256']
            cached = f'assets/cache/sha256/{key[:2]}/{key}'
            originals.append((cached, asset_hash(cached) if (stage / cached).is_file() else None))
        payload = {
            'image': image_id, 'shared': common, 'event': event,
            'files': [(path, asset_hash(path)) for path in sorted(dependencies)],
            'external': sorted(event_external, key=lambda row: row['legacy_path']),
            'originals': sorted(originals),
            'raster': sorted((row for row in rasters if applies(row.get('path'))), key=lambda row: row['path']),
            'rights': sorted((row for row in rights if applies(row.get('path'))), key=lambda row: row['path']),
        }
        keys[event['path']] = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return keys


def previous_outputs(root):
    if root is None:
        return {}, {}
    try:
        report = json.loads((root / 'build-report.json').read_text())
        if report.get('status') != 'built-candidates-not-visually-approved':
            return {}, {}
        index = json.loads((root / 'output-manifest.json').read_text())['files']
        files = {row['path']: row for row in index}
        if any(not isinstance(name, str) for name in files):
            return {}, {}
        return report.get('event_builds', {}), files
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}, {}


def restore(root, stage, event, key, prior, files):
    """Check every reused file before copying any of the previous output."""
    base = event['path']
    if not key or not isinstance(prior, dict) or not isinstance(prior.get(base), dict):
        return False
    if prior[base].get('input_sha256') != key:
        return False
    required = {base + '/' + name for name in event['pdfs'] + event.get('site_assets', [])}
    required.add(base + '/web/index.html')
    paths = required | {name for name in files if name.startswith(base + '/web/')}
    root_path = root.resolve()
    for name in sorted(paths):
        path = Path(name)
        if '..' in path.parts or path.as_posix() != name:
            return False
        record = files.get(name, {})
        original = root / name
        if (not original.is_file() or original.is_symlink()
                or not original.resolve().is_relative_to(root_path)
                or original.stat().st_size != record.get('bytes')
                or file_hash(original) != record.get('sha256')):
            return False
    for name in sorted(paths):
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, target)
    return True
