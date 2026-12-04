"""Produce a single machine-readable release record while preserving command diagnostics."""

from __future__ import annotations
import json, subprocess, sys, os, time
from pathlib import Path
from tempfile import TemporaryDirectory
from .toolchain import image_id, candidate_image
from ..digests import digest


def deployment_files(rows):
    """Keep .nojekyll in the export audit. It configures Pages and has no reader URL."""
    return [row for row in rows if row["path"] != ".nojekyll"]


def release_steps(root, report, compare=None):
    steps = {
        "quality": ["./scripts/check-quality.sh"],
        "source": ["make", "check", "CANDIDATES=" + str(root / "candidates")],
        **{
            "season-" + str(y): ["./scripts/soso", "season", "validate", str(y)]
            for y in report["build_years"]
        },
        "site": [
            sys.executable,
            "-B",
            "-m",
            "soso",
            "verify",
            "--root",
            root,
            "--links",
            "--public",
            "--worksheets",
            "--workshop",
            "--pdf",
        ],
        "browser": [
            sys.executable,
            "scripts/monitor_build.py",
            root,
            "./scripts/check-browser.sh",
            root,
        ],
    }
    if compare:
        steps["reproducibility"] = [
            sys.executable,
            "-B",
            "scripts/check-reproducibility.py",
            compare,
            root,
        ]
    return steps


def run(root, compare=None):
    repo = Path.cwd()
    report = json.loads((root / "candidates/build-report.json").read_text())
    export = root / "site-export.json"
    audit = json.loads(export.read_text())
    if audit.get("library") != "public":
        raise ValueError("Verify a public build before preparing deployment evidence")
    compiler = candidate_image(report)
    steps = release_steps(root, report, compare)
    data = dict(
        schema=1,
        status="running",
        source=report.get("source"),
        platform_image_id=report["platform_image_id"],
        image_id=report["image_id"],
        export=digest(export),
        checks={
            s: dict(status="skipped")
            for s in [
                *steps,
                "reproducibility",
                "visual",
                "independent_review",
                "physical_tests",
                "deployment",
            ]
        },
    )
    path = root / "release-verification.json"
    if path.is_symlink():
        raise ValueError("Linked verification record")

    def save():
        with TemporaryDirectory(dir=root) as scratch:
            f = Path(scratch) / path.name
            f.write_text(json.dumps(data, indent=2) + "\n")
            f.replace(path)

    save()
    with TemporaryDirectory(dir=root) as temp:
        evidence = Path(temp) / "checks.json"
        steps["site"] += ["--evidence", evidence]
        for name, cmd in steps.items():
            start = time.monotonic()
            entry = data["checks"][name]
            try:
                subprocess.run(
                    cmd, check=True, env=dict(os.environ, IMAGE_TAG=compiler)
                )
                if name == "browser":
                    data["browser_image_id"] = image_id("soso-browser:development")
                entry["status"] = "passed"
            except (OSError, subprocess.CalledProcessError) as exc:
                entry.update(
                    status="unavailable" if isinstance(exc, OSError) else "failed",
                    error=str(exc),
                )
                data["status"] = "failed"
                raise
            finally:
                if name == "site" and evidence.exists():
                    entry["results"] = json.loads(evidence.read_text())
                entry["seconds"] = round(time.monotonic() - start, 2)
                save()
    data["status"] = "passed"
    data["workshop_baseline"] = digest(repo / "shared/print-lab/verified.json")
    data["workshop_recipe"] = digest(repo / "build-container/Workshop.Dockerfile")
    save()
    inventory = root / "deployment-files.json"
    if inventory.is_symlink():
        raise ValueError("Linked deployment inventory")
    inventory.write_text(
        json.dumps(dict(files=deployment_files(audit["files"]))) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), os.getenv("SOSO_COMPARE_BUILD"))
