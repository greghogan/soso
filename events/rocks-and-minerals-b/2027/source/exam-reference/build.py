#!/usr/bin/env python3
"""Build the Rocks and Minerals printable binder reference from canonical specimen data."""
import json
from pathlib import Path
import re
import sys

from PIL import Image
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
EVENT = HERE.parents[1]
ROOT = EVENT.parents[2]
sys.path[:0] = [str(ROOT / 'shared'), str(ROOT)]
from build_paths import event_output
from tex_compiler import compile_xelatex
from duplex import color_pages, gallery_sides, load_properties, specimen_pages
from print_photos import PrintPhotos
from provenance import source_index
from raster_assets import decoded_asset, tex_photo
from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size


def tex(value):
    mapping = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
               '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    subscript = '₀₁₂₃₄₅₆₇₈₉'
    decimal = str.maketrans(subscript, '0123456789')
    escaped = ''.join(mapping.get(ch, ch) for ch in value)
    return re.sub(f'[{subscript}]+', lambda m: r'\textsubscript{' + m[0].translate(decimal) + '}', escaped)


def index_pages(records, photo_pages):
    pages = []
    for kind, title in [('mineral', 'Minerals and related silica'), ('rock', 'Rocks')]:
        entries = sorted((r for r in records if r['type'] == kind), key=lambda r: r['name'].casefold())
        boundaries = [round(i * len(entries) / (4 if kind == 'mineral' else 2))
                      for i in range((4 if kind == 'mineral' else 2) + 1)]
        for start, end in zip(boundaries, boundaries[1:]):
            lo, hi = entries[start]['name'], entries[end - 1]['name']
            pages.append((title, lo, hi, entries[start:end]))
    links = [r'\hyperlink{index%d}{%d: %s–%s}' % (i, i, lo[0].upper(), hi[0].upper())
             for i, (_, lo, hi, _) in enumerate(pages, 5)]
    mineral = ' · '.join(links[:4])
    rock = ' · '.join(links[4:])
    nav = r'\textbf{Minerals A–Z:} ' + mineral + r' \enspace\textbf{Rocks A–Z:} ' + rock
    sheets = []
    for i, (title, lo, hi, rows) in enumerate(pages, 5):
        sheets.append(r'\clearpage' + (r'\hypertarget{az-finder}{}\pdfbookmark[0]{A–Z evidence index}{bm-index}' if i == 5 else '') + r'\sheet{index%d}{%d\enspace %s}{%s to %s}' % (i, i, title, tex(lo), tex(hi)))
        sheets.append(r'{\footnotesize\indexkey}\begin{multicols}{2}\fontsize{10.4}{13.9}\selectfont\raggedcolumns')
        for j, row in enumerate(rows):
            if j == (len(rows) + 1) // 2:
                sheets.append(r'\columnbreak')
            hazard = row['id'] in {'galena', 'pyromorphite', 'vanadinite', 'stibnite',
                                   'actinolite', 'tremolite', 'serpentinite', 'obsidian'}
            mark = ('S' if row['state_only'] else '') + ('+' if row['clues_provided'] else '') + ('!' if hazard else '')
            name = r'\hyperlink{specimen-%s}{%s}' % (row['id'], tex(row['name'])) + (r'\enspace\textcolor{SOSOExamAccent}{[' + mark + ']}' if mark else '')
            pointer = ''
            if row['id'] in photo_pages:
                number = photo_pages[row['id']]
                name += r'\enspace{\scriptsize\hyperlink{photo-page-%d}{[Photo %d]}}' % (number, number)
            if row['id'] in ('halite', 'gypsum'):
                pointer = ' See both mineral and evaporite context.'
            sheets.append(r'\specimen{%s}{%s}' % (name, tex(row['evidence'] + pointer)))
        sheets.append(r'\end{multicols}')
    return nav, '\n'.join(sheets), len(pages) + 4


