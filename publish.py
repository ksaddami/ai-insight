import json, sys, datetime as dt, re
from pathlib import Path
ROOT=Path(__file__).parent

def validate(a):
    assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',a['slug']), 'Invalid slug'
    assert a.get('reviewed') is True and a.get('editor','').strip(), 'Human review and editor required'
    assert len({s['url'] for s in a['sources']})>=2, 'Two sources required'
    assert len(a.get('original_analysis','').split())>=50, 'Add meaningful original analysis (50-word project minimum)'
    assert len(' '.join(a['paragraphs']).split())>=100, 'Expand verified reporting (100-word project minimum)'
    assert a.get('verification_questions')==[], 'Resolve verification questions first'
    assert a['category'] in ['Technology','Innovation','Trustworthy AI','Healthcare','Research','Tools']
    assert a['title'].strip() and a['summary'].strip()

def publish(slug):
    if not re.fullmatch(r'[a-z0-9-]+',slug):raise ValueError('Invalid slug')
    p=ROOT/'data/drafts'/f'{slug}.json';a=json.loads(p.read_text(encoding='utf-8'));validate(a)
    a.update(status='published',published=dt.datetime.now(dt.timezone.utc).isoformat(),modified=dt.datetime.now(dt.timezone.utc).isoformat())
    dest=ROOT/'data/articles'/p.name
    if dest.exists():raise FileExistsError(dest)
    dest.write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding='utf-8');p.unlink()
if __name__=='__main__':publish(sys.argv[1])
