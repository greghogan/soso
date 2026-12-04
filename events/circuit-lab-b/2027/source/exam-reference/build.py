#!/usr/bin/env python3
"""Build the independently authored Circuit Lab retrieval reference."""
from pathlib import Path
import json, sys
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
EVENT = HERE.parents[1]
ROOT = EVENT.parents[2]
sys.path.insert(0, str(ROOT / 'shared'))
from build_paths import event_output
from tex_compiler import compile_xelatex
from exam_reference import validate_page_navigation
sys.path.insert(0, str(ROOT))
from soso.site.event_registry import load, reference_page_limit, validate_reference_page_size

def main():
    out = event_output(EVENT) / 'build/exam-reference'
    out.mkdir(parents=True, exist_ok=True)
    text = ((HERE / 'reference.tex').read_text()
            .replace('@@STYLE@@', (ROOT / 'shared/exam-reference-style.tex').read_text())
            .replace('@@NOTICE@@', str(ROOT / 'shared/publication-notice.tex')))
    tex = out / 'exam-reference.tex'
    tex.write_text(text)
    compile_xelatex(tex)
    pdf = out / 'exam-reference.pdf'
    reader = PdfReader(pdf)
    if len(reader.pages) != 5:
        raise ValueError('Five authored reference pages must produce exactly five PDF pages; inspect overflow.')
    event = next(e for e in load(ROOT) if e['path'] == EVENT.relative_to(ROOT).as_posix())
    limit = reference_page_limit(event)
    if limit is not None and len(reader.pages) > limit:
        raise ValueError('Reference exceeds recorded rules allowance.')
    for page in reader.pages:
        validate_reference_page_size(event, float(page.mediabox.width), float(page.mediabox.height))
        if not page.extract_text().strip():
            raise ValueError('Reference contains an empty page.')
    validate_page_navigation(reader, index_only=True)
    index_targets = {f'circuit-tab-{n}': n - 1 for n in range(2, 6)}
    links = []
    for ref in reader.pages[0].get('/Annots', ()):
        action = ref.get_object().get('/A', {})
        dest = str(action.get('/D', ''))
        if action.get('/S') == '/GoTo' and dest.startswith('circuit-tab-'):
            links.append(dest)
    if len(links) != len(index_targets) or set(links) != set(index_targets):
        raise ValueError('Circuit Lab topic index links are incorrect.')
    for name, page_no in index_targets.items():
        target = reader.named_destinations.get(name)
        if target is None or reader.get_destination_page_number(target) != page_no:
            raise ValueError(f'Circuit Lab topic index destination is incorrect: {name}')
    (out / 'layout-check.json').write_text(json.dumps({'pages': len(reader.pages), 'page_limit': limit,
        'status': 'compiled-and-structurally-checked-not-visual-approval'}, indent=2) + '\n')
    print('Built reference candidate:', pdf)

if __name__ == '__main__':
    main()
