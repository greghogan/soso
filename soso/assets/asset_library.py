"""Render public source links and a local inventory with shared filters and table controls."""
from html import escape
import json
import os
import re
from pathlib import Path
import tempfile
from urllib.parse import quote, unquote, urlsplit

from .asset_research import research_records
from .asset_sync import key

def https(value):
    if not isinstance(value, str) or not value or any(c.isspace() for c in value):
        return ''
    try:
        parts = urlsplit(value)
        return value if parts.scheme == 'https' and parts.hostname and not (parts.username or parts.password) else ''
    except ValueError:
        return ''


def name_from_url(url):
    return unquote(urlsplit(url).path.rsplit('/', 1)[-1]) if url else ''


def safe_filename(name):
    return ''.join(c if c not in '/\\:*?"<>|' and c.isprintable() else '_' for c in name).strip(' .') or 'asset'


LIBRARY_GROUPS = {
    'rules-b': 'Division B rules',
    'rules-c': 'Division C rules',
    'junkyard-challenge-b': 'Junkyard Challenge B',
    'project-research': 'Project research',
}


def citation_key(url):
    parts = urlsplit(url)
    if parts.hostname == 'arxiv.org':
        match = re.fullmatch(r'/(?:abs|pdf|html)/(.+?)(?:v[0-9]+)?(?:\.pdf)?/?', parts.path)
        if match:
            return 'https://arxiv.org/abs/' + match[1]
    return url


def path_events(path, slugs):
    events = set()
    for component in path.parts:
        if component in slugs:
            events.add(component)
        elif component.endswith('-bc'):
            prefix = component[:-3]
            events.update({prefix+'-b',prefix+'-c'} & slugs)
    return events


def inventory(root, cache, manifest, badges, *, research=True):
    records = json.loads(manifest.read_text())['assets']
    slugs = set(badges) | LIBRARY_GROUPS.keys()
    rights_path = root/'manifests/rights-inventory.json'
    rights = ({row['path']: row for row in json.loads(rights_path.read_text())['assets']}
              if rights_path.is_file() else {})
    citations = {}
    for registry in sorted((root/'events').glob('*/*/source/*registry.json')) if research else ():
        data = json.loads(registry.read_text())
        entries = data.get('sources', []) if isinstance(data, dict) else data
        if isinstance(entries, dict):
            entries = entries.values()
        for citation in entries:
            if not isinstance(citation, dict):
                continue
            url = https(citation.get('url'))
            if url:
                citations.setdefault(citation_key(url), []).append((registry.parents[2].name, citation))

    for row in records:
        path = Path(row['legacy_path'])
        right = rights.get(path.as_posix(), {})
        url = https(row['url'])
        event = path.parts[1] if len(path.parts) > 2 and path.parts[0] == 'events' else ''
        upstream = name_from_url(url)
        name = upstream if Path(upstream).suffix or not path.suffix else path.name
        yield dict(id=row['id'],sha=row['sha256'], name=name or path.name, title=right.get('title') or row['id'],
                   creator=right.get('creator'), events=[event] if event else [], years=[path.parts[2]] if event else [], kind='Build', url=url, page=https(row.get('source_page')),
                   archive='', license=right.get('license') or '', backup='', notes=row.get('note') or '',
                   size=row.get('checksums', {}).get('size'), format=row.get('format'))

    if not research:
        return
    research_rights_path = cache.parent/'research-rights.json'
    research_rights = (json.loads(research_rights_path.read_text())['assets']
                       if research_rights_path.is_file() else {})
    for row in research_records(cache):
        info = research_rights.get(row['sha256'], {})
        details = row.get('library', {})
        for slot,source in enumerate(row['sources']):
            url = https(source.get('url'))
            page = https(details.get('publisher_page'))
            hits = list(citations.get(citation_key(url), []))
            if page and page != url:
                hits.extend(citations.get(citation_key(page), []))
            local = Path(source.get('local_source') or '')
            events = set(details.get('events', [])) & slugs
            if not events:
                events = path_events(local, slugs)
                events.update(event for event,citation in hits)
            citation = next((c for event,c in hits if event in events), {})
            archive = next((https(c.get('archive_url')) for _,c in hits
                            if c.get('url') == url and https(c.get('archive_url'))), '')
            yield dict(id=row['id'],copy_key=source.get('copy_id') or str(slot),years=[str(v) for v in details.get("years",[])],sha=row['sha256'], name=source.get('name') or row['id'],
                       title=details.get('title') or citation.get('title') or '', events=sorted(events),
                       kind='Research', url=url, page=page if page!=url else '', archive=archive,
                       origin=details.get('origin', ''),
                       license=info.get('label') or citation.get('license') or 'Rights review pending',
                       rights_evidence=https(info.get('evidence')), rights_note=info.get('note',''),
                       backup='Backup approved' if source['backup_approved'] else '',
                       notes='Offline reading' if source.get('recipe') else '',
                       size=row.get('size'))


def safe_dir(path):
    if path.is_symlink():
        raise ValueError(f'Refusing to write the asset library through a symlink: {path}')
    path.mkdir(exist_ok=True)


