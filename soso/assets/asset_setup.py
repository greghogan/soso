"""Guided private asset storage setup for S3, Google Cloud Storage, and Azure Blob Storage."""
from __future__ import annotations

from .asset_prompts import text as prompt_text

import argparse
import hashlib
import json
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from .asset_cache_setup import setup_cache_key, validate_repository
from .asset_pages import github_pages, origin
from .asset_storage import prompt_prefix

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / 'assets/setup'

from .s3_setup import (ISSUER as ISSUER, POLICY_NAME, bucket_has_expiration as bucket_has_expiration,
                       verify, bucket_exists as bucket_exists, bucket_setup)
DOCS = (
    'https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws',
    'https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html',
    'https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes-enforce.html',
)


from .storage_config import (
    configuration as configuration,
    policies as policies,
    provider_module as provider_module,
    diagnostic_binding as diagnostic_binding,
    diagnostic_matches as diagnostic_matches,
    validate_storage_config as validate_storage_config,
    save_storage_config as save_storage_config,
    load_storage_config as load_storage_config,
)

def command(*args):
    return shlex.join(str(x) for x in args)


def plan(c, output, bucket_ready=False):
    output.mkdir(parents=True, exist_ok=True)
    for name, document in {**policies(c), 'config.json': c}.items():
        (output / name).write_text(json.dumps(document, indent=2) + '\n')
    arn = f"arn:aws:iam::{c['account']}:role/{c['role']}"
    print('PLAN ONLY. No AWS or GitHub changes were made. Review each permission before applying.')
    print(f'Files: {output}\nPrivate originals: s3://{c["backup"]}/sha256/ab/<sha256>')
    if bucket_ready:
        print('Bucket settings were checked in this run; no bucket creation or configuration commands are needed.')
        print('Using the workflow subject supplied above; IAM trust must match it exactly.')
    else:
        print('\n1. Verify your AWS identity and review the bucket settings.')
        print(command('aws', 'sts', 'get-caller-identity'))
        print(f'Expected AWS account: {c["account"]}. Stop if it differs. Use a dedicated private bucket or an approved existing bucket.')
        print('In S3 verify all four Block Public Access settings enabled; Object Ownership = Bucket owner enforced; default encryption = SSE-S3 (AES256). New buckets default to versioning OFF to avoid retained-version costs. Conditional hash-key writes prevent normal overwrites, but without versioning deletion cannot be recovered through S3 versions. Keep an independent backup. Existing versioning is never changed.')
        print('For a NEW dedicated bucket only, review and manually run the following. Storage/versioning costs apply. Do not run create-bucket on an existing bucket or change shared settings without review:')
        create = ['aws', 's3api', 'create-bucket', '--bucket', c['bucket'], '--region', c['region'], '--object-ownership', 'BucketOwnerEnforced']
        if c['region'] != 'us-east-1':
            create += ['--create-bucket-configuration', 'LocationConstraint=' + c['region']]
        print(command(*create))
        owner = ['--bucket', c['bucket'], '--expected-bucket-owner', c['account']]
        print(command('aws', 's3api', 'put-public-access-block', *owner, '--public-access-block-configuration', 'BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true'))
        encryption = json.dumps({'Rules': [{'ApplyServerSideEncryptionByDefault': {'SSEAlgorithm': 'AES256'}}]})
        print(command('aws', 's3api', 'put-bucket-encryption', *owner, '--server-side-encryption-configuration', encryption))
        print('\n2. Check the actual OIDC subject format for your repository. Repositories created after July 15, 2026 may include immutable owner/repository IDs.')
        print(command('gh', 'api', f'repos/{c["repo"]}', '--jq', '{owner_id: .owner.id, repository_id: .id}'))
        print(command('gh', 'api', f'repos/{c["repo"]}/actions/oidc/customization/sub'))
        print('IDs and customization settings alone do not prove the emitted subject. BLOCKING MANUAL CHECK: inspect ONLY the sub and aud claims of a token from a trusted branch workflow; never print or save the token. Match them exactly before enabling AWS access. Legacy, immutable, and custom formats differ.')
        print(f'Expected sub: {c["subject"]}')
        if c['environment']:
            print(f'Protect GitHub environment {c["environment"]!r}: restrict deployment branches to main (or your selected release branch), exclude pull requests, and use required reviewers if available. A subject scoped to an environment does NOT constrain its branch.')
        else:
            print(f'Trust is restricted to branch {c["branch"]!r}. Do not add a GitHub environment to the credential job without regenerating its trust subject.')
    print('\n3. In AWS IAM, reuse the GitHub OIDC provider if present; otherwise add provider https://' + ISSUER + ' with audience sts.amazonaws.com.')
    print('For a missing provider only (review before running; do not modify an existing shared provider):')
    print(command('aws', 'iam', 'create-open-id-connect-provider', '--url', 'https://' + ISSUER, '--client-id-list', 'sts.amazonaws.com'))
    print('Create a NEW dedicated role using trust.json; attach read.json as its sole inline policy named ' + POLICY_NAME + '. Do not attach managed policies. Review and approve IAM changes before applying.')
    print('Manual commands (not executed):')
    print(command('aws', 'iam', 'create-role', '--role-name', c['role'], '--assume-role-policy-document', 'file://' + str(output / 'trust.json'), '--max-session-duration', '3600'))
    print(command('aws', 'iam', 'put-role-policy', '--role-name', c['role'], '--policy-name', POLICY_NAME, '--policy-document', 'file://' + str(output / 'read.json')))
    print('CI gets GetObject only, never LIST/PUT/DELETE. upload.json is for a separate local backup identity, NOT the GitHub role. Its conditional writes cannot replace existing hash keys. Deletion requires separate, explicit authorization; never grant it to CI.')
    print('\n4. Set repository variables (configuration, not secrets). No S3 presigned URLs or AWS access keys belong in GitHub secrets:')
    print(f'Without gh, open https://github.com/{c["repo"]}/settings/variables/actions and create the variables with the values below.')
    for key, value in [('SOSO_ASSET_BACKUP', c['backup']), ('SOSO_AWS_REGION', c['region']), ('SOSO_AWS_ROLE_ARN', arn)]:
        print(command('gh', 'variable', 'set', key, '--repo', c['repo'], '--body', value))
    print('The credential job needs contents: read and id-token: write, with a pinned aws-actions/configure-aws-credentials action and short sessions. Run only on the trusted branch, never pull_request_target or untrusted fork code. Keep credentials out of Docker builds and artifacts.')
    print('\n5. Run the read-only verification below using your setup administrator identity. AccessDenied means UNVERIFIED, not success:')
    print(command('uv', 'run', '--locked', ROOT / 'scripts/asset_setup.py', '--check-storage', '--output', output))
    print('Verify uploaded objects using service metadata/checksums, without downloading them. Local checks do NOT prove live OIDC federation or absence of all bucket-policy grants. Byte-for-byte restore testing is a separate optional operation, not part of setup.')
    print('\nOfficial references:\n' + '\n'.join(DOCS))


