"""An extracted reading must be recoverable without accepting changed media."""
import base64
import re
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urljoin

from soso.assets import asset_fetch, asset_research, research_recipes as recipe


class ReadingRecipeTests(unittest.TestCase):
    def test_cold_recovery_and_exact_digest(self):
        figures = {name: b'\x89PNG\r\n\x1a\n' + name.encode() for name in recipe.FIGURES}
        article = ('<header>NASA chrome</header><!-- YOUR PAGE CONTENT STARTS BELOW HERE -->'
                   '<h1>Doppler Shift</h1><audio src="optional.mp3"></audio>'
                   '<p>Have you noticed that when an emergency vehicle goes by?</p>' +
                   ''.join(f'<figure><img src="{name}" alt="Science figure"></figure>' for name in figures) +
                   '<hr><footer>NASA footer</footer><!-- YOUR PAGE CONTENT ENDS ABOVE HERE -->').encode()

        class Sources:
            def download(self, url, path):
                if url == recipe.DOPPLER:
                    body = article
                else:
                    body = next(data for name, data in figures.items() if url == urljoin(recipe.DOPPLER, name))
                path.write_bytes(body)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root/'reading.html'
            (root/'assets').mkdir()
            recipe.make_research_asset(recipe.DOPPLER_RECIPE, recipe.DOPPLER, original, Sources())
            blob = original.read_bytes()
            self.assertIn(b'Doppler Shift', blob)
            self.assertIn(b'Content-Security-Policy', blob)
            self.assertNotIn(b'NASA chrome', blob)
            self.assertNotIn(b'NASA footer', blob)
            self.assertNotIn(b'optional.mp3', blob)
            self.assertNotIn(b'src="https:', blob)
            self.assertEqual([base64.b64decode(item) for item in
                              re.findall(rb'src="data:image/png;base64,([^"]+)"', blob)],
                             list(figures.values()))

            cache = root/'assets'/'cache'
            digest, _ = asset_research.archive_file(original, cache, source_url=recipe.DOPPLER, recipe=recipe.DOPPLER_RECIPE)
            self.assertEqual(digest, sha256(blob).hexdigest())
            row, = asset_research.research_records(cache)
            original.unlink()
            target = cache/'sha256'/digest[:2]/digest
            target.unlink()
            self.assertEqual(asset_research.recover_original(row, cache, Sources()).read_bytes(), blob)
            target.unlink()
            figures[recipe.FIGURES[0]] += b'changed'
            with self.assertRaisesRegex(ValueError, 'recipe output has different bytes'):
                asset_research.recover_original(row, cache, Sources())
            self.assertFalse(target.exists())

    def test_capture_citation_once_then_recover_exact_archive(self):
        name = 'nasa-venus-facts-reading-v3'
        url, *_ = recipe.SCIENCE_READINGS[name]
        doc = (b'<header>Not part of the reading</header>'
               b'<h2 id="h-introduction" class="wp-block-heading">Introduction</h2>'
               b'<p class="wp-block-paragraph">Venus &amp; Earth</p>'
               b'<figure><p class="wp-block-paragraph">Excluded figure</p></figure>'
               b'<p class="wp-block-paragraph">Surface conditions</p>'
               b'<h2 class="wp-block-heading" id="h-magnetosphere">Magnetosphere</h2>'
               b'<p class="wp-block-paragraph">Magnetic field</p>'
               b'<div class="hds-topic-cards more">Excluded footer</div>')

        class Sources:
            calls = 0

            def download(self, uri, path):
                self.calls += 1
                if uri != url:
                    raise AssertionError(uri)
                path.write_bytes(doc)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            registry = root / 'events/solar-system-b/2027/source/source-registry.json'
            registry.parent.mkdir(parents=True)
            registry.write_text(json.dumps({'sources': [{'archive_recipe': name, 'url': url}]}))
            cache = root / 'assets/cache'
            downloader = Sources()
            self.assertEqual(asset_fetch.capture_readings(root, cache, downloader), [])
            row, = asset_research.research_records(cache)
            archived = cache / 'sha256' / row['sha256'][:2] / row['sha256']
            original = archived.read_bytes()
            self.assertIn(b'Venus &amp; Earth', original)
            self.assertIn(b'Magnetic field', original)
            self.assertNotIn(b'Excluded', original)
            self.assertEqual(row['id'], 'nasa-venus-facts-reading.html')
            self.assertEqual(asset_fetch.capture_readings(root, cache, downloader), [])
            self.assertEqual(downloader.calls, 1)
            archived.unlink()
            self.assertEqual(asset_research.recover_original(row, cache, downloader).read_bytes(), original)
            with self.assertRaises(ValueError):
                recipe.science_html(doc.replace(b'h-magnetosphere', b'h-unknown'), recipe.SCIENCE_READINGS[name])

    def test_recipe_never_accepts_a_different_source(self):
        with self.assertRaisesRegex(ValueError, 'mismatched'):
            recipe.validate_recipe(recipe.DOPPLER_RECIPE, 'https://example.org/other.html')
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            recipe.validate_recipe('/tmp/run-this-script', recipe.DOPPLER)
