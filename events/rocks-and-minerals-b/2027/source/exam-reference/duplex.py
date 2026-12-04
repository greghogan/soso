"""Generate a color finder and reusable, season-neutral specimen sheets."""
import json
import re

MINERAL_FRONT = (
    ('color', 'Color'), ('hardness', 'Mohs hardness'), ('streak', 'Streak'),
    ('luster', 'Luster'), ('cleavage_fracture', 'Cleavage / fracture'),
    ('heft', 'Density / heft'), ('transparency', 'Transparency'),
    ('tenacity', 'Tenacity'), ('habit', 'Crystal habit'),
)
MINERAL_BACK = (
    ('composition', 'Composition'), ('special', 'Special properties'),
    ('formation', 'Formation / setting'), ('uses', 'Uses'),
)
ROCK_FRONT = (
    ('rock_class', 'Rock class'), ('texture', 'Texture'), ('grain_size', 'Grain size'),
    ('composition', 'Composition'), ('structures', 'Structures'),
)
ROCK_BACK = (
    ('formation', 'Formation / setting'), ('context', 'Class-specific clues'),
    ('special', 'Special properties'), ('uses', 'Uses'),
)


def load_properties(directory, valid_ids):
    result = {}
    for path in sorted(directory.glob('*.json')):
        contents = json.loads(path.read_text())
        if not isinstance(contents, dict):
            raise ValueError(f'{path.name} must map specimen IDs to property data.')
        for key, info in contents.items():
            if key not in valid_ids or key in result or not isinstance(info, dict):
                raise ValueError(f'Unknown/duplicate specimen ID or invalid data: {key}')
            fields = (MINERAL_FRONT + MINERAL_BACK if valid_ids[key]['type'] == 'mineral'
                      else ROCK_FRONT + ROCK_BACK)
            allowed = {k for k, _ in fields} | {'best_clue', 'lookalike', 'sources'}
            if set(info) != allowed:
                raise ValueError(f'Invalid property keys for {key}: missing {allowed - set(info)}, extra {set(info) - allowed}')
            if not all(info.get(k) for k in ('best_clue', 'lookalike', 'sources')):
                raise ValueError(f'Missing clue, contrast or reference list: {key}.')
            if any(v is not None and not isinstance(v, str)
                   for k, v in info.items() if k != 'sources'):
                raise ValueError(f'Expected a string or null property value for {key}.')
            result[key] = info
    if set(valid_ids) != set(result):
        raise ValueError(f'Missing structured property records: {sorted(set(valid_ids) - set(result))}')
    return result


def color_pages(path, records, specimen_photos, assets, tex, graphic, line_in):
    """Return source, physical length and color group link metadata."""
    declared = json.loads(path.read_text())['groups']
    groups = {}
    for block in declared:
        name, entries = block['name'], block['entries']
        if not isinstance(name, str) or not name.strip() or not entries or name in groups:
            raise ValueError(f'Invalid or duplicate color group: {name}')
        members = []
        for entry in entries:
            sid, photo = entry['specimen_id'], entry['source_id']
            if photo not in specimen_photos.get(sid, ()) or (sid, photo) in members:
                raise ValueError(f'Unknown or duplicate {name} color placement: {sid}, {photo}')
            members.append((sid, photo))
        groups[name] = sorted(members, key=lambda item: records[item[0]]['name'].casefold())
    indexed = {sid for items in groups.values() for sid, _ in items}
    if set(specimen_photos) - indexed:
        groups['Not yet grouped'] = [(sid, specimen_photos[sid][0])
            for sid in sorted(set(specimen_photos) - indexed, key=lambda k: records[k]['name'].casefold())]
    if not groups:
        raise ValueError('The color finder requires verified photographs.')
    order = list(groups)
    links = ' · '.join(
        r'\hyperlink{color-%d}{%s}' % (i, tex(label)) for i, label in enumerate(order, 1))
    # Use spare rows for the next color without shrinking tiles or splitting a row.
    max_rows = 4
    sides, side, rows = [], [], 0
    for i, label in enumerate(order, 1):
        members = groups[label]
        start = 0
        while start < len(members):
            if rows == max_rows or len(side) == 3:
                sides.append(side)
                side, rows = [], 0
            tile_ids = members[start:start + 3 * (max_rows - rows)]
            side.append((i, label, tile_ids, start > 0))
            rows += (len(tile_ids) + 2) // 3
            start += len(tile_ids)
    if side:
        sides.append(side)
    body = []
    for n, batch in enumerate(sides):
        body.append(r'\clearpage')
        if n == 0:
            body.append(r'\hypertarget{color-finder}{}\pdfbookmark[0]{Color photo finder}{bm-colors}')
        suffix = ' (continued)' if n else ''
        body.append(r'\examheading{Color photo finder%s}{Look up the printed name on the alphabetically filed specimen sheet.}' % suffix)
        if n == 0:
            body.append(r'{\small\textbf{Color groups:} %s\par}' % links)
        if len(specimen_photos) == len(records):
            body.append(r'{\small Each entry has at least one photograph. Use the finder to narrow your choices, then confirm with diagnostic evidence.\par}')
        else:
            body.append(r'{\small %s of %s entries have a photograph. Use the A–Z index for the others, and confirm every identification with diagnostic evidence.\par}' % (len(specimen_photos), len(records)))
        for group, label, ids, continued in batch:
            if not continued:
                body.append(r'\hypertarget{color-%d}{}' % group)
            body.append(r'\topic{%s}' % tex(label + (' (continued)' if continued else '')))
            for j, (sid, source_id) in enumerate(ids):
                record = records[sid]
                image, credit = assets[source_id]
                if j % 3 == 0:
                    body.append(r'\noindent')
                tile = .317
                art = graphic(image, line_in=line_in * tile, height_pt=94)
                body.append(r'''\begin{minipage}[t]{%g\linewidth}
\raggedright\hyperlink{specimen-%s}{%s}\par
\hyperlink{specimen-%s}{\textbf{%s}}\par
{\footnotesize %s · %s\par}
\end{minipage}''' % (
                    tile, sid, art, sid, tex(record['name']), tex(record['type'].capitalize()), credit))
                body.append(r'\par\smallskip' if j % 3 == 2 or j == len(ids) - 1 else r'\hfill')
    return '\n'.join(body), len(sides), groups


