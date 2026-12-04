#!/usr/bin/env python3
"""Static catalog, scoped web finish and package checks."""
from pathlib import Path
from html.parser import HTMLParser
import json,os,re,sys,tempfile,unittest
from soso.site import build_catalog as catalog, package_distributions as packages
from soso.site.event_registry import load as load_registry
REPO = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get('SO_PROJECT_ROOT', REPO/'build/candidates'))
class Links(HTMLParser):
 def __init__(self,text):
  super().__init__();self.links=[];self.heads=[];self.h1=[];self.table=False;self.current=None;self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a':self.links.append(a.get('href',''))
  if tag=='table':self.table=True
  if tag=='h1' or (tag=='th' and a.get('scope')=='col'):self.current=tag
 def handle_endtag(self,tag):
  if tag==self.current:self.current=None
 def handle_data(self,text):
  if self.current=='th':self.heads.append(text)
  if self.current=='h1':self.h1.append(text)
class DivisionGroups(HTMLParser):
 def __init__(self,text):
  super().__init__();self.groups=[];self.group=None;self.row=None;self.link=None;self.capture=None;self.buffer=[];self.in_body=False;self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='section' and 'data-catalog-division' in a:
   self.group={'year':a['data-year'],'division':a['data-catalog-division'],'id':a['id'],'headings':[],'headers':[],'rows':[],'heading_ids':[],'tables':[]};self.groups.append(self.group)
  if self.group is None:return
  if tag in ('h2','h3','h4'):self.capture='heading';self.buffer=[];self.group['heading_ids'].append(a.get('id'))
  if tag=='table':
   self.table={'label':a.get('aria-labelledby'),'rows':[]}
   self.group['tables'].append(self.table)
  if tag=='tbody':self.in_body=True
  if tag=='tr' and self.in_body:self.row={'event':'','links':[]}
  if tag=='th':self.capture='event' if a.get('scope')=='row' else 'header';self.buffer=[]
  if tag=='a' and self.row is not None and self.capture!='event':
   self.link={'href':a.get('href'),'label':'','aria':a.get('aria-label')};self.capture='link';self.buffer=[]
 def handle_data(self,text):
  if self.capture:self.buffer.append(text)
 def handle_endtag(self,tag):
  if self.group is None:return
  if tag in ['h2','h3','h4','th','a'] and self.capture and not (tag=='a' and self.capture=='event'):
   text=''.join(self.buffer).strip()
   if self.capture=='heading':self.group['headings'].append(text)
   elif self.capture=='header':self.group['headers'].append(text)
   elif self.capture=='event':self.row['event']=text
   elif self.capture=='link':self.link['label']=text;self.row['links'].append(self.link)
   self.capture=None;self.buffer=[]
  if tag=='tr' and self.row is not None:
   self.group['rows'].append(self.row);self.table['rows'].append(self.row);self.row=None
  if tag=='tbody':self.in_body=False
  if tag=='section':self.group=None

class DisplayText(HTMLParser):
 VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
 def __init__(self,text):super().__init__();self.stack=[];self.nodes=[];self.elements=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs)
  self.elements.append((tag,attrs))
  if tag not in self.VOID:self.stack.append((tag,attrs))
 def text_of(self,attrs):
  return ' '.join(''.join(text for stack,text in self.nodes if any(a is attrs for _,a in stack)).split())
 def handle_endtag(self,tag):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==tag:self.stack=self.stack[:i];break
 def handle_data(self,text):
  if self.stack and not any(tag in ['head','script','style'] for tag,_ in self.stack):self.nodes.append((self.stack.copy(),text))

