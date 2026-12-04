# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.58.0"]
# ///
"""Offline smoke checks for the exported website and both reader packages."""

import json
from pathlib import Path
import sys
import os
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from soso.site import build_standalone, package_distributions


def check_figures(view):
    button = view.locator(".guide-tools .figure-button")
    expect(button).to_be_visible()
    button.focus()
    button.press("Enter")
    view.locator("dialog[open] .viewer-close").press("Escape")
    expect(button).to_be_focused()
    button.click()
    pane = view.locator("dialog[open] .figure-pane").first
    select = pane.locator("select")
    select.select_option(index=11)
    image = pane.locator(".figure-window img").first
    expect(image).to_be_visible()
    image.evaluate("img=>img.decode()")
    height = pane.locator(".figure-window").bounding_box()["height"]
    select.select_option(index=10)
    if abs(pane.locator(".figure-window").bounding_box()["height"] - height) > 1:
        raise AssertionError("The viewer height changed")
    select.select_option(index=11)
    pane.locator(".figure-actions button").click()
    expect(pane.locator(".figure-actions button")).to_have_attribute(
        "aria-pressed", "true"
    )
    view.locator("dialog[open] .compare-toggle").click()
    expect(view.locator("dialog[open] .figure-pane")).to_have_count(2)
    view.locator("dialog[open] .viewer-close").click()
    expect(button).to_be_focused()


def check_page(page, url, embedded=False):
    page.goto(url)
    view = page.frame_locator("iframe:visible") if embedded else page
    if not view.locator(".guide-tools .figure-button").count() and embedded:
        view.locator('a[data-so-page="web/build-guide.html"]').first.click(timeout=5000)
    check_figures(view)
    answer = view.locator("article.lesson details summary").first
    if answer.count():
        answer.click()
        expect(answer.locator("..")).to_have_attribute("open", "")
    sheet = view.locator("a.sheet-file").first
    if sheet.count():
        expect(sheet).to_have_attribute("target", "_blank")
        original = page.url
        with page.expect_popup(timeout=6000) as opened:
            sheet.click()
        opened.value.close()
        if page.url != original:
            raise AssertionError("Worksheet replaced the reader")


def audit(page, site, events, width, failures):
    count = 0
    for event in events:
        base = site / event["path"]
        for path in sorted(base.rglob("*.html")):
            page.goto(path.as_uri(), wait_until="load")
            issues = page.evaluate("""async () => {
                const problems=[];
                if (!document.documentElement.lang || !document.title.trim()) problems.push('document identity');
                if (document.documentElement.scrollWidth>innerWidth+2) problems.push('viewport overflow '+document.documentElement.scrollWidth);
                for (const el of document.querySelectorAll('button,input,select,textarea')) {
                    if (!el.getClientRects().length || el.type==='hidden') continue;
                    if (!(el.textContent.trim() || el.labels?.length || el.getAttribute('aria-label') ||
                         el.getAttribute('aria-labelledby') || el.title || el.querySelector('img[alt]') ||
                         ['submit','button','reset'].includes(el.type) && el.value))
                        problems.push('control without label '+el.outerHTML.slice(0,95));
                }
                for (const img of document.images) {
                    if (!img.hasAttribute('alt')) problems.push('missing alt text');
                    if (img.complete && img.getAttribute('src') && !img.naturalWidth) problems.push('broken image '+img.getAttribute('src').slice(0,64));
                }
                const disclosure=document.querySelector('article.lesson details summary');
                if (disclosure) {
                    const prior=disclosure.parentNode.open;
                    disclosure.click();
                    if (disclosure.parentNode.open===prior) problems.push('disclosure did not toggle');
                }
                for(const range of document.querySelectorAll('input[type=range]:enabled')){
                    const prior=range.value;
                    if(range.step==='any') range.valueAsNumber=Number(range.min||0);
                    else if (range.valueAsNumber===Number(range.max||100)) range.stepDown();
                    else range.stepUp();
                    range.dispatchEvent(new Event('input',{bubbles:true}));
                    range.dispatchEvent(new Event('change',{bubbles:true}));
                    if (!Number.isFinite(range.valueAsNumber)) problems.push('invalid slider '+range.id);
                    range.value=prior;
                    range.dispatchEvent(new Event('input',{bubbles:true}));
                }
                for(const c of document.querySelectorAll('input[type=checkbox]:enabled,select:enabled')){
                    if(!c.getClientRects().length)continue;
                    const prior=c.selectedIndex;
                    if(c.type==='checkbox'){c.click();c.click();}
                    else if(c.options.length>1){
                        c.selectedIndex=(prior+1)%c.options.length;
                        c.dispatchEvent(new Event('change',{bubbles:true}));
                        c.selectedIndex=prior;
                        c.dispatchEvent(new Event('change',{bubbles:true}));
                    }
                }
                return [...new Set(problems)];
            }""")
            if issues:
                failures.append([width, str(path.relative_to(site)), issues])
            count += 1
    print(f"Checked {count} pages at {width}px", flush=True)


