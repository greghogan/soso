"""Exercise season selection, the real catalog and CLI routing without publishing."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from soso import cli
from soso.site import build_catalog, event_registry
from soso.site.package_distributions import verify


def seasons(root, published=None):
    if published is None:
        published = [2027]
    entries = []
    (root/'manifests').mkdir(exist_ok=True)
    for year, division in [(2026, 'B'), (2027, 'B'), (2027, 'C'), (2028, 'C')]:
        slug = 'example-' + division.lower()
        folder = root/'events'/slug/str(year)/'web'
        folder.mkdir(parents=True, exist_ok=True)
        page = ('<!DOCTYPE html><html><head><title>Fixture</title></head><body><header></header>'
                f'<article id="sample" class="reading lesson">\n<h3>Signal &amp; <i>light</i> {year}</h3>'
                '</article></body></html>')
        (folder/'index.html').write_text(page)
        entries.append(dict(slug=slug, year=year, division=division, name='Example '+division,
                            build=[['source/build.py']], web_build=['source/build.py'],
                            documents={'study': {'interactive':'web/index.html'}}))
    (root/'manifests/events.json').write_text(json.dumps(dict(
        published_years=published, events=entries)))
    return event_registry.load(root)


class SelectionTests(unittest.TestCase):
    def test_selected_years_and_explicit_overrides(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for config, expected in [([2027], [2027]), ('all', [2028, 2027, 2026]),
                                     ([2026,2028], [2026,2028])]:
                entries = seasons(root, config)
                years, selected = event_registry.select_editions(root, entries)
                self.assertEqual(years, expected)
                self.assertEqual(event_registry.select_editions(root, entries, 'current')[0], expected[:1])
                self.assertEqual(set(years), {e['year'] for e in selected})
                self.assertEqual(event_registry.select_editions(root, entries, '2026')[0], [2026])
            for invalid in ['2029','2027,', 'current,all', '2027,2027', '../2027']:
                with self.assertRaises(ValueError):
                    event_registry.select_editions(root, entries, invalid)
            with self.assertRaises(ValueError):
                event_registry.select_editions(root, entries, '2026', division='C')
            for invalid in [[], [2027, 2027], [2029], ['2027'], 'current', 2027]:
                with self.subTest(config=invalid), self.assertRaises(ValueError):
                    event_registry.select_editions(root, seasons(root, invalid))

    def test_catalog_has_only_selected_editions_and_lesson_routes(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            events = seasons(root)
            years, selected = event_registry.select_editions(root, events, '2026,2027')
            paths = [e['path'] for e in selected]
            output = build_catalog.generated(root, paths=paths, default_year=years[0])
            page = output['index.html']
            self.assertNotIn('2028',page)
            self.assertIn('data-default-year="2026"',page)
            self.assertIn('href="#year-2026"',page)
            self.assertEqual(page.count('web/index.html#sample'),3)
            self.assertIn('Signal &amp; light 2026',page)
            self.assertEqual(len(json.loads(output['catalog-data.json'])['events']),3)
            self.assertIn('index.html#year-2026',output['events/example-b/2026/index.html'])

    def test_web_preview_only_links_existing_pdfs(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            seasons(root)
            manifest = root/'manifests/events.json'
            data = json.loads(manifest.read_text())
            data['events'][0]['documents']['study']['pdf'] = 'guide.pdf'
            manifest.write_text(json.dumps(data))
            path = 'events/example-b/2026'
            guide = path+'/web/index.html'
            (root/guide).write_text('<header></header><div class="reading-links"></div>')
            for available in (False, True):
                if available:
                    (root/path/'guide.pdf').touch()
                output = build_catalog.generated(root, paths=[path], web_preview=True)
                for name in ('catalog-data.json','index.html',guide):
                    self.assertEqual('guide.pdf' in output[name], available, name)

    def test_preview_cannot_overwrite_site_or_follow_symlink(self):
        with TemporaryDirectory() as folder, patch.object(cli, 'ROOT', Path(folder).resolve()), \
                patch.object(cli,'run') as run, patch.dict(os.environ,{},clear=True):
            seasons(cli.ROOT)
            link = cli.ROOT/'link'
            link.symlink_to(cli.ROOT/'other')
            for output in (link, cli.ROOT/'build', cli.ROOT/'build/site/inside'):
                args = cli.parser().parse_args(['build','example-b','--output',str(output)])
                with self.assertRaises(ValueError):
                    cli.execute(args)
            run.assert_not_called()

    def test_partial_build_and_explicit_workflow_dispatch(self):
        with TemporaryDirectory() as folder, patch.object(cli, 'ROOT', Path(folder)), \
                patch.object(cli,'run',return_value=0) as run, patch.dict(os.environ,{},clear=True):
            seasons(Path(folder))
            cli.main(['build','example-b','--year','2026','--year','2027'])
            env = run.call_args.args[1]
            self.assertEqual(env['SOSO_BUILD_YEAR'], '2026,2027')
            self.assertEqual(env['SOSO_BUILD_EVENTS'], 'example-b')
            self.assertEqual(Path(env['BUILD_DIR']),Path(folder).resolve()/'build/preview')
            cli.main(['publish','--all-years','--dry-run'])
            self.assertEqual(run.call_count,1)
            cli.main(['publish','--year','2026'])
            self.assertEqual(run.call_args.args[0], ['gh','workflow','run','pages.yml','--ref','main','-f','years=2026'])
            cli.main(['publish','--year','current'])
            self.assertEqual(run.call_args.args[0][-1], 'years=current')
            cli.main(['publish','--year','2026','--year','2027'])
            self.assertEqual(run.call_args.args[0][-1], 'years=2026,2027')

    def test_bad_archive_fails_even_with_optimized_python(self):
        with TemporaryDirectory() as folder:
            archive = Path(folder)/'test.zip'
            with ZipFile(archive, 'w') as z:
                z.writestr('sample',b'data')
                z.writestr('MANIFEST.json',json.dumps({'sample':{'bytes':4,'sha256':'0'*64}}))
            with self.assertRaisesRegex(ValueError, 'checksum'):
                verify(archive)
            p = subprocess.run([sys.executable,'-O','-c',
                'from soso.site.package_distributions import verify; import sys; verify(sys.argv[1])',
                str(archive)],capture_output=True,text=True)
            self.assertNotEqual(p.returncode,0)
            self.assertIn('checksum mismatch',p.stderr)