from .asset_aws import AWSCommandError, request as aws, region_default


def discover_text(arguments):
    """Best-effort non-mutating configuration discovery, never echo CLI errors."""
    if arguments == ['aws', 'configure', 'get', 'region']:
        return region_default()
    try:
        result = subprocess.run(arguments, text=True, capture_output=True, timeout=30)
        return result.stdout.strip() if result.returncode == 0 else ''
    except (OSError, subprocess.TimeoutExpired):
        return ''


def github_repository_id(repo, discover):
    value = discover(['gh', 'api', '--hostname', 'github.com', f'repos/{repo}', '--jq', '.id'])
    return int(value) if re.fullmatch(r'[1-9][0-9]*', value) else None


def default_github_repository(discover):
    detected = discover(['gh', 'repo', 'view', '--json', 'nameWithOwner', '--jq', '.nameWithOwner'])
    return validate_repository(detected) if re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', detected) else ''


def oidc_probe_template(repo):
    """Return the trusted diagnostic workflow for this repository."""
    # No checkout, third-party action, secrets, artifacts, or cloud permissions.
    # Claims come directly from GitHub's runner endpoint, not user-supplied JWTs.
    workflow = """name: Inspect asset identity
on:
  workflow_dispatch:
permissions: {}
jobs:
  inspect:
    if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    permissions:
      id-token: write
    steps:
      - name: Show identity only (no cloud access)
        env:
          EXPECTED_REPOSITORY: REPOSITORY_PLACEHOLDER
        shell: bash
        run: |
          node <<'JS'
          (async () => {
            const url = new URL(process.env.ACTIONS_ID_TOKEN_REQUEST_URL);
            url.searchParams.set('audience', 'sts.amazonaws.com');
            const response = await fetch(url, {headers: {
              Authorization: `Bearer ${process.env.ACTIONS_ID_TOKEN_REQUEST_TOKEN}`
            }});
            if (!response.ok) throw new Error('GitHub identity request failed');
            const {value} = await response.json();
            if (typeof value !== 'string') throw new Error('Missing identity token');
            const claims = JSON.parse(Buffer.from(value.split('.')[1], 'base64url'));
            if (claims.iss !== 'https://token.actions.githubusercontent.com' ||
                claims.aud !== 'sts.amazonaws.com' ||
                claims.repository !== process.env.EXPECTED_REPOSITORY ||
                claims.ref !== 'refs/heads/main' ||
                claims.event_name !== 'workflow_dispatch') {
              throw new Error('Unexpected workflow identity');
            }
            console.log('Verified workflow context. Copy only the subject below:');
            console.log(JSON.stringify({sub: claims.sub, aud: claims.aud}));
          })().catch(() => { console.error('Identity inspection failed; no token logged.'); process.exit(1); });
          JS
"""
    return workflow.replace('REPOSITORY_PLACEHOLDER', repo)


