"""Generate the reader catalog, event landing pages, and web-only header finish."""
from pathlib import Path
from html.parser import HTMLParser
from . import print_lab, visuals, markup
import argparse,html,os,re,hashlib,json
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[2]
PDFS=[("study-guide.pdf","Study PDF"),("build-guide.pdf","Build PDF"),("exam-reference.pdf","Exam reference")]
def esc(text):return html.escape(str(text),quote=True)

def discover(root, registry_root=None, *, year=None):
 result=[]
 metadata={}
 source=Path(registry_root) if registry_root is not None else Path(root)
 if (source/'manifests/events.json').is_file():
  from .event_registry import load
  metadata={e['path']:e for e in load(source)}
 elif (Path(root)/'catalog-data.json').is_file():
  metadata={e['path']:e for e in json.loads((Path(root)/'catalog-data.json').read_text())['events']}
 for folder in (Path(root)/"events").glob("*/*"):
  if year is not None and folder.name != str(year):
   continue
  if folder.is_dir() and not folder.is_symlink() and re.fullmatch(r"\d{4}",folder.name):
   if folder.relative_to(root).as_posix() in metadata or (folder/"web/index.html").is_file() or any((folder/name).is_file() for name,_ in PDFS):
    record=metadata.get(folder.relative_to(root).as_posix(),{})
    result.append({**record,"division":record.get("division",folder.parent.name.rsplit("-",1)[-1].upper()),"slug":folder.parent.name,"year":folder.name,"name":record.get("name",folder.parent.name.replace("-"," ").title()),"path":folder.relative_to(root).as_posix()})
 return sorted(result,key=lambda e:(-int(e["year"]),e["name"]))
from .seasons import SeasonContext
from .navigation import CatalogLinks, SOURCE_URL, pdf_labels
# Primer Octicons mark-github-16 (MIT); see the third-party notices.
SOURCE_LINK=(
 '<a class="site-source" href="'+SOURCE_URL+'">'
 '<svg aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><path d="M6.766 11.328c-2.063-.25-3.516-1.734-3.516-3.656 0-.781.281-1.625.75-2.188-.203-.515-.172-1.609.063-2.062.625-.078 1.468.25 1.968.703.594-.187 1.219-.281 1.985-.281.765 0 1.39.094 1.953.265.484-.437 1.344-.765 1.969-.687.218.422.25 1.515.046 2.047.5.593.766 1.39.766 2.203 0 1.922-1.453 3.375-3.547 3.64.531.344.89 1.094.89 1.954v1.625c0 .468.391.734.86.547C13.781 14.359 16 11.53 16 8.03 16 3.61 12.406 0 7.984 0 3.563 0 0 3.61 0 8.031a7.88 7.88 0 0 0 5.172 7.422c.422.156.828-.125.828-.547v-1.25c-.219.094-.5.156-.75.156-1.031 0-1.64-.562-2.078-1.609-.172-.422-.36-.672-.719-.719-.187-.015-.25-.093-.25-.187 0-.188.313-.328.625-.328.453 0 .844.281 1.25.86.313.452.64.655 1.031.655s.641-.14 1-.5c.266-.265.47-.5.657-.656"/></svg>'
 '<span>Source on GitHub</span></a>')
from .navigation import portable_navigation as portable_navigation, href

def shell(title,body,css,nav,*,license_link=False):
 footer='<footer class="site-license"><span>Content: CC BY 4.0 · Code: Apache 2.0</span><a href="LICENSE.md">License</a></footer>' if license_link else ''
 return '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Independent Science Olympiad study guides, interactive explorations, and exam references. Learn the ideas, test your understanding, and prepare for your event."><title>'+esc(title)+'</title><link rel="stylesheet" href="'+esc(css)+'"></head><body class="reader-catalog"><a class="skip-link" href="#main">Skip to content</a><div class="reader-shell"><header class="site-header">'+nav+'</header><main id="main">'+body+'</main>'+footer+'</div></body></html>\n'
