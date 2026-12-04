#!/usr/bin/env python3
"""Render the shared guide and expand the offline specimen practice page."""
import json
import os
from functools import cache
from html import escape
from pathlib import Path
import subprocess
import sys

SRC = Path(__file__).resolve().parent
EVENT = SRC.parent
ROOT = EVENT.parents[2]
sys.path.insert(0, str(ROOT / "shared"))
from build_paths import event_output
from provenance import hydrate_photo


def entries_html(entries, atlas, get_photo):
    out = []
    for record in sorted(entries, key=lambda r: r["name"].casefold()):
        tags = ("State and National" if record["state_only"] else "All levels")
        if record["clues_provided"]:
            tags += " · Supplied clues"
        aliases = ", ".join(record.get("aliases", []))
        rock_context = record.get("rock_context", False)
        context = " · Sedimentary evaporite" if rock_context else ""
        searchable = ' '.join((record["name"], aliases, record["family"], record["type"], tags + context, record["evidence"], record.get("caution", "")))
        caution = f'<p class="caution">{escape(record["caution"])}</p>' if record.get("caution") else ''
        aka = f'<p class="meta">Also search: {escape(aliases)}</p>' if aliases else ''
        photos = atlas.get(record["id"], [])
        label = "View specimen photo" if len(photos) == 1 else "Compare specimen photos"
        gallery = ""
        if photos:
            gallery = f'<details class="specimen-photos"><summary>{label}</summary>'
            for view in photos:
                url, credit = get_photo(view["asset"], view["source_id"])
                gallery += (f'<figure><a href="{url}" aria-label="Open larger photo of {escape(record["name"])}">'
                            f'<img loading="lazy" src="{url}" alt="{escape(view["alt"])}"></a>'
                            f'<figcaption class="meta">{credit}</figcaption></figure>')
            gallery += '</details>'
        out.append(f'<article data-entry data-type="{record["type"]}" data-tier="{int(record["state_only"])}" '
                   f'data-rock-context="{int(rock_context)}" data-illustrated="{int(bool(photos))}" '
                   f'data-search="{escape(searchable)}"><h3>{escape(record["name"])}</h3>'
                   f'<p class="meta">{escape(record["family"])} · {tags}{context}</p>'
                   f'<p>{escape(record["evidence"])}</p>{caution}{aka}{gallery}</article>')
    return ''.join(out)


def stations_html(stations, get_photo):
    out = []
    for i, station in enumerate(stations, 1):
        views = []
        for view in station.get("views", []):
            url, credit = get_photo(view["asset"], view["source_id"], show_title=False)
            views.append(f'<figure><img loading="lazy" src="{url}" alt="{escape(view["alt"])}">'
                         f'<figcaption>{escape(view["label"])}<span class="meta photo-credit">{credit}</span>'
                         '</figcaption></figure>')
        title = escape(station.get("title", f"Station {i}"))
        out.append(f'<article class="station" id="{escape(station["id"])}"><h3>{title}</h3>'
                   + ('<div class="views">' + ''.join(views) + '</div>' if views else '')
                   + f'<p>{escape(station["question"])}</p><details><summary>Check your reasoning</summary>'
                   f'<p>{escape(station["answer"])}</p></details></article>')
    return ''.join(out)


def main():
    os.environ["SOSO_EVENT_DIR"] = str(EVENT)
    import build_thermo
    subprocess.run([sys.executable, str(ROOT / "shared/build_thermo.py"), *sys.argv[1:]], check=True)
    page = event_output(EVENT) / "web/interactives/reference.html"
    specimens = json.loads((SRC / "specimens.json").read_text())
    practice = json.loads((SRC / "practice-stations.json").read_text())
    photos = SRC / "photo-stations.json"
    photo_data = json.loads(photos.read_text())
    practice += photo_data["stations"]
    if len({station["id"] for station in practice}) != len(practice):
        raise ValueError("Duplicate practice station ID")
    by_photo = {view["source_id"]: view for station in photo_data["stations"] for view in station["views"]}
    atlas = {sid: [by_photo[pid] for pid in ids] for sid, ids in photo_data["specimen_photos"].items()}
    if not set(atlas).issubset(record["id"] for record in specimens):
        raise ValueError("Specimen gallery links to a non-index specimen")

    @cache
    def get_photo(asset, source_id, *, show_title=True):
        path = Path(asset)
        if path.is_absolute() or '..' in path.parts or not path.is_relative_to(Path("assets/specimens")):
            raise ValueError(f"Unexpected specimen asset path: {path}")
        credit = hydrate_photo({"path": path, "source_id": source_id}, EVENT)
        url = '../' + escape(build_thermo.web_asset(EVENT / path))
        title = credit["source_title"] if show_title else "Source image"
        caption = (f'<a href="{escape(credit["description_url"])}">{escape(title)}</a>'
                   f' · <a href="{escape(credit["license_url"])}">{escape(credit["credit"])}</a>')
        if credit["source_changes"]:
            caption += ' · ' + escape(credit["source_changes"])
        return url, caption

    markup = page.read_text().replace("@@SPECIMENS@@", entries_html(specimens, atlas, get_photo)).replace(
        "@@STATIONS@@", stations_html(practice, get_photo))
    page.write_text(markup)


if __name__ == "__main__":
    main()
