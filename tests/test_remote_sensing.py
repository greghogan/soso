"""Check the Remote Sensing source contract without network or private inputs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from html.parser import HTMLParser
from unittest.mock import patch

from soso.site import event_registry

ROOT = Path(__file__).resolve().parents[1]
EVENT = ROOT / 'events/remote-sensing-b/2027'
SOURCE = EVENT / 'source'


def read_json(path):
    return json.loads(path.read_text())


class StationMarkup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.elements = []
        self.feed(source)

    def handle_starttag(self, tag, attributes):
        self.elements.append((tag, dict(attributes)))


class RemoteSensingTests(unittest.TestCase):
    def test_registered_overlays_preserve_full_field_and_original_links(self):
        from soso.guides.render import renderer, dimensions
        guide = renderer(ROOT/'events/remote-sensing-b/2027')
        records = read_json(ROOT / 'manifests/rights-inventory.json')['assets']
        by_id = {r.get('id'): r for r in records}
        overlays = {}
        for division in 'bc':
            event = ROOT / f'events/remote-sensing-{division}/2027'
            for lesson in read_json(event / 'source/remote-sensing-study.json'):
                for figure in lesson.get('figures', []):
                    if 'overlay' not in figure:
                        continue
                    record = by_id[figure['source_id']]
                    layer = event / figure['overlay']
                    w, h = dimensions(layer)
                    self.assertEqual(record['width'] * h, record['height'] * w)
                    self.assertEqual(event / figure['file'], ROOT / record['path'])
                    overlays[record['id']] = layer
        self.assertEqual(overlays['rs-sacramento-before'], overlays['rs-sacramento-after'])
        self.assertIn('rs-c-ceres-aqua-flux', overlays)

        # Use only local vectors so the test also runs without archival photos.
        base = overlays['rs-sacramento-before']
        wrong = overlays['rs-c-ceres-aqua-flux']
        with TemporaryDirectory() as directory, patch.object(guide.context, 'WEB', Path(directory)):
            layer = Path(directory) / 'marks.svg'
            layer.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 5 5"/>')
            figure = dict(file=base, overlay=layer, caption='Coordinates', alt='Marked features')
            normalized, = guide.art.normalize_figures({'figure': figure})
            page = StationMarkup(guide.web.figure_html(normalized))
            imgs = [a for name, a in page.elements if name == 'img']
            self.assertEqual([i['alt'] for i in imgs], ['Marked features', ''])
            self.assertTrue(all(a['href'] == imgs[0]['src'] for name, a in page.elements if name == 'a'))
            with patch.object(guide.art, 'pdf_asset', side_effect=lambda f: f['path']):
                tex = guide.latex.figure_tex(normalized, width='300pt')
                self.assertIn(r'\leavevmode\hbox{\rlap{', tex)
                self.assertEqual(tex.count(r'\includegraphics[width=\linewidth]'), 2)
            with self.assertRaisesRegex(ValueError, 'aspect ratios differ'):
                guide.art.normalize_figures({'figure': dict(figure, overlay=wrong)})

    def test_study_and_binder_reference_without_build_guide(self):
        event = next(e for e in event_registry.load(ROOT) if e['slug'] == 'remote-sensing-b')
        self.assertEqual(set(event['documents']), {'study', 'exam'})
        self.assertIsNone(event_registry.reference_page_limit(event))
        policy = event['reference_constraints']
        self.assertEqual(policy['allocation'], 'team')
        self.assertEqual(policy['binder'], {
            'type': 'three-ring', 'limit': 1, 'pages_attached': True,
            'pages_removable_at_lab_stations': False,
        })

    def test_lesson_evidence_and_external_image_credits_resolve(self):
        lessons = read_json(SOURCE / 'remote-sensing-study.json')
        source_registry = read_json(SOURCE / 'source-registry.json')
        if isinstance(source_registry, dict):
            source_registry = source_registry['sources']
        sources = {s['id'] for s in source_registry}
        ids = {lesson['id'] for lesson in lessons}
        self.assertEqual(len(ids), len(lessons))
        remote_path = EVENT.relative_to(ROOT).as_posix() + '/'
        asset_rows = read_json(ROOT / 'manifests/rights-inventory.json')['assets']
        credits = {row.get('id'): row for row in asset_rows if row['path'].startswith(remote_path)}
        for lesson in lessons:
            with self.subTest(lesson=lesson['id']):
                self.assertTrue(lesson['question'].strip())
                self.assertTrue(str(lesson['answer']).strip())
                self.assertTrue(set(lesson['sources']) <= sources)
                for figure in lesson.get('figures', []):
                    self.assertTrue(figure['alt'].strip())
                    self.assertTrue(figure['caption'].strip())
                    if 'source_id' in figure:
                        credit = credits[figure['source_id']]
                        self.assertEqual(credit['path'], remote_path + figure['file'])
                    else:
                        self.assertTrue((EVENT / figure['file']).is_file())

    def test_offline_station_has_keyboard_control_real_local_images_and_explanations(self):
        config = read_json(SOURCE / 'guide-config.json')
        for model in config['models']:
            page = SOURCE / 'interactives/runtime' / Path(model['path']).name
            station = StationMarkup(page.read_text())
            assets = {Path(name).stem for name in config['interactive_assets']}
            images = [attrs for tag, attrs in station.elements if tag == 'img']
            self.assertEqual({Path(img['src']).stem for img in images}, assets)
            self.assertTrue(all(img['alt'].strip() and img['src'].startswith('../assets/') for img in images))
            controls = [a for tag, a in station.elements if tag == 'input' and a.get('type') == 'range']
            self.assertTrue(controls)
            labels = {a.get('for') for tag, a in station.elements if tag == 'label'}
            self.assertTrue(all(a['id'] in labels for a in controls))
            self.assertGreaterEqual(sum(tag == 'details' for tag, _ in station.elements), 2)