def generated_oidc_probe(content):
    match = re.search(rb'(?m)^          EXPECTED_REPOSITORY: ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)$', content)
    return bool(match and content == oidc_probe_template(match[1].decode()).encode())


def setup_oidc_probe(repo, output):
    existing = output / 'inspect-asset-identity.yml'
    if existing.is_file() and not existing.is_symlink():
        old = existing.read_bytes()
        if old != oidc_probe_template(repo).encode() and generated_oidc_probe(old):
            output = output / 'github' / repo
    return prepare_oidc_probe(repo, output)


def prepare_oidc_probe(repo, output):
    """Write a diagnostic only; never install/run it or infer an IAM subject."""
    output.mkdir(parents=True, exist_ok=True)
    path = output / 'inspect-asset-identity.yml'
    expected = oidc_probe_template(repo)
    if path.is_symlink():
        raise ValueError(f'Diagnostic is a symbolic link: {path}; not changed or installed.')
    if path.exists():
        if path.read_text() != expected:
            raise ValueError(f'Existing diagnostic differs from the current template for {repo}: {path}. It was preserved. Review and move it aside, then retry; do not run it as the new diagnostic.')
        print(f'Reusing diagnostic for {repo}: {path}')
    else:
        path.write_text(expected)
        print(f'Saved diagnostic for {repo}: {path}')
    return path


def check_local_oidc_probe(path, root):
    """Respect an existing workflow without adding an untracked checkout file."""
    directory = root
    for component in ('.github', 'workflows'):
        directory /= component
        if directory.is_symlink():
            raise ValueError(f'Workflow directory is a symbolic link: {directory}; setup stopped.')
    target = directory / 'inspect-asset-identity.yml'
    if target.is_symlink() or (target.exists() and (
            not target.is_file() or not (
                target.read_bytes() == path.read_bytes() or generated_oidc_probe(target.read_bytes())))):
        raise ValueError(f'Local diagnostic differs or is unsafe: {target}. It was not overwritten; review it before continuing.')