def atlas_pages(plates, out, photo_ids, source_ids, start_page, graphic, line_in):
    """Prepare the verified comparison photos; derive credit from the rights inventory."""
    provenance = source_index(ROOT)
    # Sheet photographs can also appear in interactive stations without becoming atlas cards.
    declared = {v['source_id']: v['asset'] for v in photo_ids if v['source_id'].startswith('rm-photo-')}
    if set(declared) != {f'rm-photo-{card[0]}' for plate in plates for card in plate['cards']}:
        raise ValueError('The comparison atlas must use the complete reviewed Rocks & Minerals photo set.')
    numbers, nav, tex_pages = {}, [], []
    for number, plate in enumerate(plates, start_page):
        cards = plate['cards']
        if not 2 <= len(cards) <= 4:
            raise ValueError('Expected 2–4 comparison photos per atlas page.')
        nav.append(r'\hyperlink{photo-page-%d}{\textbf{%d} %s}' % (number, number, tex(plate['index'])))
        tex_pages.extend([
            r'\clearpage' + (r'\hypertarget{comparison-atlas}{}\pdfbookmark[0]{Comparison plates}{bm-plates}' if number == start_page else '') + r'\hypertarget{photo-page-%d}{}\examheading{%d\enspace %s}{}' % (number, number, tex(plate['title'])),
            r'{\small\textbf{Fast check:} %s\par}' % tex(plate['cue']),
            r'\medskip',
        ])
        image_height = 225 if len(cards) == 2 or plate.get('large_cards') else 172
        for i, (key, title, caption) in enumerate(cards):
            src = f'rm-photo-{key}'
            record = provenance[src]
            if src in numbers or EVENT / declared[src] != ROOT / record['path']:
                raise ValueError('Duplicate plate photo or mismatched provenance: ' + src)
            numbers[src] = number
            name = tex_photo(decoded_asset(ROOT / record['path'], out / 'photo-originals'))
            credit = (r'\href{%s}{%s}; \href{%s}{%s}' %
                      (record['source_url'], tex(record['creator']),
                       record['license_url'], tex(record['license'])))
            if i == len(cards) - 1 and i % 2 == 0:
                tex_pages.append(r'\noindent\hfill')
            elif i % 2 == 0:
                tex_pages.append(r'\noindent')
            tile = .483
            art = graphic(name, line_in=line_in * tile, height_pt=image_height, detail=True,
                          lossless=key in plate.get('lossless_cards', []))
            tex_pages.append(r'''\begin{minipage}[t]{%g\linewidth}
\raggedright\textbf{%s}\par
\vspace{3pt}\noindent%s\par
{\small %s\par}
{\footnotesize Photo: %s.\par}
\end{minipage}''' % (tile, tex(title), art, tex(caption), credit))
            if i % 2 == 0 and i + 1 < len(cards):
                tex_pages.append(r'\hfill')
            else:
                if i % 2 == 0:
                    tex_pages.append(r'\hfill\null')
                tex_pages.append(r'\par\medskip')
        if 'checks' in plate:
            tex_pages.extend(
                r'\par\textbf{%s.} %s' % (tex(label), tex(detail))
                for label, detail in plate['checks'])
    MINERAL_PLATES = 3
    return (' · '.join(nav[:MINERAL_PLATES]), ' · '.join(nav[MINERAL_PLATES:]),
            '\n'.join(tex_pages), {specimen: numbers[ids[0]] for specimen, ids in source_ids.items()})



def alias_lookup(records, kind):
    def normalized(value):
        return value.replace('’', "'").casefold()
    aliases = [(term, row) for row in records if row['type'] == kind
               for term in dict.fromkeys([*row.get('aliases', []), *row['name'].split('/')[1:]])
               if normalized(term) != normalized(row['name'])]
    aliases.sort(key=lambda pair: (normalized(pair[0]), pair[1]['id']))
    return ' · '.join(r'\hyperlink{specimen-%s}{%s → %s}' %
                      (row['id'], tex(term), tex(row['name'])) for term, row in aliases)


