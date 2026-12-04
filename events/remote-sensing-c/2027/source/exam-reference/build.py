"""Render the staged Remote Sensing C binder using the shared print style and verified cached originals."""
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
from exam_reference import validate_page_navigation
from provenance import hydrate_photo, source_index
from raster_assets import decoded_asset, print_raster

STAGE = event_output(EVENT) / 'build/exam-reference'
STAGE.mkdir(parents=True, exist_ok=True)
OUT = STAGE / 'exam-reference.tex'
PAGES = json.loads((HERE / 'pages.json').read_text())
ASSETS = json.loads((HERE / 'plates.json').read_text())
RIGHTS = source_index(ROOT)
if len(PAGES) != len({page['id'] for page in PAGES}) or not all(
    re.fullmatch(r'[a-z]+', page['id']) for page in PAGES
):
    raise ValueError('Invalid or duplicate binder page identifier')
escapes = {
    '&': r'\&', '%': r'\%', '#': r'\#', '$': r'\$', '_': r'\_',
    '₂': r'\textsubscript{2}', '₃': r'\textsubscript{3}', '₄': r'\textsubscript{4}',
    'ε': r'\(\epsilon\)', 'σ': r'\(\sigma\)', 'π': r'\(\pi\)', '≈': r'\(\approx\)',
    '⁺': r'\textsuperscript{+}', '²': r'\textsuperscript{2}', '⁴': r'\textsuperscript{4}',
    '⁻': r'\textsuperscript{−}', '⁸': r'\textsuperscript{8}',
}
def esc(text):
    import re
    patterns = {'εσT⁴': r'\(\epsilon\sigma T^4\)', 'πR²': r'\(\pi R^2\)', 
                '4πR²': r'\(4\pi R^2\)', 'CO₂': r'\(\mathrm{CO_2}\)',
                'NO₂': r'\(\mathrm{NO_2}\)', 'SO₂': r'\(\mathrm{SO_2}\)',
                'NH₄⁺': r'\(\mathrm{NH_4^+}\)', 'NH₃': r'\(\mathrm{NH_3}\)',
                'N₂O': r'\(\mathrm{N_2O}\)', 'N₂': r'\(\mathrm{N_2}\)'}
    pattern = '(' + '|'.join(map(re.escape, patterns)) + ')'
    return ''.join(patterns[piece] if piece in patterns else escape_plain(piece) for piece in re.split(pattern, text))

def escape_plain(text):
    text = text.replace('⁻⁸', '†').replace('⁻²','‡').replace('⁻⁴','§')
    options = escapes | {'†':r'\textsuperscript{−8}', '‡':r'\textsuperscript{−2}', '§':r'\textsuperscript{−4}'}
    return ''.join(options.get(c,c) for c in text)

lines = [r'\RequirePackage{fix-cm}',r'\documentclass[10pt,letterpaper]{article}',
         r'\usepackage[margin=.55in,top=.46in,bottom=.66in,footskip=24pt]{geometry}',
         r'\usepackage{graphicx,booktabs,tabularx}',
         (ROOT / 'shared/exam-reference-style.tex').read_text(),
         rf'\input{{{ROOT / "shared/publication-notice.tex"}}}',
         rf'\examsetup{{Remote Sensing C}}{{2027}}{{{len(PAGES)}}}{{remote-sensing-c}}',
         r'\examindexfooter',r'\setlength{\parskip}{5pt}\setlength{\emergencystretch}{15pt}',
         r'\renewcommand{\examsectionfont}{\fontsize{11}{13}\selectfont}',
         r'\begin{document}']
