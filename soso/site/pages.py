"""Read HTML links consistently during candidate generation and site validation."""
from html.parser import HTMLParser
import re


def picture_sources(value):
    # Only descriptor separators delimit candidates. Data URLs can contain commas.
    while value.strip(" ,\t\r\n"):
        value = value.lstrip(" ,\t\r\n")
        match = re.match(r"\S+", value)
        token = match[0]
        yield token.rstrip(",")
        value = value[match.end():]
        if not token.endswith(","):
            value = value.partition(",")[2]


class Page(HTMLParser):
    def __init__(self, path=None):
        super().__init__()
        self.ids = set()
        self.links = []
        if path is not None:
            self.feed(path.read_text())
            self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value:
                continue
            if key == "id":
                self.ids.add(value)
            if key in ("href","src","poster"):
                self.links.append(value)
            if key == "srcset":
                self.links.extend(picture_sources(value))
