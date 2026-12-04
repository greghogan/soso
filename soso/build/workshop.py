"""Isolate the CAD toolchain from the project and the host Python environment."""

import json, os, subprocess, sys
from ..assets.generated import cache_candidate, stage_workshop
from ..site.workshop import estimates


def run(repo, options):
    source = repo / "shared/print-lab"
    output = options.output.resolve()
    if (
        output.exists()
        or options.output.is_symlink()
        or not output.is_relative_to(repo / "build")
        or output.is_relative_to(repo / "build/site")
    ):
        raise ValueError("Choose a fresh folder under build/ outside the local site")
    previous = getattr(options, "previous", None)
    if previous:
        previous = previous.absolute()
        if (
            not previous.is_relative_to(repo / "build")
            or previous.resolve() != previous
            or not (previous / "review-jobs.json").is_file()
            or any(p.is_symlink() for p in previous.rglob("*"))
        ):
            raise ValueError(
                "Choose an unlinked previous workshop candidate under build/"
            )
    estimates(source, options.price_per_kg)
    output.mkdir(parents=True)
    monitor = [sys.executable, repo / "scripts/monitor_build.py", output]
    tag = "soso-workshop:development"
    # OpenCascade for this release has a Linux wheel for x86-64 only.
    with (repo / "build-container/Workshop.Dockerfile").open("rb") as recipe:
        subprocess.run(
            [*monitor, "docker", "build", "--platform", "linux/amd64", "-t", tag, "-"],
            stdin=recipe,
            check=True,
        )
    from .toolchain import image_id

    tag = image_id(tag)
    stage_workshop(repo, output / "baseline")
    subprocess.run(
        [
            *monitor,
            "docker",
            "run",
            "--platform",
            "linux/amd64",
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
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "-v",
            f"{output / 'baseline'}:/lab:ro",
            "-v",
            f"{output}:/out",
            *(["-v", f"{previous}:/previous:ro"] if previous else []),
            tag,
            "/out/candidate",
            *(["--previous", "/previous"] if previous else []),
            *(["--full"] if getattr(options, "full", False) else []),
            *(["--slice"] if options.slice else []),
        ],
        check=True,
    )
    import shutil

    from .trial import prepare

    dest = output / "candidate"
    prepare(
        output / "baseline",
        dest,
        options.price_per_kg,
        previous if not options.full else None,
        sliced=options.slice,
    )
    versions = json.loads((dest / "versions.json").read_text())
    versions["image_id"] = tag
    (dest / "versions.json").write_text(json.dumps(versions, indent=2) + "\n")
    from ..assets.promotion import review_record

    (dest / "review-template.json").write_text(
        json.dumps(review_record(output / "baseline", dest), indent=2) + "\n"
    )
    shutil.rmtree(output / "baseline")
    print(f"Cached {cache_candidate(repo, dest)} generated products. Review {dest}")
    return 0
