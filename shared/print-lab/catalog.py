"""Generate a local workshop browser and a self-contained source and model archive."""
import argparse
import csv
from hashlib import sha256
from html import escape
from io import BytesIO, StringIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT))
from soso.site import print_lab as workshop
from soso.site.package_distributions import zipped

ARCHIVE = 'workshop-models.zip'
STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f6f7f4;color:#192f36;font:17px/1.52 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}
main{max-width:1160px;margin:auto;padding:clamp(15px,4vw,48px)}
header{padding-bottom:25px;border-bottom:2px solid #234c4b}
h1{font:normal clamp(2.1rem,5vw,3.6rem)/1.05 Georgia,serif;letter-spacing:-.035em;margin:16px 0}
h2{font-size:1.28rem;line-height:1.18;margin:.65rem 0}
p{max-width:70ch}a{color:#005f69;text-underline-offset:.18em}
small{color:#28635c;font-weight:650;letter-spacing:.06em;text-transform:uppercase;font-size:.78rem}
nav,.files{display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.primary{background:#125557;padding:.7rem 1rem;border-radius:5px;color:#fff;text-decoration:none;font-weight:bold}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,305px),1fr));gap:18px;margin-top:24px}
article{border:1px solid #c7d4d0;padding:18px;background:white;border-radius:9px;display:flex;flex-direction:column;overflow-wrap:anywhere}
img{width:100%;height:auto;display:block;margin-bottom:.8rem}
.spec{margin:.4em 0;color:#495959;font-variant-numeric:tabular-nums;font-size:.95rem}
summary{cursor:pointer;font-weight:650;color:#14585a}
details{margin:.6rem 0 1rem}
.files{border-top:1px solid #dde6e2;padding-top:14px;font-size:.93rem;font-weight:600;margin-top:auto}
article:target{border:2px solid #b95b29}
@media print{.grid{display:block}article{break-inside:avoid}img{max-width:42%}}
"""


def assignments(year=workshop.DEFAULT_YEAR):
    lab = workshop.edition(year)
    registry = json.loads((PROJECT / 'manifests/events.json').read_text())['events']
    labels = {e['slug']: e['name'] for e in registry if str(e['year']) == year}
    where = {n: [] for n in lab.SOLIDS}
    for slug, lessons in lab.LESSONS[year].items():
        for lesson, names in lessons.items():
            for n in names:
                where[n].append((labels[slug], slug, lesson))
    return {k: v for k, v in where.items() if v}


def handbook(portable, year=workshop.DEFAULT_YEAR):
    lab = workshop.edition(year)
    prefix = '' if portable else 'gallery/'
    folder = prefix + 'plans'
    events = {slug: label for uses in assignments(year).values() for label, slug, _ in uses}
    links, pages = [], []
    for i, plan in enumerate(sorted(lab.plans_for(year), key=lambda g: g['id']), 1):
        key = plan['id']
        label = escape(' / '.join(events[slug] for slug in plan['events']))
        links.append(f'<a href="#{key}">{label}</a>')
        body = lab.plan_html(plan, folder, compact=True).replace('loading="lazy" ', '')
        downloads = ''
        if plan.get('pieces'):
            downloads = f'<a download href="{folder}/{key}.step">Fitted STEP detail</a>'
        else:
            figures = []
            for part in plan['parts']:
                src = f'{prefix}{part}/{part}.png'
                figures.append(f'<figure><img alt="{part}" src="{src}"><figcaption>{part}</figcaption></figure>')
            body = '<div class="plan-views">' + ''.join(figures) + '</div>' + body
        gallery = 'index.html' if portable else 'workshop.html'
        files = ''.join(f'<a href="{gallery}#{n}">{n}</a>' for n in plan['parts'])
        pages.append(f'<section id="{key}"><header><small>{year} &nbsp; / &nbsp; {label}</small>'
                     f'<small>{i:02d} &nbsp; / &nbsp; {len(lab.plans_for(year))}</small></header>'
                     f'<h1>{escape(plan["name"])}</h1>{body}'
                     '<div class="results"><strong>Bench notes</strong> &nbsp; Record the same measurement and units for all three trials.'
                     '<div>Conventional</div><div>Hybrid</div><div>Print-intensive</div></div>'
                     '<footer>Workshop practice only. Keep the examples at home. Times and fit need bench checks.</footer>'
                     f'<nav>{downloads}{files}<a href="#top">All plans ↑</a></nav></section>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Build plans · {year} workshop</title><style>{STYLE}
main{{max-width:940px}}section{{margin-top:2rem;background:white;padding:clamp(16px,4vw,44px);overflow-wrap:anywhere}}
header{{display:flex;justify-content:space-between;gap:1em;padding-bottom:10px}}h1{{font-size:clamp(1.65rem,3vw,2.3rem)}}
.plan-views{{display:flex;justify-content:space-around;gap:1em}}figure{{margin:0;text-align:center;flex:1}}
figure img{{margin:0;max-width:100%;height:clamp(110px,21vw,230px);object-fit:contain}}
figcaption,footer{{color:#455d62;font-size:.85em}}p{{max-width:none;margin:.78em 0}}strong{{color:#155657}}
.set-info{{padding:.8em;border-left:3px solid #11665e;background:#ebf5f1;font-size:.92em}}nav{{margin-top:1em;font-size:.9em}}
@media screen and (max-width:530px){{.plan-views{{display:block}}figure img{{height:152px}}}}
.results{{display:none}}@page{{size:letter;margin:.42in .52in}}
@media print{{
 body,main,section{{background:white;padding:0;margin:0;max-width:none}}
 body{{font:10.6pt/1.27 Arial,sans-serif}}nav{{display:none}}section+section{{break-before:page}}
 h1{{font:normal 21pt/1.07 Georgia,serif;margin:12pt 0 5pt}}header small{{font-size:9pt}}
 figure img{{height:104pt}}p{{margin:.4em 0}}.set-info{{font-size:9.6pt;padding:.44em .74em}}
 .results{{display:block;font-size:9.6pt;margin:9pt 0}}.results div{{padding:7pt 0 4pt;color:#3c565b;border-bottom:1px solid #a8bdbd}}footer{{font-size:9pt}}figcaption{{font-size:9pt}}
}}
</style></head><body><main id="top"><nav>{''.join(links)}</nav>{''.join(pages)}</main></body></html>"""


def page(where, portable, year=workshop.DEFAULT_YEAR):
    lab = workshop.edition(year)
    if portable:
        nav = '<a href="README.md">Printing instructions</a><a href="bench-log.csv">Bench log</a>'
    else:
        nav = f'<a class="primary" download href="{ARCHIVE}">Download all {len(where)} models · ZIP</a>'
        nav += '<a href="bench-log.csv" download>Bench log · CSV</a>'
    prefix = '' if portable else 'gallery/'
    folder = prefix + 'assemblies'
    cards = []
    for name, uses in sorted(where.items(), key=lambda item: item[1][0][0]):
        paths = {ext: f'{prefix}{name}/{name}.{ext}' for ext in ('png','step','stl','py','md')}
        title, *notes = (lab.ROOT / 'models' / (name + '.md')).read_text().strip().split('\n\n')
        links = ' · '.join(escape(label) if portable else
                    f'<a href="../site/events/{slug}/{year}/web/build-guide.html#{key}">{escape(label)}</a>'
                    for label, slug, key in uses)
        specs = lab.SLICING[name]
        copies = specs['copies']
        mins = round(specs['seconds'] * copies / 60)
        dims = ' × '.join(f'{n:g}' for n in lab.SOLIDS[name]['size_mm'])
        qty = '1 copy' if copies == 1 else f'{copies} copies'
        estimate = f'{qty} · ~{mins} min · {specs["g"]*copies:.1f} g (PLA profile)'
        details = ''.join('<p>' + escape(t.replace('**','')) + '</p>' for t in notes)
        files = ''.join(f'<a download href="{paths[key]}">{label}</a>' for key,label in
                        [('stl','STL'), ('step','STEP'), ('py','CadQuery'), ('md','Notes')])
        safe = escape(title.removeprefix('# '))
        cards.append(f'<article id="{name}"><img src="{paths["png"]}" width="800" height="520" alt="{safe}">'
                     f'<small>{links}</small><h2>{safe}</h2><p class="spec">{dims} mm per copy<br>{estimate}</p>'
                     f'<details><summary>Use and hand-built alternative</summary>{details}</details>'
                     f'<div class="files">{files}</div></article>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Build workshop · {year}</title><style>{STYLE}</style></head><body><main>
<header><small>Study Omnibrary &nbsp; / &nbsp; {year} build guides</small><h1>Build workshop</h1>
<p>Start with card or scrap stock. If a fit is hard to repeat, open a plan and try its first print. The full sets are optional.
Use these tools for practice and leave them at home.</p><nav><a class="primary" href="plans.html">Compare three build methods · {len(lab.plans_for(year))} plans</a>{nav}</nav>
<p class="spec">Re-slice for the specified material before printing. PLA estimates cover the listed quantity, sliced one copy at a time with a 0.4 mm nozzle and 0.20 mm layers.
Allow extra time for setup and retries. Physical fit still needs testing.</p>
<details><summary>Inspect two assembled fits in CAD</summary>
<p>These STEP files show placement. Slice each part separately.</p>
<nav><a download href="{folder}/track-joint.step">Coaster joint · 3 pieces</a>
<a download href="{folder}/pin-fit.step">Pin fit · 2 pieces</a>
<a href="{folder}/README.md">Inspection notes</a></nav></details></header>
<div class="grid">{''.join(cards)}</div></main></body></html>"""


def build(directory, year=workshop.DEFAULT_YEAR):
    lab = workshop.edition(year)
    where = assignments(year)
    log = StringIO()
    table = csv.writer(log)
    table.writerow(['event','lesson','example','method','revision','date','operator','printer',
                    'material','orientation','target_mm','measured_mm','setup_min','fabrication_min',
                    'finishing_min','material_g','failed_attempts','trial','outcome','decision'])
    for n, uses in where.items():
        for label, _, key in uses:
            for method in ('conventional','hybrid','print-intensive'):
                table.writerow([label,key,n,method] + [''] * 16)
    with ZipFile(BytesIO(lab.package(where, year=year))) as z:
        files = {k: z.read(k) for k in z.namelist()}
    folder = lab.ROOT / 'assemblies'
    checks = json.loads((folder / 'checksums.json').read_text())
    for filename, digest in checks.items():
        key = Path(filename).stem + '/' + filename
        data = files[key] if key in files else lab.product(folder / filename).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f'Rebuild the assemblies after changing {filename}')
        if key not in files:
            files['assemblies/' + filename] = data
    for doc in ('README.md', 'fit.py', 'checksums.json'):
        files['assemblies/' + doc] = (folder / doc).read_bytes()
    files.update({'plans.html': handbook(True, year).encode(), 'index.html': page(where, True, year).encode(), 'bench-log.csv': log.getvalue().encode()})
    directory.mkdir(parents=True, exist_ok=True)
    # Keep download names and shared previews identical in the local and zipped galleries.
    gallery = directory.resolve() / 'gallery'
    for name, data in files.items():
        target = gallery / name
        if not target.is_relative_to(gallery) or target.resolve() != target:
            raise ValueError(f'Invalid gallery path {name}')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (directory / ARCHIVE).write_bytes(zipped(files))
    (directory / 'plans.html').write_text(handbook(False, year))
    (directory / 'workshop.html').write_text(page(where, False, year))
    (directory / 'bench-log.csv').write_bytes(files['bench-log.csv'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=PROJECT/'build/build-review',
                        help='Directory alongside the local site directory')
    parser.add_argument('--year', choices=sorted(workshop.SEASONS), default=workshop.DEFAULT_YEAR)
    args = parser.parse_args()
    build(args.output, args.year)