DOCUMENTS=[('study','Study guide','Concepts, worked examples and practice.'),('build','Build guide','Design choices, measurements and testing.'),('exam','Exam reference','A compact reference for quick lookup.')]
def editions(root,event):
 if 'documents' in event:return event['documents']
 # Compatibility for generated snapshots without source metadata.
 base=Path(root)/event['path']
 return {'study':{'pdf':'study-guide.pdf','interactive':'web/study-guide.html' if (base/'web/study-guide.html').is_file() else 'web/index.html'},'build':{'pdf':'build-guide.pdf','interactive':'web/build-guide.html'},'exam':{'pdf':'exam-reference.pdf'}}
CATALOG_CONTROLS = ''.join((visuals.ASSETS/name).read_text() for name in ('controls.js','filter.js'))
DIVISION_GRADES={'B':'6–9','C':'9–12'}
def catalog(root,entries,default_year=None):
 def event_rows(events,year):
  rows=[]
  for event in sorted(events,key=lambda e:e['name']):
   documents=editions(root,event)
   cells=[]
   for kind,group,_ in DOCUMENTS:
    resources=[(documents.get(kind,{}).get(fmt),label) for fmt,label in [('interactive','Interactive'),('pdf','PDF')] if kind!='exam' or fmt=='pdf']
    links=[]
    for name,label in resources:
     target=event['path']+'/'+name if name else ''
     description=year+' '+event['name']+' — '+group+' '+label
     button='<span class="resource-title">'+esc(group)+'</span> <span class="resource-format">'+label+'</span>'
     if target and (Path(root)/target).is_file():
      links.append('<a href="'+esc(quote(target,safe='/.-'))+'" aria-label="'+esc(description)+'">'+button+'</a>')
     else:
      links.append('<span class="resource-unavailable" aria-disabled="true" title="Not available">'+button+'<span class="visually-hidden"> ('+esc(group)+' not available)</span></span>')
    cells.append('<td><span class="mobile-guide-label" aria-hidden="true">'+group+'</span><div class="resource-links">'+''.join(links)+'</div></td>')
   topics=' data-topics="'+visuals.topic_index(root,event)+'"' if controls else ''
   rows.append('<tr'+topics+'><th scope="row" class="event-name">'+'<a href="'+esc(event['path']+'/index.html')+'">'+esc(event['name'])+'</a></th>'+''.join(cells)+'</tr>')
  return ''.join(rows)
 def event_table(events,year,heading):
  headers=''.join('<th scope="col"><span class="visually-hidden">'+label+'</span></th>'
                  for label in ['Event',*(title for _,title,_ in DOCUMENTS)])
  return ('<table class="event-table" aria-labelledby="'+heading+'"><thead><tr>'+headers
          +'</tr></thead><tbody>'+event_rows(events,year)+'</tbody></table>')
 entries=[{**e,'division':e.get('division',e['slug'].rsplit('-',1)[-1].upper())} for e in entries]
 entries=[e for e in entries if e['division'] in DIVISION_GRADES]
 context=SeasonContext.from_events(entries,default_year)
 years=context.years
 divisions=sorted({e['division'] for e in entries})
 single_season=len(years)==1
 controls=bool(years)
 division_tag='h2' if single_season else 'h3'
 trial_tag='h3' if single_season else 'h4'
 sections=[]
 for year in years:
  groups=[]
  for division in divisions:
   events=[e for e in entries if e['year']==year and e['division']==division]
   if not events:continue
   target='year-'+year+'-'+division.lower()
   heading='heading-'+target
   official=[e for e in events if not e.get('trial')]
   trials=[e for e in events if e.get('trial')]
   group=('<section class="catalog-division" id="'+target+'" data-catalog-division="'+esc(division)
          +'" data-year="'+year+'" aria-labelledby="'+heading+'"><'+division_tag
          +' class="catalog-division-heading" id="'+heading+'">Division '+esc(division)+'</'+division_tag+'>')
   if official:
    group+=event_table(official,year,heading)
   if trials:
    trial_heading=heading+'-trials'
    group+=('<'+trial_tag+' class="catalog-trials" id="'+trial_heading+'">Trial events</'+trial_tag+'>'
            +event_table(trials,year,trial_heading))
   groups.append(group+'</section>')
  if single_season:
   sections.append('<section class="catalog-year" aria-labelledby="heading-year-'+year+'">'+''.join(groups)+'</section>')
  else:
   sections.append('<section class="catalog-year" id="year-'+year+'" aria-labelledby="heading-year-'+year+'"><h2 id="heading-year-'+year+'">'+year+'</h2>'+''.join(groups)+'</section>')
 if single_season:
  year=years[0]
  body='<div class="catalog-heading" id="year-'+year+'"><h1 id="heading-year-'+year+'">'+year+'</h1>'
 elif years:
  primary=context.primary
  seasons=''.join(f'<a href="#year-{y}" data-season="{y}">{y}</a>' for y in years)
  body=('<h1 class="visually-hidden">Science Olympiad Study Omnibrary</h1>'
        '<div class="catalog-heading"><nav class="catalog-seasons" aria-label="Competition year" '
        f'data-default-year="{primary}">{seasons}</nav>')
 else:
  body='<h1 class="visually-hidden">Science Olympiad Study Omnibrary</h1>'
 if controls:
  buttons=''
  for d in divisions:
   targets=' '.join('year-'+y+'-'+d.lower() for y in years if any(
       e['year']==y and e['division']==d for e in entries))
   buttons+=('<button type="button" data-division="'+d+'" aria-controls="'+targets
             +'" aria-pressed="false">Division '+d+' <span class="catalog-division-grades">(grades '
             +DIVISION_GRADES[d]+')</span></button>')
  body+='<div class="catalog-filters" role="group" aria-label="Choose a division" hidden>'+buttons+'</div>'
  body+=('<label class="catalog-search" hidden><span class="visually-hidden">Search events and lesson titles</span>'
         '<input id="topic-search" type="search" placeholder="Event or lesson"></label>')
 if years:body+='</div>'
 if controls:body+='<p id="event-count" class="visually-hidden" role="status"></p>'
 body+=''.join(sections)
 if controls:body+='<script>'+CATALOG_CONTROLS+'</script>'
 home='<a class="site-identity" href="index.html" aria-label="SOSO home"><span class="wordmark">so<span>so</span></span><span class="site-name">Science Olympiad<br>Study Omnibrary</span></a>'
 return shell("SOSO · Science Olympiad Study Omnibrary",body,"shared/reader-navigation.css",home+SOURCE_LINK,license_link=True)
