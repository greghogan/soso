"""Read-only CI backup verification using exact object keys."""
import sys

from . import asset_sync
from .asset_fetch import ci_backup_destination


def main():
    try:
        backup = ci_backup_destination(manual=True)
        print(f'Storage destination: {backup}')
        assets = asset_sync.records(asset_sync.DEFAULT_MANIFEST)
        return 0 if asset_sync.verify_assets(assets, asset_sync.DEFAULT_CACHE, backup) else 1
    except (ValueError, RuntimeError, OSError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
