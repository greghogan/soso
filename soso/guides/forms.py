"""One origin for worksheet filenames, destinations, labels and content identity."""

import json
from hashlib import sha256
from html import escape
import re


def entry(slug, kind, lesson):
    form = lesson["worksheet"]
    key = form["id"]
    if not re.fullmatch("[A-Za-z0-9_-]+", key):
        raise ValueError(f"Invalid worksheet {key}")
    content = json.dumps(form, sort_keys=True, default=dict, ensure_ascii=False)
    return dict(
        id=key,
        lesson=lesson["id"],
        kind=kind,
        title=form["title"],
        status=form.get("status", "Practice sheet"),
        href=f"worksheets/{slug}-{key}.pdf",
        destination="worksheet:" + key,
        content_sha256=sha256(content.encode()).hexdigest(),
    )


def inventory(slug, guides):
    items = [
        entry(slug, g["kind"], row)
        for g in guides
        for row in g.get("lessons", [])
        if row.get("worksheet")
    ]
    if len({i["id"] for i in items}) != len(items):
        raise ValueError(f"Repeated worksheet ID in {slug}")
    return items


def link(item):
    return (
        f'<a class="sheet-file" href="{escape(item["href"])}" '
        'target="_blank" rel="noopener">Open worksheet PDF ↗</a>'
    )
