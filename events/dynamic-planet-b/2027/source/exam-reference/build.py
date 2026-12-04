"""Compile either Dynamic Planet 2027 binder from one shared plate set."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
PLATES = (
    ('budget', 'Water budget, residence time, rain shadow, snow'),
    ('basin', 'Contours, basin divide, Strahler order, terrain map'),
    ('channel', 'Sinuosity, bedforms, channel and floodplain forms'),
    ('discharge', 'Gauging, Manning, runoff volume, flood frequency'),
    ('groundwater', 'Water table, Darcy, wells, recharge, karst'),
    ('lakes', 'Lake budgets, turnover, shores and wetlands'),
    ('record', 'Sediment record, dams, pollution and monitoring'),
    ('storm', 'Peachtree Creek 2002 rainfall and discharge'),
    ('station', 'Worked division-edition station'),
    ('lake-evidence', 'Lake evidence: mixing and dissolved oxygen'),
    ('well-evidence', 'Well evidence: map a confined aquifer'),
)
ASSETS = {
    'peachtree.gif': '714994c6bd11d368b7e0f48f004880fa04ae632d6ad7e6bd939da6cccae3e7f5',
}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--division', choices=('B', 'C'), required=True)
    parser.add_argument('--root', type=Path, help='Repository root (for isolated proof builds).')
    parser.add_argument('--out', type=Path, help='Specific candidate directory.')
    parser.add_argument('--originals', type=Path, help='Exact local test originals instead of content-addressed cache.')
    args = parser.parse_args()
    root = args.root.resolve() if args.root else HERE.parents[4]
    sys.path.insert(0, str(root / 'shared'))
    from build_paths import event_output
    from tex_compiler import compile_xelatex
    from exam_reference import validate_page_navigation

    letter = args.division
    slug = f'dynamic-planet-{letter.lower()}'
    event = root / 'events' / slug / '2027'
    out = args.out.resolve() if args.out else event_output(event) / 'build/exam-reference'
    out.mkdir(parents=True, exist_ok=True)
    for name, sha in ASSETS.items():
        original = (args.originals / name if args.originals else root / 'assets/cache/sha256' / sha[:2] / sha)
        if not original.is_file() or hashlib.sha256(original.read_bytes()).hexdigest() != sha:
            raise SystemExit(f'Missing or altered Dynamic Planet source asset: {name} ({sha}).')
        with Image.open(original) as image:
            if image.n_frames != 1:
                raise ValueError('Expected a static plot.')
            image.convert('RGB').save(out / 'peachtree.png')
    diagrams = HERE.parent / 'figures'
    for name in ('meadow-mountain', 'deep-creek-dam'):
        subprocess.run(['rsvg-convert', '--format=pdf', '--output='+str(out / f'{name}.pdf'),
                        str(diagrams / f'{name}.svg')], check=True)
    labels = [rf'\noindent\hyperlink{{dp-{key}}}{{\textbf{{{i}}}\quad {title}}}\par' for i, (key, title) in enumerate(PLATES, 2)]
    pages = len(PLATES) + 1
    template = (HERE / 'reference.tex').read_text()
    values = {
        'STYLE': str(root / 'shared/exam-reference-style.tex'), 'NOTICE': str(root / 'shared/publication-notice.tex'),
        'DIV': letter, 'SLUG': letter.lower(), 'COUNT': str(pages), 'RULEPAGES': 'B20--B21' if letter == 'B' else 'C24--C25',
        'INDEX': '\n'.join(labels), 'STATION': (HERE / f'station-{letter.lower()}.tex').read_text(),
    }
    for name, replacement in values.items():
        template = template.replace('@@' + name + '@@', replacement)
    if '@@' in template:
        raise ValueError('Unresolved boilerplate token.')
    tex = out / 'exam-reference.tex'
    tex.write_text(template)
    compile_xelatex(tex)
    reader = PdfReader(out / 'exam-reference.pdf')
    if len(reader.pages) != pages:
        raise SystemExit(f'Expected {pages} pages but got {len(reader.pages)}.')
    for p in reader.pages:
        if (float(p.mediabox.width), float(p.mediabox.height)) != (612, 792) or not p.extract_text().strip():
            raise ValueError('Expected nonempty US Letter pages.')
    validate_page_navigation(reader, index_only=True)
    links = set()
    for a in reader.pages[0].get('/Annots', ()):
        action = a.get_object().get('/A', {})
        if action.get('/S') == '/GoTo':
            links.add(str(action.get('/D', '')))
    expected = {f'dp-{key}' for key, _ in PLATES}
    if links != expected:
        raise ValueError(f'Printed index links mismatch: {expected ^ links}.')
    for i, (key, _) in enumerate(PLATES, 1):
        dest = reader.named_destinations[f'dp-{key}']
        if reader.get_destination_page_number(dest) != i:
            raise ValueError(f'Wrong destination page for {key}.')
    (out / 'layout-check.json').write_text(json.dumps({
        'division': letter, 'pages': pages, 'plates': [key for key, _ in PLATES],
        'status': 'compiled-and-structurally-checked-not-visual-approval',
    }, indent=2) + '\n')
    print(f'Built candidate: {out / "exam-reference.pdf"}')


if __name__ == '__main__':
    main()
