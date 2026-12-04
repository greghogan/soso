"""Create missing CI/S3 access resources after explicit user approval."""
import json
import re
import subprocess
import time

from botocore.exceptions import BotoCoreError, ClientError

from .asset_aws import client

ISSUER = 'token.actions.githubusercontent.com'
AUDIENCE = 'sts.amazonaws.com'
POLICY_NAME = 'SosoAssetRead'


def gh(*args):
    result = subprocess.run(['gh', 'api', '--hostname', 'github.com', *args],
                            capture_output=True, text=True, timeout=45)
    if result.returncode:
        raise ValueError('GitHub access check or create failed. Check gh authentication and repository permissions.')
    return result.stdout


def optional(read, **kwargs):
    try:
        return read(**kwargs)
    except ClientError as error:
        if error.response.get('Error', {}).get('Code') == 'NoSuchEntity':
            return None
        raise


def github_configuration(c, github, license_only):
    repo = c['repo']
    endpoint = f'repos/{repo}/actions/variables'

    def inspect():
        repository = json.loads(github(f'repos/{repo}'))
        if repository['full_name'].casefold() != repo.casefold() or repository['default_branch'] != 'main':
            raise ValueError('GitHub repository or default branch no longer matches the trusted workflow.')
        immutable = re.fullmatch(r'repo:[^/@]+@(\d+)/[^/@]+@(\d+):ref:refs/heads/main', c['subject'])
        if immutable and (str(repository['owner']['id']), str(repository['id'])) != immutable.groups():
            raise ValueError('GitHub repository identity changed. Nothing was overwritten.')
        if license_only:
            from .asset_diagnostic_run import default_main_subject
            oidc = json.loads(github(f'repos/{repo}/actions/oidc/customization/sub'))
            if default_main_subject(repo, repository, oidc) != c['subject']:
                raise ValueError('GitHub OIDC settings changed. Nothing was overwritten.')
        pages = json.loads(github('--paginate', '--slurp', endpoint))
        if not isinstance(pages, list) or not pages:
            raise ValueError('Could not verify existing GitHub variables.')
        current = {}
        for page in pages:
            if not isinstance(page['variables'], list):
                raise ValueError('Invalid GitHub variable listing.')
            for record in page['variables']:
                name = record['name']
                if name in current or not isinstance(record['value'], str):
                    raise ValueError('Ambiguous GitHub variable response.')
                current[name] = record['value']
        if any(page.get('total_count') != len(current) for page in pages):
            raise ValueError('Incomplete or changing GitHub variable listing. No writes attempted for this check.')
        return current

    def create(name, value):
        github('--method', 'POST', endpoint, '-f', f'name={name}', '-f', f'value={value}')

    return inspect, create


