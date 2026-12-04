"""Make an offline, two-view exercise from photos already used in a guide."""
from html import escape
import json
import shutil

if __package__:
    from .provenance import source_index
else:
    from provenance import source_index


def comparison_html(files, figmap, web, shared):
    # Atlas and lesson photographs have already passed hydrate_photo at this point.
    photos = {key: (lesson, figure) for lesson, figures in figmap.items()
              for figure in figures if (key := figure.get('atlas_photo') or figure.get('source_id'))}
    credits = source_index()
    options, templates = [], []
    for path in files:
        for pair in json.loads(path.read_text()):
            keys = pair['photos']
            if len(keys) != 2 or keys[0] == keys[1] or not set(keys) <= photos.keys():
                raise ValueError(f'Expected two distinct guide photos in {path}: {keys}')
            # The labeled lesson alt text can name the specimen before a student answers.
            descriptions = pair.get('descriptions')
            if not isinstance(descriptions, list) or len(descriptions) != 2 or not all(
                    isinstance(text, str) and text.strip() for text in descriptions):
                raise ValueError(f'Expected two photo descriptions in {path}: {keys}')
            if pair['answer'] not in ('A', 'B', 'unknown') or not pair['reason'].strip():
                raise ValueError(f'Invalid comparison feedback in {path}: {keys}')
            number = len(options) + 1
            options.append(f'<option value="{number}">{number} · {escape(pair["title"])}</option>')
            views, links = [], {}
            for label, key, description in zip('AB', keys, descriptions):
                lesson, photo = photos[key]
                credit = credits[key]
                url = escape(photo['web_path'])
                views.append(
                    f'<figure><a href="{url}" class="field-view" target="_blank" rel="noopener" '
                    f'title="Inspect photo {label}">'
                    f'<img src="{url}" alt="Photo {label}. {escape(description)}">'
                    f'<span aria-hidden="true">{label}</span></a>'
                    f'<figcaption><strong>{label}</strong> · '
                    f'<a href="{escape(credit["source_url"])}">{escape(credit["creator"])}</a> · '
                    f'<a href="{escape(credit["license_url"])}">{escape(credit["license"])}</a></figcaption></figure>')
                links.setdefault(lesson, []).append(label)
            refs = ''.join(f'<a href="#{escape(lesson)}">Lesson for {" and ".join(labels)}</a>'
                           for lesson, labels in links.items())
            templates.append(
                f'<template id="field-case-{number}" data-answer="{pair["answer"]}" '
                f'data-question="{escape(pair["question"])}">'
                f'<div class="field-views">{"".join(views)}</div>'
                f'<div class="field-reason" hidden><p>{escape(pair["reason"])}</p>{refs}</div></template>')
    if not options:
        raise ValueError('No field comparisons configured')
    for file in ('field_comparison.js', 'field_comparison.css'):
        shutil.copy2(shared / file, web / file)
    return f'''<section id="field-comparison" aria-labelledby="field-title" hidden>
<div class="field-tools"><h2 id="field-title">Compare the photos</h2>
<select id="field-pair" aria-label="Choose a photo pair">{"".join(options)}</select>
<button type="button" id="field-next">Next pair →</button></div>
<h3 id="field-question" tabindex="-1"></h3><div id="field-stage"></div>
<div class="field-choices" role="group" aria-labelledby="field-question">
<button type="button" data-choice="A">Photo A</button>
<button type="button" data-choice="B">Photo B</button>
<button type="button" data-choice="unknown">Can’t tell from photos</button></div>
<div id="field-result" role="status" aria-atomic="true"></div>
{"".join(templates)}</section>'''
