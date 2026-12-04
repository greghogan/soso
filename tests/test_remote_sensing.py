"""Check the Remote Sensing source contract without network or private inputs."""
import json
from pathlib import Path
import unittest
from html.parser import HTMLParser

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
