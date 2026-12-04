"""Exercise the download path without installing a CAD kernel on the build host."""
from io import BytesIO
import json
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import struct
import unittest
from zipfile import ZipFile

from soso.site import print_lab


from soso.assets.generated import workshop_paths
PRODUCTS=workshop_paths(print_lab.ROOT.parents[1])
def ready():
    try:
        print_lab.product(print_lab.ROOT/"solids/cross-pin.step")
    except FileNotFoundError:
        return False
    return True

class WorkshopTests(unittest.TestCase):
    @unittest.skipUnless(ready(), "Fetch generated products for binary integration checks")
    def test_assembly_previews_match_their_plans(self):
        folder = print_lab.ROOT / 'assemblies'
        previews = {}
        for plan in print_lab.PLANS:
            if not plan.get('pieces'):
                continue
            key = plan.get('preview_id', plan['id'])
            colors = [list(plan['parts']).index(piece[0]) for piece in plan['pieces']]
            geometry = plan['pieces'], plan['view'], colors
            self.assertEqual(previews.setdefault(key, geometry), geometry, plan['id'])
            page = print_lab.plan_html(plan, source_images=True)
            for suffix in ('fit', 'open'):
                self.assertIn(f'src="workshop/{key}-{suffix}.png"', page)
        files = {print_lab.ROOT/name for name in PRODUCTS if name.startswith("assemblies/") and name.endswith(".png")}
        self.assertEqual(files, {folder / f'{key}-{suffix}.png'
                                 for key in previews for suffix in ('fit', 'open')})
        self.assertEqual(len(files), len({print_lab.product(path).read_bytes() for path in files}))

    @unittest.skipUnless(ready(), "Fetch generated products for binary integration checks")
    def test_downloads_match_lesson_sources(self):
        events = json.loads((print_lab.ROOT.parents[1] / 'manifests/events.json').read_text())['events']
        builds = {e['slug'] for e in events if str(e['year']) == '2027' and 'build' in e.get('documents', {})}
        assignments = print_lab.LESSONS['2027']
        self.assertEqual(builds, set(assignments))
        seen = set()
        for slug, lessons in assignments.items():
            event = dict(year=2027, slug=slug)
            plain = ''.join(f'<article class="lesson" id="{k}"><h3>Title</h3><p>Text</p></article>' for k in lessons)
            content = print_lab.add_examples(plain, event)
            self.assertEqual(print_lab.add_examples(content, event), content)
            self.assertEqual(print_lab.without_examples(content), plain)
            self.assertEqual(content.count('class="print-lab"'), len(lessons))
            assets = print_lab.assets(event)
            archive = 'workshop/' + print_lab.filename(event)
            self.assertIn('href="' + archive + '" download="' + print_lab.filename(event) + '"', content)
            with ZipFile(BytesIO(assets[archive])) as z:
                self.assertIsNone(z.testzip())
                for doc in ('NOTICE', 'LICENSE.md', 'LICENSES/Apache-2.0.txt', 'LICENSES/CC-BY-4.0.txt'):
                    self.assertEqual(z.read(doc), (print_lab.ROOT.parents[1] / doc).read_bytes())
                names = {name for group in lessons.values() for name in group}
                self.assertEqual(set(json.loads(z.read('inventory.json'))), names)
                for name in names:
                    seen.add(name)
                    for ext in ('md', 'stl', 'step', 'py', 'png'):
                        self.assertIn(f'{name}/{name}.{ext}', z.namelist())
                    image = assets[f'workshop/{name}.png']
                    self.assertEqual(image, z.read(f'{name}/{name}.png'))
                    self.assertEqual(struct.unpack('>II', image[16:24]), (800, 520))
                    self.assertIn(f'src="workshop/{name}.png"', content)
        self.assertEqual(seen, set(print_lab.SOLIDS))
        self.assertEqual(seen, set(print_lab.SLICING))

    @unittest.skipUnless(ready(), "Fetch generated products for binary integration checks")
    def test_plans_cover_each_event_and_match_the_archive(self):
        assignments = print_lab.LESSONS['2027']
        planned = []
        for plan in print_lab.PLANS:
            for slug, lesson in plan['events'].items():
                planned.append(slug)
                self.assertLessEqual(set(plan['parts']), set(assignments[slug][lesson]))
                event = dict(slug=slug, year=2027)
                assets = print_lab.assets(event)
                with ZipFile(BytesIO(assets['workshop/' + print_lab.filename(event)])) as archive:
                    self.assertIn('plans/' + plan['id'] + '.md', archive.namelist())
                    if plan.get('pieces'):
                        self.assertIn('plans/' + plan['id'] + '.step', archive.namelist())
                        for suffix in ('-fit.png', '-open.png'):
                            key = plan['id'] + suffix
                            self.assertEqual(assets['workshop/' + key], archive.read('plans/' + key))
            self.assertIn(plan['first_print']['part'], plan['parts'])
            self.assertIn(print_lab.first_print(plan), print_lab.plan_html(plan))
            for field, label in print_lab.STEPS:
                self.assertTrue(plan[field].strip(), label)
            for part, qty in plan['parts'].items():
                self.assertGreater(qty, 0)
                self.assertEqual(print_lab.SLICING[part]['copies'], qty)
        self.assertCountEqual(planned, assignments.keys())

    @unittest.skipUnless(ready(), "Fetch generated products for binary integration checks")
    def test_full_workshop_is_portable(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)
            subprocess.run([sys.executable, str(print_lab.ROOT / 'catalog.py'),
                            '--output', str(out)], check=True)
            with ZipFile(out / 'workshop-models.zip') as archive:
                self.assertIsNone(archive.testzip())
                page = archive.read('index.html').decode()
                self.assertNotIn('../', page)
                self.assertEqual(page.count('<article '), len(print_lab.SOLIDS))
                for name in ('plans.html', 'workshop.html'):
                    html = (out / name).read_text()
                    self.assertNotIn('../../shared/', html)
                    links = re.findall(r'(?:src|href)="gallery/([^"]+)"', html)
                    self.assertTrue(links)
                    for link in links:
                        self.assertEqual((out / 'gallery' / link).read_bytes(), archive.read(link))
                for design in ('pin-fit', 'track-joint'):
                    path = 'assemblies/' + design + '.step'
                    self.assertIn('href="' + path + '"', page)
                    self.assertIn(path, archive.namelist())
                log = archive.read('bench-log.csv')
                self.assertEqual(log, (out / 'bench-log.csv').read_bytes())
                placements = sum(len(names) for lessons in print_lab.LESSONS['2027'].values()
                                 for names in lessons.values())
                self.assertEqual(len(log.splitlines()), 1 + placements * 3)

    def test_moved_lesson_is_reported_and_other_years_are_untouched(self):
        page = '<article class="lesson" id="unknown"><h3>Lesson</h3></article>'
        event = dict(year='2027', slug='roller-coaster-b')
        with self.assertRaisesRegex(ValueError, 'workshop lesson'):
            print_lab.add_examples(page, event)
        event.update(year='2028')
        self.assertEqual(print_lab.add_examples(page, event), page)
        self.assertEqual(print_lab.assets(event), {})