def inode(path):
    info = path.stat()
    return [info.st_dev, info.st_ino]


def link_asset(alias, target, previous):
    """Replace only a known generated link; never overwrite an unowned file."""
    expected = inode(target)
    if alias.is_symlink():
        if os.readlink(alias) != os.path.relpath(target, alias.parent):
            raise ValueError(f'Refusing to replace unrelated symlink: {alias}')
    elif alias.exists():
        actual = inode(alias)
        if alias.is_file() and actual == expected:
            return expected
        if not alias.is_file() or actual != previous:
            raise ValueError(f'Refusing to replace existing file: {alias}')
    else:
        os.link(target, alias, follow_symlinks=False)
        return expected
    with tempfile.TemporaryDirectory(dir=alias.parent, prefix='.link-') as tmp:
        ready = Path(tmp)/'asset'
        os.link(target, ready, follow_symlinks=False)
        ready.replace(alias)
    return expected


def publish_index(root, cache, manifest, *, collect=None):
    """Refresh status from local files only. Do not hash, fetch or delete anything."""
    badges = {r['slug']: r.get('name') or r['slug'].replace('-', ' ').title()
              for r in json.loads((root/'manifests/events.json').read_text())['events']}
    badges.update(LIBRARY_GROUPS)
    rows = sorted(inventory(root, cache, manifest, badges), key=lambda r:(r['name'].casefold(), r['sha'], r['kind']))
    output = root/'private-resources'/'asset-library'
    for directory in (output.parent, output, output/'files'):
        safe_dir(directory)
    ledger = output/'hardlinks.json'
    if ledger.is_symlink():
        raise ValueError(f'Refusing symlinked asset library ledger: {ledger}')
    previous = json.loads(ledger.read_text()) if ledger.is_file() else {}
    if not isinstance(previous, dict):
        raise ValueError('Invalid asset library hard-link ledger')
    current = dict(previous)
    for row in rows:
        target = cache/key(row['sha'])
        row['status'] = 'Missing'
        if (not target.is_symlink() and not target.parent.is_symlink()
                and not target.parent.parent.is_symlink() and not cache.is_symlink()
                and not cache.parent.is_symlink() and target.is_file()):
            actual_size = target.stat().st_size
            row['status'] = 'Available' if row['size'] in (None, actual_size) else 'Size mismatch'
        filename = safe_filename(row['name'])
        folder = output/'files'/row['sha']
        safe_dir(folder)
        alias = folder/filename
        relative = alias.relative_to(output).as_posix()
        row['alias'] = 'files/'+row['sha']+'/'+quote(filename, safe='')
        if row['status'] == 'Available':
            current[relative] = link_asset(alias, target, previous.get(relative))
        row['type'] = row.get('format') or Path(filename).suffix.removeprefix('.').upper() or 'Other'
    if collect is not None:
        collect.extend(rows)
    index = output/'index.html'
    if index.is_symlink():
        raise ValueError(f'Refusing to replace a symlinked index: {index}')
    with tempfile.TemporaryDirectory(dir=output, prefix='.index-') as temporary:
        scratch = Path(temporary)/'index.html'
        scratch.write_text(render(rows, badges), encoding='utf-8')
        scratch.chmod(0o600)
        scratch.replace(index)
        state = Path(temporary)/'hardlinks.json'
        state.write_text(json.dumps(current, sort_keys=True), encoding='utf-8')
        state.chmod(0o600)
        state.replace(ledger)
    return index, len(rows), sum(r['status'] != 'Available' for r in rows)


def opt(values, all_label, labels=None):
    labels = labels or {}
    label = lambda v: labels.get(v, v)
    return f'<option value="">{escape(all_label)}</option>'+''.join(
        f'<option value="{escape(v)}">{escape(label(v))}</option>'
        for v in sorted(values, key=lambda v: label(v).casefold()))


