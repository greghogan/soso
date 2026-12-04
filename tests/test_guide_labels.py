"""Check rendered event identity in both raw and catalog-finalized HTML."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from soso.site import build_catalog as catalog

ROOT = Path(__file__).resolve().parents[1]


class Identity(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.target = None
        self.labels = {}
        self.links = []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'a' and 'href' in attrs:
            self.links.append(attrs['href'])
        if tag in ('span', 'p') and attrs.get('class') in ('edition', 'eyebrow'):
            self.target = tag, attrs['class']

    def handle_endtag(self, tag):
        if self.target and self.target[0] == tag:
            self.target = None

    def handle_data(self, value):
        if self.target:
            self.labels.setdefault(self.target[1], []).append(value.strip())


class GuideLabelsTests(unittest.TestCase):
    def test_finalized_guide_uses_its_registry_division(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / 'soso', root / 'soso', ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copytree(ROOT / 'shared', root / 'shared', ignore=shutil.ignore_patterns('__pycache__'))
            (root / 'manifests').mkdir()
            for division in ('B', 'C'):
                with self.subTest(division=division):
                    slug = 'example-' + division.lower()
                    event = root / 'events' / slug / '2028'
                    source = event / 'source'
                    source.mkdir(parents=True)
                    config = {
                        'name': 'Example guide',
                        'year': 2028,
                        'guides': [['study', 'study.json', 'Study guide', 'A short fixture.']],
                    }
                    (source / 'guide-config.json').write_text(json.dumps(config))
                    (source / 'study.json').write_text(json.dumps([{
                        'id': 'fixture', 'title': 'Trace an argument', 'panels': [['Start', 'Read the evidence.']],
                        'chapter': 'Fixture chapter',
                    }]))
                    (root / 'manifests/events.json').write_text(json.dumps({'events': [{
                        'slug': slug, 'year': 2028, 'name': 'Example guide', 'division': division,
                        'build': [['@root/soso/guides/render.py']],
                        'web_build': ['@root/soso/guides/render.py', '--web-only'],
                        'documents': {'study': {'interactive': 'web/study-guide.html'}},
                        'web_landing': True,
                    }]}))
                    env = dict(os.environ, SOSO_EVENT_DIR=str(event), SOSO_EVENT_OUTPUT_DIR=str(event), PYTHONDONTWRITEBYTECODE='1')
                    command = [sys.executable, str(root / 'soso/guides/render.py'), '--web-only']
                    run = subprocess.run(command, env=env, capture_output=True, text=True, check=False)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    shown = 'Division ' + division
                    for name in ('index.html', 'study-guide.html'):
                        identity = Identity((event / 'web' / name).read_text())
                        self.assertEqual(identity.labels['edition'], ['2028 · ' + shown])
                        self.assertIn('Science Olympiad · ' + shown + ' · 2028', identity.labels['eyebrow'])
                        self.assertNotIn('build-guide.html', identity.links)
                    pages = catalog.generated(root)
                    path = f"events/{slug}/2028"
                    reader = Identity(pages[f"{path}/web/study-guide.html"])
                    self.assertEqual(reader.labels['edition'], [shown])
                    self.assertIn('Science Olympiad · ' + shown, reader.labels['eyebrow'])
                    for relative in ("index.html", "web/index.html"):
                        landing = Identity(pages[f"{path}/{relative}"])
                        self.assertIn(shown, landing.labels['eyebrow'])
                    # A contradictory opt-in config must not override the registry.
                    config['division'] = 'B' if division == 'C' else 'C'
                    (source / 'guide-config.json').write_text(json.dumps(config))
                    bad = subprocess.run(command, env=env, capture_output=True, text=True, check=False)
                    self.assertNotEqual(bad.returncode, 0)
                    self.assertIn('Guide and registry divisions disagree', bad.stderr)


if __name__ == '__main__':
    unittest.main()
