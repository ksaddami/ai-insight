import json, sys, datetime as dt, re
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).parent
CATEGORIES=['AI News','Gadgets','AI Tools','Hardware','Future Tech','Big Tech','Gaming','Security']
LEGACY=['Technology','Innovation','Trustworthy AI','Healthcare','Research','Tools']
CATEGORY_MAP=dict(zip(LEGACY,['Hardware','Future Tech','Security','Future Tech','AI News','AI Tools']))
def validate_content(a):
    errors=[]
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',str(a.get('slug',''))):errors.append('Invalid slug')
    for k in ('title','summary'):
        if not isinstance(a.get(k),str) or not a[k].strip():errors.append('Missing '+k)
    p=a.get('paragraphs')
    if not isinstance(p,list) or not all(isinstance(x,str) for x in p) or len(' '.join(p).split())<100:errors.append('Reporting needs at least 100 words')
    if not isinstance(a.get('original_analysis'),str) or len(a['original_analysis'].split())<50:errors.append('Analysis needs at least 50 words')
    sources=a.get('sources',[])
    if not isinstance(sources,list):sources=[]
    urls={s.get('url','') for s in sources if isinstance(s,dict) and isinstance(s.get('url'),str) and urlsplit(s['url']).scheme in ('http','https') and urlsplit(s['url']).hostname and s.get('title')}
    if len(urls)<2:errors.append('Two sources required')
    if a.get('category') not in CATEGORIES+LEGACY:errors.append('Invalid category')
    if not isinstance(a.get('verification_questions'),list) or not all(isinstance(x,str) for x in a['verification_questions']):errors.append('Invalid verification questions')
    if errors:raise ValueError('; '.join(errors))
def validate(a):
    validate_content(a)
    errors=[]
    if a.get('reviewed') is not True or not str(a.get('editor','')).strip():errors.append('Human review and editor required')
    if a.get('verification_questions')!=[]:errors.append('Resolve verification questions first')
    if errors:raise ValueError('; '.join(errors))
def publish(slug):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug):raise ValueError('Invalid slug')
    p=ROOT/'data/drafts'/f'{slug}.json';a=json.loads(p.read_text(encoding='utf-8'))
    if a.get('slug')!=slug:raise ValueError('Slug does not match filename')
    validate(a)
    now=dt.datetime.now(dt.timezone.utc).isoformat();a.update(status='published',published=now,modified=now)
    dest=ROOT/'data/articles'/p.name;dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise FileExistsError(dest)
    dest.write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding='utf-8');p.unlink()
    print('Published:',slug)
if __name__=='__main__':publish(sys.argv[1])