def representatives(events):
    """Keep one example for each available behavior within each published year."""
    from collections import defaultdict

    choices = defaultdict(dict)
    for e in sorted(events, key=lambda e: e["path"]):
        docs = e["documents"]
        for feature, present in (
            ("companion", e.get("reference_companion")),
            ("reference only", set(docs) == {"exam"}),
            ("several guides", sum("interactive" in doc for doc in docs.values()) > 1),
            ("worksheet", e.get("worksheets")),
            ("interactive model", e.get("models")),
            ("study", "study" in docs),
            ("build", "build" in docs),
        ):
            if present:
                choices[e["year"]].setdefault(feature, e)
    for year, selected in choices.items():
        print(
            f"{year} reader coverage",
            {key: value["slug"] for key, value in selected.items()},
        )
        for path in sorted({e["path"] for e in selected.values()}):
            yield (
                next(e for e in events if e["path"] == path),
                {f for f, e in selected.items() if e["path"] == path},
            )


def check_routes(page, example, features, entry, embedded):
    from urllib.parse import quote

    base = entry.as_uri()
    routes = ["web/index.html"]
    routes.extend(
        doc["interactive"]
        for doc in example["documents"].values()
        if "interactive" in doc
    )
    if "interactive model" in features:
        routes.append(example["models"][0]["path"])
    sheets = 0
    companion = False
    for route in dict.fromkeys(routes):
        url = (
            base + "#page=" + quote(route, safe="")
            if embedded
            else (entry / route).as_uri()
        )
        page.goto(url)
        view = page.frame_locator("iframe:visible") if embedded else page
        expect(view.locator("body")).to_be_visible()
        if embedded:
            page.wait_for_function(
                """key => {
                const current = document.querySelector('iframe[data-ready]:not([hidden])')
                const pages = JSON.parse(document.getElementById('bundle-data').textContent).pages
                return current && current.title === pages[key].title
            }""",
                arg=route,
            )
        expect(view.locator("[data-soso-year]").first).to_have_attribute(
            "href", "https://greghogan.github.io/soso/#year-" + str(example["year"])
        )
        expect(view.locator("a.site-source")).to_have_count(0)
        sheets += view.locator(".sheet-file").count()
        companion |= bool(view.locator('a[title^="Separate download"]').count())
    if "worksheet" in features and not sheets:
        raise AssertionError(f"Missing worksheet links in {example['path']}")
    if "companion" in features and not companion:
        raise AssertionError(f"Missing companion download in {example['path']}")


def run(root):
    site = root / "site"
    events = json.loads((site / "catalog-data.json").read_text())["events"]
    with sync_playwright() as pw, TemporaryDirectory() as folder:
        scratch = Path(folder)
        browser = pw.chromium.launch(executable_path=os.getenv("SOSO_CHROMIUM"))
        failures = []
        samples = list(representatives(events))
        for width in (390, 1360):
            page = browser.new_page(
                offline=True, viewport={"width": width, "height": 870}
            )
            page.on("pageerror", lambda error: failures.append(str(error)))
            page.set_default_timeout(6000)
            page.goto((site / "index.html").as_uri())
            expect(page.locator(".catalog-division:visible")).to_have_count(1)
            if (site / "assets/index.html").exists():
                page.locator(".asset-library").click()
                expect(page.locator("h1")).to_have_text("Asset Library")
                page.locator("#query").fill(
                    page.locator("tbody tr").first.get_attribute("data-name").split()[0]
                )
                shown = page.locator("tbody tr:visible")
                if not shown.count():
                    raise AssertionError("Library search failed")
                page.locator("#reset").click()
                page.locator("#kind").select_option("Research")
                if (site / "assets/index.html").read_text().find(
                    'class="local-file"'
                ) >= 0:
                    expect(page.locator("#status")).to_be_visible()
                else:
                    expect(page.locator("#status")).to_have_count(0)
                    if (
                        not shown.first.locator("a")
                        .first.get_attribute("href")
                        .startswith("https://")
                    ):
                        raise AssertionError("Expected an online research link")
            audit(page, site, events, width, failures)
            for event in events:
                if (
                    event["slug"] != "roller-coaster-b"
                    or "build" not in event["documents"]
                ):
                    continue
                base = Path(event["path"])
                guide = event["documents"]["build"]["interactive"]
                check_page(page, (site / base / guide).as_uri())
                if (root / "candidates" / base).is_dir():
                    candidates = root / "candidates"
                    archive = scratch / "reader.zip"
                    archive.write_bytes(
                        package_distributions.zipped(
                            package_distributions.runtime(candidates, event)
                        )
                    )
                    package_distributions.verify(archive)
                    with ZipFile(archive) as bundle:
                        bundle.extractall(scratch / "zip")
                    check_page(page, (scratch / "zip" / guide).as_uri())
                    reader = scratch / "reader.html"
                    reader.write_bytes(
                        build_standalone.build(
                            candidates, event["slug"], event["year"]
                        )[0]
                    )
                    check_page(page, reader.as_uri(), True)
            for example, features in samples:
                candidates = root / "candidates"
                if not (candidates / example["path"]).exists():
                    continue
                folder = scratch / example["path"]
                reader = folder / "standalone.html"
                if not folder.exists():
                    folder.mkdir(parents=True)
                    archive = folder / "reader.zip"
                    package_distributions.write_runtime(archive, candidates, example)
                    with ZipFile(archive) as bundle:
                        bundle.extractall(folder / "unzipped")
                    with reader.open("xb") as stream:
                        build_standalone.write(
                            stream, candidates, example["slug"], example["year"]
                        )
                check_routes(page, example, features, folder / "unzipped", False)
                check_routes(page, example, features, reader, True)
            page.close()
        browser.close()
        if failures:
            raise AssertionError(failures)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
