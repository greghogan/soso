"""Render one lesson's overview with identical landmarks in both editions."""
from html import escape
import re


def opening_plate(lessons, event):
    authors = [d for d in lessons if 'opening_plate' in d]
    if not authors:
        return None
    if len(authors) != 1:
        raise ValueError('A guide can have only one opening plate')
    lesson, = authors
    art = lesson['opening_plate']
    base = lesson.get('_asset_event', event).resolve()
    path = (base / art['file']).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        raise ValueError('Missing or invalid opening master: ' + str(path))
    ids = {d['id'] for d in lessons}
    if len(art['points']) != 3 or not all(art[k].strip() for k in ('question', 'alt', 'note')):
        raise ValueError('Opening plate needs three landmarks, a question, alt text and scope')
    for point in art['points']:
        if (point['lesson'] not in ids or not re.fullmatch('[a-zA-Z0-9_-]+', point['lesson'])
                or not point['label'].strip() or not point['text'].strip()
                or not all(type(point[k]) is int and 6 <= point[k] <= 94 for k in ('x', 'y'))):
            raise ValueError('Invalid opening plate landmark: ' + str(point))
    return dict(art, path=path)


def plate_html(art, src):
    pins, keys = [], []
    for i, p in enumerate(art['points'], 1):
        label = escape(p['label'])
        target = '#' + p['lesson']
        pins.append(f'<a class="plate-pin" href="{target}" aria-label="{i}. {label}" '
                    f'style="left:{p["x"]}%;top:{p["y"]}%">{i}</a>')
        keys.append(f'<li><a href="{target}">{label}</a> {escape(p["text"])}</li>')
    return (f'<figure class="opening-plate"><div class="plate-art">'
            f'<img src="{escape(src)}" alt="{escape(art["alt"])}">{"".join(pins)}</div>'
            f'<figcaption><strong>{escape(art["question"])}</strong>'
            f'<ol>{"".join(keys)}</ol><small>{escape(art["note"])} '
            f'<a href="{escape(src)}">Full illustration</a></small></figcaption></figure>')


def plate_tex(art, image, event_name, edition, tx):
    pins, keys = [], []
    for i, p in enumerate(art['points'], 1):
        target = 'lesson:' + p['lesson']
        pins.append(r'\platepin{%s}{%s}{%s}{%s}' % (p['x'], p['y'], i, target))
        keys.append(r'\platekey{%s}{%s}{%s}{%s}' % (i, tx(p['label']), tx(p['text']), target))
    return (r'\openingplate{%s}{%s}{%s}{%s}{%s}{%s}{%s}' %
            (tx(event_name), tx(edition), image.as_posix(), ''.join(pins),
             tx(art['question']), r'\hfill'.join(keys), tx(art['note']))) + '\n'