class CatalogTests(unittest.TestCase):
 def test_edition_order_and_format_links(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder)
   event={'slug':'sample-b','year':'2027','name':'Sample B','path':'events/sample-b/2027','documents':{'study':{'interactive':'web/index.html','pdf':'study.pdf'},'build':{'pdf':'build.pdf'},'exam':{'pdf':'exam.pdf'}}}
   for editions in event['documents'].values():
    for filename in editions.values():
     path=root/event['path']/filename;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('')
   page=DisplayText(catalog.catalog(root,[event]))
   labels=[page.text_of(attrs) for _,attrs in page.elements if 'resource-format' in attrs.get('class','').split()]
   self.assertEqual(labels,['Interactive','PDF','Interactive','PDF','PDF'])
   for web in (False,True):
    landing=DisplayText(catalog.event_landing(root,event,web))
    actions=[(landing.text_of(attrs),attrs['href']) for tag,attrs in landing.elements
             if tag=='a' and 'edition-action' in attrs.get('class','').split()]
    source=event['path']+('/web/index.html' if web else '/index.html')
    expected=[(label,catalog.href(source,event['path']+'/'+filename)) for label,filename in
              [('Interactive','web/index.html'),('PDF','study.pdf'),('PDF','build.pdf'),('PDF','exam.pdf')]]
    self.assertEqual(actions,expected)
 def test_online_headers_link_to_source_without_changing_offline_navigation(self):
  event={'slug':'sample-b','year':'2027','name':'Sample B','path':'events/sample-b/2027'}
  sample='<html><head></head><body><header class="topbar"></header></body></html>'
  for html in (catalog.catalog(ROOT,[event]),catalog.event_landing(ROOT,event),
               catalog.normalise_page(ROOT,event,'web/study-guide.html',sample),
               catalog.normalise_page(ROOT,event,'web/interactives/model.html',sample)):
   page=DisplayText(html)
   anchors=[(attrs,page.text_of(attrs)) for tag,attrs in page.elements
            if tag=='a' and attrs.get('href')=='https://github.com/greghogan/soso']
   self.assertEqual(len(anchors),1)
   attrs,label=anchors[0]
   self.assertEqual(label,'Source on GitHub')
   self.assertTrue(any(tag=='svg' and svg.get('aria-hidden')=='true' for tag,svg in page.elements))
   self.assertTrue(any(any(a is attrs for _,a in stack) and any(t=='header' for t,_ in stack)
                       and not any(t=='nav' for t,_ in stack) for stack,_ in page.nodes))
   self.assertNotIn(attrs['href'],Links(catalog.portable_navigation(html)).links)
  with_controls=sample.replace('</header>','<button>Contents</button></header>')
  first=catalog.normalise_page(ROOT,event,'web/study-guide.html',with_controls)
  self.assertLess(first.index('<button>Contents</button>'),first.index('class="site-source"'))
  self.assertEqual(first,catalog.normalise_page(ROOT,event,'web/study-guide.html',first))
 def test_catalog_branding_and_portable_license_links(self):
  entries=catalog.discover(ROOT)
  page=catalog.catalog(ROOT,entries)
  self.assertIn('SOSO · Science Olympiad Study Omnibrary',page)
  self.assertNotIn('Greg Hogan and the soso contributors',page)
  self.assertNotIn('Not affiliated with or endorsed by Science Olympiad.',page)
  self.assertNotIn('Start with understanding.',page)
  self.assertNotIn('Learn. Explore. Compete.',page)
  self.assertNotIn('Build understanding with study guides',page)
  years={e['year'] for e in entries}
  self.assertEqual(Links(page).h1,[next(iter(years)) if len(years)==1 else 'Science Olympiad Study Omnibrary'])
  rendered=DisplayText(page)
  footer,= [attrs for tag,attrs in rendered.elements if tag=='footer']
  self.assertIn('Content: CC BY 4.0 · Code: Apache 2.0',rendered.text_of(footer))
  self.assertIn('LICENSE.md',Links(page).links)
  self.assertFalse(any(link.startswith('/') for link in Links(page).links))
  for event in catalog.discover(ROOT):
   for web,prefix in [(False,'../../../'),(True,'../../../../')]:
    self.assertNotIn(prefix+'LICENSE.md',Links(catalog.event_landing(ROOT,event,web)).links)
 @unittest.skipUnless(catalog.discover(ROOT), "Integration check: set SO_PROJECT_ROOT to a generated candidate tree")
 def test_current_catalog_complete_and_year_first(self):
  events=catalog.discover(ROOT)
  report_path=ROOT/'build-report.json'
  report=json.loads(report_path.read_text()) if report_path.is_file() else {}
  selected=report.get('selection',{})
  seasons=report.get('build_years') or ([report['build_year']] if report.get('build_year') else [])
  registered=[e for e in load_registry(REPO) if (not seasons or int(e['year']) in seasons)
              and (not selected.get('events') or e['slug'] in selected['events'])
              and (not selected.get('division') or e['division']==selected['division'])
              and (not selected.get('exam') or 'exam' in e.get('documents',{}))]
  self.assertEqual({e['path'] for e in events},{e['path'] for e in registered})
  outputs=catalog.generated(ROOT);page=Links(outputs['index.html'])
  years=sorted({str(e['year']) for e in registered},key=int,reverse=True)
  self.assertTrue(page.table)
  if len(years)==1:
   self.assertIn('<main id="main"><div class="catalog-heading"',outputs['index.html'])
  self.assertNotIn('data-feature=',outputs['index.html'])
  expected_pairs=[(y,d) for y in years for d in sorted({e['division'] for e in events if e['year']==y})]
  groups=DivisionGroups(outputs['index.html']).groups
  self.assertEqual([(g['year'],g['division']) for g in groups],expected_pairs)
  self.assertNotIn('>All</button>',outputs['index.html'])
  self.assertNotIn('<select',outputs['index.html'])
  self.assertEqual(page.heads,['Event','Study guide','Build guide','Exam reference']*sum(len(g['tables']) for g in groups))
  for group in groups:
   division_events=[e for e in events if (e['year'],e['division'])==(group['year'],group['division'])]
   official=sorted(e['name'] for e in division_events if not e.get('trial'))
   trials=sorted(e['name'] for e in division_events if e.get('trial'))
   self.assertEqual([[r['event'] for r in t['rows']] for t in group['tables']],
                    [names for names in (official,trials) if names])
   self.assertEqual('Trial events' in group['headings'],bool(trials))
  expected=[]
  for event in registered:
   for editions in event.get('documents',{}).values():
    for name in editions.values():
     target=event['path']+'/'+name
     self.assertTrue((ROOT/target).is_file(),'Missing registered document: '+target)
     expected.append(target)
  self.assertEqual(sorted(x for x in page.links if x.startswith('events/') and x not in [e['path']+'/index.html' for e in events]),sorted(expected))
  for event in events:
   landing=outputs[event['path']+'/index.html'];parsed=Links(landing)
   self.assertEqual(parsed.h1,[event['year']+' '+event['name']])
   self.assertNotRegex(landing,r'(?i)unchanged|revision|[0-9]+ pages|open the offline')
   if any('interactive' in ed for ed in event.get('documents',{}).values()):self.assertIn('>Interactive</a>',landing)
   if 'exam' in event.get('documents',{}):self.assertIn('<h2>Exam reference</h2>',landing)
  for name,text in outputs.items():
   self.assertEqual((ROOT/name).read_bytes(),catalog.as_bytes(text),'Regeneration is not idempotent: '+name)
 def test_discovery_ignores_unbuilt_and_handles_new_year(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);(root/'events/future-b/2028').mkdir(parents=True);(root/'events/future-b/2028/README.md').write_text('Not built')
   self.assertEqual(catalog.discover(root),[])
   (root/'events/future-b/2028/web').mkdir();(root/'events/future-b/2028/web/index.html').write_text('<h1>Built</h1>')
   events=catalog.discover(root);self.assertEqual([(e['year'],e['name']) for e in events],[('2028','Future B')])
   page=Links(catalog.catalog(root,events));self.assertIn('events/future-b/2028/web/index.html',page.links)
 def test_division_sections_direct_resources_and_year_anchors(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder)
   fixtures={
    'events/beta-b/2028':['study-guide.pdf','build-guide.pdf'],
    'events/alpha-b/2028':['web/index.html'],
    'events/old-b/2026':['exam-reference.pdf','study-guide.pdf','web/index.html'],
    'events/older-b/2025':['build-guide.pdf'],
    'events/only-c/2028':['study-guide.pdf'],
    'events/not-built-b/2029':['README.md']}
   for base,names in fixtures.items():
    for name in names:
     path=root/base/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('Temporary discovery fixture')
   entries=catalog.discover(root)
   # Reverse input to prove grouping/default expansion does not rely on caller order.
   text=catalog.catalog(root,list(reversed(entries)));groups=DivisionGroups(text).groups
   self.assertEqual([(g['year'],g['division'],g['id']) for g in groups],[
    ('2028','B','year-2028-b'),('2028','C','year-2028-c'),('2026','B','year-2026-b'),('2025','B','year-2025-b')])
   self.assertIn('id="year-2028"',text)
   self.assertNotIn('2029',text)
   self.assertEqual(groups[1]['headings'],['Division C'])
   self.assertEqual([[r['event'] for r in g['rows']] for g in groups],[['Alpha B','Beta B'],['Only C'],['Old B'],['Older B']])
   for group in groups:
    self.assertEqual(group['headers'],['Event','Study guide','Build guide','Exam reference'])
    self.assertEqual([t['label'] for t in group['tables']],group['heading_ids'])
    for row in group['rows']:
     for link in row['links']:
      self.assertTrue((root/link['href']).is_file(),link)
      self.assertTrue(link['aria'].startswith(group['year']+' '+row['event']+' — '))
      self.assertTrue(link['aria'].endswith(link['label']))
      self.assertTrue(link['href'].endswith(('.pdf','/web/index.html')))
   self.assertEqual([l['label'] for l in groups[0]['rows'][0]['links']],['Study guide Interactive'])
   self.assertEqual([l['label'] for l in groups[0]['rows'][1]['links']],['Study guide PDF','Build guide PDF'])
   self.assertEqual([l['label'] for l in groups[2]['rows'][0]['links']],['Study guide Interactive','Study guide PDF','Exam reference PDF'])
   self.assertEqual([l['label'] for l in groups[3]['rows'][0]['links']],['Build guide PDF'])
 def test_unavailable_guides_preserve_slots_without_links(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);path=root/'events/example-b/2027/study-guide.pdf'
   path.parent.mkdir(parents=True);path.write_text('fixture')
   html=catalog.catalog(root,catalog.discover(root))
   page=DisplayText(html)
   slots=[page.text_of(attrs) for _,attrs in page.elements if 'resource-title' in attrs.get('class','').split()]
   formats=[page.text_of(attrs) for _,attrs in page.elements if 'resource-format' in attrs.get('class','').split()]
   self.assertEqual(list(zip(slots,formats)),[
    ('Study guide','Interactive'),('Study guide','PDF'),
    ('Build guide','Interactive'),('Build guide','PDF'),('Exam reference','PDF')])
   disabled=[(tag,page.text_of(attrs)) for tag,attrs in page.elements if attrs.get('aria-disabled')=='true']
   self.assertEqual(len(disabled),4)
   for tag,label in disabled:
    self.assertNotEqual(tag,'a')
    self.assertIn('not available',label.lower())
   headers=[page.text_of(attrs) for tag,attrs in page.elements if tag=='th' and attrs.get('scope')=='col']
   self.assertEqual(headers,['Event','Study guide','Build guide','Exam reference'])
   self.assertEqual([link for link in Links(html).links if link.startswith('events/') and not link.endswith('/2027/index.html')],
                    ['events/example-b/2027/study-guide.pdf'])
 def test_empty_catalog_does_not_invent_years_or_documents(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);text=catalog.catalog(root,catalog.discover(root))
   self.assertEqual(DivisionGroups(text).groups,[])
   self.assertFalse(any(link.startswith('events/') for link in Links(text).links))
 def test_single_season_heading_puts_grades_inside_division_buttons(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder)
   for division in ('b','c'):
    pdf=root/f'events/example-{division}/2027/study-guide.pdf'
    pdf.parent.mkdir(parents=True);pdf.touch()
   page=DisplayText(catalog.catalog(root,catalog.discover(root)))
   self.assertEqual([page.text_of(attrs) for tag,attrs in page.elements if tag=='h1'],['2027'])
   self.assertEqual([page.text_of(attrs) for tag,attrs in page.elements if tag=='button'],
                    ['Division B (grades 6–9)','Division C (grades 9–12)'])
   self.assertEqual([attrs['aria-controls'] for tag,attrs in page.elements if tag=='button'],
                    ['year-2027-b','year-2027-c'])
   status, = [attrs for _,attrs in page.elements if attrs.get('id')=='event-count']
   self.assertEqual(status['role'],'status')
   self.assertIn('visually-hidden',status['class'].split())
 @unittest.skipUnless(catalog.discover(ROOT), "Integration check: set SO_PROJECT_ROOT to a generated candidate tree")
 def test_scoped_web_finish_preserves_controls(self):
  for event in catalog.discover(ROOT):
   base=ROOT/event['path']
   for path in (base/'web').rglob('*.html'):
    text=path.read_text()
    again=catalog.normalise_page(ROOT,event,path.relative_to(base).as_posix(),text)
    self.assertEqual(text,again)
    self.assertEqual(re.findall(r'\bid="([^"]+)"',text),re.findall(r'\bid="([^"]+)"',again))
 @unittest.skipUnless(catalog.discover(ROOT), "Integration check: set SO_PROJECT_ROOT to a generated candidate tree")
 def test_interactive_breadcrumbs_and_display_labels(self):
  for event in catalog.discover(ROOT):
   base=ROOT/event['path']
   for page in [base/'index.html',*(base/'web').rglob('*.html')]:
    parsed=DisplayText(page.read_text())
    source=page.relative_to(ROOT).as_posix()
    home=catalog.href(source,'index.html')
    crumbs=[]
    for stack,_ in parsed.nodes:
     if not any(tag=='nav' and a.get('aria-label')=='Breadcrumb' for tag,a in stack):continue
     tag,attrs=stack[-1]
     if tag=='a':
      self.assertTrue(any(tag=='header' for tag,_ in stack))
      crumbs.append((parsed.text_of(attrs),attrs['href']))
    self.assertEqual(crumbs,[('SOSO',home),(event['year'],home+'#year-'+event['year']),
                             (event['name'],catalog.href(source,event['path']+'/index.html'))],str(page))
    for stack,text in parsed.nodes:
     tag,attrs=stack[-1]
     if page.name=='index.html' and page.parent==base:continue
     if tag=='h1' or 'eyebrow' in attrs.get('class','').split() or 'edition' in attrs.get('class','').split():
      self.assertNotIn(event['year'],text,(page,tag,text))
 @unittest.skipUnless(catalog.discover(ROOT), "Integration check requires generated site")
 def test_reader_navigation_and_model_prominence(self):
  for event in catalog.discover(ROOT):
   base=ROOT/event['path']
   for page in (base/'web').rglob('*.html'):
    text=page.read_text();self.assertIn('data-soso-home',text)
    self.assertNotIn('aria-label="Companion guides"',text)
    self.assertNotIn('id="guide-return-nav"',text)
   if event.get('models'):
    landing=catalog.event_landing(ROOT,event)
    for model in event['models']:
     self.assertIn(catalog.href(event['path']+'/index.html',event['path']+'/'+model['path']),Links(landing).links)
 def test_thermodynamics_guides_keep_models_prominent(self):
  # This is a renderer-specific convention, not a requirement of model metadata.
  event=next((e for e in catalog.discover(ROOT) if e['path']=='events/thermodynamics-b/2027'),None)
  if event is None:self.skipTest('Thermodynamics B 2027 is outside the built season')
  for kind in ('study','build'):
   text=(ROOT/event['path']/event['documents'][kind]['interactive']).read_text()
   page=DisplayText(text)
   links=[page.text_of(attrs) for tag,attrs in page.elements if tag=='a' and attrs.get('href')=='#explorers']
   self.assertIn('Explore the models',links)
   ids=[attrs.get('id') for _,attrs in page.elements]
   first_chapter=next(i for i,value in enumerate(ids) if value and value.startswith('chapter-'))
   self.assertLess(ids.index('explorers'),first_chapter)
 def test_generated_thermodynamics_has_no_old_blanket_lid_ban(self):
  pages=list((ROOT/'events/thermodynamics-b/2027/web').rglob('*.html'))
  if not pages:self.skipTest('Thermodynamics B 2027 is outside the built season')
  banned=('post-setup adjustments are not part of the allowed procedure','a lid opened or a latch reset','without moving or adjusting the device','Do not assume a movable greenhouse lid is legal','only cup insertion and removal are allowed')
  for page in pages:
   text=page.read_text()
   for phrase in banned:self.assertNotIn(phrase,text,str(page))
 def test_display_finish_preserves_scientific_dates_citations_and_metadata(self):
  event={'slug':'solar-system-b','year':'2099','name':'Solar System B','path':'events/solar-system-b/2099'}
  title='<title>Solar System B 2099: sources checked 2099</title>'
  source='<p class="source-title">Science Olympiad 2099 Division B Rules</p>'
  science='<p id="launch-2099">A mission launches in 2099; use the official 2099 rules.</p>'
  link='<a href="science-2099.html#launch-2099" data-label="Solar System B 2099">Flight in 2099</a>'
  raw='<html><head>'+title+'<meta content="2099" name="edition"></head><body><header class="topbar"><a class="brand" href="#introduction">Solar System B</a><span class="edition">2099 · Illustrated study guide</span></header><section class="hero" id="introduction"><h1>2099 Solar System B</h1></section><article class="lesson" id="foundation-1"><p class="deck">2099 • A visual investigation</p></article>'+science+source+link+'<h2>The 2099 flyby</h2><footer class="footer">Solar System B · 2099. Independent material.</footer><footer>Rule basis: 2099 manual.</footer></body></html>'
  result=catalog.normalise_page(ROOT,event,'web/index.html',raw)
  for preserved in [title,source,science,link,'<meta content="2099" name="edition">','<h2>The 2099 flyby</h2>','<footer>Rule basis: 2099 manual.</footer>']:
   self.assertIn(preserved,result)
  self.assertIn('href="../../../../index.html#year-2099">2099</a>',result)
  self.assertIn('href="../index.html">Solar System B</a>',result)
  self.assertIn('<h1>Solar System B</h1>',result)
  self.assertIn('<p class="deck">A visual investigation</p>',result)
  self.assertNotIn('Independent material.',result)
  self.assertNotIn('Greg Hogan and the soso contributors',result)
  self.assertEqual(result,catalog.normalise_page(ROOT,event,'web/index.html',result))
 def test_nested_reader_keeps_body_attributes_and_places_the_year_in_the_breadcrumb(self):
  event={'slug':'example-b','year':'2027','name':'Example B','path':'events/example-b/2027'}
  raw=('<html><head></head><body data-event="Example B"><main>'
       '<p class="edition">Example B · 2027</p><h1>Timed practice</h1>'
       '<p>Rules checked in 2027.</p></main></body></html>')
  result=catalog.normalise_page(ROOT,event,'web/interactives/example.html',raw)
  self.assertIn('<body data-event="Example B"><header class="model-header">',result)
  self.assertIn('aria-label="Breadcrumb"',result)
  self.assertIn('<p class="edition">Example B</p>',result)
  self.assertIn('<p>Rules checked in 2027.</p>',result)
  self.assertEqual(result,catalog.normalise_page(ROOT,event,'web/interactives/example.html',result))
 def test_preserve_content_without_publication_footer(self):
  event={'slug':'example-b','year':'2027','name':'Example B','path':'events/example-b/2027'}
  for note in ('', '<footer><a href="#science">Model assumptions</a></footer>'):
   main='<main><p id="science">A credited model.</p>'+note+'</main>'
   old_notice=' <span class="affiliation-notice">Not affiliated with or endorsed by Science Olympiad.</span>'
   raw='<html><head></head><body><header></header>'+main.replace('</footer>', old_notice+'</footer>')+'</body></html>'
   result=catalog.normalise_page(ROOT,event,'web/interactives/example.html',raw)
   self.assertEqual(result.count(main),1)
   self.assertNotIn('Greg Hogan and the soso contributors',result)
   self.assertEqual(result,catalog.normalise_page(ROOT,event,'web/interactives/example.html',result))
 @unittest.skipUnless(catalog.discover(ROOT), "Integration check: set SO_PROJECT_ROOT to a generated candidate tree")
 def test_runtime_archives_have_current_pdfs_and_no_broken_local_files(self):
  for event in catalog.discover(ROOT):
   files=packages.runtime(ROOT,event)
   for name,data in packages.license_files(ROOT).items():self.assertEqual(files[name],data)
   self.assertIn('LICENSE.md',Links(files['index.html'].decode()).links)
   self.assertIn('index.html',files)
   for editions in catalog.editions(ROOT,event).values():
    if 'pdf' in editions:
     name=editions['pdf']
     self.assertEqual(files[name],(ROOT/event['path']/name).read_bytes())
   for name,data in files.items():
    if name.endswith('.html'):
     page=Links(data.decode())
     self.assertIn('https://greghogan.github.io/soso/',page.links)
     self.assertIn('https://greghogan.github.io/soso/#year-'+event['year'],page.links)
     self.assertEqual('LICENSE.md' in page.links,name=='index.html')
     for link in page.links:
      if re.match(r'[a-z]+:|#',link):continue
      local=link.partition('#')[0]
      if local:self.assertIn(os.path.normpath(str(Path(name).parent/local)),files,(name,link))
   archive=packages.zipped(files)
   self.assertEqual(archive,packages.zipped(files))
   with tempfile.TemporaryDirectory() as directory:
    out=Path(directory)/'event.zip';out.write_bytes(archive);self.assertEqual(packages.verify(out),len(files)-1)
if __name__=='__main__':unittest.main(verbosity=2)

