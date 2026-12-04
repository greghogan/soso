"""Trusted, versioned recipes for research artifacts that are not direct downloads."""
import base64
from html import escape
from html.parser import HTMLParser
from urllib.parse import urljoin
import re

DOPPLER = 'https://imagine.gsfc.nasa.gov/features/yba/M31_velocity/spectrum/doppler_more.html'
DOPPLER_RECIPE = 'nasa-doppler-reading-v3'
FIGURES = tuple('images/' + name + '.png' for name in (
    'siren_stationary', 'siren_moving', 'doppler_eqn_frequency', 'doppler_eqn', 'doppler_shift_light',
))
TITLE = 'Doppler Shift'


SCIENCE_READINGS = {
    'nasa-habitable-zone-reading-v3': (
        'https://science.nasa.gov/exoplanets/habitable-zone/', 'Habitable Zone',
        'h-fast-facts-what-is-the-habitable-zone', 'h-where-are-we-looking-for-life-and-why',
        '<div class="label margin-bottom-2">Webb telescope investigation</div>',
    ),
    'nasa-venus-facts-reading-v3': (
        'https://science.nasa.gov/venus/facts/', 'Venus Facts', 'h-introduction',
        'h-magnetosphere', 'class="hds-topic-cards ',
    ),
}


class ReadingText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, value):
        self.parts.append(value)


def science_html(source, config):
    url, title, first, last, cutoff = config
    page = source.decode('utf-8')
    start_pattern = r'<h2\b[^>]*\bid="' + re.escape(first) + '"[^>]*>'
    first_headings = list(re.finditer(start_pattern, page))
    if len(first_headings) != 1:
        raise ValueError('NASA Science reading start changed')
    start = first_headings[0].start()
    end = page.index(cutoff, start)
    region = page[start:end]
    if region.count(f'id="{last}"') != 1:
        raise ValueError('NASA Science reading end changed')
    region = re.sub(r'<(figure|iframe|script|style|template|noscript|svg|aside|nav)\b[^>]*>.*?</\1\s*>',
                    '', region, flags=re.S | re.I)
    blocks = []
    for tag, body in re.findall(
        r'<(h[234]|p)\b[^>]*\bclass="wp-block-(?:heading|paragraph)"[^>]*>(.*?)</\1>', region, re.S
    ):
        if re.search(r'<(?:script|iframe|style|template|object)\b', body, re.I):
            raise ValueError('Unexpected active content in a NASA text block')
        parser = ReadingText()
        parser.feed(body)
        parser.close()
        value = escape(' '.join(''.join(parser.parts).split()), quote=False)
        blocks.append(f'<{tag}>{value}</{tag}>')
    if sum(b.startswith('<p>') for b in blocks) < 3:
        raise ValueError('NASA Science reading structure changed')
    contents = ''.join(blocks)
    return (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title><style>body{{font:1.075rem/1.65 system-ui;max-width:46rem;'
            'margin:2rem auto;padding:0 1rem}</style><main>'
            f'<h1>{title}</h1>{contents}</main></html>').encode('utf-8')


class DopplerReading(HTMLParser):
    """Keep the lesson’s static markup, not site chrome or embedded audio."""
    tags = {'h1', 'p', 'em', 'strong', 'b', 'ul', 'li', 'figure', 'figcaption', 'sub', 'sup', 'br'}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.figures = set()

    def handle_starttag(self, tag, attrs):
        if tag in self.tags:
            self.parts.append(f'<{tag}>')
        elif tag == 'img':
            attrs = dict(attrs)
            src = attrs.get('src')
            if src not in FIGURES or src in self.figures:
                raise ValueError('Unexpected figure in NASA Doppler lesson')
            self.figures.add(src)
            self.parts.append(f'<img src="{escape(urljoin(DOPPLER, src))}" alt="{escape(attrs.get("alt") or "")}">')
        elif tag != 'div':
            raise ValueError(f'Unexpected markup in NASA Doppler lesson: {tag}')

    def handle_endtag(self, tag):
        if tag in self.tags and tag != 'br':
            self.parts.append(f'</{tag}>')

    def handle_data(self, data):
        self.parts.append(escape(data, quote=False))


def doppler_html(source):
    source = source.decode('utf-8').replace('\r\n', '\n')
    start = source.index('<!-- YOUR PAGE CONTENT STARTS BELOW HERE -->')
    end = source.index('<!-- YOUR PAGE CONTENT ENDS ABOVE HERE -->', start)
    region = source[start:end]
    title = '<h1>Doppler Shift</h1>'
    first = '<p>Have you noticed that when an emergency vehicle'
    main = region[region.index(first):region.index('<hr>')]
    if region.count(title) != 1:
        raise ValueError('NASA Doppler title changed')
    reader = DopplerReading()
    reader.feed(main.strip())
    reader.close()
    if reader.figures != set(FIGURES):
        raise ValueError('NASA Doppler figure set changed')
    text = ''.join(reader.parts)
    return (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{TITLE}</title><style>body{{font:1.075rem/1.65 system-ui;max-width:46rem;'
            'margin:2rem auto;padding:0 1rem}img{max-width:100%;height:auto}figure{margin:1.5rem 0}'
            'figcaption{font-size:.9em}aside{font-size:.9em;color:#445}</style><main>'
            f'{title}<aside>Optional listening: <a href="https://www.astrocappella.com/doppler.shtml">'
            'Doppler Shifting by Alan Smale and The Chromatics</a>.</aside>'
            f'{text}</main></html>').encode('utf-8')


def standalone_html(reading, figures):
    """Embed reviewed PNGs; prevent the local document from loading remote assets."""
    for url, data in figures.items():
        if not data.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError('NASA figure is not a PNG')
        old = f'src="{escape(url)}"'.encode('ascii')
        if reading.count(old) != 1:
            raise ValueError('Archived figure reference changed')
        reading = reading.replace(old, b'src="data:image/png;base64,' + base64.b64encode(data) + b'"', 1)
    marker = b'<meta charset="utf-8">'
    if reading.count(marker) != 1:
        raise ValueError('Unexpected archived HTML document')
    policy = b'''<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">'''
    return reading.replace(marker, marker + policy, 1)


def validate_recipe(recipe, url):
    expected = DOPPLER if recipe == DOPPLER_RECIPE else SCIENCE_READINGS.get(recipe, (None,))[0]
    if not expected or url != expected:
        raise ValueError('Unknown recipe or mismatched original URL')


def make_research_asset(recipe, url, target, downloader):
    validate_recipe(recipe, url)
    temp = target.with_name('recipe-input')
    downloader.download(url, temp)
    if recipe in SCIENCE_READINGS:
        if temp.stat().st_size > 4 * 1024 * 1024:
            raise ValueError('NASA Science HTML exceeds 4 MiB')
        target.write_bytes(standalone_html(science_html(temp.read_bytes(), SCIENCE_READINGS[recipe]), {}))
        return
    if temp.stat().st_size > 1024 * 1024:
        raise ValueError('NASA lesson HTML exceeds 1 MiB')
    source = temp.read_bytes()
    pictures = {}
    for name in FIGURES:
        downloader.download(urljoin(url, name), temp)
        if temp.stat().st_size > 4 * 1024 * 1024:
            raise ValueError('NASA diagram exceeds 4 MiB')
        data = temp.read_bytes()
        pictures[urljoin(url, name)] = data
    target.write_bytes(standalone_html(doppler_html(source), pictures))
