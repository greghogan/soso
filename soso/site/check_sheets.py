"""Validate each separate handout against the named page in its guide."""

from pathlib import Path
import sys
import json
import fitz
from html.parser import HTMLParser


class Sheets(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.paths = []
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "a" and "sheet-file" in d.get("class", "").split():
            if d.get("target") != "_blank":
                raise ValueError("Worksheet must open separately")
            self.paths.append(d["href"])


def same_printed_area(sheet, original, clip):
    """Separate type rasterization from changes to coordinates, rules or labels."""

    def pixels(page):
        return page.get_pixmap(clip=clip, dpi=144).samples

    if pixels(sheet) == pixels(original):
        return True
    # Independent XeTeX jobs can subset the same typeface differently. Never
    # accept a pixel discrepancy based on a percentage or color threshold alone.
    if (
        sheet.get_text("dict", clip=clip) != original.get_text("dict", clip=clip)
        or sheet.get_drawings() != original.get_drawings()
    ):
        return False
    levels = fitz.TOOLS.show_aa_level()
    if levels["graphics"] != levels["text"]:
        return False
    try:
        fitz.TOOLS.set_aa_level(0)
        return pixels(sheet) == pixels(original)
    finally:
        fitz.TOOLS.set_aa_level(levels["graphics"])


def check(root):
    seen = set()
    for event in json.loads((root / "catalog-data.json").read_text())["events"]:
        base = root / event["path"]
        for kind,doc in event["documents"].items():
            if not doc.get("interactive"):
                continue
            guide = base / doc["interactive"]
            paths = Sheets(guide).paths
            expected=[row["href"] for row in event.get("worksheets",[]) if row["kind"]==kind]
            if "worksheets" in event and paths!=expected:
                raise ValueError(f"Handout inventory mismatch in {guide}")
            if not paths:
                continue
            with fitz.open(base / doc["pdf"]) as pdf:
                names = pdf.resolve_names()
                for rel in paths:
                    path = guide.parent / rel
                    if path in seen:
                        raise ValueError(f"Duplicate handout {path}")
                    seen.add(path)
                    key = path.stem.removeprefix(event["slug"] + "-")
                    original = pdf[names["worksheet:" + key]["page"]]
                    with fitz.open(path) as handout:
                        sheet = handout[0]
                        rect = sheet.rect
                        footer = fitz.Rect(0, rect.height - 36, rect.width, rect.height)
                        clip = fitz.Rect(0, 0, rect.width, rect.height - 36)
                        if (
                            len(handout) != 1
                            or rect != original.rect
                            or sheet.get_text("words", clip=footer)
                        ):
                            raise ValueError(f"Unexpected page or footer in {path}")
                        if not same_printed_area(sheet, original, clip):
                            raise ValueError(
                                f"Printed area differs from guide in {path}"
                            )
    unlinked = set(root.glob("events/*/*/web/worksheets/*.pdf")) - seen
    if unlinked:
        raise ValueError(f"Unlinked worksheets {unlinked}")
    return len(seen)


if __name__ == "__main__":
    print(check(Path(sys.argv[1])))
