#!/usr/bin/env python3
import html,json,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent)); from books import ALIASES
BASE=Path(__file__).resolve().parent.parent; SITE=BASE/'site'
EN=json.loads((BASE/'data/douay-rheims.json').read_text()); LA=json.loads((BASE/'data/clementine-vulgate.json').read_text()); ES=json.loads((BASE/'data/torres-amat.json').read_text())
MODES={'english':('English','Douay-Rheims, American Edition of 1899 (Challoner revision)'),'latin':('Latin','Clementine Vulgate, 1598'),'spanish':('Español','Biblia Torres Amat, Montaner y Simón, 1883–1884'),'parallel':('Parallel','Douay-Rheims 1899 · Clementine Vulgate 1598')}
DATA={'english':EN,'latin':LA,'spanish':ES}
LANGATTR={'english':'en','latin':'la','spanish':'es','parallel':'en'}
PSALM={'english':'Psalm','latin':'Psalm','spanish':'Salmo','parallel':'Psalm'}
E=html.escape
def page(title,root,mode,body,wide=False,tools=''):
    modes=''.join(f'<a href="{root}{m}/"{" aria-current=\"page\"" if m==mode else ""}>{v[0]}</a>' for m,v in MODES.items())
    return f'''<!doctype html><html lang="{LANGATTR[mode]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} — Biblia</title><meta name="description" content="Independent static Bible reader prototype using public-domain texts.">
<link rel="stylesheet" href="{root}assets/style.css?v=4"><link rel="stylesheet" href="https://robertmcatee.net/assets/estate/estate.css"></head><body data-root="{root}" data-mode="{mode}">
<noscript><div class="estate-ribbon estate-ribbon--georgia"><a class="estate-ribbon-door" href="https://robertmcatee.net/">ROBERT MᶜATEE</a><span><a class="estate-ribbon-stop" href="https://robertmcatee.net/projects">Projects</a><a class="estate-ribbon-stop" href="https://robertmcatee.net/log">The Log</a></span></div></noscript>
<a class="skip" href="#main">Skip to text</a><header class="site"><div class="bar">
<a class="brand" href="{root}index.html"><b>✠</b> Biblia</a><span class="tag">Independent prototype</span>
<nav class="modes" aria-label="Text">{modes}<a href="{root}search.html">Search</a><button data-act="theme" title="Light or dark" aria-label="Light or dark">◐</button></nav></div>{tools}</header>
<main id="main" class="{'wide' if wide else ''}">{body}</main>
<footer>Public-domain and CC0 texts. An independent prototype — not a Vatican publication and not endorsed by the Holy See. <a href="{root}about.html">Sources &amp; method</a></footer>
<script src="{root}assets/books.js"></script><script src="{root}assets/app.js"></script></body></html>'''
def tools(root,mode,data,book=None,chapter=None):
    bo=''.join(f'<option value="{b["slug"]}"{" selected" if book and b["slug"]==book["slug"] else ""}>{E(b["name"])}</option>' for b in data)
    co=''
    if book: co='<label class="sr" for="chapter-picker">Chapter</label><select id="chapter-picker">'+''.join(f'<option value="{c["n"]}"{" selected" if chapter==c["n"] else ""}>{c["n"]}</option>' for c in book['chapters'])+'</select>'
    return f'''<div class="tools"><label class="sr" for="book-picker">Book</label><select id="book-picker">{bo}</select>{co}
<form class="ref" role="search"><label class="sr" for="ref">Go to reference</label><input id="ref" placeholder="John 1:14" autocomplete="off"><button>Go</button></form>
<div class="settings" aria-label="Reading settings"><button data-act="smaller" aria-label="Smaller text">A−</button><button data-act="larger" aria-label="Larger text">A+</button><button data-act="verses" title="Verse numbers">№</button><button data-act="theme" title="Light or dark">◐</button></div></div>'''
def write(p,s): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding='utf-8')
def book_list(mode,root,data):
    def ul(books): return '<ul class="books">'+''.join(f'<li><a href="{root}{mode}/{b["slug"]}/">{E(b["name"])}</a></li>' for b in books)+'</ul>'
    return f'<h2 class="testament">Old Testament</h2>{ul(data[:46])}<h2 class="testament">New Testament</h2>{ul(data[46:])}'
