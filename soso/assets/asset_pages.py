"""Discover the forge from origin and check Pages without changing settings."""
import json
import re
from urllib.parse import quote


def parse_origin(url):
    match = re.fullmatch(
        r'(?:(?:https://|ssh://git@)(github\.com|gitlab\.com)/|git@(github\.com|gitlab\.com):)'
        r'([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)/?', url, re.IGNORECASE)
    if match is None:
        return None
    web_or_ssh, scp, path = match.groups()
    host = (web_or_ssh or scp).lower()
    if path.lower().endswith('.git'):
        path = path[:-4]
    if any(part in {'', '.', '..'} for part in path.split('/')):
        return None
    if host == 'github.com' and path.count('/') != 1:
        return None
    return host, path


def origin(root, discover):
    return parse_origin(discover(['git', '-C', str(root), 'remote', 'get-url', 'origin']))


def github_pages(repo, discover, public_read=None, *, ask=None):
    endpoint = f'repos/{repo}/pages'
    while True:
        raw = discover(['gh', 'api', '--hostname', 'github.com', endpoint])
        try:
            site = json.loads(raw) if raw else public_read(endpoint) if public_read else {}
        except ValueError:
            site = {}
        source = site.get('build_type') if isinstance(site, dict) else None
        if source == 'workflow':
            print('VERIFIED: GitHub Pages source is GitHub Actions.')
            return True
        if source == 'legacy':
            print('GitHub Pages publishes from a branch.')
        else:
            print('UNVERIFIED: GitHub Pages source.')
        print('In Settings → Pages, select GitHub Actions under Build and deployment → Source.')
        print(f'https://github.com/{repo}/settings/pages')
        if ask is None:
            return False
        if ask('Recheck GitHub Pages now? [y/N]: ').strip().lower() not in ('y', 'yes'):
            print('Finishing setup with GitHub Pages unconfirmed.')
            return False


def gitlab_pages(repo, read):
    import yaml

    endpoint = f'projects/{quote(repo, safe="")}'
    try:
        project = read(endpoint)
        if project.get('path_with_namespace', '').casefold() != repo.casefold():
            raise ValueError('GitLab returned a different project.')
    except ValueError:
        print('UNVERIFIED: Could not read GitLab project settings. Check API access.')
        return False
    level = project.get('pages_access_level')
    if level not in {'private', 'enabled', 'public'}:
        print('GitLab Pages is disabled.' if level == 'disabled' else 'UNVERIFIED: GitLab Pages access level is unavailable.')
        print(f'https://gitlab.com/{repo}/edit')
        return False
    print(f'VERIFIED: GitLab Pages is enabled (access level {level}).')

    branch = project.get('default_branch')
    if not isinstance(branch, str) or not branch:
        print('UNVERIFIED: GitLab has no default branch to check for a Pages job.')
        return False
    try:
        ref = quote(branch, safe='')
        lint = read(f'{endpoint}/ci/lint?content_ref={ref}')
        if lint.get('valid') is not True:
            raise ValueError('GitLab CI has no valid configuration on the default branch.')
        config = yaml.safe_load(lint.get('merged_yaml', ''))
    except (ValueError, TypeError, yaml.YAMLError):
        print(f'UNVERIFIED: Could not confirm a Pages job on GitLab {branch}. A new project needs its CI configuration pushed first.')
        return False
    if not isinstance(config, dict):
        print(f'UNVERIFIED: GitLab returned invalid merged CI configuration for {branch}.')
        return False
    jobs = [
        name for name, job in config.items()
        if isinstance(name, str) and not name.startswith('.') and isinstance(job, dict)
        and (job.get('pages') is True or isinstance(job.get('pages'), dict)
             or (name == 'pages' and job.get('pages') is not False and 'script' in job))
    ]
    if not jobs:
        print(f'GitLab CI has no Pages job on {branch}.')
        return False
    print(f'VERIFIED: GitLab CI declares a Pages job on {branch} ({", ".join(jobs)}).')
    try:
        deployments = read(f'{endpoint}/pages').get('deployments')
        if not isinstance(deployments, list):
            raise ValueError('Invalid GitLab Pages deployment listing.')
        print('GitLab Pages has an active deployment.' if deployments else 'GitLab Pages has no active deployment yet.')
    except ValueError:
        print('UNVERIFIED: Could not read GitLab Pages deployments. Maintainer or Owner access is required.')
    return True