def guide_oidc_probe(repo, output, ask, on_dispatch):
    from .asset_diagnostic_git import publish
    from .asset_diagnostic_run import preflight, run
    print()
    preflight(repo)
    print('Workflow identity diagnostic')
    path = setup_oidc_probe(repo, output)
    check_local_oidc_probe(path, ROOT)
    commit = publish(ROOT, repo, path, ask, generated_probe=generated_oidc_probe)
    return run(repo, commit, on_dispatch=on_dispatch) if commit else None


def guide_license_bootstrap(repo, bootstrap, ask, manual):
    from .asset_diagnostic_git import publish_license
    from .asset_diagnostic_run import license_subject, preflight, public_document
    print('\nLicense-only setup')
    if not manual:
        preflight(repo)
    if not publish_license(ROOT, repo, bootstrap, ask):
        print('License push declined.')
        return None
    subject = license_subject(repo, public_document) if manual else license_subject(repo)
    print('GitHub confirms the main-branch OIDC subject.')
    return subject


def guided_setup(backup, output, run=aws, ask=input, discover=discover_text, saved=None, dry_run=False):
    if not sys.stdin.isatty():
        raise ValueError('Guided setup requires an interactive terminal.')
    print('\nChecking AWS identity...', flush=True)
    try:
        account = run('sts', 'get-caller-identity').get('Account')
    except AWSCommandError as error:
        if error.code in ('CredentialsUnavailable', 'ExpiredToken', 'ExpiredTokenException',
                          'InvalidClientTokenId', 'UnrecognizedClientException', 'AuthFailure'):
            raise ValueError('AWS authentication failed. Refresh credentials for your selected AWS profile, then retry. If it uses SSO, run aws sso login --profile PROFILE.') from None
        raise
    if not account or not re.fullmatch(r'\d{12}', account):
        raise ValueError('AWS returned no valid account ID; identity could not be verified.')
    print(f'AWS account {account}.')
    saved = saved or {}
    same_destination = saved.get('backup', '').removeprefix('s3://').rstrip('/') == backup.removeprefix('s3://').rstrip('/')
    if same_destination and saved.get('account') != account:
        raise ValueError('Current AWS account does not match saved destination; no changes made.')
    def prompt(label, default=''):
        return prompt_text(ask, label, default)
    # Validate the destination before any bucket calls; the provisional region
    # is never used for creation or saved as detected evidence.
    bucket_args = argparse.Namespace(backup=backup, account=account, repo='local/storage', region='us-east-1',
                                    role='soso-asset-read', subject='')
    if same_destination:
        for field in ('repo', 'role', 'subject'):
            setattr(bucket_args, field, saved[field])
    adopted = False
    while True:
        c = configuration(bucket_args, require_subject=False)
        owner = ['--bucket', c['bucket'], '--expected-bucket-owner', account]
        print(f'Checking S3 bucket {c["bucket"]}...', flush=True)
        try:
            exists = bucket_exists(owner, run)
        except AWSCommandError:
            print('Could not verify the bucket or its owner with the current AWS credentials.')
        else:
            if not exists:
                mode = 'new'
                break
            try:
                location = run('s3api', 'get-bucket-location', *owner)
                if 'LocationConstraint' not in location:
                    raise ValueError('Missing bucket region in AWS response.')
                region = location['LocationConstraint']
                region = 'us-east-1' if region is None else {'EU': 'eu-west-1'}.get(region, region)
                if not isinstance(region, str) or not re.fullmatch(r'[a-z]{2}-[a-z]+-\d', region):
                    raise ValueError('Unrecognized bucket region.')
            except (AWSCommandError, ValueError):
                print('Could not verify the bucket region.')
            else:
                bucket_args.region = region
                c = configuration(bucket_args, require_subject=False)
                print(f'Checking bucket settings in {region}...', flush=True)
                # This verifies emptiness (including old versions), not just access.
                require_empty = not (same_destination and saved.get('initialized') is True and c['backup'] == saved['backup'] and c['region'] == saved.get('region'))
                result = bucket_setup(c, 'existing', run=run, confirm=ask, require_empty=require_empty)
                if result:
                    return result
                adopted = True
                mode = 'existing'
                break
        replacement = ask('Another bucket name (blank to stop): ').strip()
        if not replacement:
            print('Stopped; no bucket changes made.')
            return 1
        if '/' in replacement:
            raise ValueError('Enter a bucket name only; the selected prefix is unchanged.')
        bucket_args.backup = replacement + ('/' + c['prefix'] if c['prefix'] else '')
    if mode == 'new':
        print('Bucket not found.')
        bucket_args.region = prompt('AWS region', saved.get('region', '') if same_destination else discover(['aws', 'configure', 'get', 'region']))
        c = configuration(bucket_args, require_subject=False)
        mode = prompt('Bucket action: create or skip', 'skip')
        if mode not in ('create', 'skip'):
            raise ValueError('Choose create or skip; no bucket changes made.')
        if mode == 'create' and dry_run:
            print(f'Dry run: would create private bucket {c["bucket"]} in {c["region"]}, with public access blocked, ACLs disabled, SSE-S3 encryption, and versioning off.')
        elif mode == 'create':
            result = bucket_setup(c, mode, run=run, confirm=ask)
            if result:
                return result
    c['initialized'] = adopted or mode == 'create'
    if saved and diagnostic_matches(saved.get('diagnostic'), c):
        c['diagnostic'] = saved['diagnostic']
    if not dry_run:
        output.mkdir(parents=True, exist_ok=True)
        save_storage_config({**c, 'provider': 's3'}, output)
        print('Saved storage settings.')
    return github_access(c, output, ask=ask, discover=discover, run=run,
                         **({'dry_run': True} if dry_run else {}))


