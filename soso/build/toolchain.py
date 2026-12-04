"""Resolve immutable, platform-specific toolchain identities for planning and execution."""

import os, subprocess, sys
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]


def resolve(image=None):
    name = image or os.getenv("IMAGE_TAG", "soso-builder:development")
    words = subprocess.check_output(
        ["sh", ROOT / "build-container/image-identity.sh", name],
        text=True,
        timeout=20,
        stderr=subprocess.PIPE,
    ).split()
    if len(words) != 2:
        raise ValueError("Docker did not resolve the compiler")
    return tuple(words)


def image_id(name):
    return subprocess.check_output(
        ["docker", "image", "inspect", "--format", "{{.Id}}", name], text=True
    ).strip()


def candidate_image(report):
    """BuildKit can replace an index while retaining the identical platform manifest."""
    original = report["image_id"]
    try:
        current, platform = resolve()
    except (OSError, ValueError, subprocess.SubprocessError):
        return image_id(original)
    if platform == report.get("platform_image_id") or current == original:
        return current
    return image_id(original)


def browser(recipe, compiler=None):
    compiler = compiler or resolve()[0]
    alias = "soso-compiler:" + uuid4().hex
    subprocess.run(["docker", "tag", compiler, alias], check=True)
    try:
        if image_id(alias) != compiler:
            raise ValueError("Unexpected compiler image")
        with recipe.open("rb") as stream:
            subprocess.run(
                [
                    "docker",
                    "build",
                    "--build-arg",
                    "COMPILER=" + alias,
                    "-t",
                    "soso-browser:development",
                    "-",
                ],
                stdin=stream,
                stdout=sys.stderr,
                check=True,
            )
        return image_id("soso-browser:development")
    finally:
        subprocess.run(["docker", "image", "rm", alias], stdout=sys.stderr, check=False)


if __name__ == "__main__":
    if sys.argv[1:] == ["browser"]:
        print(browser(ROOT / "build-container/Browser.Dockerfile"))
    else:
        print(*resolve(*sys.argv[1:]))
