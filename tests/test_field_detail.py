"""Diagnostic viewports must remain registered to the credited full photo."""
from html import escape
from pathlib import Path
import unittest

from soso.guides.render import load_guide
from shared.field_detail import detail_html, detail_tex
from shared.provenance import source_index, supplemental

ROOT = Path(__file__).resolve().parents[1]


class FieldDetails(unittest.TestCase):
    def test_credited_details_in_both_outputs(self):
        rights = source_index()
        lesson_path = ROOT / 'events/rocks-and-minerals-b/2027/source/rocks-and-minerals-study.json'
        rows, _ = load_guide(lesson_path)
        photos = [figure for row in rows for figure in row.get('figures', [])]
        photos += supplemental(ROOT / 'events/water-quality-b/2027')
        scales = []
        for photo in photos:
            detail = photo.get('detail', {})
            if not detail.get('locator'):
                continue
            key = photo['source_id']
            with self.subTest(source_id=key):
                self.assertIn('locator', rights[key]['study_view'])
                image = Path(rights[key]['path'])
                figure = dict(photo, web_path=image.name, path=image)
                html = detail_html(figure, '', (800, 600), escape)
                tex = detail_tex(figure, image, '', (800, 600), str)
                self.assertEqual(html.count(f'src="{image.name}"'), 2)
                self.assertEqual(tex.count('{' + image.as_posix() + '}'), 2)
                self.assertIn(escape(detail['label']), html)
                self.assertIn(escape(detail['alt']), html)
                self.assertIn(detail['label'], tex)
                self.assertIn(r'\clip', tex)
                if 'scale' in detail:
                    scales.append((detail['scale'], detail['crop'][2] - detail['crop'][0]))
                    self.assertIn('1 mm', tex)
                    self.assertIn('field-ruler', html)
        self.assertEqual(len(scales), 2)
        self.assertEqual(scales[0][0], scales[1][0])
        self.assertAlmostEqual(scales[0][1], scales[1][1])

    def test_invalid_locator_and_scale_fail_closed(self):
        detail = dict(crop=[0, .5, 1, 1.1], label='Trace the edge', alt='Two fine lines.')
        figure = dict(path='image.jpg', detail=detail)
        with self.assertRaisesRegex(ValueError, 'bounds'):
            detail_html(figure, '', (800, 600), escape)
        detail.update(crop=[0, .5, .25, 1], scale=dict(fraction=.6, label='1 mm'))
        with self.assertRaisesRegex(ValueError, 'scale'):
            detail_tex(figure, Path('image.jpg'), '', (800, 600), str)
