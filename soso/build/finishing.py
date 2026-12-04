"""Retain pristine reader inputs before catalog navigation and workshop injection."""

from pathlib import Path
from soso.build.files import copy
import json
from soso.digests import digest
from .products import digest as key_for


def capture(stage, output, event):
    from .release import capture as freeze

    freeze(stage, output)
    base = Path(event["path"])
    saved = output / "build-logs" / base
    data: dict[str, list[str]] = {}

    def save(kind, source, relative):
        dest = saved / relative
        dest.parent.mkdir(exist_ok=True, parents=True)
        copy(source, dest)
        data.setdefault(kind, []).append(dest.relative_to(output).as_posix())

    for f in sorted((stage / base / "web").rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(stage / base / "web")
        if f.suffix in {".html", ".css", ".js", ".json"}:
            save("web", f, "raw" / rel)
        else:
            data.setdefault("web", []).append(f.relative_to(stage).as_posix())
    # The shared renderer keeps TeX masters with its isolated source build.
    source = stage / base / "source"
    for f in sorted((source / "build").glob("*-worksheets.pdf")):
        save("worksheets", f, Path("build") / f.name)
    for f in sorted((source / "build/generated-diagrams").rglob("*")):
        if f.is_file():
            save("diagrams", f, f.relative_to(source))
    meta = stage / base / "research/render-manifest.json"
    if meta.is_file():
        data.setdefault("web", []).append(
            (saved / "render-manifest.json").relative_to(output).as_posix()
        )
    return data


def finish_key(source, keys, years, platform, entries=(), records=None):
    inputs = {}
    for name in (
        "soso",
        "shared/print-lab",
        "manifests",
        "LICENSES",
        "LICENSE.md",
        "NOTICE",
        "THIRD_PARTY_NOTICES.txt",
    ):
        item = source / name
        for p in item.rglob("*") if item.is_dir() else [item]:
            if not p.is_file() or "__pycache__" in p.parts or p.name == ".DS_Store":
                continue
            if name == "shared/print-lab" and p.suffix in (".png", ".stl", ".step"):
                continue
            rel = p.relative_to(source).as_posix()
            if name == "soso" and not rel.startswith(
                (
                    "soso/site/",
                    "soso/digests.py",
                    "soso/assets/generated.py",
                    "soso/build/dependencies.py",
                )
            ):
                continue
            if rel.startswith(
                (
                    "soso/site/package_",
                    "soso/site/standalone/",
                    "soso/site/build_standalone.",
                    "soso/site/dependencies.",
                    "soso/site/catalog/worksheet",
                )
            ):
                continue
            inputs[rel] = digest(p)
    if records is not None:
        # Index ordering is global. A reader only links to its own year's companion.
        policy = {
            k: v
            for k, v in inputs.items()
            if not k.startswith("manifests/") and not k.startswith("shared/print-lab/")
        }
        from ..assets.resources import scope_entries
        from ..assets.generated import inventory

        generated = inventory(source)
        for event in entries:
            base = event["path"]
            peer = next(
                (
                    e["path"]
                    for e in entries
                    if e["year"] == event["year"]
                    and e["slug"] == event.get("reference_companion")
                ),
                None,
            )
            lab = {}
            if "build" in event.get("documents", {}):
                include = scope_entries(source, [event])
                lab = {
                    k: v for k, v in inputs.items() if k.startswith("shared/print-lab/")
                }
                lab.update(
                    {r["path"]: r["sha256"] for r in generated if include(r["path"])}
                )
            records[base]["finish_key"] = key_for(
                [keys.get(base), platform, policy, lab, peer, keys.get(peer)]
            )
    return key_for([years, list(keys.items()), platform, inputs])


def restore_readers(stage, previous, report, files):
    if not previous or not files:
        return []
    old = json.loads((previous / "build-report.json").read_text()).get(
        "event_builds", {}
    )
    reused = []
    for base, record in report["event_builds"].items():
        if (
            not record.get("reused")
            or not record.get("finish_key")
            or old.get(base, {}).get("finish_key") != record["finish_key"]
        ):
            continue
        names = {
            n
            for n in files
            if n.startswith(base + "/web/") or n == base + "/index.html"
        }
        if not {base + "/web/index.html", base + "/index.html"} <= names:
            continue
        if not all(
            (previous / n).resolve() == (previous / n).absolute()
            and ".." not in Path(n).parts
            and digest(previous / n) == files[n]["sha256"]
            for n in names
        ):
            continue
        for n in names:
            dest = stage / n
            dest.parent.mkdir(parents=True, exist_ok=True)
            copy(previous / n, dest)
        reused.append(base)
    return reused


def reuse_finished(previous, output, report, files):
    if not previous or not files or "build-report.json" not in files:
        return False
    old = json.loads((previous / "build-report.json").read_text())
    if (
        old.get("finish_key") != report["finish_key"]
        or old.get("events") != report["events"]
    ):
        return False
    if not {"index.html", "catalog-data.json", "shared/reader-navigation.css"}.issubset(
        files
    ):
        return False
    for name, row in files.items():
        path = previous / name
        if (
            not path.is_file()
            or not path.resolve().is_relative_to(previous.resolve())
            or path.resolve() != path.absolute()
            or path.stat().st_size != row["bytes"]
            or digest(path) != row["sha256"]
        ):
            return False
    for name in files:
        if name != "build-report.json":
            dest = output / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            copy(previous / name, dest)
    from .release import refresh_runtime

    refresh_runtime(output)
    for key in (
        "typesetting_warnings",
        "web_dependencies",
        "output_web_dependencies",
        "photo_pixel_hashes",
        "pdfs",
        "status",
    ):
        report[key] = old[key]
    for base, entry in report["event_builds"].items():
        entry["intermediates"] = old["event_builds"][base].get("intermediates", {})
    report.update(jobs=0, reused_finish=True)
    return True