def site_nav(source,event):
 links=CatalogLinks.local(source)
 home=links.home
 year=event['year']
 event_page=event['path']+'/index.html'
 current=' aria-current="page"' if source==event_page else ''
 return (
  '<nav class="soso-nav" aria-label="Breadcrumb"><ol>'
  '<li><a class="soso-home" data-soso-home href="'+esc(home)+'">SOSO</a></li>'
  '<li><span aria-hidden="true">›</span><a data-soso-year="'+esc(year)+'" href="'+esc(links.year(year))+'">'+esc(year)+'</a></li>'
  '<li><span aria-hidden="true">›</span><a href="'+esc(href(source,event_page))+'"'+current+'>'+esc(event['name'])+'</a></li>'
  '</ol></nav>')
def model_cards(event,source):
 cards=[]
 for model in event.get('models',[]):
  path,sep,anchor=model['path'].partition('#')
  target=href(source,event['path']+'/'+path)+sep+anchor
  cards.append('<a href="'+esc(target)+'"><strong>'+esc(model['title'])+'</strong><span>'+esc(model.get('description',''))+'</span></a>')
 heading=esc(event.get("model_heading","Explore the models"))
 return '<section class="model-panel"><h2>'+heading+'</h2><div class="model-cards">'+''.join(cards)+'</div></section>' if cards else ''
