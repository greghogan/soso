"""Web-only entry points into the rendered lessons. No separate figure inventory."""
from html import escape
from .lessons import LessonParser
from pathlib import Path
import json
import re
from unicodedata import normalize

ASSETS = Path(__file__).with_name("catalog")


def guide_pages(root, event):
    for doc in event.get("documents", {}).values():
        name = doc.get("interactive")
        if name:
            path = Path(root) / event["path"] / name
            if path.is_file():
                yield name, path.read_text()


def lesson_records(root, event):
    """Use structured titles and routes for current renders, including cached builds."""
    if not event.get("documents"):
        return {}
    base = Path(event["path"])
    for manifest in (Path(root)/base/"research/render-manifest.json",
                     Path(root)/"build-logs"/base/"render-manifest.json"):
        if manifest.is_file():
            guides = json.loads(manifest.read_text()).get("guides", [])
            return {event["documents"][g["kind"]]["interactive"]:g["lessons"]
                    for g in guides if "lessons" in g and "interactive" in event["documents"].get(g["kind"],{})}
    return {}


def topic_index(root, event):
    """Limit search data to titles and local routes. Answers stay in the guide."""
    lessons = []
    metadata = lesson_records(root, event)
    for name, text in guide_pages(root, event):
        parsed = LessonParser(text).lessons
        if name in metadata:
            canonical = metadata[name]
            if [x["id"] for x in canonical] != list(parsed):
                raise ValueError(f"Lesson order differs from the renderer in {name}")
            for row in canonical:
                visible = parsed[row["id"]].title.strip()
                if normalize("NFKC",row["title"]) != normalize("NFKC",visible):
                    raise ValueError(f"Lesson title differs from the renderer in {name}#{row['id']}")
                lessons.append([name + "#" + row["id"], row["title"]])
            continue
        for lesson in parsed.values():
            if not lesson.title.strip():
                raise ValueError(f"Missing lesson title: {event['path']}/{name}#{lesson.key}")
            lessons.append([name + "#" + lesson.key, lesson.title.strip()])
    return escape(json.dumps(lessons, ensure_ascii=False, separators=(",", ":")))


def guide_finish(text, kind):
    """Install a single progressive enhancement on guides, never standalone models."""
    if not {'lesson','figure-enlarge'} <= LessonParser(text).classes:
        return text
    text = re.sub(r'<body\b([^>]*)>', lambda m: '<body'+re.sub(r'''\sdata-guide=(?:"[^"]*"|'[^']*')''','',m[1])+f' data-guide="{kind}">', text, count=1)
    # Create routes before standalone packaging. A new hash link inserted at
    # runtime in an iframe would navigate away from the embedded document.
    for anchor, title in (("orbit-lab", "Explore an orbit"), ("field-comparison", "Compare photos")):
        if f'id="{anchor}"' in text and f'data-activity="{anchor}"' not in text:
            link = f'<a data-activity="{anchor}" href="#{anchor}" hidden>{title}</a>'
            text = re.sub(r'(<div class="reading-links guide-tools">.*?)(</div>)',
                          lambda m: m[1] + link + m[2], text, count=1, flags=re.S)
    script = '<script defer src="figures.js"></script>'
    if script not in text:
        text = text.replace("</head>", script + "</head>", 1)
    return text