def render(rows, badges, *, public=False, site=False):
    domains = set()
    events = set()
    types = set()
    body = []
    for r in rows:
        ev = r['events'] or ['Event not recorded']
        events.update(ev)
        host = urlsplit(r['page'] or r['url']).hostname or r.get('origin') or 'Source not verified'
        domains.add(host)
        types.add(r['type'])
        title = escape(r['name'])
        target = (r['url'] or r['page'] or r['archive']) if public else ''
        if public:
            title = f'<a href="{escape(target)}">{title}</a>'
        elif r['status'] == 'Available':
            title = f'<a class="local-file" href="{escape(r["alias"])}">{title}</a>'
        links = [f'<a href="{escape(url)}">{label}</a>' for label,url in (
            ('Publisher', r['page']), ('Source file' if r['page'] else 'Source', r['url']), ('Archived copy', r['archive']))
            if url and url != target]
        context = [escape(v) for v in (r['title'],r.get('creator'), r['notes']) if v and v != r['name']]
        license_label = {
            'arXiv distribution only': 'Reuse not cleared',
            'Public domain (U.S. Geological Survey)': 'Public domain (U.S.)',
        }.get(r['license'], r['license'])
        license_text = escape(license_label or 'Reuse rights not recorded')
        rights_detail = ''
        evidence = r.get('rights_evidence')
        if evidence and urlsplit(evidence).hostname == 'arxiv.org':
            # The abstract identifies the license for this paper version, not a grant to SOSO.
            license_text = f'<a href="{escape(evidence)}" title="License on the arXiv version page">{license_text}</a>'
        elif r.get('rights_note') or evidence:
            evidence_link = f' <a href="{escape(evidence)}">Source</a>' if evidence else ''
            rights_detail = ('<details class="rights-note"><summary>Rights evidence</summary>'
                             +escape(r.get('rights_note',''))+evidence_link+'</details>')
        reuse = ' · '.join(s for s in (license_text, escape(r['backup'])) if s)
        status = '' if public else f' data-status="{escape(r["status"])}"'
        cell = '' if public else f'<td data-label="Local status"><span class="status">{escape(r["status"])}</span></td>'
        years = escape('|'.join(r.get('years',[])))
        divisions = escape('|'.join(sorted({v[-1].upper() for v in ev if v.endswith(('-b','-c'))})))
        stable = escape(r.get('id',''))
        resource = escape(r.get('resource_id',r.get('id','')))
        body.append(
            f'<tr data-name="{escape(r["name"])}" data-event-label="{escape(", ".join(badges.get(v,v) for v in ev))}" data-event="{escape("|".join(ev))}" data-source="{escape(host)}" data-type="{escape(r["type"])}" '
            f'data-asset-id="{stable}" data-resource-id="{resource}" data-kind="{escape(r["kind"])}" data-year="{years}" data-division="{divisions}"{status}>'
            f'<td data-label="File"><strong>{title}</strong><div class="quiet">{" · ".join(context)}</div></td><td data-label="Event"><span>{escape(", ".join(badges.get(slug, slug) for slug in ev))}</span></td>'
            f'<td data-label="Source"><span class="host">{escape(host)}</span><div class="quiet">{" · ".join(links)}</div></td>'
            f'<td data-label="Collection &amp; rights"><span>{escape(r["kind"])} · {escape(r["type"])}</span><div class="quiet">{reuse}</div>{rights_detail}</td>' +
            cell + '</tr>')
    def select(id_, label, values, labels=None):
        return f'<select id="{id_}" aria-label="{label}">{opt(values, label, labels)}</select>'

    columns = (
        ('name','File','<input type="search" id="query" aria-label="Search assets" placeholder="Search names, titles, and notes">'),
        ('eventLabel','Event',select('event','Any event',events,badges)),
        ('source','Source',select('source','Any source',domains)),
        ('kind','Collection &amp; rights',select('kind','Any collection',{'Build','Research'})
             +select('type','Any file type',types)),
        ('status','Local status',select('status','Any status',{'Available','Missing','Size mismatch'})),
    )
    if public:
        columns = columns[:-1]
    col = '' if public else '<col class="col-status">'
    heading = ('<nav class="kicker" aria-label="Breadcrumb"><a href="../index.html">SOSO</a> › Asset Library</nav>'
               if site else '<p class="kicker">SOSO / LOCAL DEVELOPER TOOLS</p>')
    extra = ''
    if site:
        extra = '<div class="edition-filters">'+select('year','Any season',{y for row in rows for y in row.get('years',[])})+select('division','Any division',{'B','C'})+'</div>'
    if public:
        columns=[(name,'Resource' if name=='name' else label,control.replace('Search names, titles, and notes','Search names and titles')) for name,label,control in columns]
    style = re.sub(r'td\[data-label=.Local status[^\n]+', '', STYLE) if public else STYLE
    if site:
        style = '<link rel="stylesheet" href="../shared/reader-navigation.css">' + style
    headers = ''.join(
        '<th scope="col"'+(' aria-sort="ascending"' if id_ == 'name' else '')+'>'
        f'<button class="sort" data-sort="{id_}" type="button">{label}</button>{control}</th>'
        for id_,label,control in columns)
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width, initial-scale=1"><title>SOSO · Asset Library</title>'
            + style + '<main><header>'+heading+'<h1>Asset Library</h1>'
            +extra+'</header>'+
            f'<div class="table-tools"><p id="count" role="status">{len(rows):,} entries</p>'
            '<button type="button" id="reset">Clear filters</button></div><div class="table-wrap"><table>'
            '<colgroup><col class="col-file"><col class="col-event"><col class="col-source">'
            '<col class="col-rights">'+col+'</colgroup>'
            '<thead><tr>' + headers + '</tr></thead>'
            '<tbody>' + ''.join(body) + '</tbody></table></div></main>' + (SCRIPT.replace("'status',", '') if public else SCRIPT) + '</html>')


STYLE = '<style>\n' + Path(__file__).with_name('library.css').read_text() + '</style>'
SCRIPT = ('<script>\n' + (Path(__file__).parents[1]/'site/catalog/controls.js').read_text()
          + Path(__file__).with_name('library.js').read_text() + '</script>')