def github_access(c, output, ask=input, discover=discover_text, run=aws, dry_run=False):
    def prompt(label, default=''):
        return prompt_text(ask, label, default)
    remote = origin(ROOT, discover)
    if remote and remote[0] == 'gitlab.com':
        return gitlab_access(c, remote[1], ask, dry_run)
    print('\nGitHub Actions access')
    default_repo = remote[1] if remote else (c['repo'] if c['repo'] != 'local/storage' else default_github_repository(discover))
    has_gh = shutil.which('gh') is not None
    recorded = re.search(r'@(\d+):ref:refs/heads/', c.get('subject', ''))
    saved_id = (c.get('diagnostic') or {}).get('repository_id') or (int(recorded[1]) if recorded else None)
    current_id = github_repository_id(default_repo, discover) if has_gh and default_repo == c['repo'] and saved_id else None
    recreated = current_id is not None and current_id != saved_id
    if recreated:
        print('GitHub repository ID changed. Checking the new workflow identity.')
    if default_repo == c['repo'] and not recreated:
        if detect_github_access(c, run=run, discover=discover) is True:
            if not dry_run:
                setup_cache_key(c['repo'], ask=ask)
            return 0
    saved_run = c.get('diagnostic')
    print('1. Set up GitHub access')
    print('2. Generate IAM templates from a workflow identity')
    print('3. Skip GitHub access')
    print('4. Set up the encrypted Pages cache only')
    if not has_gh:
        print('GitHub CLI unavailable. Option 1 uses browser setup.')
    access = ask('Choice [1]: ').strip() or '1'
    if access == '3':
        print('Skipped GitHub access setup.')
        return 0
    if access not in ('1', '2', '4'):
        raise ValueError('Choose 1, 2, 3, or 4.')
    repo = validate_repository(prompt('GitHub repository OWNER/REPO', default_repo))
    if access == '4':
        if dry_run:
            print(f'Dry run: would offer cache key setup for {repo}.')
        else:
            setup_cache_key(repo, ask=ask)
        return 0
    bucket_args = argparse.Namespace(**c)
    bucket_args.repo = repo
    if repo != c['repo'] or recreated:
        bucket_args.subject = ''
        saved_run = None
    resume = saved_run is not None
    state = {**configuration(bucket_args, require_subject=False),
             'provider': 's3', 'initialized': c.get('initialized', False)}
    if saved_run is not None:
        state['diagnostic'] = saved_run

    def remember(run_id):
        state['diagnostic'] = diagnostic_binding(state, run_id, github_repository_id(repo, discover))
        save_storage_config(state, output)

    manual = access == '1' and not has_gh
    bootstrap = None
    if access == '1' and not dry_run:
        from .asset_diagnostic_git import license_bootstrap
        bootstrap = license_bootstrap(ROOT, repo)
    if bootstrap is not None:
        subject = guide_license_bootstrap(repo, bootstrap, ask, manual)
        if subject is None:
            return 0
        bucket_args.subject = subject
        state.pop('diagnostic', None)
    elif manual:
        if dry_run:
            print(f'Dry run: would guide browser setup for {repo}.')
            return 0
        if not bucket_args.subject:
            path = setup_oidc_probe(repo, output)
            from .asset_diagnostic_git import publish
            check_local_oidc_probe(path, ROOT)
            if not publish(ROOT, repo, path, ask, generated_probe=generated_oidc_probe):
                print(f'You can add {path} to {repo} on main as .github/workflows/inspect-asset-identity.yml.')
            print(f'Open https://github.com/{repo}/actions and run Inspect asset identity on main.')
            bucket_args.subject = prompt('OIDC subject (sub) from the successful run, or press Enter to resume later')
        if not bucket_args.subject:
            save_storage_config(state, output)
            return 0
    elif access == '1':
        if not dry_run:
            save_storage_config(state, output)
        if dry_run and not resume:
            print(f'Dry run: would verify the workflow identity for {repo} before IAM setup.')
            return 0
        if resume:
            from .asset_diagnostic_run import DiagnosticUnavailable, recover
            try:
                subject = recover(repo, saved_run['id'], oidc_probe_template(repo).encode('utf-8'))
            except DiagnosticUnavailable as exc:
                print(f'Saved diagnostic run {saved_run["id"]} cannot be reused: {exc}')
                if dry_run:
                    print('Dry run: would offer a new workflow identity check. No changes made.')
                    return 0
                resume = False
            except ValueError as exc:
                if dry_run:
                    print(f'Dry run: saved run {saved_run["id"]} could not be verified; no retry would be attempted. {exc}')
                    return 0
                raise ValueError(f'{exc} Saved run {saved_run["id"]} was retained; no retry was attempted.') from None
        if not resume:
            subject = guide_oidc_probe(repo, output, ask, remember)
        if subject is None:
            return 0
        bucket_args.subject = subject
    if access == '2':
        print('\nIAM policy templates')
        print('Copy only the OIDC subject (sub) from your trusted workflow run. Keep the token private.')
        bucket_args.subject = prompt('GitHub workflow identity (OIDC subject)', bucket_args.subject)
    if access in ('1', '2'):
        if bucket_args.subject != c.get('subject') or recreated:
            scope = f'{bucket_args.subject}\0{bucket_args.backup}'
            bucket_args.role = 'soso-asset-read-' + hashlib.sha256(scope.encode()).hexdigest()[:16]
        planned = configuration(bucket_args)
        if access == '1' and (planned['branch'] != 'main' or planned['environment']):
            raise ValueError('This diagnostic runs on main without an environment; the subject must match that workflow.')
        if not dry_run:
            save_storage_config({**state, **planned}, output)
        if access == '1' and not manual and c.get('initialized') is True:
            from .asset_iam_setup import configure
            documents = policies(planned)
            configured = configure({**planned, 'initialized': True}, documents['trust.json'],
                                   documents['read.json'], ask=ask,
                                   **({'dry_run': True} if dry_run else {}),
                                   **({'license_only': True} if bootstrap is not None else {}))
            if configured is True and not dry_run:
                setup_cache_key(repo, ask=ask)
                if bootstrap is not None:
                    print('\nRemote main is at the license commit. Run make sync-assets, then push local main.')
        elif dry_run:
            print(f'Dry run: would prepare local IAM policy templates for {repo}; no files written.')
        else:
            plan(planned, output, bucket_ready=c.get('initialized') is True)
            if manual:
                setup_cache_key(repo, ask=ask)
    return 0


