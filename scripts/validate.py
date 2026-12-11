#!/usr/bin/env python3
"""Fail loudly if JSON or generated HTML loses/alters a verse, or a local link breaks."""
import json,re,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urlparse
BASE=Path(__file__).resolve().parent.parent
def norm(s): return re.sub(r'\s+',' ',s or '').strip()
def xml_verses(path):
    root=ET.parse(path).getroot()
    for p in root.iter():
        for c in list(p):
            if c.tag=='f': p.remove(c)  # commentary excluded; tails in these sources are whitespace
    out={}
    for b in root.findall('book'):
        ch=None; v=None
        def rec(e):
            nonlocal ch,v
            if e.tag=='c': ch=int(e.get('id')); v=None; return
            if e.tag=='v': v=e.get('id'); out[(b.get('id'),ch,v)]=''; return
            if ch is not None and v and e.text: out[(b.get('id'),ch,v)]+=e.text
            for c in e:
                rec(c)
                if ch is not None and v and c.tail: out[(b.get('id'),ch,v)]+=c.tail
        rec(b)
    return {k:norm(v) for k,v in out.items()}
class Verses(HTMLParser):
    def __init__(self): super().__init__(); self.out={}; self.cur=None; self.sup=0; self.depth=0
    def handle_starttag(self,t,a):
        a=dict(a)
        if t=='span' and 'verse' in (a.get('class') or ''): self.cur=a['data-v']; self.depth=1
        elif self.cur and t=='span': self.depth+=1
        if t=='sup': self.sup+=1
    def handle_endtag(self,t):
        if t=='sup' and self.sup: self.sup-=1
        if t=='span' and self.cur:
            self.depth-=1
            if not self.depth: self.cur=None
    def handle_data(self,d):
        if self.cur and not self.sup: self.out[self.cur]=self.out.get(self.cur,'')+' '+d
report={}
for mode,xml,js in [('english','sources/engDRA/engDRA_usfx.xml','data/douay-rheims.json'),('latin','sources/latVUC/latVUC_usfx.xml','data/clementine-vulgate.json')]:
    src=xml_verses(BASE/xml); data=json.loads((BASE/js).read_text())
    got={(b['code'],c['n'],v):t for b in data for c in b['chapters'] for v,t in c['verses'].items()}
    if src!=got:
        bad=[k for k in set(src)|set(got) if src.get(k)!=got.get(k)][:10]
        raise SystemExit(f'{mode} XML/JSON MISMATCH {bad} '+repr([(k,src.get(k),got.get(k)) for k in bad[:2]]))
    for b in data:
        for c in b['chapters']:
            p=BASE/'site'/mode/b['slug']/f"{c['n']}.html"; h=Verses(); h.feed(p.read_text())
            hv={k:norm(v) for k,v in h.out.items()}
            if hv!=c['verses']: raise SystemExit(f"{mode} HTML MISMATCH {b['code']} {c['n']}: {[(k,c['verses'].get(k),hv.get(k)) for k in set(hv)|set(c['verses']) if hv.get(k)!=c['verses'].get(k)][:3]}")
    report[mode]={'books':len(data),'chapters':sum(len(b['chapters']) for b in data),'verses':len(got)}
    print(mode,report[mode],'XML=JSON=HTML OK')
# links
broken=[]; n=0
for p in (BASE/'site').rglob('*.html'):
    for href in re.findall(r'(?:href|src)="([^"]+)"',p.read_text()):
        u=urlparse(href)
        if u.scheme or href.startswith('#') or not u.path: continue
        n+=1; t=(p.parent/unquote(u.path)).resolve()
        if u.path.endswith('/'): t=t/'index.html'
        if not t.exists(): broken.append((str(p),href))
if broken: raise SystemExit(f'BROKEN LINKS {broken[:10]}')
print('links checked',n,'broken 0')
(BASE/'data/validation.json').write_text(json.dumps({'texts':report,'local_links_checked':n,'broken':0},indent=2))
