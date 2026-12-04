"""Create current ordinary ZIP distributions; never generate standalone HTML files."""

from pathlib import Path
import argparse, hashlib, json, zipfile
from .build_catalog import discover, event_landing, portable_navigation, companion_pdf
from .build_standalone import Compiler, license_files

ROOT = Path(__file__).resolve().parents[2]


def write_zip(stream, files):
    from shutil import copyfileobj

    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            script = name.endswith(".sh") and (
                data.read_bytes() if isinstance(data, Path) else data
            ).startswith(b"#!")
            info.external_attr = (0o100755 if script else 0o100644) << 16
            if isinstance(data, Path):
                with data.open("rb") as source, archive.open(info, "w") as target:
                    copyfileobj(source, target)
            else:
                archive.writestr(
                    info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9
                )


def zipped(files):
    import io

    stream = io.BytesIO()
    write_zip(stream, files)
    return stream.getvalue()


def checksum(stream):
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()


def write_runtime(target, root, event):
    with target.open("xb") as fh:
        write_zip(fh, runtime(root, event, disk_members=True))
    with target.open("rb") as fh:
        return dict(
            path=target.name,
            bytes=target.stat().st_size,
            sha256=checksum(fh),
            verified_members=verify(target),
        )


def inventory(files, sources=None):
    return {
        name: sources[name]
        if isinstance(data, Path)
        else {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        for name, data in sorted(files.items())
    }


def runtime(root, event, *, disk_members=False):
    base = Path(root) / event["path"]
    compiler = Compiler(base, include_pdfs=True, embed=False)
    compiler.compile()
    files = compiler.members
    peer = companion_pdf(root, event)
    landing = portable_navigation(
        event_landing(root, event, license_link=True),
        reference_peer=peer,
        source=event["path"] + "/index.html",
    )
    files.update(license_files(root))
    files["index.html"] = landing.encode()
    files["README.txt"] = (
        "Open index.html after extracting this event folder. All guide pages, model pages, assets and current PDFs are local. External source citations optionally use the internet. These ZIPs are ordinary multi-file offline bundles; a separate on-demand script can produce a single embedded HTML.\n"
    ).encode()
    files["MANIFEST.json"] = (
        json.dumps(
            inventory(files, compiler.sources), sort_keys=True, indent=2
        ).encode()
        + b"\n"
    )
    if not disk_members:
        return {
            name: data.read_bytes() if isinstance(data, Path) else data
            for name, data in files.items()
        }
    return files


def verify(path):
    with zipfile.ZipFile(path) as archive:
        corrupt = archive.testzip()
        if corrupt:
            raise ValueError(f"Corrupt member: {corrupt}")
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate archive member")
        records = json.loads(archive.read("MANIFEST.json"))
        if set(names) != set(records) | {"MANIFEST.json"}:
            raise ValueError("Archive contents disagree with manifest")
        for name, record in records.items():
            with archive.open(name) as source:
                digest = checksum(source)
            if (
                archive.getinfo(name).file_size != record["bytes"]
                or digest != record["sha256"]
            ):
                raise ValueError(f"Archive size or checksum mismatch: {name}")
    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-directory",
        type=Path,
        default=ROOT / "build/distributions",
        help="ZIP output directory (default: build/distributions)",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=ROOT / "build/candidates",
        help="Generated candidate tree (default: build/candidates)",
    )
    args = parser.parse_args()
    out = args.output_directory.resolve()
    if out.is_relative_to(ROOT) and not out.is_relative_to(ROOT / "build"):
        parser.error(
            "Choose an output directory under build/ or outside the source project"
        )
    out.mkdir(parents=True, exist_ok=True)
    from tempfile import TemporaryDirectory

    entries = discover(args.project_root)
    if not entries:
        parser.error(
            "No generated events found. Select a candidate directory with --project-root."
        )
    targets = [
        (event, out / f"{event['slug']}-{event['year']}-offline.zip")
        for event in entries
    ]
    for _, target in targets:
        if target.exists() or target.is_symlink():
            parser.error("Refusing to overwrite " + str(target))
    results = []
    with TemporaryDirectory(dir=out) as scratch:
        for event, target in targets:
            path = Path(scratch) / target.name
            record = write_runtime(path, args.project_root, event)
            results.append(dict(record, path=str(target)))
        for _, target in targets:
            (Path(scratch) / target.name).rename(target)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
