"""Replace known HTML elements in place without serializing the rest of the reader."""

from html.parser import HTMLParser
from dataclasses import dataclass
import re


@dataclass
class Element:
    tag: str
    attrs: dict
    start: int
    content: int
    closing: int = 0
    end: int = 0

    def has(self, name):
        return name in (self.attrs.get("class") or "").split()


class Markup(HTMLParser):
    def __init__(self, text, tags):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.lines = [0] + [m.end() for m in re.finditer("\n", text)]
        self.open: dict[str, list[Element]] = {tag: [] for tag in tags}
        self.nodes = []
        self.feed(text)
        self.close()

    def position_in_text(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in self.open:
            start = self.position_in_text()
            node = Element(
                tag, dict(attrs), start, start + len(self.get_starttag_text() or "")
            )
            self.open[tag].append(node)
            self.nodes.append(node)

    def handle_endtag(self, tag):
        if self.open.get(tag):
            node = self.open[tag].pop()
            node.closing = self.position_in_text()
            node.end = self.text.index(">", node.closing) + 1

    def find(self, tag, cls):
        return next(
            (n for n in self.nodes if n.end and n.tag == tag and n.has(cls)), None
        )

    def edit(self, changes):
        cursor = 0
        chunks: list[str] = []
        for start, end, data in sorted(changes, key=lambda edit: edit[:2]):
            if start < cursor:
                continue
            chunks.extend((self.text[cursor:start], data))
            cursor = end
        return "".join(chunks) + self.text[cursor:]


def header(text, nav, source, nested):
    tree = Markup(text, ("body", "header", "nav", "a"))
    changes = []
    for node in tree.nodes:
        if not node.end:
            continue
        if (
            node.tag == "nav"
            and (
                node.has("toplinks")
                or node.has("soso-nav")
                or node.attrs.get("id") == "guide-return-nav"
            )
        ) or (node.tag == "a" and (node.has("brand") or node.has("site-source"))):
            changes.append((node.start, node.end, ""))
    body = next((n for n in tree.nodes if n.tag == "body"), None)
    head = next((n for n in tree.nodes if n.tag == "header" and n.end), None)
    if (
        nested
        and body
        and not tree.find("header", "model-header")
        and (not head or not body.attrs)
    ):
        changes.append(
            (
                body.content,
                body.content,
                '<header class="model-header">' + nav + source + "</header>",
            )
        )
    elif head:
        changes.extend(
            ((head.content, head.content, nav), (head.closing, head.closing, source))
        )
    return tree.edit(changes)


def guide_actions(text, actions):
    tree = Markup(text, ("div", "section"))
    links = tree.find("div", "reading-links")
    intro = tree.find("section", "guide-heading")
    models = tree.find("section", "explorers")
    changes = [(links.start, links.end, actions)] if links else []
    if intro and models and models.attrs.get("id") == "explorers":
        changes.extend(
            [
                (models.start, models.end, ""),
                (intro.end, intro.end, text[models.start : models.end]),
            ]
        )
    return tree.edit(changes)


def library_link(html, anchor):
    tree = Markup(html, ("a",))
    source = tree.find("a", "site-source")
    link = tree.find("a", "asset-library")
    if link:
        return tree.edit([(link.start, link.end, anchor)])
    if not source:
        raise ValueError("Missing site navigation source anchor")
    return tree.edit([(source.start, source.start, anchor)])


def remove_credits(text, name):
    tree = Markup(text, ("footer", "span"))
    notice = "Not affiliated with or endorsed by Science Olympiad."
    known = {
        v + " " + notice
        for v in (
            "Independent practice.",
            "Independent SOSO learning material.",
            name + ".",
        )
    }
    edits = []
    for node in tree.nodes:
        if not node.end:
            continue
        content = text[node.content : node.closing]
        if node.tag == "footer" and (
            node.has("footer") or node.has("soso-credit") or content in known
        ):
            edits.append((node.start, node.end, ""))
        elif (
            node.tag == "span" and node.has("affiliation-notice") and content == notice
        ):
            edits.append(
                (
                    node.start - int(text[node.start - 1 : node.start] == " "),
                    node.end,
                    "",
                )
            )
    return tree.edit(edits)


def resources(text, css, script):
    tree = Markup(text, ("link", "head", "body", "script"))
    edits = []
    for node in tree.nodes:
        if (
            node.tag == "head"
            and node.end
            and not any(n.attrs.get("href") == css for n in tree.nodes)
        ):
            edits.append(
                (
                    node.closing,
                    node.closing,
                    '<link rel="stylesheet" href="' + css + '">',
                )
            )
        if (
            node.tag == "body"
            and node.end
            and script
            and not any("data-model-controls" in n.attrs for n in tree.nodes)
        ):
            edits.append(
                (
                    node.closing,
                    node.closing,
                    "<script data-model-controls>" + script + "</script>",
                )
            )
    return tree.edit(edits)
