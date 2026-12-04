"""Materialize canonical raster masters as disposable build inputs."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def external_masters(root):
    """Record source images by their logical pre-migration master paths."""
    manifest = Path(root) / 'manifests/external-assets.json'
    if not manifest.is_file():
        return {}
    result = {}
    for record in json.loads(manifest.read_text())['assets']:
        path = record['legacy_path']
        if path in result:
            raise ValueError('Duplicate external image path: '+path)
        result[path] = record
    return result


def decoded_asset(path, cache, web=False):
    path = Path(path)
    extension = path.suffix.lower()
    if extension != '.jxl' and (extension not in {'.png', '.jpg'} or not path.is_relative_to(ROOT)):
        return path
    logical_path = path.relative_to(ROOT).as_posix()
    external = external_masters(ROOT).get(logical_path)
    if extension != '.jxl' and external is None:
        return path
    records = json.loads((ROOT / 'manifests/raster-masters.json').read_text())['assets']
    record = next(item for item in records if item['path'] == logical_path)
    suffix = extension if extension != '.jxl' else ('.jpg' if record['reversible_jpeg'] else '.png')
    if external is not None:
        key = external['sha256']
        compatible = (extension, suffix) in {('.jxl', '.jpg'), ('.png', '.png'), ('.jpg', '.jpg')}
        if not compatible or key != record['original_sha256']:
            raise ValueError('External image manifest disagrees with raster metadata: '+str(path))
        cache_root = ROOT / 'assets/cache'
        original = cache_root / 'sha256' / key[:2] / key
        if not original.exists() and not original.is_symlink():
            raise FileNotFoundError(f'Missing verified original for {path.name} ({key}); run ./scripts/asset_fetch.py --build-only before building.')
        if (original.is_symlink() or not original.is_file()
                or not original.resolve().is_relative_to(cache_root.resolve())):
            raise ValueError('Original-image cache verification failed: '+str(original))
        data = original.read_bytes()
        if hashlib.sha256(data).hexdigest() != key:
            raise ValueError('Original-image cache verification failed: '+str(original))
    else:
        key = hashlib.sha256(path.read_bytes()).hexdigest()
    cache = Path(cache); cache.mkdir(parents=True, exist_ok=True)
    target = cache / (key + '-normalized' + suffix)
    if external is not None:
        from PIL import Image
        from io import BytesIO
        with Image.open(BytesIO(data)) as image:
            frames = record.get('gif_frames')
            if frames is not None:
                if (suffix != '.png' or image.format != 'GIF' or not isinstance(frames, list)
                        or len(frames) != 2 or any(type(n) is not int for n in frames)
                        or not 0 <= frames[0] < frames[1] < image.n_frames):
                    raise ValueError('Invalid verified GIF frame pair: '+str(path))
                digest = hashlib.sha256((key+'-frames-'+','.join(map(str, frames))).encode()).hexdigest()
                target = cache / (digest + '-normalized.png')
                rgb = Image.new('RGB', (2 * image.width + 16, image.height), 'white')
                for i, frame in enumerate(frames):
                    image.seek(frame)
                    rgb.paste(image.convert('RGB'), (i * (image.width + 16), 0))
                saved = BytesIO()
                rgb.save(saved, 'PNG')
                data = saved.getvalue()
            else:
                expected_format = 'PNG' if suffix == '.png' else 'JPEG'
                if image.format != expected_format:
                    raise ValueError('Original image format disagrees with raster metadata: '+str(path))
                rgb = image.convert('RGB')
            if hashlib.sha256(rgb.tobytes()).hexdigest() != record['decoded_rgb_sha256']:
                raise ValueError('Original image decoded pixel mismatch: '+str(path))
        if not target.is_file() or target.read_bytes() != data:
            # Publish only fully verified bytes; concurrent renders may share the cache.
            with tempfile.TemporaryDirectory(dir=cache) as directory:
                pending = Path(directory) / 'original'
                pending.write_bytes(data)
                pending.replace(target)
        return target
    if not target.exists():
        subprocess.run(['djxl', str(path), str(target)], check=True, capture_output=True)
        from PIL import Image
        with Image.open(target) as image:
            # Match the existing Pillow PNG path: djxl also writes gamma/chromaticity
            # chunks, which can change XeLaTeX color interpretation without changing pixels.
            if suffix == '.png':
                pixels=image.copy()
                metadata={k:image.info[k] for k in ('icc_profile','exif') if image.info.get(k)}
            actual=hashlib.sha256(image.convert('RGB').tobytes()).hexdigest()
        if suffix == '.png':
            pixels.save(target,'PNG',**metadata)
        if actual != record['decoded_rgb_sha256']:
            target.unlink(); raise ValueError('JPEG XL decoded pixel mismatch: '+str(path))
        if record['reversible_jpeg'] and hashlib.sha256(target.read_bytes()).hexdigest()!=record['original_sha256']:
            target.unlink(); raise ValueError('JPEG reconstruction mismatch: '+str(path))
    if web and suffix == '.png':
        from PIL import Image
        web_target = cache / (key + '-normalized.webp')
        if not web_target.exists():
            with Image.open(target) as image:
                metadata = {k:image.info[k] for k in ('icc_profile','exif') if image.info.get(k)}
                image.save(web_target, 'WEBP', lossless=True, **metadata)
        return web_target
    return target



def print_raster(path, cache, max_edge_px=None):
    """Prepare an explicitly sized print derivative, without clipping the field."""
    if max_edge_px is None:
        return tex_photo(path, cache)
    if type(max_edge_px) is not int or max_edge_px <= 0:
        raise ValueError(f'Invalid print_max_edge_px for {path}: {max_edge_px!r}')
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in {'.jpg', '.png'}:
        raise ValueError(f'Print raster sizing requires a JPEG or PNG: {path}')

    from PIL import Image
    with Image.open(path) as source:
        if max(source.size) <= max_edge_px:
            return tex_photo(path, cache)
        if source.mode not in {'RGB', 'L'} or 'transparency' in source.info:
            raise ValueError(f'Print raster sizing requires an opaque RGB or grayscale image: {path}')
        # Keep the embedded color profile, or PNG gamma/sRGB, as relevant.
        options = {'dpi': (300, 300)}
        if profile := source.info.get('icc_profile'):
            options['icc_profile'] = profile
        if suffix == '.jpg':
            options.update(quality=90, subsampling=0, optimize=True)
        else:
            from PIL.PngImagePlugin import PngInfo
            import struct
            metadata = options['pnginfo'] = PngInfo()
            if 'srgb' in source.info:
                metadata.add(b'sRGB', bytes([source.info['srgb']]))
            if 'gamma' in source.info:
                metadata.add(b'gAMA', struct.pack('>I', round(100_000 * source.info['gamma'])))
            options['optimize'] = True
        digest = hashlib.sha256(path.read_bytes() + f':print-raster-v1:{max_edge_px}'.encode()).hexdigest()
        target = Path(cache) / (digest + '-print' + suffix)
        if not target.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            source.thumbnail((max_edge_px, max_edge_px), Image.Resampling.LANCZOS)
            with tempfile.TemporaryDirectory(dir=target.parent) as pending:
                staged = Path(pending) / ('figure' + suffix)
                pixels = (source.convert('RGB') if suffix == '.jpg' and source.mode == 'L'
                          and options.get('icc_profile', b'')[16:20] == b'RGB ' else source)
                pixels.save(staged, **options)
                staged.replace(target)
    return target


def tex_photo(path, cache=None):
    """Keep originals intact while correcting print density and incompatible JPEG profiles."""
    path = Path(path)
    if path.suffix.lower() not in {'.jpg', '.png'}:
        return path
    from PIL import Image
    with Image.open(path) as image:
        density = image.info.get('dpi')
        profile = image.info.get('icc_profile')
        # Some one-channel publisher JPEGs carry a three-channel profile.
        # Expanding equal samples into RGB keeps the profile valid for PDF readers.
        expand_gray = (path.suffix.lower() == '.jpg' and image.mode == 'L'
                       and profile is not None and profile[16:20] == b'RGB ')
        # XeTeX measures the natural size before graphicx applies its explicit
        # width and height. A 1 dpi file can exceed TeX's dimension limit.
        valid_density = density is None or all(dpi > 0 and 72.27 * pixels / dpi < 16_000
                                                for pixels, dpi in zip(image.size, density))
        if valid_density and not expand_gray:
            return path
        target = path.with_name(path.stem + '-tex.png')
        if cache is not None:
            cache = Path(cache)
            cache.mkdir(parents=True, exist_ok=True)
            target = cache / (hashlib.sha256(path.read_bytes()).hexdigest() + '-tex.png')
        if not target.is_file():
            options = {'dpi': (72, 72)}
            pixels = image if path.suffix.lower() == '.png' else image.convert('RGB')
            if profile and (pixels.mode == image.mode or expand_gray):
                options['icc_profile'] = profile
            if path.suffix.lower() == '.png':
                from PIL.PngImagePlugin import PngInfo
                import struct
                metadata = options['pnginfo'] = PngInfo()
                if 'srgb' in image.info:
                    metadata.add(b'sRGB', bytes([image.info['srgb']]))
                if 'gamma' in image.info:
                    metadata.add(b'gAMA', struct.pack('>I', round(100_000 * image.info['gamma'])))
                if 'transparency' in image.info:
                    options['transparency'] = image.info['transparency']
            # Change only the disposable render input, not the verified original.
            with tempfile.TemporaryDirectory(dir=target.parent) as pending:
                staged = Path(pending) / 'figure.png'
                pixels.save(staged, 'PNG', **options)
                staged.replace(target)
    return target
