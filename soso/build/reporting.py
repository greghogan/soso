"""Candidate document inventory including loose worksheets."""

from ..site.identity import digest


def pdf_inventory(output):
    import fitz

    records = []
    for path in sorted(output.rglob("*.pdf")):
        if path.is_relative_to(output / "build-logs"):
            continue
        with fitz.open(path) as doc:
            records.append(
                {
                    "path": path.relative_to(output).as_posix(),
                    "pages": len(doc),
                    "sha256": digest(path),
                }
            )
    return records
