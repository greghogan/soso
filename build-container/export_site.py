#!/usr/bin/env python3
"""Prepare a NEW local site directory. No Git or network operations; review required."""
from pathlib import Path
import hashlib,json,os,platform,posixpath,re,shutil,sys,tempfile,time
from io import BytesIO
from urllib.parse import quote, unquote
from event_cache import file_hash
LICENSE_FILES=('LICENSE.md','NOTICE','LICENSES/Apache-2.0.txt','LICENSES/CC-BY-4.0.txt', 'THIRD_PARTY_NOTICES.txt')
EXTENSIONS={'.html','.css','.js','.svg','.png','.jpg','.jpeg','.webp','.gif','.woff','.woff2','.json','.txt','.pdf','.zip'}
GITHUB_PAGES_LIMIT_BYTES = 1_000_000_000
IMAGE_EXTENSIONS = {'.svg', '.png', '.jpg', '.jpeg', '.webp', '.gif'}
READING_VIEWS = {
    ('rocks-and-minerals-c', 'basalt-xpl'): (1600, False),
    ('remote-sensing-c', 'ceres-aqua-flux-20110318'): (2200, True),
}


class DerivativeCache:
    """Reuse transformations whose inputs, encoder and allowed photo pixels match."""

    def __init__(self, previous, image_id, photo_hashes):
        self.previous = previous.resolve() if previous is not None else None
        self.photo_hashes = frozenset(photo_hashes)
        self.entries = {}
        self.old_entries = {}
        self.old_files = {}
        self.old_photo_hashes = frozenset()
        self.hits = 0
        self.encoder = None
        if not re.fullmatch(r'sha256:[0-9a-f]{64}', image_id or ''):
            return
        self.encoder = [image_id, platform.machine(), file_hash(Path(__file__))]
        if self.previous is None:
            return
        try:
            old = json.loads(self.previous.with_name(self.previous.name+'-export.json').read_text())
            cache = old['derivative_cache']
            if (not self.previous.is_dir() or cache['encoder'] != self.encoder
                    or old['status'] != 'local-candidate-not-approved-for-publication'
                    or old['published_bytes'] > GITHUB_PAGES_LIMIT_BYTES
                    or not isinstance(cache['entries'], dict)):
                return
            self.old_files = {row['path']: row for row in old['files']}
            self.old_photo_hashes = frozenset(cache['photo_hashes'])
            self.old_entries = cache['entries']
        except (OSError, ValueError, KeyError, TypeError):
            # An older, incomplete or removed export is a normal cold start.
            return

    def remember(self, rel, output, source_hash, collision, seen):
        self.entries[rel.as_posix()] = {
            'output': output.as_posix(), 'source_sha256': source_hash,
            'collision': collision, 'image_hashes': sorted(seen),
        }

    def restore(self, dest, rel, webp, source_hash, collision=False):
        record = self.old_entries.get(rel.as_posix())
        if not isinstance(record, dict):
            return None
        try:
            output = record['output']
            allowed = {rel.as_posix()}
            if not collision and webp is not None:
                allowed.add(webp.as_posix())
            if (record['source_sha256'] != source_hash or record['collision'] != collision
                    or output not in allowed):
                return None
            images = frozenset(record['image_hashes'])
            if images & self.photo_hashes != images & self.old_photo_hashes:
                return None
            published = record.get('published', output)
            file = self.old_files[published]
            if published != output and not (
                isinstance(published, str)
                and re.fullmatch(r'shared/images/[a-z0-9-]+\.[0-9a-f]{64}\.[a-z]+', published)
                and Path(published).suffix == Path(output).suffix
                and Path(published).name.split('.')[1] == file['sha256']
            ):
                return None
            cached = self.previous / published
            if (not cached.is_file() or cached.is_symlink()
                    or not cached.resolve().is_relative_to(self.previous)
                    or cached.stat().st_size != file['bytes']):
                return None
            target = dest / output
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as pending:
                copy = Path(pending) / target.name
                shutil.copy2(cached, copy)
                if copy.stat().st_size != file['bytes'] or file_hash(copy) != file['sha256']:
                    return None
                copy.replace(target)
        except (OSError, KeyError, TypeError, ValueError):
            return None
        self.entries[rel.as_posix()] = record
        self.hits += 1
        return Path(output)

    def audit(self):
        return {'encoder': self.encoder, 'photo_hashes': sorted(self.photo_hashes),
                'entries': self.entries, 'reused': self.hits}