def gitlab_access(c, repo, ask, dry_run):
    from .asset_diagnostic_git import check_origin, license_bootstrap, publish_license
    from .asset_gitlab import GitLab
    from .asset_iam_setup import configure

    forge = GitLab(repo)
    print(f'\nGitLab CI access for {repo}')
    if dry_run:
        print('Dry run: would check main and offer GitLab CI access to the verified S3 bucket.')
        return 0
    if ask('Set up GitLab CI access to the S3 backup? [Y/n]: ').strip().lower() not in {'', 'y', 'yes'}:
        return 0
    if c.get('initialized') is not True:
        raise ValueError('Create or verify the S3 bucket before configuring GitLab CI access.')
    forge.project()

    def check(root, project):
        check_origin(root, project, forge.issuer)

    bootstrap = license_bootstrap(ROOT, repo, check=check)
    if bootstrap is not None and not publish_license(ROOT, repo, bootstrap, ask, check=check):
        return 0
    planned, documents = forge.binding(c)
    if configure(planned, documents['trust.json'], documents['read.json'], ask=ask, forge=forge):
        forge.setup_cache(ask)
        if bootstrap is not None:
            print('\nRemote main is at the license commit. Run make sync-assets, then push local main.')
    return 0


def check_pages(discover=discover_text, *, ask=None):
    remote = origin(ROOT, discover)
    if remote is None:
        print('UNVERIFIED: Set origin to a github.com or gitlab.com repository to check Pages.')
        return False
    host, repo = remote
    if host == 'gitlab.com':
        from .asset_gitlab import GitLab
        return GitLab(repo).check_pages()
    from .asset_diagnostic_run import public_document
    return github_pages(repo, discover, public_read=public_document, ask=ask)


