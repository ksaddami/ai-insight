import json, html, shutil, re, sys, datetime as dt
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree.ElementTree import Element, SubElement, tostring
from publish import validate, CATEGORIES, LEGACY, CATEGORY_MAP
R=Path(__file__).parent; C=json.loads((R/'config.json').read_text()); preview='--preview' in sys.argv
D=R/('preview' if preview else 'dist'); BASE=C['url'].rstrip('/'); NAME=C['name']; live=C['launch'] and not preview
E=lambda x:html.escape(str(x),quote=True)
CATS=CATEGORIES
slug=lambda s:re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
if live and (urlsplit(BASE).scheme!='https' or urlsplit(BASE).hostname in ('example.com',None) or not C['editor'].strip() or '@' not in C['email']):raise SystemExit('Set real HTTPS domain, editor and contact before launch')
if D.exists():shutil.rmtree(D)
D.mkdir();shutil.copytree(R/'assets',D/'assets')
A=[]
for p in (R/'data/articles').glob('*.json'):
    a=json.loads(p.read_text(encoding='utf-8'));validate(a)
    if a['status']=='published': A.append(a)
A.sort(key=lambda a:a['published'],reverse=True)
if preview:
    A=[dict(title=t,summary=s,category=c,slug='demo-'+str(i),published='2026-11-28T00:00:00+00:00',modified='2026-11-28T00:00:00+00:00',editor='Demo only',paragraphs=['This is a layout demonstration, not a published news report.'],original_analysis='Example analysis area.',sources=[],viral_score=0) for i,(t,s,c) in enumerate([('What makes an AI model trustworthy?','A guide to evaluating reliability, transparency and oversight.','Security'),('Understanding the next wave of AI hardware','An editorial layout example for accelerator coverage.','Hardware'),('From research to real-world AI','A sample story about evaluating emerging applications.','Future Tech')])]
nav=[('Home','/'),('Trending','/trending/')]+[(c,'/category/'+slug(c)+'/') for c in CATS]
legal=[('About','/about/'),('Contact','/contact/'),('Editorial policy','/editorial/'),('Privacy','/privacy/'),('Corrections','/corrections/')]
def links(items):return ''.join(f'<a href="{E(u)}">{E(t)}</a>' for t,u in items)
def write(path,content):
    p=D/path.lstrip('/');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content,encoding='utf-8')
