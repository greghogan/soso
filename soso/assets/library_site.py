"""Generate the site library. Publication reads tracked records only."""

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

from .asset_library import LIBRARY_GROUPS, https, inventory, publish_index, render

ROOT = Path(__file__).resolve().parents[2]
PUBLIC_FIELDS = {
    "id",
    "years",
    "title",
    "events",
    "type",
    "license",
    "url",
    "page",
    "archive",
}
PRIVATE = re.compile(
    r"file:/|private-resources|/Users/|assets/cache/|local_source|backup_approved|X-Amz-|[?&](?:token|signature|key|password|access_token)=",
    re.I,
)


def public_rows(root, badges):
    for row in inventory(
        root, None, root / "manifests/external-assets.json", badges, research=False
    ):
        yield dict(
            id=row["id"],
            name=row["name"],
            creator=row.get("creator"),
            title=row["title"],
            events=row["events"],
            years=row["years"],
            type=row.get("format") or Path(row["name"]).suffix[1:].upper() or "Image",
            kind="Build",
            license=row["license"],
            page=row["page"],
            url=row["url"],
            archive="",
            backup="",
            notes="",
        )
    approved = set()
    for item in json.loads((root / "manifests/public-research.json").read_text()):
        if item.keys() - PUBLIC_FIELDS or PRIVATE.search(json.dumps(item)):
            raise ValueError("Private or unexpected field in public research catalog")
        if (
            not re.fullmatch("reading-[0-9a-f]{16}", item.get("id", ""))
            or item["id"] in approved
            or not item.get("years")
            or any(not re.fullmatch(r"\d{4}", year) for year in item["years"])
        ):
            raise ValueError(
                "Expected a unique approved reading with explicit editions"
            )
        approved.add(item["id"])
        row = dict(
            events=[],
            page="",
            url="",
            archive="",
            license="",
            backup="",
            notes="",
            kind="Research",
        )
        row.update(item)
        row["name"] = row["title"]
        yield row


def edition_rows(rows, events, selection=None):
    """Normalize public and private usage records with the same explicit edition scope."""
    registered = {e["slug"] for e in events}
    allowed = {
        (e["slug"], str(e["year"]))
        for e in (events if selection is None else selection)
    }
    for source in rows:
        row = dict(source)
        years = set(map(str, row.get("years", ())))
        slugs = set(row["events"])
        pairs = {
            (s, y)
            for s, y in allowed
            if (not slugs & registered or s in slugs) and (not years or y in years)
        }
        if selection is not None and not pairs and (years or slugs & registered):
            continue
        if years:
            row["years"] = (
                sorted(years & {y for _, y in pairs})
                if selection is not None
                else sorted(years)
            )
        row["events"] = [
            s
            for s in row["events"]
            if s not in registered or any(k == s for k, _ in pairs)
        ]
        yield row


def library(root, public, selection=None):
    events = json.loads((root / "manifests/events.json").read_text())["events"]
    badges = {e["slug"]: e["name"] for e in events}
    badges.update(LIBRARY_GROUPS)
    years = defaultdict(set)
    for event in events:
        years[event["slug"]].add(str(event["year"]))
    if public:
        rows = list(public_rows(root, badges))
    else:
        rows = []
        index, _, _ = publish_index(
            root,
            root / "assets/cache",
            root / "manifests/external-assets.json",
            collect=rows,
        )
        for row in rows:
            row["alias"] = index.parent.as_uri() + "/" + row["alias"]
            if row["status"] == "Available":
                local = Path(unquote(urlsplit(row["alias"]).path))
                if (
                    not local.is_file()
                    or local.is_symlink()
                    or not local.is_relative_to(index.parent / "files")
                ):
                    raise ValueError(f"Invalid local asset alias {local}")
    selections = json.loads((root / "manifests/public-research.json").read_text())
    if not public:
        from .resources import bind

        path = root / "assets/public-selections.json"
        selected = (
            {r["fields"]["id"]: r["copies"] for r in json.loads(path.read_text())}
            if path.is_file()
            else None
        )
        bind([row for row in rows if row["kind"] == "Research"], selections, selected)
    for row in rows:
        if public:
            links = [row[key] for key in ("url", "page", "archive") if row[key]]
            if not links or any(not https(url) or PRIVATE.search(url) for url in links):
                raise ValueError("Expected a public HTTPS destination")
        if not row.get("years") and row["kind"] == "Build":
            row["years"] = sorted(
                {year for slug in row["events"] for year in years[slug]}
            )
    rows = list(edition_rows(rows, events, selection))
    rows.sort(key=lambda r: r["name"].casefold())
    html = render(rows, badges, public=public, site=True)
    if public and (
        PRIVATE.search(html)
        or any(
            s in html
            for s in (
                "data-status=",
                "Local status",
                "Backup approved",
                'class="local-file"',
            )
        )
    ):
        raise ValueError("Unexpected local data in public library")
    return html, {
        (slug, str(year))
        for row in rows
        for slug in row["events"]
        for year in row.get("years", [])
    }


