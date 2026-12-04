"""Pure policy construction and persistence of non-secret configuration."""
import json, os, tempfile, importlib, re, argparse
from pathlib import Path
ISSUER = 'token.actions.githubusercontent.com'

def configuration(args, require_subject=True):
    destination = args.backup.removeprefix('s3://').rstrip('/')
    bucket, _, prefix = destination.partition('/')
    if not re.fullmatch(r'[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]', bucket) or '..' in bucket or re.fullmatch(r'[0-9.]+', bucket):
        raise ValueError('Expected a standard S3 bucket name, optionally followed by a prefix.')
    if prefix and (not re.fullmatch(r'[A-Za-z0-9_/-]+', prefix) or any(x in ('', '.', '..') for x in prefix.split('/'))):
        raise ValueError('Prefix must have nonempty path segments without wildcards or dot segments.')
    if not re.fullmatch(r'\d{12}', args.account):
        raise ValueError('--account must be a 12-digit AWS account ID.')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', args.repo):
        raise ValueError('--repo must be OWNER/REPOSITORY.')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', args.role):
        raise ValueError('--role must be a simple IAM role name.')
    if not re.fullmatch(r'[a-z]{2}-[a-z]+-\d', args.region):
        raise ValueError('Expected a commercial AWS region; other partitions need separate policies.')
    owner, repo = args.repo.split('/')
    identity = rf'{re.escape(owner)}(?:@\d+)?/{re.escape(repo)}(?:@\d+)?'
    match = re.fullmatch(rf'repo:({identity}):(ref:refs/heads/([^:*?\s]+)|environment:([^:*?\s]+))', args.subject)
    if (args.subject or require_subject) and (not match or (('@' in match[1]) and match[1].count('@') != 2)):
        raise ValueError('--subject must exactly match this repo and a branch or environment; no wildcards. Use both immutable IDs when enabled.')
    if any(c in args.subject for c in ('"', "'", '\\')):
        raise ValueError('Unsafe subject characters.')
    return dict(bucket=bucket, prefix=prefix, account=args.account, repo=args.repo,
                region=args.region, role=args.role, subject=args.subject,
                backup=destination, environment=match[4] if match else None, branch=match[3] if match else None)


def policies(c, *, issuer=ISSUER, claims=None):
    root = '/'.join(x for x in (c['prefix'], 'sha256') if x)
    resource = f"arn:aws:s3:::{c['bucket']}/{root}/*"
    read = {'Version': '2012-10-17', 'Statement': [
        {'Effect': 'Allow', 'Action': ['s3:GetObject'], 'Resource': [resource]}]}
    upload = {'Version': '2012-10-17', 'Statement': [
        {'Effect': 'Allow', 'Action': ['s3:GetObject'], 'Resource': [resource]},
        {'Effect': 'Allow', 'Action': ['s3:PutObject'], 'Resource': [resource],
         'Condition': {'StringEquals': {'s3:if-none-match': '*'}}}]}
    conditions = {'aud': 'sts.amazonaws.com', 'sub': c['subject'], **(claims or {})}
    trust = {'Version': '2012-10-17', 'Statement': [
        {'Effect': 'Allow', 'Principal': {'Federated': f"arn:aws:iam::{c['account']}:oidc-provider/{issuer}"},
         'Action': 'sts:AssumeRoleWithWebIdentity', 'Condition': {'StringEquals': {
             f'{issuer}:{key}': value for key, value in conditions.items()}}}]}
    return {'trust.json': trust, 'read.json': read, 'upload.json': upload}


def provider_module(provider):
    """Import only the selected adapter, for direct and package invocation."""
    name = 'asset_setup_' + provider
    return importlib.import_module('.' + name, __package__) if __package__ else importlib.import_module(name)


def diagnostic_binding(c, run_id, repository_id=None):
    binding = {'id': run_id, **{key: c[key] for key in ('repo', 'backup', 'account', 'region')}}
    if repository_id is not None:
        binding['repository_id'] = repository_id
    return binding


def diagnostic_matches(diagnostic, c):
    if not isinstance(diagnostic, dict) or type(diagnostic.get('id')) is not int or diagnostic['id'] <= 0:
        return False
    repository_id = diagnostic.get('repository_id')
    return ((repository_id is None or (type(repository_id) is int and repository_id > 0))
            and diagnostic_binding(c, diagnostic['id'], repository_id) == diagnostic)


def validate_storage_config(saved):
    """Normalize only known, nonsecret fields; saved values never prove live access."""
    if not isinstance(saved, dict) or type(saved.get('initialized', False)) is not bool:
        raise ValueError('Invalid saved storage configuration.')
    provider = {'az': 'azure', 'gs': 'gcs'}.get(saved.get('provider'), saved.get('provider', 's3'))
    if provider == 's3':
        required = ('backup', 'account', 'repo', 'region', 'role', 'subject')
        if any(not isinstance(saved.get(k), str) for k in required):
            raise ValueError('Saved S3 configuration has missing or invalid fields.')
        c = configuration(argparse.Namespace(**saved), require_subject=False)
        if diagnostic_matches(saved.get('diagnostic'), c):
            c['diagnostic'] = saved['diagnostic']
    elif provider == 'gcs':
        c = provider_module('gcs').configuration(saved['backup'], saved['project'], saved['project_number'])
    elif provider == 'azure':
        c = provider_module('azure').configuration(saved['backup'], saved['subscription'], saved['tenant'], saved['group'], saved['location'])
    elif provider in ('r2', 'b2'):
        from .asset_storage import parse
        storage = parse(saved['backup'])
        if storage.provider != provider:
            raise ValueError('Saved provider and destination conflict.')
        c = dict(backup=f'{provider}://{storage.bucket}' + ('/' + storage.prefix if storage.prefix else ''))
        if saved.get('mode') not in (None, 'new', 'existing'):
            raise ValueError('Invalid saved storage mode.')
        if 'mode' in saved:
            c['mode'] = saved['mode']
        if 'status' in saved:
            if saved['status'] not in ('unverified-plan', 'endpoint-verified-security-unverified'):
                raise ValueError('Invalid saved storage status.')
            c['status'] = saved['status']
        if 'endpoint_identity' in saved:
            pattern = r'[0-9a-f]{32}' if provider == 'r2' else r'[a-z]{2}-[a-z]+-[0-9]{3}'
            if not re.fullmatch(pattern, saved['endpoint_identity']):
                raise ValueError('Invalid saved endpoint identity.')
            c['endpoint_identity'] = saved['endpoint_identity']
    else:
        raise ValueError('Unknown saved storage provider.')
    return {**c, 'provider': provider, 'initialized': saved.get('initialized', False)}


def save_storage_config(c, output):
    c = validate_storage_config(c)
    output.mkdir(parents=True, exist_ok=True)
    path = output / 'storage-config.json'
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=output, delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(json.dumps(c, indent=2) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(pending, path)
        finally:
            pending.unlink(missing_ok=True)


def load_storage_config(output):
    path = output / 'storage-config.json'
    if path.exists():
        return validate_storage_config(json.loads(path.read_text()))
    return None


