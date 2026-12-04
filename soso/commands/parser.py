"""Build, check and package the SOSO library. Use publish to dispatch a GitHub Pages deployment."""

from __future__ import annotations

import argparse
from pathlib import Path


def parser():
    cli = argparse.ArgumentParser(prog="soso", description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    for action, help_text in (
        ("workshop", "Rebuild and compare CAD products in Docker"),
        ("review-index", "Index local review proofs without changing reviewer notes"),
        ("compare", "Compare published PDF pages with an approved site"),
        ("storage", "Measure local outputs and free space"),
        (
            "season",
            "Compare registered years, check profiles or create an unpublished draft",
        ),
        ("doctor", "Inspect local tools and locks"),
        ("install", "Verify and install a staged build"),
        ("recover", "Roll back a marked interrupted installation"),
        ("explain", "Show product invalidations for selected events"),
        ("status", "Show configured seasons, local site and disk usage"),
        ("plan", "Show the proposed edition list and output location"),
        ("build", "Build the local library or an isolated preview"),
        ("publish", "Dispatch the GitHub Pages workflow on remote main"),
        ("check", "Run source, model and optional candidate tests"),
        ("verify", "Verify the local site, catalog and exported file hashes"),
        ("package", "Create downloadable collections in a new directory"),
        ("assets", "Run the existing asset tools"),
        ("clean", "Remove known build products including the local site"),
    ):
        command = commands.add_parser(action, help=help_text, description=help_text)
        if action == "season":
            command.add_argument(
                "operation", choices=("validate", "diff", "create", "snapshot")
            )
            command.add_argument("year", type=int)
            command.add_argument("--from", dest="source", type=int)
            command.add_argument("--output", type=Path)
            continue
        if action == "workshop":
            command.add_argument("output", type=Path)
            command.add_argument("--full", action="store_true")
            command.add_argument("--previous", type=Path)
            command.add_argument("--slice", action="store_true")
            command.add_argument("--price-per-kg", type=float)
            continue
        if action == "review-index":
            command.add_argument("--year", required=True)
        if action == "compare":
            command.add_argument("baseline", type=Path)
            command.add_argument("--root", type=Path)
            command.add_argument("--json", action="store_true")
        if action == "clean":
            group = command.add_mutually_exclusive_group()
            for target in (
                "staged",
                "failures",
                "candidates",
                "previews",
                "packages",
                "site",
                "asset-cache",
                "venv",
            ):
                group.add_argument(
                    "--" + target, action="store_const", const=target, dest="target"
                )
        if action == "assets":
            command.add_argument(
                "tool",
                choices=(
                    "setup",
                    "fetch",
                    "sync",
                    "verify",
                    "library",
                    "verify-links",
                    "project",
                    "recovery",
                    "aliases",
                    "gc",
                    "promote",
                ),
            )
            command.add_argument("options", nargs=argparse.REMAINDER)
            continue
        if action == "package":
            command.add_argument(
                "collection",
                choices=("offline", "worksheets", "guides", "workshop", "all"),
            )
            command.add_argument("--output-directory", type=Path)
        if action in ("build", "plan", "explain", "check", "package"):
            command.add_argument(
                "events", nargs="*", metavar="EVENT", help="Registered event slugs"
            )
            command.add_argument("--division", type=str.upper, choices=("B", "C"))
        if action in ("build", "plan", "explain", "publish", "package", "check"):
            choice = command.add_mutually_exclusive_group()
            choice.add_argument(
                "--year",
                "--years",
                action="append",
                help="Year or comma list (first opens by default), current or all. Repeatable.",
            )
            choice.add_argument(
                "--all-years",
                action="store_true",
                help="Include every registered season",
            )
        if action in ("plan", "build", "explain"):
            command.add_argument(
                "--preview",
                action="store_true",
                help="Keep the main local site untouched",
            )
            command.add_argument(
                "--force",
                action="store_true",
                help="Ignore candidate and export caches",
            )
            mode = command.add_mutually_exclusive_group()
            mode.add_argument(
                "--document",
                choices=("exam", "build", "study"),
                help="Compile only this PDF for one event. No website is generated.",
            )
            mode.add_argument(
                "--web",
                action="store_true",
                help="Render an isolated HTML preview without compiling PDFs",
            )
            mode.add_argument(
                "--pdf",
                action="store_true",
                help="Build a preview and list its full-resolution PDF paths",
            )
            mode.add_argument(
                "--exam",
                action="store_true",
                help="Preview editions with exam references and list those PDFs",
            )
            command.add_argument("--output", type=Path, help="Alternate build root")
            command.add_argument(
                "--stage-only",
                action="store_true",
                help="Stop after verification, before installing the site",
            )
            command.add_argument(
                "--site-only",
                action="store_true",
                help="Discard candidate products after installation",
            )
        if action in ("clean", "publish", "build"):
            command.add_argument("--dry-run", action="store_true")
        if action in (
            "verify",
            "check",
            "status",
            "package",
            "storage",
            "install",
            "recover",
            "clean",
        ):
            command.add_argument(
                "--root", type=Path, help="Build root containing site/ and candidates/"
            )
        if action in (
            "status",
            "plan",
            "verify",
            "storage",
            "doctor",
            "explain",
            "build",
            "install",
        ):
            command.add_argument("--json", action="store_true")
        if action == "verify":
            command.add_argument("--evidence", type=Path)
            command.add_argument("--review-record", type=Path)
            command.add_argument(
                "--local-assets",
                action="store_true",
                help="Verify private library hard links on this machine",
            )
            for option in ("public", "browser", "worksheets", "workshop"):
                command.add_argument("--" + option, action="store_true")
            command.add_argument(
                "--links",
                action="store_true",
                help="Also check local HTML links and anchors",
            )
            command.add_argument(
                "--pdf",
                action="store_true",
                help="Also check compiled citations using Docker",
            )
            command.add_argument(
                "--visual",
                metavar="BASELINE",
                type=Path,
                help="Compare candidate PDF pages to an approved directory using Docker",
            )
        if action == "check":
            command.add_argument(
                "--candidates",
                type=Path,
                help="Include integration tests against this candidate tree",
            )
    return cli
