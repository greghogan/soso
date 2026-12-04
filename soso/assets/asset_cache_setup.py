"""Set up the Pages cache secret through GitHub CLI or the repository settings."""
import json
import re
import secrets
import shutil
import subprocess
import sys


SECRET = "SOSO_ASSET_CACHE_KEY"


def validate_repository(repo):
    if (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo)
            or any(part in {".", ".."} for part in repo.split("/"))):
        raise ValueError("Expected a GitHub repository as OWNER/REPO.")
    return repo


def existing_secret(gh, options):
    try:
        result = subprocess.run([gh, "secret", "list", *options, "--json", "name"],
                                capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            rows = json.loads(result.stdout)
            if isinstance(rows, list) and all(
                isinstance(row, dict) and isinstance(row.get("name"), str) for row in rows
            ):
                return any(row["name"] == SECRET for row in rows)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        pass
    return None


def setup_cache_key(repo, *, ask=input):
    repo = validate_repository(repo)
    print('\nEncrypted Pages cache')
    gh = shutil.which("gh")
    options = ["--repo", f"github.com/{repo}", "--app", "actions"]
    exists = existing_secret(gh, options) if gh else None
    if exists is True:
        print(f"{SECRET} already exists for {repo}.")
        return
    if exists is None:
        print(f"Open https://github.com/{repo}/settings/secrets/actions")
        print(f"Keep the existing {SECRET} or select New repository secret.")
        if not (sys.stdin.isatty() and sys.stdout.isatty()):
            raise ValueError("Browser setup needs a private interactive terminal to display the new key.")
        if ask("Type generate to display a new key, or press Enter to skip: ").strip() == "generate":
            print(f"Secret name {SECRET}")
            print(secrets.token_hex(32), flush=True)
            print("Paste the displayed value into the repository secret and select Add secret.")
        return
    if ask(f"Create the {SECRET} repository secret for {repo}? [y/N]: ").strip().lower() not in {"y", "yes"}:
        return
    if existing_secret(gh, options) is not False:
        raise ValueError("Could not confirm the cache secret is still absent. Inspect GitHub settings and rerun.")
    # gh reads the value from stdin and encrypts it for GitHub's public key.
    # Never pass the value as an argument, write it to disk, or echo child output.
    try:
        result = subprocess.run([gh, "secret", "set", SECRET, *options],
                                input=secrets.token_hex(32), capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError("Could not confirm secret creation. Check repository Actions settings before retrying.") from None
    if result.returncode or existing_secret(gh, options) is not True:
        raise ValueError("Could not confirm secret creation. Check repository Actions settings before retrying.")
    print(f"Created {SECRET} for {repo}.")