def selected(root):
    paths=[Path('index.html'),Path('shared/reader-navigation.css'),Path('catalog-data.json')]
    report=json.loads((root/'build-report.json').read_text())
    entries=report.get('events')
    if entries is None:
        # Read older successful candidate layouts without assuming an event or year.
        entries=[{'path':str(p.relative_to(root)), 'pdfs':[f.name for f in p.glob('*.pdf')],
                  'site_assets':[str(f.relative_to(p)) for f in (p/'assets').rglob('*.svg')]}
                 for p in sorted((root/'events').glob('*/*')) if p.is_dir()]
    for event in entries:
        base=Path(event['path'])
        paths.extend(base/name for name in ['index.html']+event['pdfs']+event.get('site_assets',[]))
        paths.extend(p.relative_to(root) for p in sorted((root/base/'web').rglob('*')) if p.is_file() and p.name != '.DS_Store')
    paths.extend(Path(name) for name in LICENSE_FILES)
    for rel in paths:
        path=root/rel
        if path.is_symlink() or not path.is_file() or (path.suffix.lower() not in EXTENSIONS and str(rel) not in LICENSE_FILES):
            raise ValueError(f'Unsupported or missing site file: {rel}')
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f'File escapes candidate tree: {rel}')
    return list(dict.fromkeys(paths))


def optimize_pdf(path, photo_hashes=(), seen=None):
    """Encode opted-in opaque photos; keep text/vectors and other rasters intact.

    300 ppi is the print target, with 20% headroom before resampling. A shared
    image uses its largest placement anywhere in the document, including crops.
    """
    import fitz
    from PIL import Image,ImageFile
    doc=fitz.open(path)
    images={}
    for page in doc:
        for info in page.get_image_info(xrefs=True):
            xref=info['xref']
            if not xref or info['width']<128 or info['height']<128:continue
            # Transform describes the full image, not just the clipped viewport.
            a,b,c,d,_,_=info['transform']
            width=(a*a+b*b)**.5; height=(c*c+d*d)**.5
            if not width or not height:continue
            size=(min(info['width'],round(width/72*300)),min(info['height'],round(height/72*300)))
            if xref in images:
                prev=images[xref][1];size=(max(prev[0],size[0]),max(prev[1],size[1]))
            images[xref]=(page.number,size,(info['width'],info['height']))
    photo_hashes=set(photo_hashes)
    changed=0
    replaced_pages=set()
    for xref,(number,size,original) in images.items():
        resize=min(original[0]/max(size[0],1),original[1]/max(size[1],1))>1.2
        # Soft masks / indexed graphics require extra handling: leave untouched.
        # Nonstandard sample depths or decode maps need a separate color path.
        if doc.xref_get_key(xref,'BitsPerComponent')[1]!='8':continue
        if doc.xref_get_key(xref,'Decode')[0]!='null':continue
        extracted=doc.extract_image(xref)
        if extracted.get('smask'):continue
        with Image.open(BytesIO(extracted['image'])) as im:
            if im.mode not in {'RGB','L'}:continue
            pixel_hash=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
            if seen is not None:seen.add(pixel_hash)
            photo=pixel_hash in photo_hashes
            if not photo:continue
            opaque=im.mode in {'RGB','L'}
            # Suitable source JPEGs pass through: don't add a needless generation.
            jpeg=photo and opaque and (extracted.get('ext')!='jpeg' or resize)
            if not resize and not jpeg:continue
            if resize:im.thumbnail(size,Image.Resampling.LANCZOS)
            stream=BytesIO()
            if jpeg:
                # Pillow's optimized 4:4:4 encoder needs room for noisy images.
                ImageFile.MAXBLOCK=max(ImageFile.MAXBLOCK,im.width*im.height*4)
                im.save(stream,format='JPEG',quality=90,subsampling=0,optimize=True)
            else:im.save(stream,format='PNG',optimize=True)
        # Do not inflate a compact original JPEG merely to lower its resolution.
        if len(stream.getvalue())>=len(doc.xref_stream_raw(xref)):continue
        # Reuse the original PDF color interpretation (including ICC profiles).
        colorspace=doc.xref_get_key(xref,'ColorSpace')[1]
        doc[number].replace_image(xref,stream=stream.getvalue())
        doc.xref_set_key(xref,'ColorSpace',colorspace)
        changed+=1
        replaced_pages.add(number)
    if changed:
        # replace_image() inserts a temporary image name on the selected page.
        # The original draw operators still reference the old name (now updated
        # in place), but the temporary Resources entry keeps another stream live.
        # Remove names not painted before garbage collection and compression.
        for number in sorted(replaced_pages):
            doc[number].clean_contents(sanitize=True)
        output=doc.tobytes(garbage=4,deflate=True)
        if len(output)<path.stat().st_size:path.write_bytes(output)
    doc.close()
    return changed