def verify_github_variables(c, discover=discover_text):
    if c['repo'] == 'local/storage':
        print('UNVERIFIED: no GitHub repository has been saved.')
        return False
    variables_match = False
    raw = discover(['gh', 'variable', 'list', '--repo', c['repo'], '--json', 'name,value'])
    try:
        entries = json.loads(raw)
        if not isinstance(entries, list):
            raise ValueError()
        variables = {item['name']: item['value'] for item in entries}
        expected = {'SOSO_ASSET_BACKUP': c['backup'], 'SOSO_AWS_REGION': c['region'],
                    'SOSO_AWS_ROLE_ARN': f"arn:aws:iam::{c['account']}:role/{c['role']}"}
        variables_match = all(variables.get(k) == v for k, v in expected.items())
        if variables_match:
            print('VERIFIED: GitHub repository variables match saved storage settings.')
        else:
            print('UNVERIFIED: GitHub repository variables are missing or differ; no changes made.')
    except (ValueError, TypeError, KeyError):
        print('UNVERIFIED: GitHub repository variables could not be read; check gh access if needed.')
    return variables_match


def detect_github_access(c, run=aws, discover=discover_text):
    """Read-only observation, not proof of a live workflow or authorization."""
    print('Checking saved CI settings...', flush=True)
    variables_match = verify_github_variables(c, discover=discover)
    role_matches = False
    if c.get('subject'):
        role_matches = verify(c, run=run, show_passes=False) == 0
        if role_matches:
            print('VERIFIED: AWS role and policy match. Live CI access is unverified.')
    else:
        print('UNVERIFIED: no saved workflow subject to compare with the AWS trust policy.')
    return variables_match and role_matches