for i,page in enumerate(PAGES,1):
    if i>1: lines.append(r'\clearpage')
    title=f"{i} · {esc(page['title'])}"
    lines.extend([rf"\pdfbookmark[0]{{{title}}}{{rs-c-{page['id']}}}",
                  rf"\examheading{{{title}}}{{Climate Change}}",
                  r"\hypertarget{rs-topic-"+str(i)+r"}{}\fontsize{11}{14}\selectfont\raggedright"])
    if i==1:
        lines.append(r'\examsection{Station finder}')
        links = [rf"\hyperlink{{rs-topic-{n}}}{{\textbf{{{n}}}\enspace {esc(other['title'])}}}"
                 for n, other in enumerate(PAGES[1:], 2)]
        split = (len(links) + 1) // 2
        right = links[split:] + [''] * (len(links) % 2)
        lines.append(r'{\setlength{\parskip}{2pt}\noindent\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}X@{}}')
        lines.extend(left + ' & ' + other + r'\\' for left, other in zip(links[:split], right))
        lines.append(r'\end{tabularx}\par}')
    if key:=page.get('image'):
        raw = ASSETS[key]
        row = hydrate_photo(raw, EVENT)
        right = RIGHTS[raw['source_id']]
        master = EVENT / raw['path']
        asset = print_raster(decoded_asset(master, STAGE / 'decoded-assets'),
                             STAGE / 'decoded-assets', raw.get('print_max_edge_px'))
        height = raw.get('height_in', 3.90 if key in {'grace', 'harvey'} else 3.05)
        lines.append(rf"\noindent\makebox[\linewidth][c]{{\includegraphics[width=\linewidth,height={height}in,keepaspectratio]{{{asset}}}}}\par")
        lines.append(rf"{{\small {esc(raw['caption'])}\par"
                     rf"\href{{{row['description_url']}}}{{{esc(right['creator'])}}} · "
                     rf"\href{{{row['license_url']}}}{{{esc(right['license'])}}}.\par}}")
    if table := page.get('table'):
        lines.extend([r'\noindent\begin{tabularx}{\linewidth}{@{}lXrr@{}}',
                      r'\toprule', ' & '.join(map(esc, table['headings']))+r'\\\midrule'])
        for n,row in enumerate(table['rows']):
            if n == table.get('separator_before'):
                lines.append(rf"\multicolumn{{4}}{{@{{}}l}}{{\emph{{{esc(table['separator'])}}}}}\\")
            lines.append(' & '.join(map(esc, row))+r'\\')
        lines.extend([r'\bottomrule\end{tabularx}\par',
                      rf"{{\small\href{{{table['source_url']}}}{{{esc(table['source_label'])}}}. "
                      rf"\href{{{table['license_url']}}}{{{esc(table['license_label'])}}}. {esc(table['caption'])}\par}}"])
    for title,body in page['blocks']:
        lines.extend([rf'\examsection{{{esc(title)}}}',esc(body)+r'\par'])
lines.append(r'\end{document}')
OUT.write_text('\n'.join(lines)+'\n')

compile_xelatex(OUT)
pdf = STAGE / 'exam-reference.pdf'
reader = PdfReader(pdf)
if len(reader.pages) != len(PAGES):
    raise ValueError(f'Expected {len(PAGES)} pages; inspect typesetting overflow.')
for page in reader.pages:
    if (float(page.mediabox.width), float(page.mediabox.height)) != (612.,792.):
        raise ValueError('Reference must render to Letter pages.')
    if not page.extract_text().strip():
        raise ValueError('Reference contains a blank page.')
validate_page_navigation(reader, index_only=True)
index_targets = {
    str(action.get('/D',''))
    for ref in reader.pages[0].get('/Annots',())
    if (action := ref.get_object().get('/A',{})).get('/S') == '/GoTo'
}
if index_targets != {f'rs-topic-{page}' for page in range(2,len(PAGES)+1)}:
    raise ValueError('Station finder does not link every binder page.')
for i in range(1,len(PAGES)+1):
    if reader.get_destination_page_number(reader.named_destinations[f'rs-topic-{i}']) != i-1:
        raise ValueError('Station finder page destination mismatch.')

(STAGE / 'layout-check.json').write_text(json.dumps({
    'pages':len(reader.pages),'page_limit':None,
    'status':'compiled-and-structurally-checked-not-visual-approval'},indent=2)+'\n')
print('Built reference candidate:', pdf)
