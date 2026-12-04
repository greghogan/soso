"""Photo exercises must use already credited lesson views, including imports."""
from html import escape
import json
from pathlib import Path
import re
import tempfile
import unittest

from soso.guides.render import load_guide
from shared.field_comparison import comparison_html
from shared.provenance import atlas, source_index, supplemental

ROOT = Path(__file__).resolve().parents[1]


class FieldComparison(unittest.TestCase):
    def test_exercises_reference_credited_guide_photos(self):
        rights = source_index()
        for slug in ('rocks-and-minerals-b', 'rocks-and-minerals-c', 'water-quality-b', 'water-quality-c'):
            with self.subTest(event=slug), tempfile.TemporaryDirectory() as folder:
                src = ROOT / 'events' / slug / '2027/source'
                cfg = json.loads((src / 'guide-config.json').read_text())
                files = [src / filename for filename in cfg['field_comparisons']]
                pairs = [pair for path in files for pair in json.loads(path.read_text())]
                self.assertEqual({pair['answer'] for pair in pairs}, {'A', 'B', 'unknown'})
                if 'atlas' in cfg:
                    event = ROOT / cfg['atlas_event'] if cfg.get('atlas_event') else src.parent
                    photos = atlas(event)['organisms'] + supplemental(event)
                    figures = {}
                    for photo in photos:
                        lesson = 'water-id-' + photo.get('organism_id', photo['id'])
                        figures.setdefault(lesson, []).append(dict(photo, atlas_photo=photo['source_id'],
                                                                  web_path=photo['source_id'] + '.jpg'))
                else:
                    rows, _ = load_guide(src / 'rocks-and-minerals-study.json')
                    figures = {row['id']: [dict(f, web_path=f['file']) for f in row.get('figures', [])]
                               for row in rows}
                markup = comparison_html(files, figures, Path(folder), ROOT / 'shared')
                self.assertEqual(markup.count('<figure>'), len(pairs) * 2)
                descriptions = re.findall(r'alt="Photo [AB]\. ([^"]+)"', markup)
                self.assertEqual(descriptions, [escape(text) for pair in pairs for text in pair['descriptions']])
                for text in descriptions:
                    self.assertNotRegex(text.lower(), r'urchin|grouper|sweetlips|snapper|sea fan|coral|shrimp|lobster|'
                                        r'fluorite|quartz|breccia|conglomerate|hematite|magnetite|labradorite|'
                                        r'amazonite|microcline|plagioclase|coquina|limestone|garnet|feldspar')
                self.assertLessEqual(set(re.findall('href="#([^"]+)"', markup)), figures.keys())
                ids = re.findall(' id="([^"]+)"', markup)
                self.assertEqual(len(ids), len(set(ids)))
                for pair in pairs:
                    self.assertIn(escape(pair['question']), markup)
                    self.assertIn(escape(pair['reason']), markup)
                    for key in pair['photos']:
                        for field in ('creator', 'source_url', 'license', 'license_url'):
                            self.assertIn(escape(rights[key][field]), markup)
                with self.assertRaisesRegex(ValueError, 'distinct guide photos'):
                    comparison_html(files, {}, Path(folder), ROOT / 'shared')
