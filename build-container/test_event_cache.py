import json
from pathlib import Path
import tempfile
import unittest

from event_cache import file_hash, input_keys, previous_outputs, restore


class EventCacheTests(unittest.TestCase):
    def test_local_and_shared_inputs_have_different_invalidation_scopes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            photo = 'assets/cache/sha256/aa/' + 'a' * 64
            contents = {
                'events/alpha-b/2027/source/build.py': 'first event',
                'events/beta-c/2027/source/build.py': 'second event',
                'shared/guide-style.tex': 'common',
                'soso/assets/asset_setup.py': 'storage setup',
                'soso/site/event_registry.py': 'renderer registry',
                photo: 'verified input',
                'manifests/external-assets.json': json.dumps({'assets': [{
                    'legacy_path': 'events/alpha-b/2027/assets/plate.jpg', 'sha256': 'a' * 64,
                }]}),
            }
            for name, value in contents.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(value)
            alpha = {'path': 'events/alpha-b/2027', 'build': [['source/build.py']]}
            beta = {'path': 'events/beta-c/2027', 'build': [['source/build.py']]}
            image = 'sha256:' + '1' * 64
            events = [alpha, beta]
            initial = input_keys(root, events, image)
            (root / 'soso/assets/asset_setup.py').write_text('changed storage setup')
            self.assertEqual(initial, input_keys(root, events, image))
            (root / 'soso/site/event_registry.py').write_text('changed registry')
            changed_registry = input_keys(root, events, image)
            self.assertTrue(all(initial[key] != changed_registry[key] for key in initial))
            (root / beta['path'] / 'source/build.py').write_text('changed second event')
            modified = input_keys(root, events, image)
            self.assertEqual(changed_registry[alpha['path']], modified[alpha['path']])
            self.assertNotEqual(changed_registry[beta['path']], modified[beta['path']])
            beta['build_dependencies'] = [alpha['path']]
            linked = input_keys(root, events, image)
            (root / photo).write_text('changed asset')
            after_photo = input_keys(root, events, image)
            self.assertTrue(all(linked[k] != after_photo[k] for k in linked))
            (root / 'shared/guide-style.tex').write_text('changed shared style')
            after_shared = input_keys(root, events, image)
            self.assertTrue(all(after_photo[k] != after_shared[k] for k in after_photo))
            after_image = input_keys(root, events, 'sha256:' + '2' * 64)
            self.assertTrue(all(after_shared[k] != after_image[k] for k in after_shared))
            self.assertEqual(input_keys(root, events, None), {})

    def test_catalog_and_packaging_only_inputs_do_not_recompile_events(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            events = [dict(path='events/alpha-b/2027',build=[])]
            image = 'sha256:' + 'a'*64
            before = input_keys(root,events,image)
            for name in ('soso/site/catalog/navigation.css', 'soso/site/package_collections.py',
                         'shared/print-lab/models/thermo-slope-block.md',
                         'events/alpha-b/2027/source/production-review.md'):
                path = root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text('new content')
                self.assertEqual(before,input_keys(root,events,image),name)

    def test_only_a_matching_intact_successful_build_is_reused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'old'
            event = {'path': 'events/alpha-b/2027', 'pdfs': ['study-guide.pdf']}
            paths = [event['path'] + '/' + name for name in ('study-guide.pdf', 'web/index.html', 'web/figure.svg')]
            files = []
            for name in paths:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('verified')
                files.append({'path': name, 'bytes': path.stat().st_size, 'sha256': file_hash(path)})
            (root / 'build-report.json').write_text(json.dumps({
                'status': 'built-candidates-not-visually-approved',
                'event_builds': {event['path']: {'input_sha256': 'match'}},
            }))
            report=root/"build-report.json"
            files.append(dict(path=report.name,bytes=report.stat().st_size,sha256=file_hash(report)))
            (root / 'output-manifest.json').write_text(json.dumps({'files': files}))
            prior, inventory = previous_outputs(root)
            untouched = Path(folder) / 'untouched'
            self.assertFalse(restore(root, untouched, event, 'different', prior, inventory))
            self.assertTrue(restore(root, Path(folder) / 'stage', event, 'match', prior, inventory))
            (root / paths[-1]).write_text('altered!')
            self.assertFalse(restore(root, untouched, event, 'match', prior, inventory))
            self.assertFalse(untouched.exists())
            (root / 'build-report.json').write_text('{"status":"failed"}')
            self.assertEqual(previous_outputs(root), ({}, {}))
