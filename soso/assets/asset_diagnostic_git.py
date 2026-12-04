"""Publish only the reviewed diagnostic, without moving the local branch or index."""
import os
import re
import subprocess
import tempfile
from pathlib import Path

from .asset_pages import parse_origin

WORKFLOW = '.github/workflows/inspect-asset-identity.yml'
MAIN = 'refs/heads/main'
LICENSE_TREE = rb'100644 blob [a-f0-9]{40,64}\tLICENSE\.md\n'


def git(root, *args, data=None, index=None, diagnostic_commit=None):
    env = dict(os.environ)
    for key in ('GIT_DIR', 'GIT_COMMON_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE',
                'GIT_NAMESPACE', 'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES'):
        env.pop(key, None)
    if index is not None:
        env['GIT_INDEX_FILE'] = str(index)
    if diagnostic_commit is not None:
        env['SOSO_SETUP_DIAGNOSTIC_COMMIT'] = diagnostic_commit
    result = subprocess.run(['git', '-C', str(root), '-c', 'remote.origin.mirror=false', *args], input=data,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    if result.returncode:
        raise ValueError(f'Git {args[0]} failed. No force push was attempted. Check Git access and whether remote main changed, then rerun.')
    return result.stdout


def check_origin(root, repo, host):
    for flags in ((), ('--push',)):
        urls = git(root, 'remote', 'get-url', *flags, '--all', 'origin').decode().splitlines()
        target = parse_origin(urls[0]) if len(urls) == 1 else None
        if target is None or (target[0], target[1].casefold()) != (host, repo.casefold()):
            raise ValueError(f'Git origin must have one fetch URL and one push URL for {host}/{repo}. Nothing was published.')


def github_origin(root, repo):
    check_origin(root, repo, 'github.com')


def remote_main(root):
    response = git(root, 'ls-remote', '--symref', 'origin').decode().splitlines()
    if not response:
        return None
    if f'ref: {MAIN}\tHEAD' not in response:
        raise ValueError('The remote default branch must be main. Nothing was published.')
    tips = [line.split()[0] for line in response if re.fullmatch(r'[a-f0-9]{40,64}\t' + MAIN, line)]
    if len(tips) != 1:
        raise ValueError('Could not establish remote main. Nothing was published.')
    return tips[0]


def license_bootstrap(root, repo, *, check=None):
    """Identify an empty remote or an earlier push of this checkout's license root."""
    (check or github_origin)(root, repo)
    previous = remote_main(root)
    roots = git(root, 'rev-list', '--max-parents=0', 'HEAD').decode().splitlines()
    if previous is not None and roots != [previous]:
        return None
    if len(roots) == 1:
        tree = git(root, 'ls-tree', roots[0])
        headers = git(root, 'cat-file', 'commit', roots[0]).split(b'\n\n', 1)[0]
        if re.fullmatch(LICENSE_TREE, tree) and not re.search(rb'^parent ', headers, re.MULTILINE):
            return roots[0], previous
    if previous is None:
        raise ValueError('An empty remote needs a local history beginning with a LICENSE.md-only commit.')
    return None


def publish_license(root, repo, bootstrap, ask, *, check=None):
    license_commit, previous = bootstrap
    if previous is not None:
        print(f'{repo} main already contains the license-only commit.')
        return True
    if ask(f'Create {repo} main with only LICENSE.md ({license_commit[:12]})? [y/N]: ').strip().lower() not in ('y', 'yes'):
        return False
    if license_bootstrap(root, repo, check=check) != bootstrap:
        raise ValueError('The branch or license commit changed while awaiting approval. Nothing was pushed.')
    git(root, 'push', '--no-follow-tags', '--recurse-submodules=no', 'origin', f'{license_commit}:{MAIN}')
    if remote_main(root) != license_commit:
        raise ValueError('Could not confirm that remote main contains the license-only commit.')
    print(f'Pushed the license-only commit to {repo} main.')
    return True


def publish(root, repo, path, ask, *, generated_probe=None):
    github_origin(root, repo)
    previous = remote_main(root)
    if previous is None:
        raise ValueError('Run license-only setup before publishing a diagnostic to this repository.')
    base = previous
    git(root, 'fetch', '--no-tags', '--no-write-fetch-head', '--no-recurse-submodules', 'origin', base)
    if re.fullmatch(LICENSE_TREE, git(root, 'ls-tree', base)):
        raise ValueError('Remote main contains only LICENSE.md. Finish license-only setup before publishing the project.')
    content = path.read_bytes()
    entry = git(root, 'ls-tree', base, '--', WORKFLOW)
    identical = False
    if entry:
        old = git(root, 'show', f'{base}:{WORKFLOW}') if entry.startswith(b'100644 blob ') else None
        identical = old == content
        if identical:
            print(f'The identical diagnostic is already published on {repo} main.')
            if ask(f'Run the diagnostic on {repo} main? [y/N]: ').strip().lower() not in ('y', 'yes'):
                return None
            return base
        if not identical and (old is None or generated_probe is None or not generated_probe(old)):
            raise ValueError('Main already has a custom diagnostic. It was not overwritten.')
    commit = base
    if not identical:
        with tempfile.TemporaryDirectory(prefix='soso-diagnostic-') as directory:
            index = Path(directory) / 'index'
            git(root, 'read-tree', base, index=index)
            blob = git(root, 'hash-object', '-w', '--stdin', data=content).decode().strip()
            git(root, 'update-index', '--add', '--cacheinfo', f'100644,{blob},{WORKFLOW}', index=index)
            tree = git(root, 'write-tree', index=index).decode().strip()
        if git(root, 'diff-tree', '--name-only', '-r', '-z', base, tree) != WORKFLOW.encode() + b'\0':
            raise ValueError('Proposed commit is not limited to the diagnostic. Nothing was published.')
        commit = git(root, 'commit-tree', tree, '-p', base, '-m',
                     'Add GitHub workflow identity diagnostic').decode().strip()
    print(f'The script will publish only the diagnostic to {repo} main.')
    if ask('Publish the GitHub identity diagnostic? [y/N]: ').strip().lower() not in ('y', 'yes'):
        print('Nothing published or run. Rerun setup when ready.')
        return None
    github_origin(root, repo)
    if remote_main(root) != previous:
        raise ValueError('Remote main changed while awaiting approval. Nothing was published; rerun setup.')
    git(root, 'push', '--no-follow-tags', '--recurse-submodules=no', 'origin', f'{commit}:{MAIN}',
        diagnostic_commit=commit)
    if remote_main(root) != commit:
        raise ValueError('Push returned success, but remote main has since changed. Check GitHub before continuing.')
    print(f'Published diagnostic commit {commit[:12]} to {repo} main.')
    print('After setup, fetch origin/main and integrate the diagnostic commit before pushing local changes.')
    return commit
