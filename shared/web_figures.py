"""Reserve the reader's natural image boxes before following lesson links."""
from html import unescape
from pathlib import Path
import re
from xml.etree import ElementTree


def dimensions(path):
    if path.suffix == '.svg':
        with path.open('rb') as stream:
            _, svg = next(ElementTree.iterparse(stream, events=['start']))
        if svg.get('viewBox'):
            _, _, width, height = re.split(r'[\s,]+', svg.get('viewBox').strip())
        else:
            width, height = (svg.get(k).removesuffix('px') for k in ('width', 'height'))
        return round(float(width)), round(float(height))
    from PIL import Image
    with Image.open(path) as image:
        return image.size


def size_images(text, web):
    """Keep lazy loading without the scroll jump as earlier figures materialize."""
    def size(match):
        tag = match[0]
        if ' width="' in tag:
            return tag
        path = Path(web) / unescape(match[1])
        width, height = dimensions(path)
        return tag[:-1] + f' width="{width}" height="{height}">'
    return re.sub(r'<img src="(assets/[^"]+)"[^>]*>', size, text)
