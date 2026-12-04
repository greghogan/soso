"""The same artwork and lesson destinations must survive both editions."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from shared.opening_plate import opening_plate, plate_html, plate_tex


ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text())


class OpeningPlateTests(unittest.TestCase):
    def test_all_authored_plates(self):
        owners = set()
        technical = {r['path']: r for r in load(ROOT/'manifests/raster-masters.json')['assets']}
        inventory = {r['path']: r for r in load(ROOT/'manifests/rights-inventory.json')['assets']}
        for path in (ROOT/'events').glob('*/2027/source/*-study.json'):
            if '"opening_plate"' not in path.read_text():
                continue
            data = load(path)
            lessons = data if isinstance(data, list) else data['lessons']
            art = opening_plate(lessons, path.parents[1])
            master = art['path']
            rel = master.relative_to(ROOT).as_posix()
            self.assertNotIn(rel, owners)
            owners.add(rel)
            w, h = technical[rel]['dimensions']
            self.assertEqual(w * 2, h * 3, 'Print landmarks use a 3:2 field')
            self.assertEqual(inventory[rel]['review_status'], 'provenance_supported_generated')
            digest = hashlib.sha256(master.read_bytes()).hexdigest()
            self.assertEqual(technical[rel]['sha256'], digest)
            self.assertEqual(inventory[rel]['sha256'], digest)
            notes = load(ROOT / inventory[rel]['evidence'][0])['generated_illustrations']
            self.assertIn(digest, [row['sha256'] for row in notes])
            web = plate_html(art, 'art.webp')
            pdf = plate_tex(art, Path('art.png'), 'Test', 'Guide', str)
            for i, point in enumerate(art['points'], 1):
                target = point['lesson']
                self.assertIn(f'href="#{target}"', web)
                self.assertIn(f'left:{point["x"]}%;top:{point["y"]}%', web)
                self.assertIn(r'\platepin{%s}{%s}{%d}{lesson:%s}' %
                              (point['x'], point['y'], i, target), pdf)
                self.assertIn(r'\platekey{%d}' % i, pdf)
        self.assertGreaterEqual(len(owners), 6)

    def test_import_resolution_and_invalid_targets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root/'source'
            source.mkdir()
            master = source/'art.jxl'
            master.touch()
            points = [dict(x=x, y=50, lesson='first', label='Part', text='Describe it.')
                      for x in (20, 40, 60)]
            plate = dict(file='art.jxl', question='What changes?', alt='Example',
                         note='Conceptual section', points=points)
            lesson = dict(id='first', _asset_event=source, opening_plate=plate)
            self.assertIsNone(opening_plate([], root))
            self.assertEqual(opening_plate([lesson], root)['path'], master.resolve())
            with self.assertRaises(ValueError):
                opening_plate([lesson, lesson], root)
            for key, value in [('lesson', 'missing'), ('x', 100), ('y', -1), ('x', '20%')]:
                broken = dict(plate, points=[dict(points[0], **{key: value}), *points[1:]])
                with self.assertRaises(ValueError):
                    opening_plate([dict(lesson, opening_plate=broken)], root)