def photo_mapping(out, photos, roster):
    """Extend the existing reviewed mapping with separately sourced specimen photos."""
    specimen_photos = {k: list(v) for k, v in photos['specimen_photos'].items()}
    declared = {v['source_id']: v['asset'] for station in photos['stations'] for v in station['views']}
    captions = {}
    crops = {}
    keep = set()
    lossless_keys = set()
    lossless_files = set()
    for sid, entries in json.loads((HERE / 'specimen-photo-sources.json').read_text()).items():
        if sid not in roster or not isinstance(entries, list) or not entries:
            raise ValueError(f'Invalid supplemental photograph mapping for {sid}')
        leading, supplemental = [], []
        for entry in entries:
            key, clue = entry['source_id'], entry['visible_clue']
            if key in captions or not isinstance(clue, str) or not clue.strip():
                raise ValueError(f'Duplicate supplemental photo or missing clue: {key}')
            appearance = entry.get('appearance_frequency')
            if appearance is not None:
                if (not isinstance(appearance, dict)
                        or appearance.get('label') not in {'common', 'uncommon', 'rare'}
                        or not re.fullmatch(r'https?://[^\s{}]+', appearance.get('source_url', ''))):
                    raise ValueError(f'Invalid or unsourced appearance frequency: {key}')
            if "crop_px" in entry:
                crops[key] = entry["crop_px"]
            lossless = entry.get('lossless', False)
            if type(lossless) is not bool:
                raise ValueError(f'Expected a boolean lossless flag for {key}.')
            if lossless:
                lossless_keys.add(key)
            captions[key] = (clue, appearance)
            lead = entry.get('lead', False)
            if type(lead) is not bool:
                raise ValueError(f'Expected a boolean lead flag for {key}.')
            (leading if lead else supplemental).append(key)
        specimen_photos[sid] = leading + specimen_photos.get(sid, []) + supplemental
    inventory = source_index(ROOT)
    assets = {}
    for sid, ids in specimen_photos.items():
        if sid not in roster or not ids or len(ids) != len(set(ids)):
            raise ValueError(f'Unknown specimen or duplicate photograph mapping: {sid}')
        for key in ids:
            rec = inventory[key]
            master = ROOT / rec['path']
            if not master.is_relative_to(EVENT / 'assets') or (
                key in declared and master != EVENT / declared[key]
            ):
                raise ValueError(f'Photograph does not match this event and its provenance: {key}')
            if key not in assets:
                source_file = decoded_asset(master, out / 'photo-originals')
                if not source_file.is_file():
                    raise FileNotFoundError(f'Missing photograph: {source_file}')
                if key in crops:
                    box = crops[key]
                    with Image.open(source_file) as image:
                        if (not isinstance(box, list) or len(box) != 4
                                or any(type(v) is not int for v in box)
                                or not (0 <= box[0] < box[2] <= image.width
                                        and 0 <= box[1] < box[3] <= image.height)):
                            raise ValueError(f'Invalid pixel crop for {key}: {box}')
                        panel = source_file.with_name(source_file.stem + '-panel.png')
                        profile = image.info.get('icc_profile')
                        image.crop(tuple(box)).save(panel, **({'icc_profile': profile} if profile else {}))
                    source_file = panel
                source_file = tex_photo(source_file)
                if key in crops or key in lossless_keys:
                    lossless_files.add(source_file)
                if key in {'rm-sheet-photo-ooids-thin-section', 'rm-sheet-photo-tigers-eye-light-comparison'}:
                    keep.add(source_file)
                credit = r'\href{%s}{%s}; \href{%s}{%s}' % (
                    rec['source_url'], tex(rec['creator']), rec['license_url'], tex(rec['license']))
                assets[key] = (source_file.as_posix(), credit)
    return specimen_photos, assets, captions, keep, lossless_files


def audit_duplex(reader, roster, front_count, specimen_photos):
    """Test physical pairing and portable digital destinations, not just PDF length."""
    destinations = reader.named_destinations
    start = front_count
    for row in roster:
        sid, name = row['id'], row['name']
        for offset, dest in enumerate(('specimen-' + sid, 'specimen-back-' + sid)):
            page = reader.pages[start + offset]
            content = ' '.join(page.extract_text().split())
            if reader.get_destination_page_number(destinations[dest]) != start + offset:
                raise ValueError(f'Expected {dest} on physical page {start + offset + 1}.')
            if name not in content or ('Front' if offset == 0 else 'Back') not in content:
                raise ValueError(f'Missing face title from {dest}.')
            photos = specimen_photos.get(sid, ())
            count = min(1, len(photos)) if offset == 0 else (
                2 if len(photos) == 3 else int(len(photos) > 1)
            )
            if len(page.images) != count:
                raise ValueError(f'Unexpected number of core sheet photos: {dest}.')
        start += 2
        sides = gallery_sides(specimen_photos.get(sid, ()))
        for offset, keys in enumerate(sides):
            dest = f'gallery-{sid}-{offset + 1}'
            page = reader.pages[start + offset]
            if (reader.get_destination_page_number(destinations[dest]) != start + offset
                    or name not in ' '.join(page.extract_text().split())
                    or len(page.images) != len(keys)):
                raise ValueError(f'Missing supplement title, photo or destination: {dest}.')
        start += len(sides)
    if start != len(reader.pages):
        raise ValueError('Unexpected material after the last specimen.')
    for page in reader.pages:
        for annotation in page.get('/Annots', []):
            action = annotation.get_object().get('/A', {})
            if action.get('/S') == '/GoTo' and str(action['/D']) not in destinations:
                raise ValueError(f'Broken internal destination: {action["/D"]}')