def property_rows(data, fields, tex):
    result = [r'\begin{specimenproperties}\hline']
    for key, label in fields:
        value = data.get(key)
        if key == 'composition' and value:
            subscripts = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
            value = re.sub(r'(?<=[A-Za-z)])\d+', lambda m: m[0].translate(subscripts), value)
        result.append(r'%s & %s\\\hline' % (tex(label), tex(value) if value else r'\textit{Not recorded}'))
    result.append(r'\end{specimenproperties}')
    return '\n'.join(result)


def gallery_sides(photos):
    """Photographs that need a dedicated duplex supplement."""
    extras = photos[2:] if len(photos) > 3 else []
    if not extras:
        return []
    side_count = 2 * ((len(extras) + 3) // 4)
    # Use both sides of every supplement sheet without adding more sheets.
    doubles = len(extras) - side_count
    sides = []
    offset = 0
    for side in range(side_count):
        size = 2 if side < doubles else 1
        sides.append(extras[offset:offset + size])
        offset += size
    return sides


def photo_caption(key, captions, tex):
    if key not in captions:
        return ''
    clue, appearance = captions[key]
    prefix = ''
    if appearance:
        prefix = r'\textbf{\href{%s}{%s appearance}.} ' % (
            appearance['source_url'], tex(appearance['label'].capitalize()))
    return r'{\small %s%s\par}' % (prefix, tex(clue))


def gallery_pages(sid, name, heading, sides, assets, captions, tex, graphic, line_in):
    chunks = []
    for i, side in enumerate(sides, 1):
        label = 'Photo supplement · %s · %s' % ((i + 1) // 2, 'Front' if i % 2 else 'Back')
        chunks.extend([
            r'\clearpage\thispagestyle{empty}\hypertarget{gallery-%s-%d}{}' % (sid, i),
            r'\duplexheading{%s}{%s}{%s}' % (tex(name), heading, tex(label)),
        ])
        for key in side:
            image, credit = assets[key]
            art = graphic(image, line_in=line_in, width=.90, height_pt=220, detail=True)
            chunks.append(r'''\begin{center}
%s\par
%s
{\footnotesize Photo: %s.}
\end{center}''' % (art, photo_caption(key, captions, tex), credit))
        links = [r'\hyperlink{specimen-%s}{Specimen properties}' % sid,
                 r'\hyperlink{color-finder}{Color photo finder}']
        if i < len(sides):
            links.append(r'\hyperlink{gallery-%s-%d}{More photos}' % (sid, i + 1))
        chunks.append(r'\vfill{\footnotesize %s}' % r'\enspace ·\enspace '.join(links))
    return chunks


def specimen_pages(records, data, specimen_photos, assets, captions, tex, graphic, line_in):
    chunks = []
    ordered = sorted(records.values(), key=lambda r: (r['type'] != 'mineral', r['name'].casefold()))
    for idx, r in enumerate(ordered):
        sid, name, kind = r['id'], r['name'], r['type']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', sid):
            raise ValueError(f'Unsafe specimen ID: {sid}')
        d = data[sid]
        front_rules, back_rules = (MINERAL_FRONT, MINERAL_BACK) if kind == 'mineral' else (ROCK_FRONT, ROCK_BACK)
        kind_label = {'opal': 'Mineraloid'}.get(sid, kind.capitalize())
        heading = tex(kind_label + ' · ' + r['family'])
        photos = specimen_photos.get(sid, [])
        gallery = gallery_sides(photos)
        chunks.append(r'\clearpage\thispagestyle{empty}')
        if idx == 0 or kind != ordered[idx - 1]['type']:
            chunks.append(r'\pdfbookmark[0]{%s sheets}{bm-type-%s}' % (kind.capitalize(), kind))
        chunks.extend([
            r'\hypertarget{specimen-%s}{}\pdfbookmark[1]{%s}{bm-%s}' % (sid, tex(name), sid),
            r'\duplexheading{%s}{%s}{Front · Identification}' % (tex(name), heading),
            r'\textbf{Best clue.} %s\par' % tex(d.get('best_clue') or r['evidence']),
        ])
        if d.get('lookalike'):
            chunks.append(r'\textbf{Common lookalike.} %s\par' % tex(d['lookalike']))
        chunks.append(r'{\small\textbf{Safe evidence.} Observe or use supplied results unless instructions permit testing. Do not scratch, streak or break suspect fibrous or toxic material.\par}')
        if photos:
            image, credit = assets[photos[0]]
            cue = photo_caption(photos[0], captions, tex)
            more = (r' \enspace \hyperlink{specimen-back-%s}{Another specimen on back.}' % sid
                    if len(photos) > 1 else '')
            art = graphic(image, line_in=line_in, width=.88, height_pt=215)
            chunks.append(r'''\begin{center}
%s\par
%s
{\footnotesize Photo: %s.%s}
\end{center}''' % (art, cue, credit, more))
        else:
            chunks.append(r'{\small\itshape No verified photograph in this reference.\par\medskip}')
        chunks.extend([r'\topic{Properties}', property_rows(d, front_rules, tex)])
        chunks.extend([
            r'\clearpage\thispagestyle{empty}\hypertarget{specimen-back-%s}{}' % sid,
            r'\duplexheading{%s}{%s}{Back · Context and distinctions}' % (tex(name), heading),
            r'\topic{Evidence notes}', tex(r['evidence']) + r'\par',
        ])
        if r.get('aliases'):
            chunks.append(r'\textbf{Also filed as:} %s\par' % tex('; '.join(r['aliases'])))
        if r.get('caution'):
            chunks.append(r'\textbf{Caution:} %s\par' % tex(r['caution']))
        if r.get('rock_context'):
            chunks.append(r'\textbf{Also check:} Evaporite textures and depositional setting.\par')
        chunks.extend([r'\topic{Context}', property_rows(d, back_rules, tex)])
        if len(photos) == 3 and photos[2].endswith('-light-comparison'):
            for key, width, height in zip(photos[1:], (.60, .90), (105, 166)):
                image, credit = assets[key]
                art = graphic(image, line_in=line_in, width=width, height_pt=height, detail=True)
                chunks.append(r"""\begin{center}
%s\par
%s
{\footnotesize Photo: %s.}
\end{center}""" % (art, photo_caption(key, captions, tex), credit))
        elif len(photos) == 3:
            pair = []
            for key in photos[1:]:
                image, credit = assets[key]
                tile = .47
                art = graphic(image, line_in=line_in * tile, height_pt=175)
                if key == 'rm-sheet-photo-garnet-schist-side':
                    # Vector overlay is registered to panel B's authored crop.
                    art = r'\garnetedge{' + art + '}'
                pair.append(r"""\begin{minipage}[t]{%g\linewidth}
\vspace{0pt}\centering
%s\par
%s
{\footnotesize Photo: %s.}
\end{minipage}""" % (tile, art, photo_caption(key, captions, tex), credit))
            chunks.append(r'\begin{center}' + r'\hfill'.join(pair) + r'\end{center}')
        elif len(photos) > 1:
            image, credit = assets[photos[1]]
            cue = photo_caption(photos[1], captions, tex)
            art = graphic(image, line_in=line_in, width=.79, height_pt=175)
            chunks.append(r'''\begin{center}
%s\par
%s
{\footnotesize Photo: %s.}
\end{center}''' % (art, cue, credit))
        sources = d.get('sources') or []
        if not isinstance(sources, list):
            raise ValueError(f'Expected reference array for {sid}.')
        if sources:
            chunks.append(r'\topic{References}')
            for s in sources:
                if not isinstance(s, dict) or not s.get('title') or not re.fullmatch(r'https?://[^\s{}]+', s.get('url','')):
                    raise ValueError(f'Invalid reference on {sid}: {s}')
                chunks.append(r'{\small\href{%s}{%s}\par}' % (s['url'], tex(s['title'])))
        else:
            chunks.append(r'{\footnotesize\hyperlink{rocks}{General reference sources}\par}')
        if gallery:
            chunks.append(r'{\small\hyperlink{gallery-%s-1}{More appearances on the photo supplement.}\par}' % sid)
        chunks.append(r'\vfill{\footnotesize\hyperlink{az-finder}{A–Z evidence index}\enspace ·\enspace\hyperlink{color-finder}{Color photo finder}}')
        chunks.extend(gallery_pages(sid, name, heading, gallery, assets, captions, tex, graphic, line_in))
    return '\n'.join(chunks), ordered

