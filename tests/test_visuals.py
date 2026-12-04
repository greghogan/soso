"""Shared reader components and links to existing evidence."""
from html import unescape
import json
from pathlib import Path
import tempfile
import unittest
from shared.web_figures import size_images
from soso.site import build_catalog, visuals


class WebVisuals(unittest.TestCase):
    def test_event_directory_links_to_guide_without_repeating_its_figure(self):
        event = dict(slug='botany-c', year='2027', division='C', name='Botany C',
                     path='events/botany-c/2027', documents={'study': {'interactive': 'web/study-guide.html'}})
        caption = 'A section. <i>Creator</i> · CC BY 4.0.'
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            web = root / event['path'] / 'web'
            web.mkdir(parents=True)
            page = web / 'study-guide.html'
            page.write_text('<article class="lesson" id="one"><h3>Growth &amp; form</h3>'
                            '<figure><a class="figure-enlarge"><img src="assets/maize-stem.jpg" alt="Section"></a>'
                            f'<figcaption>{caption}</figcaption></figure><details>Answer</details></article>')
            for nested, prefix in [(True, ''), (False, 'web/')]:
                landing = build_catalog.event_landing(root, event, web=nested)
                self.assertIn(f'href="{prefix}study-guide.html"', landing)
                self.assertNotIn('<img', landing)
                self.assertNotIn(caption, landing)
                self.assertNotIn('class="investigation"', landing)
            self.assertEqual(json.loads(unescape(visuals.topic_index(root, event))),
                             [['web/study-guide.html#one', 'Growth & form']])

    def test_activity_jumps_are_present_before_offline_packaging(self):
        for anchor in ('field-comparison', 'orbit-lab'):
            text = ('<html><head></head><body><div class="reading-links guide-tools"></div>'
                    '<article class="lesson"><a class="figure-enlarge"></a>'
                    f'<section id="{anchor}"></section></article></body></html>')
            rendered = visuals.guide_finish(text, 'study')
            self.assertIn(f'data-activity="{anchor}" href="#{anchor}"', rendered)
            self.assertEqual(rendered, visuals.guide_finish(rendered, 'study'))

    def test_image_boxes_and_guide_script_are_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'assets').mkdir()
            (root / 'assets/a.svg').write_text('<svg viewBox="0 0 516 350"></svg>')
            text = ('<html><head></head><body><article class="lesson"><a class="figure-enlarge">'
                    '<img src="assets/a.svg" alt="Comparison"></a></article></body></html>')
            sized = size_images(text, root)
            self.assertIn('width="516" height="350"', sized)
            self.assertEqual(size_images(sized, root), sized)
            finished = visuals.guide_finish(sized, 'build')
            self.assertIn('data-guide="build"', finished)
            self.assertEqual(finished.count('figures.js'), 1)
            self.assertEqual(visuals.guide_finish(finished, 'build'), finished)