def event_landing(root,event,web=False,*,license_link=False):
 base=Path(root)/event['path'];source=event['path']+('/web/index.html' if web else '/index.html')
 heading=event['year']+' '+event['name']
 labels=[]
 if (division:=event.get('division')) and not event['name'].endswith(' '+division):
  labels.append('Division '+division)
 if event.get('trial'):
  labels.append('Trial event')
 eyebrow='<p class="eyebrow">'+esc(' · '.join(labels))+'</p>' if labels else ''
 body=('<header class="page-heading">'+eyebrow
       +'<h1>'+esc(event['name'] if web else heading)+'</h1></header>')
 cards=[]
 for kind,title,description in DOCUMENTS:
  links=[]
  for fmt,label in [('interactive','Interactive'),('pdf','PDF')]:
   filename=editions(root,event).get(kind,{}).get(fmt)
   if filename and (base/filename).is_file():links.append('<a class="edition-action edition-'+fmt+'" href="'+esc(href(source,event['path']+'/'+filename))+'">'+label+'</a>')
  if links:cards.append('<section class="event-guide"><h2>'+title+'</h2><p>'+description+'</p><div class="edition-actions">'+''.join(links)+'</div></section>')
 body+='<div class="event-guides">'+''.join(cards)+'</div>'
 if target := companion_pdf(root,event):
  body+='<section class="event-guide"><h2>Shared specimen binder</h2><p>Use the shared specimen sheets with the Division C exam reference above.</p><div class="edition-actions"><a class="edition-action edition-pdf" href="'+esc(href(source,target))+'">Shared binder · PDF</a></div></section>'
 extras=[]
 for name,text in visuals.guide_pages(root,event):
  for anchor,title,description in [
    ('orbit-lab','Kepler’s orbit lab','Change the orbit’s shape and compare the areas swept out in equal times.'),
    ('field-comparison','Compare photographs','Test which features distinguish two specimens and when the evidence falls short.')]:
   if 'id="'+anchor+'"' in text:extras.append(dict(path=name+'#'+anchor,title=title,description=description))
 body+=model_cards({**event,'models':extras+event.get('models',[])},source)
 return shell(heading,body,'navigation.css' if web else '../../../shared/reader-navigation.css',site_nav(source,event)+SOURCE_LINK,license_link=license_link)
def companion_pdf(root,event):
 if companion:=event.get('reference_companion'):
  peer=next((e for e in discover(root) if e['slug']==companion and e['year']==event['year']),None)
  if peer and (pdf:=editions(root,peer).get('exam',{}).get('pdf')):
   target=peer['path']+'/'+pdf
   if (Path(root)/target).is_file():return target

def reader_labels(event,text):
 """Edit only known display text nodes, preserving science, attributes and metadata."""
 year=event['year'];name=event['name'];heading=year+' '+name
 division=event.get('division')
 if division and name.endswith(' '+division):
  tree=markup.Markup(text,("header","span","p"))
  head=tree.find("header","topbar")
  if head:
   labels={'Division '+division,year+' · Division '+division}
   text=tree.edit([(n.start,n.end,'') for n in tree.nodes
                   if n.end and head.content<=n.start<n.end<=head.closing
                   and n.tag in ('span','p') and n.has('edition')
                   and text[n.content:n.closing].strip() in labels])
 class Labels(HTMLParser):
  VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
  def __init__(self):
   super().__init__(convert_charrefs=False);self.stack=[];self.changes=[]
   self.lines=[0]
   for match in re.finditer('\n',text):self.lines.append(match.end())
  def handle_starttag(self,tag,attrs):
   if tag not in self.VOID:self.stack.append((tag,dict(attrs)))
  def handle_startendtag(self,tag,attrs):pass
  def handle_endtag(self,tag):
   for i in range(len(self.stack)-1,-1,-1):
    if self.stack[i][0]==tag:self.stack=self.stack[:i];break
  def handle_data(self,data):
   if not self.stack:return
   tag,attrs=self.stack[-1];classes=attrs.get('class','').split();value=data
   if tag in ('p','span') and 'edition' in classes:
    value=re.sub(r'^'+re.escape(year)+r'\s*·\s*','',value)
    if value==name+' · '+year:value=name
   if tag=='p' and 'eyebrow' in classes:
    division=event.get('division','')
    labels={'Science Olympiad · Division '+division+' · '+year:'Science Olympiad · Division '+division}
    for kind in ['Build','Model']:
     labels[heading+' · '+kind+' explorer']=kind+' explorer'
     labels[name.upper()+' '+year+' · '+kind.upper()+' EXPLORER']=kind+' explorer'
    value=labels.get(value,value)
   if tag=='h1' and any(set(a.get('class','').split())&{'hero','guide-heading'} for _,a in self.stack):
    if value in [heading,name+' '+year]:value=name
   lesson=next((a.get('id') for t,a in reversed(self.stack) if t=='article' and 'lesson' in a.get('class','').split()),None)
   if tag=='p' and 'deck' in classes:
    if lesson=='foundation-1' and value.startswith(year+' • '):value=value[len(year+' • '):]
    if lesson=='thermo-overview' and value=='Study guide '+year:value='Study guide'
    if lesson=='thermo-build-mission' and value=='An engineering guide for the '+year+' hybrid event.':value='An engineering guide for the hybrid event.'
   if tag=='h4' and lesson=='thermo-overview' and value=='The '+year+' written test':value='The written test'
   if value!=data:
    line,column=self.getpos();start=self.lines[line-1]+column
    self.changes.append((start,start+len(data),value))
 parser=Labels();parser.feed(text)
 for start,end,value in reversed(parser.changes):text=text[:start]+value+text[end:]
 return text
