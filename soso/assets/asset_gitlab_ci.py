"""Restore S3 originals for GitLab Pages and cache only verified ciphertext."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

import boto3
from botocore import UNSIGNED
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import asset_ci_cache, asset_fetch, asset_sync


ENCRYPTED = Path('build/soso-encrypted-originals')


def with_aws_credentials(role, region, token, module, *args):
    if (not re.fullmatch(r'arn:aws:iam::[0-9]{12}:role/soso-asset-read-[0-9a-f]{16}', role)
            or not re.fullmatch(r'[a-z]{2}-[a-z]+-[0-9]', region) or not token):
        raise ValueError('GitLab OIDC credentials or S3 region are missing or invalid. Run asset setup.')
    print('Obtaining short-lived AWS credentials for GitLab asset access.', flush=True)
    try:
        sts = boto3.client('sts', region_name=region, config=Config(
            signature_version=UNSIGNED, ignore_configured_endpoint_urls=True,
            connect_timeout=15, read_timeout=45))
        credentials = sts.assume_role_with_web_identity(
            RoleArn=role, RoleSessionName='soso-gitlab-pages', WebIdentityToken=token,
            DurationSeconds=900)['Credentials']
    except (BotoCoreError, ClientError, KeyError):
        raise ValueError('AWS did not issue GitLab OIDC credentials. Check protected main, role trust, and configured variables.') from None
    env = {name: value for name, value in os.environ.items()
           if not name.startswith('AWS_') and name not in {'SOSO_GITLAB_OIDC_TOKEN', 'SOSO_ASSET_CACHE_KEY'}}
    env.update(AWS_DEFAULT_REGION=region, AWS_ACCESS_KEY_ID=credentials['AccessKeyId'],
               AWS_SECRET_ACCESS_KEY=credentials['SecretAccessKey'], AWS_SESSION_TOKEN=credentials['SessionToken'],
               AWS_IGNORE_CONFIGURED_ENDPOINT_URLS='true')
    subprocess.run([sys.executable, '-m', module, *args], env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='verify S3 object metadata during a web pipeline')
    args = parser.parse_args()
    try:
        if not asset_fetch.trusted_gitlab_pipeline(manual=args.verify):
            if args.verify:
                raise ValueError('GitLab backup verification requires a web pipeline on protected main.')
            raise ValueError('GitLab asset restore requires a push or web pipeline on protected main.')
        token = os.environ.pop('SOSO_GITLAB_OIDC_TOKEN', '')
        key = os.environ.pop('SOSO_ASSET_CACHE_KEY', '')
        role, region = os.environ.get('SOSO_AWS_ROLE_ARN', ''), os.environ.get('SOSO_AWS_REGION', '')
        if args.verify:
            asset_fetch.ci_backup_destination(manual=True)
            with_aws_credentials(role, region, token, 'soso.assets.asset_sync_ci')
            return 0
        from .inventory import release
        from .inventory import publication_scope
        rows = release(asset_sync.ROOT,selected=publication_scope(asset_sync.ROOT))
        originals = asset_sync.DEFAULT_CACHE
        restored = 0
        cipher = AESGCM(asset_ci_cache.key_bytes(key)) if key else None
        if cipher is not None:
            if ENCRYPTED.parent.is_symlink() or ENCRYPTED.is_symlink():
                raise ValueError('Encrypted asset cache path must not be a symlink.')
            restored, rejected = asset_ci_cache.restore(cipher, rows, originals, ENCRYPTED)
            print(f'Encrypted asset cache restored {restored:,}/{len(rows):,} originals ({rejected:,} rejected).', flush=True)
        if restored != len(rows):
            asset_fetch.ci_backup_destination()
            with_aws_credentials(role, region, token, 'soso.assets.asset_fetch', '--ci-backup')
            if cipher is not None:
                asset_ci_cache.seal(cipher, rows, originals, ENCRYPTED)
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
