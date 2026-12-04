"""Freeze the exact inputs used to create offline collections alongside candidates."""

import json
from pathlib import Path
from soso.build.files import copy
import shutil
import subprocess
import os
from tempfile import TemporaryDirectory
from ..digests import digest

SNAPSHOT = Path("build-logs/release")


def capture(stage, output):
    dest = output / SNAPSHOT
    if dest.exists():
        return
    dest.mkdir(parents=True)
    for name in (
        "soso",
        "shared/print-lab",
        "manifests",
        "LICENSES",
        "LICENSE.md",
        "NOTICE",
        "THIRD_PARTY_NOTICES.txt",
    ):
        p = stage / name
        if p.is_dir():
            shutil.copytree(
                p,
                dest / name,
                copy_function=copy,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
            )
        elif p.is_file():
            copy(p, dest / name)
    recipe = Path("/source/build-container/Browser.Dockerfile")
    if not recipe.is_file():
        recipe = (
            Path(__file__).resolve().parents[2] / "build-container/Browser.Dockerfile"
        )
    if recipe.is_file():
        copy(recipe, dest / "Browser.Dockerfile")
    record_inputs(dest)


def refresh_runtime(output):
    """Refresh frozen packaging inputs on catalog hits, retaining staged workshop binaries."""
    dest = output / SNAPSHOT
    if not (dest / "release-inputs.json").is_file():
        return
    repo = Path(__file__).resolve().parents[2]
    shutil.rmtree(dest / "soso")
    shutil.copytree(
        repo / "soso",
        dest / "soso",
        copy_function=copy,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )
    recipe = repo / "build-container/Browser.Dockerfile"
    if recipe.is_file():
        copy(recipe, dest / "Browser.Dockerfile")
    record_inputs(dest)


def record_inputs(dest):
    records = {
        p.relative_to(dest).as_posix(): digest(p)
        for p in sorted(dest.rglob("*"))
        if p.is_file() and p != dest / "release-inputs.json"
    }
    (dest / "release-inputs.json").write_text(json.dumps(records, indent=2) + "\n")


def select_release(root, args):
    """A previously built selection stays usable after a season rolls over."""
    from ..site.event_registry import select_editions

    path = root / "site/catalog-data.json"
    if not path.is_file():
        raise ValueError(f"Missing {path}. Build the selected editions first.")
    catalog = json.loads(path.read_text())
    events = catalog["events"]
    years = (
        "all"
        if args.all_years
        else ",".join(args.year or []) or os.getenv("SOSO_BUILD_YEAR") or "all"
    )
    if years == "current":
        years = str(catalog.get("default_year") or max(int(x["year"]) for x in events))
    return select_editions(
        root, events, years, slugs=args.events, division=args.division
    )[1]


def package(repo, root, target, collection, paths):
    from ..site.identity import check_pair
    from ..site.verify import check_export

    candidates = root / "candidates"
    site = root / "site"
    check_pair(site, candidates, verify_files=True)
    check_export(root)
    snapshot = candidates / SNAPSHOT
    if not (snapshot / "release-inputs.json").is_file():
        raise ValueError("Build candidates with a release snapshot before packaging")
    if (
        target.resolve() != target.absolute()
        or target.exists()
        or target.is_symlink()
        or (target.is_relative_to(repo) and not target.is_relative_to(repo / "build"))
    ):
        raise ValueError(f"Choose a new output outside source folders: {target}")
    if any(
        target.is_relative_to(p)
        for p in (candidates, site, root / ".next", root / ".previous")
    ):
        raise ValueError("Collections must be outside site and candidates")
    target.parent.mkdir(parents=True, exist_ok=True)
    from .toolchain import browser, candidate_image

    recipe_path = snapshot / "Browser.Dockerfile"
    if not recipe_path.exists():
        recipe_path = repo / "build-container/Browser.Dockerfile"
    compiler = candidate_image(
        json.loads((candidates / "build-report.json").read_text())
    )
    image_id = browser(recipe_path, compiler)
    with TemporaryDirectory(dir=target.parent) as folder:
        work = Path(folder)
        command = [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--read-only",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "--tmpfs",
            "/tmp:exec",
            "--shm-size=512m",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "-v",
            f"{snapshot}:/source:ro",
            "-v",
            f"{site}:/release/site:ro",
            "-v",
            f"{root / 'site-export.json'}:/release/site-export.json:ro",
            "-v",
            f"{candidates}:/release/candidates:ro",
            "-v",
            f"{work}:/out",
            image_id,
            "-m",
            "soso.site.package_collections",
            collection,
            "--site",
            "/release/site",
            "--candidates",
            "/release/candidates",
            "--output-directory",
            "/out/collections",
        ]
        for path in paths:
            command += ["--edition", path]
        subprocess.run(command, check=True)
        output = work / "collections"
        inventory = {
            p.relative_to(output).as_posix(): digest(p)
            for p in sorted(output.rglob("*"))
            if p.is_file()
        }
        (output / "checksums.json").write_text(
            json.dumps(
                dict(
                    schema=1,
                    packager_image=image_id,
                    recipe=digest(recipe_path),
                    candidate=digest(candidates / "output-manifest.json"),
                    files=inventory,
                ),
                indent=2,
            )
            + "\n"
        )
        output.rename(target)
    print(f"Collections written to {target}")
    return 0