def install(root, output, public):
    """Only called on the unpublished stage, before inventory verification."""
    report = output / "site-export.json"
    site = output / "site"
    manifest = json.loads(report.read_text())
    records = {r["path"]: r for r in manifest["files"]}

    def write(name, content):
        data = content.encode()
        path = site / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
        records[name] = dict(
            path=name, bytes=len(data), sha256=sha256(data).hexdigest()
        )

    events = json.loads((site / "catalog-data.json").read_text())["events"]
    content, slugs = library(root, public, events)
    write("assets/index.html", content)
    for event in [None, *events]:
        name = event["path"] + "/index.html" if event else "index.html"
        html = (site / name).read_text()
        from ..site.markup import library_link

        anchor = ""
        if not event or (event["slug"], str(event["year"])) in slugs:
            link = (
                "../../../assets/index.html?event="
                + event["slug"]
                + "&amp;year="
                + str(event["year"])
                if event
                else "assets/index.html"
            )
            anchor = f'<a class="asset-library" href="{link}">Asset Library</a>'
        write(name, library_link(html, anchor))
    css = "shared/reader-navigation.css"
    style = (site / css).read_text()
    if ".asset-library" not in style:
        write(
            css,
            style
            + "\n.site-header .asset-library{margin-inline-start:auto;font:600 .86rem var(--interface);padding:10px 0}.site-header .asset-library+a.site-source{margin-inline-start:0}@media(max-width:540px){.site-header:has(.asset-library){column-gap:10px}.site-header:has(.asset-library) .site-name{display:none}.site-header .asset-library{font-size:.81rem}}\n",
        )
    manifest.update(
        files=list(records.values()),
        published_bytes=sum(x["bytes"] for x in records.values()),
        library="public" if public else "local",
    )
    if manifest.get("library") == "local":
        manifest["cache_references"] = content.count('class="local-file"')
    else:
        manifest.pop("cache_references", None)
    if public and manifest["published_bytes"] > manifest["github_pages_limit_bytes"]:
        raise ValueError("Public site including library exceeds configured size budget")
    report.write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        f"Installed {manifest['library']} asset library with {content.count('<tr data-name=')} entries."
    )


def check_links(argv=None):
    import time
    from tempfile import NamedTemporaryFile

    parser = argparse.ArgumentParser()
    parser.add_argument("--max-age-hours", type=int, default=24)
    args = parser.parse_args(argv)
    path = ROOT / "assets/cache/public-link-checks.json"
    if path.resolve() != path:
        raise ValueError("Linked results location")
    path.parent.mkdir(parents=True, exist_ok=True)
    saved = json.loads(path.read_text())["checks"] if path.is_file() else {}
    cutoff = time.time() - args.max_age_hours * 3600

    urls = sorted(
        {
            r[k]
            for r in public_rows(ROOT, {})
            for k in ("url", "page", "archive")
            if r[k]
        }
    )

    def check(url):
        try:
            with urlopen(Request(url, method="HEAD"), timeout=12) as response:
                return response.status
        except OSError as exc:
            return str(exc)

    with ThreadPoolExecutor(4) as pool:
        pending = [url for url in urls if saved.get(url, {}).get("when", 0) <= cutoff]
        for url, result in zip(pending, pool.map(check, pending)):
            saved[url] = dict(when=time.time(), result=result)
            with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temp:
                json.dump(dict(schema=1, checks=saved), temp)
            Path(temp.name).replace(path)
    results = {url: saved[url]["result"] for url in urls}
    print(json.dumps(results, indent=2))
    return int(any(isinstance(result, str) for result in results.values()))


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", action="store_true")
    parser.add_argument("--stage", type=Path)
    args = parser.parse_args(argv)
    if args.stage:
        if args.stage.name != ".next" or args.stage.is_symlink():
            parser.error("Expected a temporary build stage")
        install(ROOT, args.stage, args.public)
    else:
        from .refresh import refresh

        refresh(ROOT, args.public)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
