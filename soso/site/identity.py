"""Export, candidate and source identity checks. Accept legacy unversioned pairs."""

import json
from pathlib import Path


from soso.digests import digest


def check_pair(site, candidates, *, verify_files=False):
    report = site.with_name(site.name + "-export.json")
    manifest = candidates / "output-manifest.json"
    info = json.loads(report.read_text()) if report.is_file() else {}
    expected = info.get("candidate_manifest_sha256")
    if not expected:
        if info.get("schema", 0) >= 2 or (
            manifest.is_file()
            and json.loads(manifest.read_text()).get("schema", 0) >= 2
        ):
            raise ValueError("Missing candidate manifest identity")
        return
    if not manifest.is_file() or digest(manifest) != expected:
        raise ValueError("Site and candidates come from different builds")
    if verify_files:
        candidate_inventory(candidates, verify=True)


def candidate_inventory(candidates, *, verify=False):
    manifest = candidates / "output-manifest.json"
    if candidates.is_symlink() or manifest.is_symlink():
        raise ValueError("Unexpected linked candidate")
    records = json.loads(manifest.read_text())["files"]
    files = {row["path"]: row for row in records}
    actual = set()
    for p in candidates.rglob("*"):
        if p.is_symlink():
            raise ValueError("Unexpected linked candidate")
        if p.is_file() and p != manifest:
            actual.add(p.relative_to(candidates).as_posix())
    if len(files) != len(records) or actual != files.keys():
        raise ValueError("Candidate output mismatch, duplicate or unlisted file")
    if verify:
        for name, row in files.items():
            path = candidates / name
            if path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]:
                raise ValueError(f"Candidate output mismatch for {name}")
    return files