def optimize_web_image(path, photo_hashes, seen, *, reading_view=None):
    from PIL import Image,ImageOps
    with Image.open(path) as im:
        if getattr(im,'is_animated',False) or im.mode not in {'RGB','RGBA','L','P'}:
            if reading_view is not None:
                raise ValueError(f'Unsupported reading figure: {path}')
            return None
        pixel_hash=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
        im=ImageOps.exif_transpose(im)
        opaque=im.mode in {'RGB','L'} or ('A' in im.getbands() and im.getchannel('A').getextrema()==(255,255))
        if opaque:
            seen.add(pixel_hash)
        photo=opaque and pixel_hash in photo_hashes
        lossless = not photo
        resized = photo and max(im.size)>1600
        if reading_view is not None:
            edge, lossless = reading_view
            if not lossless:
                im = basalt_reading_plate(im)
                im.thumbnail((edge, edge), Image.Resampling.LANCZOS)
            else:
                im.thumbnail((edge, edge), Image.Resampling.LANCZOS)
        elif photo:
            im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
        stream=BytesIO()
        im.save(stream,format='WEBP',lossless=lossless,quality=90,method=6,exact=True,
                **({'icc_profile':im.info['icc_profile']} if im.info.get('icc_profile') else {}))
    data=stream.getvalue()
    # Do not discard resolution for a negligible storage gain.
    if reading_view is not None:
        if len(data) >= path.stat().st_size:
            raise ValueError(f'Reading figure should be smaller than its master: {path}')
        return data
    return data if len(data)<path.stat().st_size*(0.9 if resized else 1) else None