def main():
    out = event_output(EVENT) / 'build/exam-reference'
    out.mkdir(parents=True, exist_ok=True)
    records = json.loads((HERE.parent / 'specimens.json').read_text())
    plates = json.loads((HERE / 'atlas.json').read_text())
    photos = json.loads((HERE.parent / 'photo-stations.json').read_text())
    _, _, core_pages = index_pages(records, {})
    roster = {r['id']: r for r in records}
    data = load_properties(HERE / 'specimen-properties', roster)
    specimen_photos, assets, captions, keep, lossless_files = photo_mapping(out, photos, roster)
    print_photos = PrintPhotos(keep, lossless_files)
    # These dimensions also supply the document geometry below.
    front_margin, inner, outer = .53, .78, .55
    front_line = 8.5 - 2 * front_margin
    specimen_line = 8.5 - inner - outer
    mineral_nav, rock_nav, atlas, photo_pages = atlas_pages(
        plates, out, [v for station in photos['stations'] for v in station['views']],
        photos['specimen_photos'], core_pages + 1, print_photos.graphic, front_line)
    nav, index, _ = index_pages(records, photo_pages)
    colors, color_count, _ = color_pages(
        HERE / 'color-index.json', roster, specimen_photos, assets, tex, print_photos.graphic, front_line)
    pages, ordered = specimen_pages(
        roster, data, specimen_photos, assets, captions, tex, print_photos.graphic, specimen_line)
    front_count = core_pages + len(plates) + color_count
    if front_count % 2:
        colors += '\n' + r'\clearpage\examheading{Binder setup and personal index}{Keep this side with the front reference, not in the reusable specimen section.}\smallskip\textbf{Duplex printing:} Print double-sided, flip on the long edge, and keep each specimen front and back on the same sheet. File by the printed names. New official rosters may change what you file, without changing a sheet.\par\medskip\topic{Personal tab names and labels}\vspace{4pt}'
        colors = colors.replace(r'\foreachunused', (r'\vspace{21pt}\hrule'+'\n') * 9)
        front_count += 1
    gallery_count = sum(len(gallery_sides(photos)) for photos in specimen_photos.values())
    page_count = front_count + 2 * len(ordered) + gallery_count
    text = ((HERE / 'reference.tex').read_text()
            .replace('@@STYLE@@', (ROOT / 'shared/exam-reference-style.tex').read_text())
            .replace('@@NOTICE@@', str(ROOT / 'shared/publication-notice.tex'))
            .replace('@@FRONT_MARGIN@@', f'{front_margin:g}in')
            .replace('@@INNER_MARGIN@@', f'{inner:g}in').replace('@@OUTER_MARGIN@@', f'{outer:g}in')
            .replace('@@INDEX@@', index).replace('@@NAV@@', nav)
            .replace('@@ATLAS@@', atlas).replace('@@COLORS@@', colors)
            .replace('@@SPECIMEN_SHEETS@@', pages)
            .replace('@@MINERAL_PHOTOS@@', mineral_nav).replace('@@ROCK_PHOTOS@@', rock_nav)
            .replace('@@MINERAL_ALIASES@@', alias_lookup(records, 'mineral'))
            .replace('@@ROCK_ALIASES@@', alias_lookup(records, 'rock')))
    source = out / 'exam-reference.tex'
    source.write_text(print_photos.prepare(text, out / 'photo-derivatives'))
    compile_xelatex(source)
    pdf = out / 'exam-reference.pdf'
    # XeLaTeX can embed the same photo separately for the finder, atlas and
    # specimen sheet. Merge identical PDF streams without encoding the photos again.
    import fitz
    compact = out / 'exam-reference-compact.pdf'
    with fitz.open(pdf) as document:
        document.save(compact, garbage=4, deflate=True)
    compact.replace(pdf)
    # Passing a path makes pypdf load the entire image-heavy PDF into memory.
    # Keep a seekable file open through the audit and read only objects it needs.
    with pdf.open('rb') as stream:
        reader = PdfReader(stream)
        built_pages = len(reader.pages)
        if built_pages != page_count:
            raise ValueError(f'Expected {page_count} pages; inspect for overflow (got {built_pages}).')
        event = next(e for e in load(ROOT) if e['path'] == EVENT.relative_to(ROOT).as_posix())
        limit = reference_page_limit(event)
        if limit is not None and built_pages > limit:
            raise ValueError('Reference exceeds recorded rules allowance.')
        for page in reader.pages:
            validate_reference_page_size(event, float(page.mediabox.width), float(page.mediabox.height))
            if not page.extract_text().strip():
                raise ValueError('Reference contains an empty page.')
        audit_duplex(reader, ordered, front_count, specimen_photos)
        for number, plate in enumerate(plates, core_pages + 1):
            page = reader.pages[number - 1]
            if len(page.images) != len(plate['cards']) or any(card[1] not in page.extract_text() for card in plate['cards']):
                raise ValueError(f'Missing caption or image on comparison plate {number}.')
    (out / 'layout-check.json').write_text(json.dumps({'pages': built_pages, 'page_limit': limit,
        'front_matter': front_count, 'specimen_sheets': len(ordered),
        'photo_supplement_sheets': gallery_count // 2,
        'photographed_specimens': len(specimen_photos), 'structured_property_records': len(data),
        'status': 'compiled-and-structurally-checked-not-visual-approval'}, indent=2) + '\n')
    print('Built reference candidate:', pdf)


if __name__ == '__main__':
    main()
