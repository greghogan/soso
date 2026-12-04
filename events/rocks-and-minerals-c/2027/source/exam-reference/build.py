#!/usr/bin/env python3
"""Build the Division C Rocks and Minerals binder addendum."""
import json
from pathlib import Path
import re
import sys

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
EVENT = HERE.parents[1]
ROOT = EVENT.parents[2]
sys.path[:0] = [str(ROOT / 'shared'), str(ROOT)]
from build_paths import event_output
from tex_compiler import compile_xelatex
from provenance import source_index
from raster_assets import decoded_asset, tex_photo
from soso.site.event_registry import load, validate_reference_page_size

TITLES = (
    'Solid solutions and feldspar diagrams', 'Read phase diagrams',
    'Silicate structures and crystal systems', 'Track how a melt changes',
    'Read metamorphic facies and tectonic setting', 'Thin section mineral optics and textures',
    'Garnet growth records a pressure change',
)
PHOTOS = (
    ('microcline-xpl', 'Microcline', 'In the central grain, two stripe directions intersect.'),
    ('plagioclase-xpl', 'Plagioclase', 'Follow the parallel light and dark stripes through a single grain.'),
)


def photo_tex(out, provenance, photo_paths=None):
    images = []
    for key, name, cue in PHOTOS:
        record = provenance['rm-c-thin-' + key]
        path = (photo_paths[key] if photo_paths is not None else
                tex_photo(decoded_asset(ROOT / record['path'], out / 'photo-originals')))
        images.append(r'\begin{minipage}[t]{.47\linewidth}\centering'
                      + rf'\includegraphics[height=112pt,width=\linewidth,keepaspectratio]{{{path.as_posix()}}}\par'
                      + rf'{{\raggedright\small\textbf{{{name}:}} {cue}\par}}'
                      + rf'{{\raggedright\scriptsize\href{{{record["source_url"]}}}{{{record["creator"]}}}; '
                      + rf'\href{{{record["license_url"]}}}{{{record["license"]}}}.\par}}'
                      + r'\end{minipage}')
    return r'\noindent ' + r'\hfill '.join(images) + r'\par'


def render_source(root, template, content, images):
    marker = '@@C_OPTICS_PHOTOS@@'
    if content.count(marker) != 1:
        raise ValueError('Expected one Division C optics figure placement.')
    # The first supplied page starts at the document boundary.
    if content.count(r'\examheading{') != len(TITLES) or content.count(r'\clearpage') != len(TITLES):
        raise ValueError('Expected one heading and break for each Division C section.')
    content = content.replace(r'\clearpage', '', 1).replace(marker, images)
    rendered = (template.replace('@@STYLE@@', (root / 'shared/exam-reference-style.tex').read_text())
                .replace('@@NOTICE@@', (root / 'shared/publication-notice.tex').as_posix())
                .replace('@@ADVANCED@@', content))
    if re.search(r'@@[A-Z_]+@@', rendered):
        raise ValueError('Unresolved reference placeholder.')
    return rendered


def validate(out, event=None):
    with (out / 'exam-reference.pdf').open('rb') as stream:
        reader = PdfReader(stream)
        if len(reader.pages) != len(TITLES):
            raise ValueError(f'Expected {len(TITLES)} reference pages; got {len(reader.pages)}.')
        for page, heading in zip(reader.pages, TITLES):
            if heading not in ' '.join(page.extract_text().split()):
                raise ValueError(f'Missing heading: {heading}')
            if event is not None:
                validate_reference_page_size(event, float(page.mediabox.width), float(page.mediabox.height))
            elif (float(page.mediabox.width), float(page.mediabox.height)) != (612, 792):
                raise ValueError('Expected US Letter.')
        if len(reader.pages[5].images) != 2:
            raise ValueError('Expected two photographs on the optics page.')
        if len(reader.outline) != len(TITLES):
            raise ValueError('Missing lookup bookmarks.')


def main():
    out = event_output(EVENT) / 'build/exam-reference'
    out.mkdir(parents=True, exist_ok=True)
    provenance = source_index(ROOT)
    source = render_source(ROOT, (HERE / 'reference.tex').read_text(),
                           (HERE / 'advanced-pages.tex').read_text(), photo_tex(out, provenance))
    (out / 'exam-reference.tex').write_text(source)
    compile_xelatex(out / "exam-reference.tex")
    event = next(e for e in load(ROOT) if e['path'] == EVENT.relative_to(ROOT).as_posix())
    validate(out, event)
    (out / 'layout-check.json').write_text(json.dumps({'pages': len(TITLES), 'photo_count': len(PHOTOS),
        'status': 'compiled-and-structurally-checked-not-visual-approval'}, indent=2) + '\n')
    print('Built reference candidate:', out / 'exam-reference.pdf')


if __name__ == '__main__':
    main()