def basalt_reading_plate(source):
    """Pair the intact 25 mm field with a labeled crop from its upper half."""
    from PIL import Image, ImageDraw, ImageFont
    bounds = (.37, .19, .67, .42)
    crop = source.crop(tuple(round(bound * source.size[i % 2]) for i, bound in enumerate(bounds)))
    source.thumbnail((1080, 1080), Image.Resampling.LANCZOS)
    crop.thumbnail((source.width, 620), Image.Resampling.LANCZOS)
    out = Image.new('RGB', (source.width, source.height + crop.height + 62), '#101820')
    out.paste(source, (0, 0))
    out.paste(crop, ((out.width - crop.width) // 2, source.height + 62))
    draw = ImageDraw.Draw(out)
    box = tuple(round(bound * source.size[i % 2]) for i, bound in enumerate(bounds))
    draw.rectangle(box, outline='#70dbff', width=5)
    draw.text((out.width // 2, source.height + 31), 'Boxed area · fine crystalline groundmass',
              fill='white', font=ImageFont.load_default(size=32), anchor='mm')
    if 'icc_profile' in source.info:
        out.info['icc_profile'] = source.info['icc_profile']
    return out


def optimize_web_images(dest,paths,photo_hashes=(),cache=None, *, rewrite=True, progress=None):
    """Reader-sized derivatives; full masters stay in the source tree.

    A 1600-pixel long edge retains high-density reading and identification views.
    JPEG/WebP photographs and artwork use quality 90. PNG and transparent
    assets stay lossless. Keep originals when encoding is larger.
    """
    photo_hashes=set(photo_hashes)
    changes={}
    images = [rel for rel in paths if 'web' in rel.parts
              and rel.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp'}]
    last_update = time.monotonic()
    for number, rel in enumerate(images, 1):
        path=dest/rel
        webp=rel.with_suffix('.webp')
        collision=webp!=rel and (dest/webp).exists()
        source_hash=file_hash(path) if cache else None
        new=cache.restore(dest,rel,webp,source_hash,collision) if cache else None
        if new is None:
            seen=set()
            view = READING_VIEWS.get((rel.parts[1], rel.stem)) if len(rel.parts) > 2 else None
            if view is not None and collision:
                raise ValueError(f'Reading figure conflicts with another asset: {webp}')
            data = (optimize_web_image(path, photo_hashes, seen, reading_view=view) if view is not None
                    else optimize_web_image(path, photo_hashes, seen))
            new=rel
            if data is not None and not collision:
                new=webp
                (dest/new).write_bytes(data)
            if cache:
                cache.remember(rel,new,source_hash,collision,seen)
        if new!=rel:
            path.unlink();paths[paths.index(rel)]=new;changes[rel]=new
        now = time.monotonic()
        if progress is not None and (number == len(images) or now - last_update >= 20):
            progress(f'  Checked {number:,}/{len(images):,} reader raster images.')
            last_update = now
    if rewrite:
        rewrite_image_links(dest, paths, changes)
    return changes

# Relative path tokens used in HTML attributes, srcset, CSS url(), and the
# local data strings in readers. Never match inside a remote URL or data URI.
IMAGE_URL = re.compile(
    r'''(?<=[\x22'\s(,])(?P<path>[^\s\x22'()?,#<>:]+\.(?:svg|png|jpe?g|webp|gif))(?=[?#\x22')\s,]|$)''',
    re.IGNORECASE,
)


def rewrite_image_links(dest, paths, changes):
    if not changes:
        return
    for rel in paths:
        if (rel.suffix not in {'.html', '.css', '.js', '.json'}
                or rel.name == 'MANIFEST.json' or rel.name.endswith('-standalone.html')):
            continue
        path = dest / rel
        text = path.read_text()

        def replace(match):
            old = match['path']
            if old.startswith('/'):
                return old
            target = Path(posixpath.normpath(posixpath.join(rel.parent.as_posix(), unquote(old))))
            if target not in changes:
                return old
            new = posixpath.relpath(changes[target].as_posix(), rel.parent.as_posix())
            return ('./' if old.startswith('./') and not new.startswith('../') else '') + quote(new, safe='/')

        updated = IMAGE_URL.sub(replace, text)
        if updated != text:
            path.write_text(updated)


def share_images(dest, paths):
    """Install one descriptive, content-addressed URL per final image."""
    groups = {}
    for rel in paths:
        suffix = rel.suffix.lower()
        if suffix in IMAGE_EXTENSIONS:
            digest = file_hash(dest / rel)
            groups.setdefault((digest, suffix), []).append(rel)
    changes = {}
    removed = 0
    for (digest, suffix), sources in sorted(groups.items()):
        names = [re.sub(r'[^a-z0-9]+', '-', rel.stem.lower()).strip('-') for rel in sources]
        name = min(n for n in names if n) if any(names) else 'image'
        shared = Path('shared/images') / f'{name[:80]}.{digest}{suffix}'
        target = dest / shared
        if target.exists():
            raise ValueError(f'Shared image would overwrite {shared}')
        target.parent.mkdir(parents=True, exist_ok=True)
        (dest / sources[0]).replace(target)
        for rel in sources[1:]:
            path = dest / rel
            removed += path.stat().st_size
            path.unlink()
        changes.update(dict.fromkeys(sources, shared))
    paths[:] = list(dict.fromkeys(changes.get(rel, rel) for rel in paths))
    return changes, removed


def export(root,dest,previous=None,*,image_id=None,minify=None,progress=None):
    announce = progress or (lambda message: None)
    if dest.exists() or dest.with_name(dest.name+'-export.json').exists():
        raise FileExistsError('Site destination and adjacent export report must not exist; existing files are never replaced.')
    report=json.loads((root/'build-report.json').read_text())
    if report['status']!='built-candidates-not-visually-approved':raise ValueError('Successful candidate build required.')
    year = report.get('build_year')
    if year is not None:
        prefix = str(year)
        catalog = json.loads((root/'catalog-data.json').read_text())['events']
        events = {entry['path'] for entry in report['events']}
        if (not events or events != {entry['path'] for entry in catalog}
                or any(Path(path).name != prefix for path in events)
                or any(str(entry['year']) != prefix for entry in catalog)):
            raise ValueError(f'Catalog and build report must agree on the {year} competition season')
    paths=selected(root)
    photo_hashes=report.get('photo_pixel_hashes',[])
    reuse=DerivativeCache(previous,image_id,photo_hashes)
    cache=reuse if reuse.encoder else None
    source_bytes = sum((root / rel).stat().st_size for rel in paths)
    dest.mkdir(parents=True)
    announce(f'Preparing {len(paths):,} release files (PDF optimization and copies)...')
    last_update = time.monotonic()
    for i, rel in enumerate(paths, 1):
        now = time.monotonic()
        if i % 250 == 0 or now - last_update >= 20:
            announce(f'  Prepared {i - 1:,}/{len(paths):,} files. Next: {rel.as_posix()}')
            last_update = now
        source=root/rel
        pdf=rel.suffix=='.pdf'
        if pdf and cache:
            source_hash=file_hash(source)
            if cache.restore(dest,rel,None,source_hash):
                continue
        target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        if pdf and cache:
            seen=set()
            optimize_pdf(target,photo_hashes,seen)
            cache.remember(rel,rel,source_hash,False,seen)
        elif pdf:
            optimize_pdf(target,photo_hashes)
    announce('Finished PDF optimization and file copies. Optimizing web images...')
    conversions = optimize_web_images(dest,paths,photo_hashes,cache,rewrite=False,progress=announce)
    announce(f'Completed {len(conversions):,} web image conversions. Sharing duplicate images...')
    shared, duplicate_bytes = share_images(dest, paths)
    moves = shared | {old: shared[new] for old, new in conversions.items()}
    rewrite_image_links(dest, paths, moves)
    if cache:
        for record in cache.entries.values():
            output = Path(record['output'])
            if output in shared:
                record['published'] = shared[output].as_posix()
    if minify is not None:
        announce('Minifying release CSS and JavaScript...')
    minified = minify(dest, paths) if minify else 0
    # Check the transformed reader, not only the full-resolution candidate.
    announce('Checking local links and hashing the release files...')
    import importlib.util
    spec=importlib.util.spec_from_file_location('site_dependency_checks',Path(__file__).with_name('run_build.py'))
    checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks)
    checks.check_web_dependencies(dest.resolve())
    for rel in paths:
        if rel.name=='MANIFEST.json' and 'web' in rel.parts:
            folder=rel.parent
            files={p for p in paths if p.is_relative_to(folder) and p != rel}
            files.update(shared[old] for old in shared if old.is_relative_to(folder))
            entries={posixpath.relpath(p.as_posix(),folder.as_posix()):file_hash(dest/p) for p in sorted(files)}
            (dest/rel).write_text(json.dumps(entries,indent=2)+'\n')
    (dest/'.nojekyll').write_bytes(b'')
    paths.append(Path('.nojekyll'))
    manifest = []
    for rel in paths:
        path = dest / rel
        manifest.append({'path': str(rel), 'bytes': path.stat().st_size, 'sha256': file_hash(path)})
    published_bytes = sum(entry['bytes'] for entry in manifest)
    pdf_bytes = sum(entry['bytes'] for entry in manifest if Path(entry['path']).suffix.lower() == '.pdf')
    # Audit stays alongside destination, never inside the public site.
    audit = {
        'status': 'local-candidate-not-approved-for-publication',
        'source_bytes': source_bytes,
        'published_bytes': published_bytes,
        'pdf_bytes': pdf_bytes,
        'shared_images': len(set(shared.values())),
        'duplicate_image_bytes_removed': duplicate_bytes,
        'minified_css_js_files': minified,
        'github_pages_limit_bytes': GITHUB_PAGES_LIMIT_BYTES,
        'image_policy': {
            'web_long_edge_px': 1600,
            'web_encoding': 'WebP quality 90, method 6 for opaque photos/art; lossless for PNG/transparency; only when smaller',
            'pdf_photo_encoding': 'JPEG quality 90, 4:4:4; suitable existing JPEGs unchanged',
            'pdf_target_ppi': 300,
            'pdf_resize_threshold_ppi': 360,
        },
        'files': manifest,
    }
    if year is not None:
        audit['build_year'] = year
    if cache:
        audit['derivative_cache'] = cache.audit()
    audit_path = dest.with_name(dest.name + '-export.json')
    audit_path.write_text(json.dumps(audit, indent=2) + '\n')
    if published_bytes > GITHUB_PAGES_LIMIT_BYTES:
        raise ValueError(
            f'Site export is {published_bytes:,} bytes, above the GitHub Pages limit of '
            f'{GITHUB_PAGES_LIMIT_BYTES:,} bytes. Size report: {audit_path}'
        )
    return manifest
if __name__=='__main__':
    if len(sys.argv) not in (3,4):
        raise SystemExit('Usage: export_site.py CANDIDATE_OUTPUT NEW_SITE_DIRECTORY [PREVIOUS_SITE_DIRECTORY]')
    previous = Path(sys.argv[3]) if len(sys.argv)==4 else None
    dest = Path(sys.argv[2])
    image_id = os.environ.get('SOSO_EXPORTER_IMAGE_ID')
    from minify_web import minify_web_assets
    files = export(Path(sys.argv[1]),dest,previous,image_id=image_id,
                   minify=minify_web_assets,progress=lambda line:print(line,flush=True))
    if image_id:
        report = json.loads(dest.with_name(dest.name+'-export.json').read_text())
        reused = report.get('derivative_cache',{}).get('reused',0)
        print(f'Reused {reused} verified PDF or image exports.')
    print(f"Prepared {len(files)} files totaling {sum(entry['bytes'] for entry in files):,} bytes.")
