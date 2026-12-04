# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.58.0"]
# ///
"""Run with uv run tests/browser_catalog.py. Uses only synthetic local pages."""
from pathlib import Path
import sys
import os
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from soso.site import build_catalog, event_registry
from tests.test_cli import seasons


def generate(root, published):
    root.mkdir()
    years, entries = event_registry.select_editions(root, seasons(root, published))
    paths = [event['path'] for event in entries]
    for name, contents in build_catalog.generated(root, paths=paths, default_year=years[0]).items():
        path = root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(build_catalog.as_bytes(contents))
    return (root/'index.html').as_uri()


def check_breadcrumb(page, home, year):
    base = home.removesuffix('index.html') + f'events/example-b/{year}/'
    for path in ('index.html', 'web/index.html'):
        page.goto(base + path)
        crumb = page.get_by_role('navigation', name='Breadcrumb').get_by_role('link', name=str(year))
        expect(crumb).to_be_visible()
        crumb.click()
        expect(page).to_have_url(home + f'#year-{year}')
        expect(page.locator(f'#year-{year}')).to_be_visible()
        expect(page.locator(f'#year-{year}-b')).to_be_visible()


def main():
    with TemporaryDirectory() as folder, sync_playwright() as pw:
        single = generate(Path(folder)/'single', [2027])
        home = generate(Path(folder)/'multiple', [2027, 2028, 2026])
        all_years = generate(Path(folder)/'all', 'all')
        browser = pw.chromium.launch(executable_path=os.getenv("SOSO_CHROMIUM"))
        for width in (390, 1360):
            page = browser.new_page(offline=True, viewport={'width':width, 'height':830})
            errors = []
            page.on('pageerror', lambda err: errors.append(str(err)))
            check_breadcrumb(page, single, 2027)
            expect(page.locator('[data-season]')).to_have_count(0)
            check_breadcrumb(page, home, 2026)
            page.goto(all_years)
            expect(page.locator('.catalog-division:visible')).to_have_id('year-2028-c')
            page.goto(home)
            visible = page.locator('.catalog-division:visible')
            expect(visible).to_have_id('year-2027-b')
            page.locator('[data-division="C"]').click()
            page.locator('[data-season="2028"]').click()
            expect(visible).to_have_id('year-2028-c')
            expect(page.locator('[data-division="B"]')).to_be_hidden()
            page.locator('#topic-search').fill('light')
            expect(page.locator('.topic-match:visible')).to_have_text('Signal & light 2028')
            page.locator('[data-season="2026"]').click()
            expect(visible).to_have_id('year-2026-b')
            expect(page.locator('.topic-match:visible')).to_have_attribute('href','events/example-b/2026/web/index.html#sample')
            page.go_back()
            expect(visible).to_have_id('year-2028-c')
            page.reload()
            expect(visible).to_have_id('year-2028-c')
            page.goto(home+'#year-2026')
            expect(visible).to_have_id('year-2026-b')
            if errors or not page.evaluate('document.documentElement.scrollWidth <= innerWidth'):
                raise AssertionError((width,errors))
            page.close()
        page = browser.new_page(offline=True, java_script_enabled=False)
        check_breadcrumb(page, single, 2027)
        check_breadcrumb(page, home, 2026)
        page.goto(home)
        expect(page.locator('.catalog-division:visible')).to_have_count(4)
        browser.close()
        print('Season defaults, breadcrumbs, search, deep links, history and script-free fallback passed.')


if __name__ == '__main__':
    main()
