#!/usr/bin/env python3
"""Image/PDF export regressions, run inside the document-builder container."""
import hashlib
import json
import random
import importlib.util
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
import fitz
from PIL import Image
spec=importlib.util.spec_from_file_location('export_site',Path(__file__).with_name('export_site.py'))
exporter=importlib.util.module_from_spec(spec);spec.loader.exec_module(exporter)

class AssetExportTests(unittest.TestCase):
    def test_two_year_release_and_offline_readers(self):
        from soso.site import build_catalog, package_collections
        from soso.assets import library_site
        from soso.site.verify import links
        from soso.site.package_distributions import verify
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            root=out/"candidates"
            root.mkdir()
            events=[]
            years=[2026,2027]
            for year in years:
                path=f"events/example-b/{year}"
                folder=root/path
                folder.mkdir(parents=True)
                with fitz.open() as pdf:
                    pdf.new_page().insert_text((32,40),str(year))
                    pdf.save(folder/"exam-reference.pdf")
                events.append(dict(name="Example B",slug="example-b",division="B",year=str(year),
                    path=path,documents={"exam":{"pdf":"exam-reference.pdf"}},web_landing=True))
            for name in exporter.LICENSE_FILES:
                p=root/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text("License")
            (root/"catalog-data.json").write_text(json.dumps(dict(events=events,default_year=2026)))
            for name,body in build_catalog.generated(root).items():
                path=root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(build_catalog.as_bytes(body))
            report=dict(status="built-candidates-not-visually-approved",build_years=years,
                        events=[dict(path=e["path"],pdfs=["exam-reference.pdf"]) for e in events],photo_pixel_hashes=[])
            (root/"build-report.json").write_text(json.dumps(report))
            site=out/"site"
            exporter.export(root,site,image_id="sha256:"+"1"*64)
            with patch.object(library_site,"library",return_value=("<html></html>",{("example-b","2026")})):
                library_site.install(root,out,True)
            links(site)
            self.assertEqual(json.loads((site/"catalog-data.json").read_text())["default_year"],2026)
            bundles=out/"packages"
            bundles.mkdir()
            package_collections.offline(root,package_collections.catalog(site),bundles)
            for event in events:
                year=event["year"]
                text=(site/event["path"]/"index.html").read_text()
                self.assertIn("#year-"+year,text)
                self.assertEqual("event=example-b&amp;year=" in text,year=="2026")
                verify(bundles/"distributions"/f"example-b-{year}-offline.zip")
                standalone=(bundles/"standalone"/f"example-b-{year}.html").read_text()
                self.assertIn("#year-"+year,standalone)

    def test_seasonal_readers_with_retirement_and_rename(self):
        from soso.site import build_catalog, package_collections
        from soso.site.verify import links
        from soso.site.seasons import WorkshopProfile
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            root=out/"candidates"
            events=[]
            for year,slug in ((2025,"old-b"),(2025,"repeat-b"),(2028,"new-b"),(2028,"repeat-b")):
                base=f"events/{slug}/{year}"
                folder=root/base
                (folder/"web").mkdir(parents=True)
                documents={}
                for kind,reader in (("study","web/index.html"),("build","web/build-guide.html")):
                    name=kind+"-guide.pdf"
                    with fitz.open() as pdf:
                        pdf.new_page().insert_text((32,40),f"{slug} {year} {kind}")
                        pdf.save(folder/name)
                    (folder/reader).write_text(f'<html><head></head><body><header></header><main>{slug} {year} {kind}</main></body></html>')
                    documents[kind]=dict(pdf=name,interactive=reader)
                events.append(dict(path=base,name=slug,slug=slug,year=str(year),division="B",documents=documents))
            for name in exporter.LICENSE_FILES:
                p=root/name
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_text("License")
            (root/"catalog-data.json").write_text(json.dumps(dict(events=events,default_year=2028)))
            with patch.object(build_catalog.print_lab,"assets",return_value={}),patch.object(build_catalog.print_lab,"add_examples",side_effect=lambda text,e:text):
                for name,body in build_catalog.generated(root).items():
                    p=root/name
                    p.parent.mkdir(exist_ok=True,parents=True)
                    p.write_bytes(build_catalog.as_bytes(body))
            report=dict(status="built-candidates-not-visually-approved",build_years=[2028,2025],
                events=[dict(path=e["path"],pdfs=[d["pdf"] for d in e["documents"].values()]) for e in events])
            (root/"build-report.json").write_text(json.dumps(report))
            site=out/"site"
            exporter.export(root,site,image_id="sha256:"+"2"*64)
            links(site)
            for event in events:
                for item in event["documents"].values():
                    self.assertIn(event["year"],(site/event["path"]/item["interactive"]).read_text())
            row=dict(name="Example",title="Record",kind="build",status="Practice sheet",key="example",out="example.pdf")
            sheet=package_collections.worksheet_index([row],"2028").decode()
            self.assertIn("2028",sheet)
            self.assertNotIn("2027",sheet)
            revision=out/"revisions/prior"
            revision.mkdir(parents=True)
            (revision/"plans.json").write_text('[{"id":"historic"}]')
            self.assertEqual(WorkshopProfile(out,dict(revision="prior")).plans(),[{"id":"historic"}])

    def test_incremental_export_checks_source_pixels_encoder_and_previous_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / 'candidates'
            event = 'events/example/2027'
            art = Path(event) / 'web/plate.png'
            other = Path(event) / 'web/diagram.png'
            pdf = Path(event) / 'study-guide.pdf'
            for rel in ['index.html', 'shared/reader-navigation.css', 'catalog-data.json',
                        f'{event}/index.html', f'{event}/web/index.html', *exporter.LICENSE_FILES]:
                file = root / rel
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text('Example')
            reader = root / event / 'web/index.html'
            reader.write_text('<img src="./plate.png?size=full"><img src="diagram.png">')
            picture = Image.new('RGB', (570, 310), 'navy')
            picture.save(root / art)
            Image.new('RGB', (570, 310), 'gold').save(root / other)
            pixels = exporter.pixels(picture)
            with fitz.open() as doc:
                page = doc.new_page()
                page.insert_image(fitz.Rect(20, 20, 100, 55), filename=root / art)
                doc.save(root / pdf)
            report = {
                'status': 'built-candidates-not-visually-approved',
                'events': [{'path': event, 'pdfs': [pdf.name]}],
                'photo_pixel_hashes': [pixels],
            }
            image_id = 'sha256:' + '1' * 64

            def run(name, previous=None, encoder=image_id):
                (root / 'build-report.json').write_text(json.dumps(report))
                dest = base / name
                with patch.object(exporter, 'optimize_pdf', wraps=exporter.optimize_pdf) as optimize_pdf, \
                        patch.object(exporter, 'optimize_web_image', wraps=exporter.optimize_web_image) as optimize_web:
                    rows = exporter.export(root, dest, previous, image_id=encoder)
                audit = json.loads(dest.with_name(name+'-export.json').read_text())
                return dest, rows, audit['derivative_cache']['reused'], optimize_pdf.call_count, optimize_web.call_count

            first, rows, hits, pdf_calls, web_calls = run('first')
            self.assertEqual((hits, pdf_calls, web_calls),(0,1,2))
            record = json.loads(first.with_name('first-export.json').read_text())['derivative_cache']['entries'][art.as_posix()]
            published = Path(record['published'])
            self.assertEqual(published.parent, Path('shared/images'))
            self.assertTrue(published.name.startswith('plate.') and published.suffix == '.webp')
            self.assertTrue((first / published).is_file())
            report['photo_pixel_hashes'].append('2'*64)
            warm, warm_rows, hits, pdf_calls, web_calls = run('warm', first)
            self.assertEqual((hits, pdf_calls, web_calls),(3,0,0))
            self.assertEqual({row['path']:row for row in warm_rows}, {row['path']:row for row in rows})
            self.assertIn(published.name+'?size=full',(warm / reader.relative_to(root)).read_text())

            derivative = warm / published
            payload = derivative.read_bytes()
            derivative.write_bytes(b'x'+payload[1:])
            repaired, repaired_rows, hits, pdf_calls, web_calls = run('repaired', warm)
            self.assertEqual((hits, pdf_calls, web_calls),(2,0,1))
            self.assertEqual({row['path']:row for row in repaired_rows}, {row['path']:row for row in rows})

            report['photo_pixel_hashes'].remove(pixels)
            changed, _, hits, pdf_calls, web_calls = run('policy-changed', repaired)
            self.assertEqual((hits, pdf_calls, web_calls),(1,1,1))
            _, _, hits, pdf_calls, web_calls = run('encoder-changed', changed, 'sha256:'+'3'*64)
            self.assertEqual((hits, pdf_calls, web_calls),(0,1,2))

            changed_cache = json.loads(changed.with_name('policy-changed-export.json').read_text())['derivative_cache']
            changed_path = changed / changed_cache['entries'][art.as_posix()]['published']
            (root / art.with_suffix('.webp')).write_bytes(changed_path.read_bytes())
            collision, _, hits, pdf_calls, web_calls = run('collision', changed)
            self.assertEqual((hits, pdf_calls, web_calls),(2,0,2))
            collision_cache = json.loads(collision.with_name('collision-export.json').read_text())['derivative_cache']
            collision_path = Path(collision_cache['entries'][art.as_posix()]['published'])
            self.assertEqual(collision_path.suffix,'.png')
            self.assertIn(collision_path.name+'?size=full',(collision / reader.relative_to(root)).read_text())
            self.assertEqual((collision / collision_path).read_bytes(),(root / art).read_bytes())
            Image.new('RGB', (570, 310), 'lime').save(root / other)
            _, _, hits, pdf_calls, web_calls = run('input-changed', collision)
            self.assertEqual((hits, pdf_calls, web_calls),(3,0,1))

    def test_export_audits_final_sizes_and_rejects_oversized_sites(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'candidate'
            event = 'events/example/2027'
            pdf = root / event / 'exam-reference.pdf'
            for rel in ['index.html', 'shared/reader-navigation.css', 'catalog-data.json',
                        f'{event}/index.html', *exporter.LICENSE_FILES]:
                file = root / rel
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text('Example')
            with fitz.open() as doc:
                doc.new_page()
                doc.save(pdf)
            (root / 'build-report.json').write_text(json.dumps({
                'status': 'built-candidates-not-visually-approved',
                'events': [{'path': event, 'pdfs': [pdf.name], 'site_assets': [pdf.name]}],
            }))
            source_bytes = sum(file.stat().st_size for file in root.rglob('*')
                               if file.is_file() and file.name != 'build-report.json')

            dest = Path(directory) / 'site'
            with patch.object(exporter, 'GITHUB_PAGES_LIMIT_BYTES', source_bytes):
                entries = exporter.export(root, dest)
            report = json.loads(dest.with_name('site-export.json').read_text())
            self.assertEqual(report['files'], entries)
            self.assertEqual(report['source_bytes'], source_bytes)
            self.assertEqual(report['published_bytes'], source_bytes)
            self.assertEqual(report['pdf_bytes'], pdf.stat().st_size)
            self.assertEqual(report['github_pages_limit_bytes'], source_bytes)
            self.assertEqual(len(entries), len({entry['path'] for entry in entries}))
            for entry in entries:
                published_file = dest / entry['path']
                self.assertEqual(entry['bytes'], published_file.stat().st_size)
                self.assertEqual(entry['sha256'], hashlib.sha256(published_file.read_bytes()).hexdigest())

            oversize_dest = Path(directory) / 'oversize'
            with patch.object(exporter, 'GITHUB_PAGES_LIMIT_BYTES', source_bytes - 1):
                with self.assertRaisesRegex(ValueError, 'above the GitHub Pages limit'):
                    exporter.export(root, oversize_dest)
            oversize_report = json.loads(oversize_dest.with_name('oversize-export.json').read_text())
            self.assertEqual(oversize_report['published_bytes'], source_bytes)

    def test_jxl_decode_preserves_pixels_without_adding_png_color_chunks(self):
        import json,subprocess
        helper=Path(__file__).resolve().parents[1]/'shared/raster_assets.py'
        spec=importlib.util.spec_from_file_location('raster_fixture',helper)
        raster=importlib.util.module_from_spec(spec);spec.loader.exec_module(raster)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'manifests').mkdir();raster.ROOT=root
            image=Image.new('RGB',(16,16),(120,80,30));image.save(root/'source.png')
            subprocess.run(['cjxl',str(root/'source.png'),str(root/'master.jxl'),'-d','0','-e','1'],check=True,capture_output=True)
            (root/'manifests/raster-masters.json').write_text(json.dumps({'assets':[{
                'path':'master.jxl','reversible_jpeg':False,
                'decoded_rgb_sha256':hashlib.sha256(image.tobytes()).hexdigest()}]}))
            decoded=raster.decoded_asset(root/'master.jxl',root/'cache')
            with Image.open(decoded) as result:
                self.assertEqual(result.tobytes(),image.tobytes())
                for key in ('gamma','chromaticity','srgb'):
                    self.assertNotIn(key,result.info)

    def test_verified_animation_pair_is_static_and_leaves_original_unchanged(self):
        import json
        from unittest.mock import patch
        helper = Path(__file__).resolve().parents[1] / 'shared/raster_assets.py'
        spec = importlib.util.spec_from_file_location('gif_raster_fixture', helper)
        raster_assets = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(raster_assets)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'manifests').mkdir()
            first, second = Image.new('RGB', (4, 5), 'navy'), Image.new('RGB', (4, 5), 'yellow')
            original = BytesIO()
            first.save(original, format='GIF', save_all=True, append_images=[second])
            raw = original.getvalue()
            key = hashlib.sha256(raw).hexdigest()
            cached = root / 'assets/cache/sha256' / key[:2] / key
            cached.parent.mkdir(parents=True)
            cached.write_bytes(raw)
            logical = root / 'comparison.png'
            work = root / 'derived'
            expected = Image.new('RGB', (24, 5), 'white')
            expected.paste(first, (0, 0))
            expected.paste(second, (20, 0))
            (root / 'manifests/external-assets.json').write_text(json.dumps({'assets':[
                {'legacy_path': logical.name, 'sha256': key}]}))
            master = {'path': logical.name, 'original_sha256': key, 'gif_frames': [0, 1],
                      'decoded_rgb_sha256': hashlib.sha256(expected.tobytes()).hexdigest()}
            manifest = root / 'manifests/raster-masters.json'
            manifest.write_text(json.dumps({'assets': [master]}))
            with patch.object(raster_assets, 'ROOT', root):
                with Image.open(raster_assets.decoded_asset(logical, work)) as out:
                    self.assertEqual(out.format, 'PNG')
                    self.assertEqual(out.tobytes(), expected.tobytes())
                    self.assertFalse(getattr(out, 'is_animated', False))
                self.assertEqual(cached.read_bytes(), raw)
                master['gif_frames'] = [0, 2]
                manifest.write_text(json.dumps({'assets': [master]}))
                with self.assertRaisesRegex(ValueError, 'Invalid verified GIF frame pair'):
                    raster_assets.decoded_asset(logical, work)

    def test_tex_photo_corrects_low_density_without_altering_original(self):
        helper = Path(__file__).resolve().parents[1] / 'shared/raster_assets.py'
        spec = importlib.util.spec_from_file_location('tex_photo_fixture', helper)
        raster = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(raster)
        cases = (('jpg', 'RGB', (31, 55, 91)), ('png', 'RGBA', (31, 55, 91, 125)))
        with tempfile.TemporaryDirectory() as directory:
            for suffix, mode, color in cases:
                with self.subTest(suffix=suffix):
                    path = Path(directory) / ('source.' + suffix)
                    Image.new(mode, (280, 280), color).save(path, dpi=(1, 1))
                    data = path.read_bytes()
                    derived = raster.tex_photo(path, Path(directory) / 'print')
                    self.assertNotEqual(derived, path)
                    self.assertEqual(path.read_bytes(), data)
                    with Image.open(derived) as view, Image.open(path) as original:
                        self.assertEqual(view.tobytes(), original.tobytes())
                        self.assertGreater(view.info['dpi'][0], 70)

    def test_print_gray_jpeg_with_rgb_profile_preserves_samples_and_original(self):
        from PIL import ImageCms
        helper = Path(__file__).resolve().parents[1] / 'shared/raster_assets.py'
        spec = importlib.util.spec_from_file_location('icc_fixture', helper)
        raster = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(raster)
        profile = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'gray.jpg'
            Image.new('L', (32, 20), 92).save(source, dpi=(300, 300), icc_profile=profile)
            original = source.read_bytes()
            output = raster.tex_photo(source, Path(directory) / 'print')
            with Image.open(output) as derivative, Image.open(source) as master:
                self.assertEqual(derivative.mode, 'RGB')
                self.assertEqual(derivative.tobytes(), master.convert('RGB').tobytes())
                self.assertEqual(derivative.info['icc_profile'], profile)
            self.assertEqual(source.read_bytes(), original)

    def test_exact_external_png_is_materialized_for_web_and_print(self):
        self.check_exact_external_original('png', 'RGBA')

    def test_exact_external_jpeg_is_materialized_for_web_and_print(self):
        self.check_exact_external_original('jpg', 'RGB')

    def check_exact_external_original(self, suffix, mode):
        import json
        helper=Path(__file__).resolve().parents[1]/'shared/raster_assets.py'
        spec=importlib.util.spec_from_file_location('external_png_fixture',helper)
        raster=importlib.util.module_from_spec(spec);spec.loader.exec_module(raster)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'manifests').mkdir();raster.ROOT=root
            image=Image.new(mode,(16,16),(120,80,30,150) if mode=='RGBA' else (120,80,30))
            buffer=BytesIO()
            image.save(buffer,format='PNG' if suffix=='png' else 'JPEG')
            data=buffer.getvalue()
            digest=hashlib.sha256(data).hexdigest()
            asset=root/('source.'+suffix)
            cached=root/'assets/cache/sha256'/digest[:2]/digest
            cached.parent.mkdir(parents=True)
            cached.write_bytes(data)
            (root/'manifests/external-assets.json').write_text(json.dumps({'assets':[{
                'legacy_path':asset.name,'sha256':digest}]}))
            with Image.open(BytesIO(data)) as stored:
                decoded_sha=hashlib.sha256(stored.convert('RGB').tobytes()).hexdigest()
            (root/'manifests/raster-masters.json').write_text(json.dumps({'assets':[{
                'path':asset.name,'reversible_jpeg':False,'original_sha256':digest,
                'decoded_rgb_sha256':decoded_sha}]}))
            for web in (False, True):
                rendered=raster.decoded_asset(asset,root/'derived',web=web)
                self.assertEqual(rendered.suffix,'.'+suffix)
                self.assertEqual(rendered.read_bytes(),data)
                self.assertFalse(asset.exists())
            cached.write_bytes(data+b'corrupt')
            with self.assertRaisesRegex(ValueError,'cache verification failed'):
                raster.decoded_asset(asset,root/'derived')

    def test_lossless_conversion_updates_local_reader_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);web=root/'events/example/2027/web';web.mkdir(parents=True)
            image=Image.new('RGB',(200,100),'navy');image.save(web/'figure.png')
            (web/'index.html').write_text('<img src="figure.png"><p>Creator · CC BY 4.0</p><a href=\"https://example.org/figure.png\">Source</a>')
            (web/'responsive.html').write_text('<img src="./figure.png?v=2#crop" srcset="figure.png 1x, ./figure.png?v=2 2x"><style>.picture{background:url(./figure.png#mask)}</style>')
            paths=[p.relative_to(root) for p in web.iterdir()]
            exporter.optimize_web_images(root,paths)
            self.assertFalse((web/'figure.png').exists())
            self.assertEqual(Image.open(web/'figure.webp').tobytes(),image.tobytes())
            self.assertEqual((web/'index.html').read_text(),'<img src="figure.webp"><p>Creator · CC BY 4.0</p><a href=\"https://example.org/figure.png\">Source</a>')
            self.assertIn((web/'figure.webp').relative_to(root),paths)
            responsive=(web/'responsive.html').read_text()
            self.assertIn('src="./figure.webp?v=2#crop"',responsive)
            self.assertIn('srcset="figure.webp 1x, ./figure.webp?v=2 2x"',responsive)
            self.assertIn('url(./figure.webp#mask)',responsive)


    def test_web_photo_policy_preserves_unselected_and_alpha(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);web=root/'web';web.mkdir()
            image=Image.frombytes('RGB',(300,300),random.Random(17).randbytes(300*300*3))
            image.save(web/'photo.webp',lossless=True)
            image.save(web/'diagram.webp',lossless=True)
            alpha=image.convert('RGBA');alpha.putalpha(128);alpha.save(web/'transparent.webp',lossless=True)
            digest=exporter.pixels(image)
            paths=[p.relative_to(root) for p in web.iterdir()]
            # First no assets are selected, so no lossy encoding is allowed.
            exporter.optimize_web_images(root,paths)
            self.assertEqual(Image.open(web/'diagram.webp').convert('RGB').tobytes(),image.tobytes())
            exporter.optimize_web_images(root,paths,[digest])
            self.assertNotEqual(hashlib.sha256(Image.open(web/'photo.webp').convert('RGB').tobytes()).hexdigest(),digest)
            self.assertEqual(Image.open(web/'transparent.webp').tobytes(),alpha.tobytes())

    def test_release_shares_images_without_alternate_urls(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            a = Path('events/a/2027/web')
            b = Path('events/b/2027/web')
            (root/a).mkdir(parents=True)
            (root/b).mkdir(parents=True)
            full, alias = a/'my-plate.webp', b/'a-plate.webp'
            reader, offline = a/'index.html', a/'study-standalone.html'
            for path, data in [(full,b'full'),(alias,b'full')]:
                (root/path).write_bytes(data)
            page = '<a href="my-plate.webp"><img src="my-plate.webp#part"></a><img src="https://example.com/my-plate.webp">'
            (root/reader).write_text(page)
            (root/offline).write_text(page)
            paths = [full, alias, reader, offline]
            links, duplicate_bytes = exporter.share_images(root, paths)
            exporter.rewrite_image_links(root, paths, links)
            self.assertEqual(duplicate_bytes, 4)
            self.assertEqual(links[full], links[alias])
            self.assertTrue(links[full].name.startswith('a-plate.'))
            html = (root/reader).read_text()
            self.assertIn('href="../../../../'+str(links[full])+'"',html)
            self.assertIn('src="../../../../'+str(links[full])+'#part"',html)
            self.assertIn('https://example.com/my-plate.webp',html)
            self.assertEqual((root/offline).read_text(),page)

    def test_featured_reading_figures_replace_the_master_in_release(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for (event, stem), (edge, lossless) in exporter.READING_VIEWS.items():
                path = Path('events', event, '2027', 'web', stem+'.png')
                local = root/path
                local.parent.mkdir(parents=True)
                size = (640, 840)
                source = Image.frombytes('RGB', size, random.Random(15).randbytes(size[0]*size[1]*3))
                source.save(local)
                paths = [path]
                exporter.optimize_web_images(root, paths)
                self.assertEqual(paths,[path.with_suffix('.webp')])
                self.assertFalse(local.exists())
                with Image.open(root/paths[0]) as out:
                    if lossless:
                        self.assertEqual(out.tobytes(), source.tobytes())
                    else:
                        self.assertGreater(out.height/out.width, size[1]/size[0])
                        self.assertLessEqual(max(out.size), edge)

    def test_release_css_and_js_minification_preserves_public_contract(self):
        from minify_web import minify_web_assets
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            css, js, html = map(Path, ('example.css', 'example.js', 'offline.html'))
            (root/css).write_text('/*! CSS license */\n.example {\n background: url("../plate.webp");\n}\n')
            (root/js).write_text('/*! JS license */\nfunction publicEntry ( ) {\n  return 2 + 2;\n}\n')
            (root/html).write_text('<script>  intact ( )  </script>')
            self.assertEqual(minify_web_assets(root,[css,js,html]),2)
            self.assertIn('/*! CSS license */',(root/css).read_text())
            self.assertIn('../plate.webp',(root/css).read_text())
            self.assertIn('/*! JS license */',(root/js).read_text())
            self.assertIn('function publicEntry()', (root/js).read_text())
            self.assertEqual((root/html).read_text(),'<script>  intact ( )  </script>')

    def test_shared_pdf_image_uses_largest_placement(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'guide.pdf';doc=fitz.open()
            stream=BytesIO();Image.new('RGB',(600,600),'navy').save(stream,format='PNG')
            first=doc.new_page();xref=first.insert_image(fitz.Rect(20,20,92,92),stream=stream.getvalue())
            second=doc.new_page();second.insert_image(fitz.Rect(20,20,308,308),xref=xref)
            doc.save(path);doc.close();before=path.read_bytes()
            self.assertEqual(exporter.optimize_pdf(path),0)
            self.assertEqual(path.read_bytes(),before)

    def test_pdf_photo_encoding_is_opt_in_and_avoids_jpeg_reencoding(self):
        with tempfile.TemporaryDirectory() as directory:
            image=Image.frombytes('RGB',(300,300),bytes((i*31+i//677)%256 for i in range(300*300*3)))
            digest=exporter.pixels(image)
            path=Path(directory)/'photo.pdf';doc=fitz.open();page=doc.new_page()
            stream=BytesIO();image.save(stream,format='PNG')
            page.insert_image(fitz.Rect(20,20,164,164),stream=stream.getvalue())
            doc.save(path);doc.close()
            self.assertEqual(exporter.optimize_pdf(path),0)
            self.assertEqual(exporter.optimize_pdf(path,[digest]),1)
            result=fitz.open(path);xref=result[0].get_images()[0][0]
            extracted=result.extract_image(xref)
            self.assertEqual(extracted['ext'],'jpeg')
            decoded=Image.open(BytesIO(extracted['image'])).convert('RGB')
            digest=exporter.pixels(decoded);result.close()
            before=path.read_bytes()
            self.assertEqual(exporter.optimize_pdf(path,[digest]),0)
            self.assertEqual(path.read_bytes(),before)

    def test_pdf_resize_preserves_text_link_and_page(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'guide.pdf';doc=fitz.open();page=doc.new_page()
            # Structured noise compresses poorly enough to exercise the smaller-output guard.
            image=Image.frombytes('RGB',(600,600),bytes((i*31+i//677)%256 for i in range(600*600*3)))
            stream=BytesIO();image.save(stream,format='PNG')
            page.insert_image(fitz.Rect(20,20,92,92),stream=stream.getvalue())
            page.insert_text((20,150),'Searchable science')
            page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(20,140,150,155),'uri':'https://example.org/source'})
            doc.save(path);doc.close()
            self.assertEqual(exporter.optimize_pdf(path,[exporter.pixels(image)]),1)
            result=fitz.open(path)
            self.assertIn('Searchable science',result[0].get_text())
            self.assertEqual(result[0].get_links()[0]['uri'],'https://example.org/source')
            self.assertEqual(result[0].get_images()[0][2:4],(300,300))
            # Only the painted, resized image should remain embedded.
            self.assertEqual(len(result[0].get_images()),1)
            self.assertEqual(sum(result.xref_get_key(x,'Subtype')[1]=='/Image'
                                  for x in range(1,result.xref_length())),1)
            self.assertEqual(result[0].rect,fitz.Rect(0,0,595,842))
            result.close()

if __name__=='__main__':unittest.main()
