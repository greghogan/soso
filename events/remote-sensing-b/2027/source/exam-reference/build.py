#!/usr/bin/env python3
"""Build the independently authored Remote Sensing binder reference."""
from pathlib import Path
import json, re, sys
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
EVENT = HERE.parents[1]
ROOT = EVENT.parents[2]
sys.path.insert(0, str(ROOT / 'shared'))
from build_paths import event_output
from tex_compiler import compile_xelatex
from exam_reference import validate_page_navigation
from provenance import hydrate_photo, source_index
from raster_assets import decoded_asset, tex_photo
sys.path.insert(0, str(ROOT))
from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size

# These worked pages use original drawings in the TeX, not catalog images.
WORKED_PAGES = (
    ('drainage', 'Drainage · stream patterns, meander and cutoff'),
    ('measure', 'Map measurements · scale, area and slope'),
    ('landslide', 'Landslide · bare scar and downslope debris'),
)


def tex_text(value):
    escapes = {'&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_',
               '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
               '\\': r'\textbackslash{}', 'ʻ': '‘'}
    return ''.join(escapes.get(char, char) for char in value)


def render_atlas(out, first_atlas_page):
    from PIL import Image

    atlas = json.loads((HERE / 'atlas.json').read_text())
    lessons = json.loads((HERE.parent / 'remote-sensing-study.json').read_text())
    insets = {fig['source_id']: fig['detail']
              for lesson in lessons for fig in lesson.get('figures', []) if fig.get('detail')}
    sources = source_index()
    pages, index = [], []
    for number, plate in enumerate(atlas, first_atlas_page):
        key = plate['id']
        layout = plate['layout']
        if not re.fullmatch(r'[a-z][a-z-]*', key) or key in {index_key for index_key, _ in index}:
            raise ValueError(f'Invalid or duplicated atlas id: {key}')
        if layout not in ('wide', 'pair') or len(plate['images']) != (1 if layout == 'wide' else 2):
            raise ValueError(f'Invalid atlas layout: {key}')
        if len(plate['read']) != 4:
            raise ValueError(f'Expected four concise decision cues: {key}')
        target = f'atlas-{key}'
        lines = [r'\clearpage',
                 rf'\pdfbookmark[0]{{{number} {tex_text(plate["tab"])}}}{{bookmark-{target}}}',
                 rf'\hypertarget{{{target}}}{{}}',
                 rf'\examheading{{{number} · {tex_text(plate["title"])}}}{{Visual atlas · see also the lookup index on p.\,1}}',
                 r'\fontsize{11}{14}\selectfont']
        if layout == 'pair':
            lines.append(r'\begin{cols}\vspace{0pt}')
        source_paths = {}
        for image_n, (source_id, title, caption) in enumerate(plate['images']):
            record = sources[source_id]
            master = ROOT / record['path']
            credit = hydrate_photo({'source_id': source_id, 'path': master}, EVENT)
            asset = tex_photo(decoded_asset(master, out / 'decoded-assets'))
            source_paths[source_id] = asset
            height = f'{plate.get("print_height_pt", 255 if layout == "pair" else 275)}pt'
            # Anchor linked credits to the original source and link the license separately.
            lines.append(rf'\atlasimage{{{height}}}{{{asset.as_posix()}}}{{{tex_text(title)}}}{{{tex_text(caption)}}}')
            osm = '' if 'https://www.openstreetmap.org/copyright' not in record['modifications'] else (
                r' · \href{https://www.openstreetmap.org/copyright}{Map data terms}')
            lines.append(rf'\atlascredit{{{tex_text(credit["description_url"])}}}'
                         rf'{{{tex_text(record["creator"])}}}'
                         rf'{{\href{{{tex_text(credit["license_url"])}}}{{{tex_text(record["license"])}}}{osm}}}')
            if image_n == 0 and layout == 'pair':
                lines.append(r'\nextcol\vspace{0pt}')
        if layout == 'pair':
            lines.append(r'\end{cols}\par')
        if plate.get('detail'):
            source_id, cue = plate['detail']
            inset = insets[source_id]
            area = inset['crop']
            if not (0 <= area[0] < area[2] <= 1 and 0 <= area[1] < area[3] <= 1):
                raise ValueError(f'Invalid authored atlas inset: {source_id}')
            detail = out / f'{source_id}-detail.png'
            with Image.open(source_paths[source_id]) as original:
                bounds = tuple(round(value * size) for value, size in zip(area, original.size * 2))
                original.crop(bounds).save(detail)
            lines.append(rf'\par\smallskip\atlasinset{{{detail.as_posix()}}}'
                         rf'{{{tex_text(inset["label"])}}}{{{tex_text(cue)}}}')
        if 'legend' in plate:
            legend = plate['legend']
            codes = [code for code, _, _ in legend]
            if not codes or len(codes) != len(set(codes)):
                raise ValueError(f'Missing or repeated map legend codes: {key}')
            lines.extend([r'\par\smallskip\sect{Legend for this map}',
                          r'{\fontsize{9.2}{11.3}\selectfont\begin{cols}'])
            for i, (code, label, swatch) in enumerate(legend):
                if type(code) is not int or not label or not re.fullmatch('[0-9A-F]{6}', swatch):
                    raise ValueError(f'Invalid legend entry: {key}/{code}')
                if i == (len(legend)+1)//2:
                    lines.append(r'\nextcol')
                lines.append(rf'\noindent\definecolor{{atlasSwatch}}{{HTML}}{{{swatch}}}'
                             rf'\fcolorbox{{black}}{{atlasSwatch}}{{\rule{{0pt}}{{4pt}}\rule{{8pt}}{{0pt}}}}'
                             rf'\quad\textbf{{{code}}}\enspace {tex_text(label)}\par')
            lines.append(r'\end{cols}}\par')
        lines.extend([r'\par\medskip\sect{Interpret at a station}', r'\begin{cols}'])
        for i, (label, body) in enumerate(plate['read']):
            if i == 2:
                lines.append(r'\nextcol')
            lines.append(rf'\term{{{tex_text(label)}}}{{{tex_text(body)}}}')
        lines.append(r'\end{cols}\par\smallskip')
        lines.append(r'{\fontsize{8.4}{10.5}\selectfont Illustrations are not at a common print scale. Use each map’s own scale and legend when supplied.}')
        pages.extend(lines)
        index.append((key, (number, f'{plate["tab"]} · {plate["lookup"]}')))
    # Printed search terms remain actionable without the click, and no other
    # page repeats this block. Visual anchors distinguish the index entries.
    next_page = first_atlas_page + len(index)
    for number, (key, topic) in enumerate(WORKED_PAGES, next_page):
        if key in dict(index):
            raise ValueError(f'Duplicate atlas and worked page: {key}')
        index.append((key, (number, topic)))
    entries = dict(index)
    lines = [r'\sect{Visual atlas and worked maps}',
             r'\fontsize{10}{13}\selectfont\begin{cols}']
    for n, (key, (page, topic)) in enumerate(index):
        if n == (len(index)+1)//2:
            lines.append(r'\nextcol')
        lines.append(rf'\noindent\hyperlink{{atlas-{key}}}{{\textbf{{{page}}}\quad {tex_text(topic)}}}\par')
    lines.append(r'\end{cols}\par')
    lines.append(r'\smallskip\textbf{Quick formulas and distinctions:} '
                 r'Radar range and phase p.\,2 · area and slope p.\,4 · '
                 r'classification and change codes p.\,6.\par')
    return '\n'.join(lines), '\n'.join(pages), entries


