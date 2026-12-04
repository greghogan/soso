"""Report exported web images and fonts with no static reference."""
import argparse
import json
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote

from export_site import IMAGE_EXTENSIONS


ASSETS = IMAGE_EXTENSIONS | {".woff", ".woff2"}
TEXT = {".html", ".css", ".js", ".json", ".svg"}
URL = re.compile(
    r"""(?<=[\x22'\s(,=])([^\s\x22'()?,#<>:]+\.(?:svg|png|jpe?g|webp|gif|woff2?))(?=[?#\x22')\s,]|$)""",
    re.IGNORECASE,
)


def audit(site):
    files = {path.relative_to(site) for path in site.rglob("*") if path.is_file()}
    assets = {path for path in files if path.suffix.lower() in ASSETS}
    referenced = set()
    for path in sorted(files):
        if path.suffix.lower() not in TEXT or path.name in {"MANIFEST.json", "catalog-data.json"}:
            continue
        for match in URL.finditer((site / path).read_text()):
            url = unquote(match[1])
            if url.startswith(("/", "//")):
                continue
            target = Path(posixpath.normpath(posixpath.join(path.parent.as_posix(), url)))
            if target in assets:
                referenced.add(target)
    return {
        "assets": len(assets),
        "referenced": len(referenced),
        "unreferenced": [
            {"path": path.as_posix(), "bytes": (site / path).stat().st_size}
            for path in sorted(assets - referenced)
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    args = parser.parse_args()
    if not (args.site / "catalog-data.json").is_file():
        parser.error("Choose an exported catalog such as build/site")
    print(json.dumps(audit(args.site), indent=2))
