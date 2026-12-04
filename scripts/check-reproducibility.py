#!/usr/bin/env python3
"""Compare independently verified candidate and site files, excluding run diagnostics."""

from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from soso.site.identity import candidate_inventory, check_pair
from soso.site.verify import check_export


def products(root):
    candidates = root / "candidates"
    rows = candidate_inventory(candidates, verify=True)
    report = json.loads((candidates / "build-report.json").read_text())
    if report["status"] != "built-candidates-not-visually-approved":
        raise ValueError(f"Unsuccessful candidate build at {root}")
    result = {
        "compiler": report["platform_image_id"],
        "selection": report["events"],
        "years": report.get("build_years"),
        "inputs": report["finish_key"],
    }
    for name, row in rows.items():
        if (
            name == "build-report.json"
            or name.startswith("build-logs/")
            and not name.startswith("build-logs/release/")
        ):
            continue
        result["candidate/" + name] = row["sha256"]
    if (root / "site").exists():
        check_export(root)
        check_pair(root / "site", candidates)
        audit = json.loads((root / "site-export.json").read_text())
        for row in audit["files"]:
            result["site/" + row["path"]] = row["sha256"]
    return result


def compare(first, second):
    if first.resolve() == second.resolve():
        raise ValueError("Choose two separate completed builds")
    a, b = products(first), products(second)
    diff = sorted(
        k for k in a.keys() | b.keys() if k not in a or k not in b or a[k] != b[k]
    )
    if diff:
        raise ValueError(f"{len(diff)} differences including {diff[:12]}")
    print(
        f"Identical verified builds with {sum(k.startswith('candidate/') for k in a)} candidate and frozen input files and {sum(k.startswith('site/') for k in a)} site files."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("first", type=Path)
    p.add_argument("second", type=Path)
    args = p.parse_args()
    try:
        compare(args.first, args.second)
    except (ValueError, KeyError, OSError) as e:
        p.error(str(e))