def configure(c, trust, read, ask=input, *, aws_client=client, github=gh, dry_run=False, license_only=False,
              forge=None, verify_only=False):
    """Apply missing settings only, using the caller's verified bucket and subject."""
    if c.get('initialized') is not True or c.get('branch') != 'main' or c.get('environment'):
        raise ValueError('Automatic access setup requires a checked bucket and a trusted main-branch workflow identity.')
    account, repo, role = c['account'], c['repo'], c['role']
    service, issuer = ('GitHub', ISSUER) if forge is None else (forge.name, forge.issuer)
    inspect_variables, create_variable = (github_configuration(c, github, license_only)
                                          if forge is None else (forge.variables, forge.create_variable))
    provider = f'arn:aws:iam::{account}:oidc-provider/{issuer}'
    role_arn = f'arn:aws:iam::{account}:role/{role}'
    variables = {'SOSO_ASSET_BACKUP': c['backup'], 'SOSO_AWS_REGION': c['region'],
                 'SOSO_AWS_ROLE_ARN': role_arn}
    try:
        iam = aws_client('iam', retry=False)
        sts = aws_client('sts', retry=False)

        def inspect():
            if sts.get_caller_identity()['Account'] != account:
                raise ValueError('Current AWS account does not match the checked bucket account.')
            registered = optional(iam.get_open_id_connect_provider, OpenIDConnectProviderArn=provider)
            if registered is not None and (registered['Url'].removeprefix('https://') != issuer
                                           or AUDIENCE not in registered['ClientIDList']):
                raise ValueError(f'Existing {service} OIDC provider differs. It was not modified.')
            existing = optional(iam.get_role, RoleName=role)
            if existing is not None:
                actual = existing['Role']
                managed = iam.list_attached_role_policies(RoleName=role)
                inline = iam.list_role_policies(RoleName=role)
                if (actual['Arn'] != role_arn or actual['AssumeRolePolicyDocument'] != trust
                        or actual.get('PermissionsBoundary') or managed.get('IsTruncated') is not False
                        or inline.get('IsTruncated') is not False or managed['AttachedPolicies'] != []
                        or inline['PolicyNames'] != [POLICY_NAME]
                        or iam.get_role_policy(RoleName=role, PolicyName=POLICY_NAME)['PolicyDocument'] != read):
                    raise ValueError(f'Existing IAM role {role} or its policies differ. Nothing was overwritten.')
            current = inspect_variables()
            for name, value in variables.items():
                if name in current and current[name] != value:
                    raise ValueError(f'Existing {service} variable {name} does not match the planned value. It was not overwritten.')
            return registered is None, existing is None, tuple(name for name in variables if name not in current)

        print(f'\nAWS read access for {repo}', flush=True)
        missing = inspect()
        if verify_only and any(missing):
            print(f'UNVERIFIED: AWS IAM or {service} variables are missing.')
            return False
        if any(missing):
            new_provider, new_role, new_variables = missing
            print(f'Proposed changes in AWS account {account}')
            if new_provider:
                print(f'  Create OIDC provider https://{issuer} for audience {AUDIENCE}.')
            if new_role:
                print(f'  Create role {role_arn}.')
                print(f'  Trust only {c["subject"]}.')
                print('  Allow only s3:GetObject on ' + read['Statement'][0]['Resource'][0] + '.')
            for name in new_variables:
                print(f'  Set {service} variable {name}={variables[name]}')
            if dry_run:
                print(f'Dry run: no AWS IAM or {service} variable changes made.')
                return True
            print()
            if ask('Apply these settings? [y/N]: ').strip().lower() not in ('y', 'yes'):
                print(f'No AWS IAM or {service} variable changes made.')
                return False
            if inspect() != missing:
                raise ValueError(f'AWS or {service} configuration changed while awaiting approval. Rerun setup.')
            if new_provider:
                iam.create_open_id_connect_provider(Url='https://' + issuer, ClientIDList=[AUDIENCE])
            if new_role:
                created = iam.create_role(RoleName=role, AssumeRolePolicyDocument=json.dumps(trust), MaxSessionDuration=3600)['Role']
                for delay in (0, 1, 2, 4):
                    if delay:
                        time.sleep(delay)
                    actual = optional(iam.get_role, RoleName=role)
                    if actual is not None:
                        break
                role_now = actual['Role'] if actual is not None else {}
                if (role_now.get('RoleId') != created['RoleId'] or role_now.get('Arn') != role_arn
                        or role_now.get('AssumeRolePolicyDocument') != trust or role_now.get('PermissionsBoundary')):
                    raise ValueError('IAM could not confirm the newly created role is unchanged. No policy was attached; inspect the role.')
                managed = iam.list_attached_role_policies(RoleName=role)
                inline = iam.list_role_policies(RoleName=role)
                if (managed.get('IsTruncated') is not False or inline.get('IsTruncated') is not False
                        or managed['AttachedPolicies'] != [] or inline['PolicyNames'] != []):
                    raise ValueError('New role already has policies or policy state could not be checked. No policy was attached.')
                # IAM has no conditional inline policy PUT. Only attach to the role created by this invocation. Do not upsert on reruns.
                iam.put_role_policy(RoleName=role, PolicyName=POLICY_NAME, PolicyDocument=json.dumps(read))
            for name in new_variables:
                try:
                    create_variable(name, variables[name])
                except ValueError as exc:
                    raise ValueError(f'Could not create {service} variable {name}. Other settings may already have been created; inspect and rerun.') from exc
            if any(inspect()):
                raise ValueError(f'Some settings are not visible yet. Check AWS and {service}, then rerun setup.')
    except (BotoCoreError, ClientError, KeyError, TypeError, json.JSONDecodeError, OSError, subprocess.TimeoutExpired):
        raise ValueError(f'Could not complete or verify AWS/{service} access setup. Some newly created settings may exist; check permissions and rerun. No rollback was attempted.') from None
    print(f'Verified IAM and {service} variables. Live CI access is unverified.')
    return True