def chapter_text(ch):
    seen=set(); out=[]
    for bl in ch['blocks']:
        cls='q' if bl['style'].startswith('q') else ''
        parts=[]
        for i in bl['items']:
            v=i['v']
            if v not in seen:
                seen.add(v); parts.append(f'<span class="verse" id="v{v}" data-v="{v}"><sup class="vno">{v}</sup>{E(i["t"])}</span>')
            else: parts.append(f'<span class="verse cont" data-v="{v}">{E(i["t"])}</span>')
        out.append(f'<p class="{cls}">'+' '.join(parts)+'</p>')
    return '<div class="text">'+''.join(out)+'</div>'
def main():
    for m in MODES:
        if (SITE/m).exists(): shutil.rmtree(SITE/m)
    meta=[{'code':b['code'],'slug':b['slug'],'name':b['name'],'chapters':len(b['chapters']),'aliases':ALIASES.get(b['code'],[])} for b in EN]
    write(SITE/'assets/books.js','window.BOOKS='+json.dumps(meta,ensure_ascii=False)+';')
    for lang,data in [('en',EN),('la',LA),('es',ES)]:
        rows=[[i,c['n'],int(v),t] for i,b in enumerate(data) for c in b['chapters'] for v,t in c['verses'].items()]
        write(SITE/f'assets/search-{lang}.json',json.dumps(rows,ensure_ascii=False,separators=(',',':')))
    hero='''<section class="hero"><div class="rule">✠</div><h1>Biblia</h1><p>Scripture, readable. A static reader prototype in the complete public-domain Douay-Rheims and Clementine Vulgate — every book, chapter, and verse at a stable address.</p>
<form class="ref"><label class="sr" for="ref">Go to reference</label><input id="ref" placeholder="John 1:14 · Psalm 22 · Tobit 3" autocomplete="off"><button>Read</button></form>
<p><a href="english/john/1.html">English</a> · <a href="latin/john/1.html">Latin</a> · <a href="spanish/john/1.html">Español</a> · <a href="parallel/john/1.html">Parallel</a> · <a href="search.html">Search the text</a></p></section>'''
    write(SITE/'index.html',page('Biblia','', 'english',hero+book_list('english','',EN),wide=True,tools=tools('','english',EN)))
    write(SITE/'search.html',page('Search','','english','''<h1 class="chapter">Search</h1><form id="search-form" class="tools" style="padding:0"><input name="q" type="search" placeholder="in the beginning" style="flex:1" required><select name="lang"><option value="english">English</option><option value="latin">Latin</option><option value="spanish">Español</option></select><button>Search</button></form><p class="note">All words must occur in the verse. The index is a static file; nothing is sent to a server.</p><div id="results" aria-live="polite"></div>'''))
    write(SITE/'about.html',page('Sources and method','','english','''<h1 class="chapter">Sources &amp; method</h1>
<p>This independent prototype contains no modern Vatican, New American Bible, or <i>Nova Vulgata</i> text.</p>
<h2>Texts</h2><p><b>English:</b> <i>The Holy Bible in English, Douay-Rheims American Edition of 1899, translated from the Latin Vulgate</i> (the Challoner revision), eBible.org <code>engDRA</code> USFX, marked Public Domain in the archive.</p>
<p><b>Latin:</b> <i>Clementine Vulgate of 1598 with Glossa Ordinaria Migne edition 1880</i>, eBible.org <code>latVUC</code> USFX, marked Public Domain. The Glossa commentary is deliberately excluded; only scripture is shown.</p>
<p><b>Español:</b> <i>La Sagrada Biblia, traducida de la Vulgata Latina por Félix Torres Amat</i>, Montaner y Simón, Barcelona 1883–1884. The translation is public domain; the digital transcription, by Emendatio (Reverdin Fides), collated from the printed pages, is dedicated CC0 and distributed through the Sacra73 corpus. The printing's own spelling is kept.</p>
<h2>Numbering</h2><p>All three editions use Vulgate numbering, including the Psalms: The psalm beginning <i>Dominus regit me</i> is Psalm 22 here, Psalm 23 in most modern English Bibles. In fourteen chapters the English and Latin editions divide a verse boundary differently; parallel pages say so and leave the absent number empty rather than inventing an alignment.</p>
<h2>Architecture</h2><p>An importer converts USFX to structured JSON, a validator recounts and compares every verse, and a builder emits one static HTML page per chapter. No database, accounts, application server, tracking, or reader data.</p>'''))
    for mode in MODES:
        data=EN if mode=='parallel' else DATA[mode]
        seq=[(bi,c['n']) for bi,b in enumerate(data) for c in b['chapters']]
        pos={x:i for i,x in enumerate(seq)}
        write(SITE/mode/'index.html',page(MODES[mode][0],'../',mode,f'<h1 class="chapter">{MODES[mode][0]}</h1><p class="edition">{MODES[mode][1]}</p>'+book_list(mode,'../',data),wide=True,tools=tools('../',mode,data)))
        for bi,b in enumerate(data):
            root='../../'
            chs=''.join(f'<li><a href="{c["n"]}.html">{c["n"]}</a></li>' for c in b['chapters'])
            write(SITE/mode/b['slug']/'index.html',page(b['name'],root,mode,f'<div class="kicker">{MODES[mode][0]}</div><h1 class="chapter">{E(b["name"])}</h1><p class="edition">{E(b["source_name"])} · {len(b["chapters"])} chapters</p><ul class="chapters">{chs}</ul>',tools=tools(root,mode,data,b)))
            for ci,ch in enumerate(b['chapters']):
                n=ch['n']; i=pos[(bi,n)]
                def link(j,rel,label):
                    if j<0 or j>=len(seq): return '<span></span>'
                    bb,nn=seq[j]; return f'<a rel="{rel}" href="../../{mode}/{data[bb]["slug"]}/{nn}.html">{label} {E(data[bb]["name"])} {nn}</a>'
                pager=f'<nav class="pager" aria-label="Chapters">{link(i-1,"prev","←")}<span class="sp"></span>{link(i+1,"next","") .replace("</a>"," →</a>")}</nav>'
                switch=' · '.join(f'<a href="../../{m}/{b["slug"]}/{n}.html">{v[0]}</a>' for m,v in MODES.items() if m!=mode)
                title=f'{PSALM[mode]} {n}' if b['code']=='PSA' else f'{b["name"]} {n}'
                note='<p class="note">Vulgate Psalm numbering.</p>' if b['code']=='PSA' else ''
                if mode=='parallel':
                    ce=EN[bi]['chapters'][ci]; cl=LA[bi]['chapters'][ci]
                    vs=sorted(set(ce['verses'])|set(cl['verses']),key=int)
                    if set(ce['verses'])!=set(cl['verses']): note+='<p class="note">The two editions divide this chapter’s final verse boundary differently; an absent number is left empty.</p>'
                    rows=''.join(f'<div class="prow" id="v{v}"><div lang="en"><sup class="vno">{v}</sup>{E(ce["verses"].get(v,"")) or "<span class=missing>— not numbered separately</span>"}</div><div class="la" lang="la"><sup class="vno">{v}</sup>{E(cl["verses"].get(v,"")) or "<span class=missing>— not numbered separately</span>"}</div></div>' for v in vs)
                    content=f'<div class="parallel">{rows}</div>'
                else: content=chapter_text(ch)
                body=f'<div class="kicker">{MODES[mode][0]} · {switch}</div><h1 class="chapter">{E(title)}</h1><p class="edition">{MODES[mode][1]}</p>{note}{pager}{content}{pager}'
                write(SITE/mode/b['slug']/f'{n}.html',page(title,root,mode,body,wide=(mode=='parallel'),tools=tools(root,mode,data,b,n)))
    print('built',sum(1 for _ in SITE.rglob('*.html')),'HTML pages')
if __name__=='__main__': main()