urls=[]
def page(path,title,desc,body,schema=None,index=True,article=False):
    canonical=BASE+path;index=bool(index and live);full=title+' | '+NAME if title!=NAME else title
    if index:urls.append(canonical)
    structured='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>' if schema and index else ''
    ads=''; pub=C.get('adsense_publisher','')
    if article and index and C.get('consent_ready') and re.fullmatch(r'pub-\d{16}',pub):ads=f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-{pub}" crossorigin="anonymous"></script>'
    out=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(full)}</title><meta name="description" content="{E(desc)}"><meta name="robots" content="{'index,follow' if index else 'noindex,follow'}"><link rel="canonical" href="{E(canonical)}"><meta property="og:title" content="{E(full)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(canonical)}"><meta property="og:type" content="{'article' if article else 'website'}"><meta name="twitter:card" content="summary"><link rel="icon" href="/assets/cover.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css">{structured}{ads}</head><body><a class="skip" href="#main">Skip to content</a><header><div class="wrap"><div class="mast"><a class="brand" href="/">{E(NAME)}<span>.</span></a><span class="tagline">AI · Gadgets · Technology</span></div><nav aria-label="Primary">{links(nav)}</nav></div></header><main class="wrap" id="main">{body}</main><footer><div class="wrap"><nav aria-label="Footer">{links(legal)}</nav><p>© {dt.date.today().year} {E(C['publisher'])}. Independent technology coverage.</p></div></footer></body></html>'''
    write(path+'index.html' if path.endswith('/') else path,out)
def cards(items):
    return '<div class="grid">'+''.join(f'<article class="tile"><img class="art" src="/assets/cover.svg" width="1200" height="675" alt="" loading="lazy"><div class="inner"><div class="eyebrow">{E(a["category"])}</div><h2><a href="/news/{E(a["slug"])}/">{E(a["title"])}</a></h2><p>{E(a["summary"])}</p><p class="meta">{E(a["published"][:10])}</p></div></article>' for a in items)+'</div>' if items else '<p>No reviewed stories yet. Check back for new coverage.</p>'
page('/',NAME,'Independent news on AI, gadgets, hardware and technology.',f'<section class="hero"><div class="eyebrow">{"Design preview — not real news" if preview else "Independent technology journalism"}</div><h1>The technology shaping tomorrow.</h1><p>Trending AI, gadgets, hardware, software and the innovations shaping everyday life.</p></section><h2 class="sectionhead">Latest stories</h2>'+cards(A),index=bool(A))
page('/trending/','Trending','Recent technology stories ranked by trend and coverage signals.', '<h1>Trending technology</h1><p>Ranked using search trends and coverage signals, not measured readership.</p>'+cards(sorted(A,key=lambda a:float(a.get('viral_score',0)),reverse=True)),index=bool(A))
for cat in CATS:
    items=[a for a in A if CATEGORY_MAP.get(a['category'],a['category'])==cat];page('/category/'+slug(cat)+'/',cat,'Reviewed AI news in '+cat,f'<h1>{E(cat)}</h1>'+cards(items),index=bool(items))
for cat in LEGACY:
    items=[a for a in A if a['category']==cat];page('/category/'+slug(cat)+'/',cat,'Archive of '+cat,f'<h1>{E(cat)} archive</h1>'+cards(items),index=bool(items))
for a in A:
    path='/news/'+a['slug']+'/'; source=''.join(f'<li><a href="{E(s["url"])}" rel="noopener">{E(s["title"])}</a></li>' for s in a['sources'] if urlsplit(s['url']).scheme in ('http','https'))
    body=f'<article class="reading"><div class="eyebrow">{E(a["category"])}</div><h1>{E(a["title"])}</h1><p class="lede">{E(a["summary"])}</p><p class="meta">Reviewed by {E(a["editor"])} · <time datetime="{E(a["published"])}">{E(a["published"][:10])}</time> · Updated {E(a["modified"][:10])}</p><p class="notice">AI-assisted drafting; human editorial review required. {"Demonstration only." if preview else ""}</p>'+''.join('<p>'+E(p)+'</p>' for p in a['paragraphs'])+f'<h2>Why it matters</h2><p>{E(a["original_analysis"])}</p><h2>Sources</h2><ol class="sources">{source}</ol><p><a href="/corrections/">Report a correction</a></p></article>'
    schema={'@context':'https://schema.org','@type':'NewsArticle','headline':a['title'],'description':a['summary'],'datePublished':a['published'],'dateModified':a['modified'],'author':{'@type':'Organization','name':C['publisher'],'url':BASE+'/about/'},'editor':{'@type':'Person','name':a['editor']},'publisher':{'@type':'Organization','name':C['publisher']},'mainEntityOfPage':BASE+path}
    page(path,a['title'],a['summary'],body,schema,article=True)
contact=f'<a href="mailto:{E(C["email"])}">{E(C["email"])}</a>' if C['email'] else 'Contact details will be added before launch.'
texts={'about':f'<p>{E(NAME)} covers AI, consumer gadgets, hardware, software, robotics, business and digital security. Our editor is {E(C["editor"] or "not yet configured")}.</p><p>We use AI to assist research and draft preparation, not to replace editorial accountability.</p>','contact':f'<p>Editorial enquiries: {contact}</p>','editorial':'<p>We select stories based on public discussion and corroborating coverage. Editors verify the original sources, resolve uncertainty, add independent analysis and approve every article before publication. We distinguish fact from commentary and do not knowingly reproduce copyrighted articles.</p><p>AI drafts are not published automatically. We correct material errors and update the modification date when content changes.</p>','privacy':f'<p>This static site does not itself request accounts or use first-party tracking scripts. Hosting providers may process IP addresses and request logs for service and security. External links have their own policies.</p><p>If Google advertising is enabled, Google and its partners may use cookies and other identifiers for advertising, measurement and fraud prevention, subject to applicable consent choices. See <a href="https://policies.google.com/technologies/partner-sites">Google partner sites privacy information</a>. Manage available choices through the consent interface when ads are enabled.</p><p>Privacy enquiries: {contact}. This notice must be adapted to actual processing and applicable law before launch.</p>','corrections':f'<p>Send the article URL, disputed claim and supporting evidence to {contact}. Editors review reports and update material errors transparently.</p>'}
for title,path in legal:page(path,title,title+' for '+NAME,f'<section class="reading"><h1>{E(title)}</h1>{texts[path.strip("/")]}</section>')
page('/404.html','Page not found','This page could not be found.','<h1>Page not found</h1><p><a href="/">Return to home</a></p>',index=False)
ns='http://www.sitemaps.org/schemas/sitemap/0.9';root=Element('urlset',xmlns=ns)
for u in urls:SubElement(SubElement(root,'url'),'loc').text=u
write('/sitemap.xml',tostring(root,encoding='unicode'))
news=Element('urlset',{'xmlns':ns,'xmlns:news':'http://www.google.com/schemas/sitemap-news/0.9'})
if live:
    for a in A:
        age=dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(a['published'])
        if dt.timedelta(0)<=age<=dt.timedelta(days=2):
            u=SubElement(news,'url');SubElement(u,'loc').text=BASE+'/news/'+a['slug']+'/';n=SubElement(u,'news:news');p=SubElement(n,'news:publication');SubElement(p,'news:name').text=NAME;SubElement(p,'news:language').text='en';SubElement(n,'news:publication_date').text=a['published'];SubElement(n,'news:title').text=a['title']
write('/news-sitemap.xml',tostring(news,encoding='unicode'))
write('/robots.txt','User-agent: *\nAllow: /\n'+(f'Sitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/news-sitemap.xml\n' if live else ''))
if live and re.fullmatch(r'pub-\d{16}',C.get('adsense_publisher','')):write('/ads.txt',f'google.com, {C["adsense_publisher"]}, DIRECT, f08c47fec0942fa0\n')
write('/_headers','/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n'+('  X-Robots-Tag: noindex\n' if not live else ''))
print('Built',D,'with',len(A),'stories')
