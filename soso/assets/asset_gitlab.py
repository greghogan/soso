"""GitLab.com asset access using a protected main branch and short-lived AWS credentials."""
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
from urllib.parse import quote
from urllib.request import urlopen

from .asset_cache_setup import SECRET
from .asset_pages import gitlab_pages


class GitLab:
    name = 'GitLab'
    issuer = 'gitlab.com'

    def __init__(self, repo):
        self.repo = repo
        self.endpoint = f'projects/{quote(repo, safe="")}'
        self.cli = shutil.which('glab')
        self.identity = None

    def api(self, endpoint, *args, data=None):
        if not self.cli:
            raise ValueError('GitLab access setup requires glab. Authenticate with glab auth login --hostname gitlab.com.')
        # Suppress CLI HTTP debug output, including request bodies and variable values.
        env = {name: value for name, value in os.environ.items()
               if name not in {'GLAB_DEBUG', 'GLAB_DEBUG_HTTP', 'DEBUG'}}
        try:
            result = subprocess.run([self.cli, 'api', '--hostname', self.issuer, endpoint, *args],
                                    input=json.dumps(data) if data is not None else None,
                                    capture_output=True, text=True, timeout=30, env=env)
        except (OSError, subprocess.TimeoutExpired):
            raise ValueError('GitLab API request unavailable or timed out.') from None
        if result.returncode:
            raise ValueError('GitLab API request failed. Check glab authentication and project permissions.')
        return result.stdout

    def read(self, endpoint, *, public=False):
        if not self.cli and not public:
            raise ValueError('GitLab access setup requires glab. Authenticate with glab auth login --hostname gitlab.com.')
        try:
            if self.cli:
                value = json.loads(self.api(endpoint))
            else:
                with urlopen(f'https://gitlab.com/api/v4/{endpoint}', timeout=15) as response:
                    value = json.load(response)
        except (ValueError, OSError) as exc:
            raise ValueError('Could not verify the GitLab API response. Check project permissions.') from exc
        if not isinstance(value, dict):
            raise ValueError('Invalid GitLab API response.')
        return value

    def project(self):
        project = self.read(self.endpoint)
        if project.get('path_with_namespace', '').casefold() != self.repo.casefold():
            raise ValueError('GitLab returned a different project than origin.')
        return project

    def main_identity(self):
        project = self.project()
        project_id, namespace_id = project.get('id'), (project.get('namespace') or {}).get('id')
        if any(type(value) is not int or value <= 0 for value in (project_id, namespace_id)):
            raise ValueError('GitLab did not confirm the project and namespace IDs.')
        if project.get('default_branch') != 'main':
            raise ValueError('GitLab must use main as its default branch for Pages setup.')
        if project.get('ci_id_token_sub_claim_components') != ['project_path', 'ref_type', 'ref']:
            raise ValueError('GitLab did not confirm the default CI ID token subject format.')
        branch = self.read(f'{self.endpoint}/repository/branches/main')
        if branch.get('name') != 'main' or branch.get('protected') is not True:
            raise ValueError(f'Protect main in https://gitlab.com/{self.repo}/-/settings/repository and rerun setup.')
        subject = f'project_path:{project["path_with_namespace"]}:ref_type:branch:ref:main'
        return subject, project_id, namespace_id

    def binding(self, storage):
        from .asset_setup import policies

        self.identity = self.main_identity()
        subject, project_id, namespace_id = self.identity
        scope = f'{self.issuer}\0{project_id}\0{namespace_id}\0{subject}\0{storage["backup"]}'
        role = 'soso-asset-read-' + hashlib.sha256(scope.encode()).hexdigest()[:16]
        c = {**storage, 'repo': self.repo, 'subject': subject, 'role': role, 'branch': 'main', 'environment': None}
        documents = policies(c, issuer=self.issuer, claims={
            'project_id': str(project_id), 'namespace_id': str(namespace_id), 'ref_protected': 'true',
            'pipeline_source': ['push', 'web'],
        })
        return c, documents

    def variable_records(self):
        _, project_id, _ = self.identity
        raw = self.api(f'projects/{project_id}/variables', '--paginate', '--output', 'ndjson')
        records = {}
        for line in raw.splitlines():
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError('Invalid GitLab variable listing.')
            name = row.get('key')
            if name not in {'SOSO_ASSET_BACKUP', 'SOSO_AWS_REGION', 'SOSO_AWS_ROLE_ARN', SECRET}:
                continue
            if (name in records or row.get('environment_scope') != '*' or row.get('protected') is not True
                    or row.get('variable_type') != 'env_var' or row.get('raw') is not True):
                raise ValueError(f'GitLab variable {name} must be unique, protected, unexpanded, and available on all environments.')
            records[name] = row
        return records

    def verify_identity(self):
        if self.main_identity() != self.identity:
            raise ValueError('GitLab project identity changed. Rerun setup.')

    def variables(self):
        self.verify_identity()
        current = {}
        for name, row in self.variable_records().items():
            if name != SECRET:
                if not isinstance(row.get('value'), str):
                    raise ValueError(f'GitLab did not return value for {name}.')
                current[name] = row['value']
        return current

    def create_variable(self, name, value, *, secret=False):
        _, project_id, _ = self.identity
        self.api(f'projects/{project_id}/variables', '--method', 'POST', '--input', '-', data={
            'key': name, 'value': value, 'protected': True, 'raw': True, 'environment_scope': '*',
            **({'masked': True, 'masked_and_hidden': True} if secret else {}),
        })

    def cache_key_exists(self):
        row = self.variable_records().get(SECRET)
        if row is None:
            return False
        if row.get('masked') is not True:
            raise ValueError(f'GitLab variable {SECRET} exists but is not masked. Fix it in project CI/CD settings.')
        # GitLab may withhold a hidden value. The CI job validates its format before use.
        value = row.get('value')
        if not row.get('hidden') and (not isinstance(value, str) or not re.fullmatch(r'[0-9a-fA-F]{64}', value)):
            raise ValueError(f'GitLab variable {SECRET} must be a 64-digit hexadecimal key.')
        return True

    def setup_cache(self, ask):
        print('\nEncrypted Pages cache')
        if self.cache_key_exists():
            print(f'{SECRET} already exists for {self.repo}.')
            return
        if ask(f'Create the protected {SECRET} variable for {self.repo}? [y/N]: ').strip().lower() not in {'y', 'yes'}:
            return
        self.verify_identity()
        if not self.cache_key_exists():
            self.create_variable(SECRET, secrets.token_hex(32), secret=True)
        if not self.cache_key_exists():
            raise ValueError('Could not confirm GitLab cache variable creation.')
        print(f'Configured {SECRET} for {self.repo}.')

    def check_pages(self):
        return gitlab_pages(self.repo, lambda endpoint: self.read(endpoint, public=True))