def normalise_page(root,event,relative,text):
 if relative=="web/index.html" and event.get("web_landing",False):return event_landing(root,event,True)
 if relative=='index.html':return event_landing(root,event)
 source=event['path']+'/'+relative
 nested=Path(relative).parent.as_posix()!='web'
 nav=site_nav(source,event)
 text=markup.header(text,nav,SOURCE_LINK,nested)
 document=next(((kind,ed) for kind,ed in editions(root,event).items() if ed.get('interactive')==relative),None)
 if document and 'class="reading-links' in text:
  kind,ed=document
  actions='<div class="reading-links guide-tools">'
  if ed.get('pdf'):actions+='<a href="'+esc(href(source,event['path']+'/'+ed['pdf']))+'">'+kind.title()+' guide · PDF</a>'
  if 'id="explorers"' in text:actions+='<a href="#explorers">'+esc(event.get("model_heading","Explore the models"))+'</a>'
  actions+='</div>'
  text=markup.guide_actions(text,actions)
 if question:=event.get("hero_question"):
  tree=markup.Markup(text,("h1",))
  text=tree.edit([(n.start,n.end,'<h1>'+esc(event["name"])+'</h1><p class="hero-question">'+esc(question)+'</p>') for n in tree.nodes if n.end and text[n.content:n.closing]==esc(question)])
 if (question and relative=='web/index.html' and 'class="reading-links guide-tools"' not in text
     and editions(root,event).get('study',{}).get('pdf')):
  tree=markup.Markup(text,("section","h1","p"))
  hero=tree.find("section","hero")
  headings=[n for n in tree.nodes if hero and hero.content<=n.start<n.end<=hero.closing and (n.tag=="h1" or n.has("hero-question"))]
  if headings:
   pos=headings[-1].end
   text=tree.edit([(pos,pos,'<div class="reading-links guide-tools"><a href="../study-guide.pdf">Study guide · PDF</a></div>')])
 text=markup.remove_credits(text,event["name"])
 text=reader_labels(event,text)
 if document:text=visuals.guide_finish(text,document[0])
 text=pdf_labels(text,PDFS)
 css=href(source,event["path"]+"/web/navigation.css")
 script=(visuals.ASSETS/'model-controls.js').read_text() if nested and '<input' in text else None
 return markup.resources(text,css,script)
def as_bytes(value):
 return value if isinstance(value,bytes) else value.encode('utf-8')

