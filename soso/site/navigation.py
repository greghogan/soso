"""Common URL rules for event downloads and self-contained readers."""

from dataclasses import dataclass
from .markup import Markup
from html import escape as esc
from urllib.parse import quote
from pathlib import Path
import os


def href(source, target):
    return quote(
        os.path.relpath(target, str(Path(source).parent)).replace(os.sep, "/"),
        safe="/.-",
    )


PUBLIC_HOME = "https://greghogan.github.io/soso/"
SOURCE_URL = "https://github.com/greghogan/soso"


@dataclass(frozen=True)
class CatalogLinks:
    home: str

    def year(self, year):
        if len(year) != 4 or not year.isascii() or not year.isdigit():
            raise ValueError(f"Invalid catalog year {year}")
        return f"{self.home}#year-{year}"

    @classmethod
    def local(cls, source):
        return cls(href(source, "index.html"))


def opening(node, **overrides):
    attributes = {**node.attrs, **overrides}
    return (
        "<"
        + node.tag
        + "".join(
            " " + k + ("" if v is None else '="' + esc(v) + '"')
            for k, v in attributes.items()
        )
        + ">"
    )


def portable_navigation(text, *, reference_peer=None, source=None):
    """Rewrite actual catalog and companion links, retaining nested labels."""
    tree = Markup(text, ("a", "link"))
    online = CatalogLinks(PUBLIC_HOME)
    peer = href(source, reference_peer) if reference_peer and source else None
    changes = []
    for node in tree.nodes:
        attrs = node.attrs
        target = attrs.get("href")
        if node.tag == "link":
            if target == "../../../shared/reader-navigation.css":
                changes.append(
                    (node.start, node.content, opening(node, href="web/navigation.css"))
                )
            continue
        if not node.end:
            continue
        if node.has("site-source") and target == SOURCE_URL:
            changes.append((node.start, node.end, ""))
            continue
        title = "Online catalog; requires internet"
        if "data-soso-home" in attrs:
            dest = online.home
        elif "data-soso-year" in attrs:
            dest = online.year(attrs["data-soso-year"] or "")
        elif peer and target == peer:
            dest = online.home + quote(reference_peer, safe="/.-")
            title = "Separate download; requires internet"
        else:
            continue
        changes.append(
            (node.start, node.content, opening(node, href=dest, title=title))
        )
    return tree.edit(changes)


def pdf_labels(text, links):
    tree = Markup(text, ("a",))
    labels = dict(links)
    return tree.edit(
        [
            (node.content, node.closing, labels[filename])
            for node in tree.nodes
            if node.end
            and "<" not in text[node.content : node.closing]
            and (
                filename := (node.attrs.get("href") or "")
                .partition("#")[0]
                .rsplit("/", 1)[-1]
            )
            in labels
        ]
    )
