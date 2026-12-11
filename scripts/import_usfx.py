#!/usr/bin/env python3
"""Import a USFX Bible to structured JSON. Commentary/footnote elements (<f>) are
excluded by design; scripture text, paragraph and poetry blocks are preserved."""
import json,re,sys,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent)); from books import BOOKS
def norm(s): return re.sub(r'\s+',' ',s or '').strip()
def walk(e,state):
    # yields (verse_id_or_None, text); state['v'] is current verse
    if e.tag=='f':  # footnote/commentary: skip content, keep tail handled by caller
        return
    if e.tag=='v': state['v']=e.get('id'); return
    if e.tag=='ve': return
    if e.text: yield state['v'],e.text
    for c in e:
        yield from walk(c,state)
        if c.tail: yield state['v'],c.tail
def parse(path):
    root=ET.parse(path).getroot(); src={b.get('id'):b for b in root.findall('book')}
    expected=[b[0] for b in BOOKS]
    if set(src)!=set(expected): raise SystemExit(f"BOOK SET MISMATCH missing={set(expected)-set(src)} extra={set(src)-set(expected)}")
    out=[]
    for code,slug,name in BOOKS:
        b=src[code]; chapters=[]; cur=None
        for e in b:
            if e.tag=='c':
                cur={'n':int(e.get('id')),'blocks':[],'verses':{}}; chapters.append(cur)
            elif cur is not None and e.tag in ('p','q'):
                if e.tag=='p' and (e.get('style') or '').startswith('mt'): continue
                state={'v':None}; items=[]
                # carry current verse across blocks if block has no leading marker
                if cur['verses']: state['v']=list(cur['verses'])[-1]
                for vid,text in walk(e,state):
                    if vid is None:
                        if norm(text): raise SystemExit(f"Text before first verse {code} {cur['n']}: {text!r}")
                        continue
                    if items and items[-1]['v']==vid: items[-1]['t']+=text
                    else: items.append({'v':vid,'t':text})
                    cur['verses'][vid]=cur['verses'].get(vid,'')+text
                items=[{'v':i['v'],'t':norm(i['t'])} for i in items if norm(i['t'])]
                if items: cur['blocks'].append({'style':e.get('style') or e.tag,'items':items})
        for ch in chapters: ch['verses']={k:norm(v) for k,v in ch['verses'].items()}
        if not chapters or any(not c['verses'] for c in chapters): raise SystemExit(f"Empty chapter in {code}")
        out.append({'code':code,'slug':slug,'name':name,'source_name':norm(b.findtext('h')),'chapters':chapters})
    return out
if __name__=='__main__':
    jobs=[('sources/engDRA/engDRA_usfx.xml','data/douay-rheims.json'),('sources/latVUC/latVUC_usfx.xml','data/clementine-vulgate.json')]
    base=Path(__file__).resolve().parent.parent
    for s,d in jobs:
        data=parse(base/s); (base/d).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        print(d,len(data),'books',sum(len(b['chapters']) for b in data),'chapters',sum(len(c['verses']) for b in data for c in b['chapters']),'verses')