def generated(root, registry_root=None, *, year=None, paths=None, default_year=None, web_preview=False, finished=()):
 root=Path(root).resolve();events=discover(root,registry_root,year=year)
 if paths is not None:
  wanted=set(paths)
  events=[event for event in events if event['path'] in wanted]
  if len(events)!=len(wanted):raise ValueError('Missing source directory for a selected edition')
 if web_preview:
  for event in events:
   for document in event.get('documents',{}).values():
    if 'pdf' in document and not (root/event['path']/document['pdf']).is_file():
     del document['pdf']
   event['documents']={kind:doc for kind,doc in event.get('documents',{}).items() if doc}
 if default_year is None and (root/'catalog-data.json').is_file():
  default_year=json.loads((root/'catalog-data.json').read_text()).get('default_year')
 css=(Path(__file__).parent/'catalog/navigation.css').read_text()
 public=[{k:v for k,v in event.items() if k in {"slug","year","name","division","trial","path","documents","models","model_heading","web_landing","reference_companion"}} for event in events]
 from ..guides.forms import inventory
 for item,event in zip(public,events):
  for meta in (root/event["path"]/"research/render-manifest.json", root/"build-logs"/event["path"]/"render-manifest.json"):
   if meta.is_file():
    item["worksheets"]=inventory(event["slug"],json.loads(meta.read_text()).get("guides",[]))
    break
  else:
   if "worksheets" in event:item["worksheets"]=event["worksheets"]
 data={"events":public}
 context=SeasonContext.from_events(events,default_year)
 if len(context.years)>1:
  data["default_year"]=int(context.primary)
 result={"shared/reader-navigation.css":css,"index.html":catalog(root,events,default_year),"catalog-data.json":json.dumps(data,indent=2)+"\n"}
 for event in events:
  if event["path"] in finished:continue
  result[event["path"]+'/index.html']=event_landing(root,event)
  base=root/event["path"]
  if event.get('web_landing') is True and set(event.get('documents', {})) == {'exam'}:
   result[event["path"]+'/web/index.html']=event_landing(root,event,True)
   result[event["path"]+'/web/navigation.css']=css
  if (base/'web').is_dir():
   result[event["path"]+'/web/navigation.css']=css
   guide=editions(root,event).get('build',{}).get('interactive')
   if guide and (base/guide).is_file():
    for name,data in print_lab.assets(event).items():
     result[event['path']+'/web/'+name]=data
   for page in sorted((base/'web').rglob('*.html')):
    relative=page.relative_to(base).as_posix()
    rendered=normalise_page(root,event,relative,page.read_text())
    if relative==guide:rendered=print_lab.add_examples(rendered,event)
    result[page.relative_to(root).as_posix()]=rendered
    if 'src="figures.js"' in rendered:
     result[event['path']+'/web/figures.js']=(visuals.ASSETS/'figures.js').read_text()
 # Refresh existing web manifests against the regenerated files, excluding themselves.
 for event in events:
  if event["path"] in finished:continue
  web=root/event["path"]/'web'
  if (web/'MANIFEST.json').is_file():
   names={p.relative_to(web).as_posix() for p in web.rglob('*') if p.is_file() and p.name not in {'MANIFEST.json','.DS_Store'} and not p.name.endswith('-standalone.html')}
   prefix=event['path']+'/web/'
   names.update(name[len(prefix):] for name in result if name.startswith(prefix) and not name.endswith('/MANIFEST.json'))
   values={}
   for name in sorted(names):
    relative=prefix+name
    data=as_bytes(result[relative]) if relative in result else (web/name).read_bytes()
    values[name]=hashlib.sha256(data).hexdigest()
   result[prefix+'MANIFEST.json']=json.dumps(values,indent=2)+'\n'
 return result
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true')
 parser.add_argument('--project-root',type=Path,default=None,help='Generated catalog tree (default: build/direct)')
 parser.add_argument('--edition',action='append',help='Include this registered edition path, repeatable')
 parser.add_argument('--default-year',type=int)
 parser.add_argument('--year',type=int,help='Limit the catalog to one competition season')
 args=parser.parse_args();root=(args.project_root or ROOT/'build/direct').resolve();changed=[]
 if root.is_relative_to(ROOT) and not root.is_relative_to(ROOT/'build') and os.environ.get('SOSO_STAGE_OUTPUTS')!='1':
  parser.error('Choose a generated tree under build/ or outside the source project')
 files=generated(root, ROOT if args.project_root is None else None,year=args.year,paths=args.edition,default_year=args.default_year,finished=os.environ.get('SOSO_FINISHED','').split() if os.environ.get('SOSO_STAGE_OUTPUTS')=='1' else ())
 if args.project_root is None:
  for name in ('LICENSE.md','NOTICE','LICENSES/Apache-2.0.txt','LICENSES/CC-BY-4.0.txt','THIRD_PARTY_NOTICES.txt'):
   files[name]=(ROOT/name).read_text()
 for relative,value in files.items():
  path=root/relative
  data=as_bytes(value)
  if not path.is_file() or path.read_bytes()!=data:
   changed.append(relative)
   if not args.check:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
 print(("Out of date: " if args.check and changed else "Updated: " if changed else "Catalog and headers are current: ")+str(len(changed))+" files")
 if args.check and changed:raise SystemExit(1)
if __name__=='__main__':main()