def setup_storage(output=DEFAULT_OUTPUT, ask=input, dry_run=False):
    """Collect the storage destination through the interactive wizard."""
    if not sys.stdin.isatty():
        raise ValueError('Guided setup requires an interactive terminal.')
    if dry_run:
        print('Dry run: setup will check what it can without writing files or changing cloud settings.')
    saved = load_storage_config(output)
    provider = None
    print('Choose a storage service:')
    choices = [('s3', 'Amazon S3'), ('gcs', 'Google Cloud Storage'),
               ('azure', 'Azure Blob Storage'), ('r2', 'Cloudflare R2'), ('b2', 'Backblaze B2')]
    saved_provider = (saved or {}).get('provider')
    for number, (choice, label) in enumerate(choices, 1):
        suffix = ' (saved default; press Enter)' if choice == saved_provider else ''
        print(f'{number}. {label}{suffix}')
    aliases = {'1': 's3', 's3': 's3', 'aws': 's3', '2': 'gcs', 'gcs': 'gcs',
               'gs': 'gcs', 'google': 'gcs', '3': 'azure', 'azure': 'azure', 'az': 'azure', '4': 'r2', 'r2': 'r2', '5': 'b2', 'b2': 'b2'}
    default = next((str(i) for i, (choice, _) in enumerate(choices, 1)
                    if choice == saved_provider), '')
    while provider is None:
        answer = (prompt_text(ask, 'Storage service', default) if default
                  else ask('Storage service [1/2/3/4/5]: '))
        provider = aliases.get(answer.strip().lower())
        if provider is None:
            print('Choose 1 (S3), 2 (GCS), 3 (Azure), 4 (R2), or 5 (B2).')
    options = {'ask': ask}
    if saved and saved['provider'] == provider:
        options['saved'] = saved
    if dry_run:
        options['dry_run'] = True
    if provider == 's3':
        print('\nS3 destination')
        default_bucket = (options.get('saved') or {}).get('bucket', '')
        bucket = prompt_text(ask, 'S3 bucket name', default_bucket)
        if not bucket or '/' in bucket:
            raise ValueError('Enter a bucket name only, without a URL or path.')
        default_prefix = (options.get('saved') or {}).get('prefix', '')
        prefix = prompt_prefix(ask, default_prefix)
        backup = bucket + ('/' + prefix if prefix else '')
        return guided_setup(backup, output, **options)
    if provider in ('r2', 'b2'):
        return provider_module('s3compatible').guided_setup(provider=provider, output=output, **options)
    return provider_module(provider).guided_setup(output=output, **options)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--dry-run', action='store_true', help='preview setup using read-only checks; save and change nothing')
    modes.add_argument('--check-storage', action='store_true', help='only check the saved storage configuration')
    modes.add_argument('--check-pages', action='store_true', help='only check publishing configuration for the repository at origin')
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT, help='local setup state directory')
    args = parser.parse_args(argv)
    try:
        if args.check_pages:
            return 0 if check_pages() else 1
        if not args.check_storage:
            status = setup_storage(args.output, dry_run=args.dry_run)
            if status == 0:
                print('\nChecking Pages configuration...')
                check_pages(ask=None if args.dry_run else input)
            return status
        saved = load_storage_config(args.output)
        if saved is None:
            raise ValueError('No saved storage configuration. Run setup first.')
        if saved['provider'] != 's3':
            module = provider_module('s3compatible' if saved['provider'] in ('r2', 'b2') else saved['provider'])
            return module.verify_saved(saved)
        c = configuration(argparse.Namespace(**saved), require_subject=False)
        remote = origin(ROOT, discover_text)
        if remote and remote[0] == 'gitlab.com':
            from .asset_gitlab import GitLab
            from .asset_iam_setup import configure
            forge = GitLab(remote[1])
            aws_status = verify(c, bucket_only=True)
            planned, documents = forge.binding(saved)
            ci_ready = configure(planned, documents['trust.json'], documents['read.json'], forge=forge, verify_only=True)
            return 0 if aws_status == 0 and ci_ready else 1
        aws_status = verify(c)
        github_matches = verify_github_variables(c)
        return 0 if aws_status == 0 and github_matches else 1
    except (ValueError, OSError, RuntimeError, KeyError, TypeError, EOFError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))


if __name__ == '__main__':
    raise SystemExit(main())
