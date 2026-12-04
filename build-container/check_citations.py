"""Check the citations delivered in a candidate or exported catalog, offline."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shared"))
sys.path.insert(0, str(ROOT))
from soso.guides.render import load_guide, source_rows


class GuideLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lessons = {}
        self.entries = {}
        self.lesson = None
        self.entry = None
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if tag == "article" and "lesson" in classes:
            self.lesson = attrs["id"]
            self.lessons[self.lesson] = set()
        if tag == "div" and "source-entry" in classes:
            self.entry = attrs["id"].removeprefix("source-")
            if self.entry in self.entries:
                raise ValueError(f"Repeated bibliography entry {self.entry}")
            self.entries[self.entry] = set()
        if self.entry is not None and tag == "div":
            self.depth += 1
        if tag == "a":
            url = attrs.get("href", "")
            if self.lesson and url.startswith("#source-"):
                self.lessons[self.lesson].add(url.removeprefix("#source-"))
            if self.entry and url.startswith(("http://", "https://")):
                self.entries[self.entry].add(url)

    def handle_endtag(self, tag):
        if tag == "article":
            self.lesson = None
        if tag == "div" and self.entry is not None:
            self.depth -= 1
            if self.depth == 0:
                self.entry = None


def pdf_urls(path):
    from pypdf import PdfReader

    links = set()
    with path.open("rb") as stream:
        for page in PdfReader(stream).pages:
            for ref in page.get("/Annots", []):
                action = ref.get_object().get("/A")
                if action and action.get_object().get("/S") == "/URI":
                    links.add(str(action.get_object()["/URI"]))
    return links


def literal_citations(template):
    """Read literal external targets in authored TeX, ignoring comments and macro parameters."""
    lines = (re.split(r"(?<!\\)%", line, maxsplit=1)[0] for line in template.splitlines())
    urls = re.findall(r"\\(?:href|url)\{(https?://[^{}\s]+)\}", "\n".join(lines))
    return {re.sub(r"\\([%#_&])", r"\1", url) for url in urls
            if not re.search(r"(?<!\\)#[1-9]", url)}


def check_event(product, event):
    base = product / event["path"]
    source = ROOT / event["path"] / "source"
    config_file = source / "guide-config.json"
    config = json.loads(config_file.read_text()) if config_file.exists() else {}
    names = ("thermodynamics-source-registry.json", "source-registry.json", "thermodynamics-sources.json")
    registry_path = next((directory / name for directory in (source, source.parent / "research")
                          for name in names if (directory / name).is_file()), None)
    if registry_path is None:
        return ["Missing event source registry"]
    local = source_rows(registry_path)
    records = dict(local)
    for group in config.get("source_imports", []):
        imported = source_rows(ROOT / group["file"])
        records.update((sid, imported[sid]) for sid in group["ids"])

    guide_files = {kind: filename for kind, filename, *_ in config.get("guides", [])}
    delivered = set()
    entries_seen = set()
    errors = []
    for kind, doc in event["documents"].items():
        pdf = pdf_urls(base / doc["pdf"])
        delivered.update(pdf)
        home = "../../../index.html"
        breadcrumbs = {home, f"{home}#year-{base.name}", "./index.html"}
        if breadcrumbs & pdf:
            for url in breadcrumbs - pdf:
                errors.append(f"{kind}: missing relative PDF breadcrumb {url}")
            for url in breadcrumbs & pdf:
                target = url.partition("#")[0]
                if not (base / target).is_file():
                    errors.append(f"{kind}: missing PDF breadcrumb target {target}")
        if kind == "exam":
            for file in (source / "exam-reference").glob("*.tex"):
                if file.stem in {"station-b", "station-c"} and not file.stem.endswith(event["division"].lower()):
                    continue
                for url in literal_citations(file.read_text()) - pdf:
                    errors.append(f"{kind}/{file.name}: PDF missing {url}")
        if "interactive" not in doc:
            continue
        reader = GuideLinks()
        reader.feed((base / doc["interactive"]).read_text())
        if kind in guide_files:
            file = source / guide_files[kind]
        elif (source / "lessons.json").is_file():
            file = source / "lessons.json"
        else:
            file = source / f"{event['slug'].rsplit('-', 1)[0]}-{kind}.json"
        lessons, _ = load_guide(file)
        for lesson in lessons:
            for ref in lesson.get("sources", []):
                sid = ref.get("id", ref.get("url")) if isinstance(ref, dict) else ref
                if sid not in reader.lessons.get(lesson['id'], set()):
                    errors.append(f"{kind}/{lesson['id']}: missing lesson link to {sid}")
        for lesson_id, ids in reader.lessons.items():
            for sid in ids - reader.entries.keys():
                errors.append(f"{kind}/{lesson_id}: unresolved bibliography entry {sid}")
        for sid, urls in reader.entries.items():
            entries_seen.add(sid)
            expected = records.get(sid, {}).get("url")
            if expected and expected not in urls:
                errors.append(f"{kind}/{sid}: bibliography missing {expected}")
            fallback = records.get(sid, {}).get("archive_url")
            if fallback and fallback not in urls:
                errors.append(f"{kind}/{sid}: bibliography missing the archived copy")
            for url in urls:
                if url not in pdf and quote(url, safe=":/?#[]@!$&'()*+,;=%") not in pdf:
                    errors.append(f"{kind}/{sid}: companion PDF missing {url}")
            delivered.update(urls)
    for sid, record in local.items():
        if record.get("url"):
            if record["url"] not in delivered:
                errors.append(f"{sid}: no reader link to {record['title']} ({record['url']})")
        elif sid not in entries_seen:
            errors.append(f"{sid}: print-only citation missing from bibliography")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", type=Path)
    product = parser.parse_args().product
    events = json.loads((product / "catalog-data.json").read_text())["events"]
    errors = [f"{event['path']}: {message}" for event in events for message in check_event(product, event)]
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Verified lesson, bibliography and PDF citations for {len(events)} event editions.")


if __name__ == "__main__":
    main()