def main():
    out = event_output(EVENT) / 'build/exam-reference'
    out.mkdir(parents=True, exist_ok=True)
    template = (HERE / 'reference.tex').read_text()
    first_atlas_page = template.split('@@ATLAS@@', 1)[0].count(r'\examheading{') + 1
    index, atlas, entries = render_atlas(out, first_atlas_page)
    authored_pages = first_atlas_page - 1 + len(entries)
    text = (template
            .replace('@@STYLE@@', (ROOT / 'shared/exam-reference-style.tex').read_text())
            .replace('@@NOTICE@@', str(ROOT / 'shared/publication-notice.tex'))
            .replace('@@PAGES@@', str(authored_pages)).replace('@@INDEX@@', index)
            .replace('@@ATLAS@@', atlas))
    for key, (page, _) in entries.items():
        text = text.replace('@@' + key.upper().replace('-', '_') + '_PAGE@@', str(page))
    tex = out / 'exam-reference.tex'
    tex.write_text(text)
    compile_xelatex(tex)
    pdf = out / 'exam-reference.pdf'
    reader = PdfReader(pdf)
    if len(reader.pages) != authored_pages:
        raise ValueError(f'Expected {authored_pages} authored pages; inspect typesetting overflow.')
    event = next(e for e in load(ROOT) if e['path'] == EVENT.relative_to(ROOT).as_posix())
    limit = reference_page_limit(event)
    if limit is not None and len(reader.pages) > limit:
        raise ValueError('Reference exceeds recorded rules allowance.')
    for page in reader.pages:
        validate_reference_page_size(event, float(page.mediabox.width), float(page.mediabox.height))
        if not page.extract_text().strip():
            raise ValueError('Reference contains an empty page.')
    validate_page_navigation(reader, index_only=True)
    index_links = set()
    for annotation in reader.pages[0].get('/Annots', ()):
        action = annotation.get_object().get('/A', {})
        destination = str(action.get('/D', ''))
        if action.get('/S') == '/GoTo' and destination.startswith('atlas-'):
            index_links.add(destination)
    if index_links != {f'atlas-{key}' for key in entries}:
        raise ValueError('Printed atlas index does not link to each atlas plate.')
    for key, (page, _) in entries.items():
        target = reader.named_destinations[f'atlas-{key}']
        if reader.get_destination_page_number(target) != page - 1:
            raise ValueError(f'Atlas index has the wrong printed page for {key}.')
    (out / 'layout-check.json').write_text(json.dumps({'pages': len(reader.pages), 'page_limit': limit,
        'atlas_pages': {key: page for key, (page, _) in entries.items()},
        'status': 'compiled-and-structurally-checked-not-visual-approval'}, indent=2) + '\n')
    print('Built reference candidate:', pdf)

if __name__ == '__main__':
    main()
