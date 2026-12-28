(function(){
const d=document.documentElement,b=document.body,root=b.dataset.root||'',mode=b.dataset.mode||'english';
const get=(k,x)=>{try{return localStorage.getItem(k)||x}catch(e){return x}},set=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
d.dataset.theme=get('bible-theme',matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
d.dataset.verses=get('bible-verses','on');let size=parseFloat(get('bible-size','1.16'));
const apply=()=>d.style.setProperty('--size',size+'rem');apply();
document.addEventListener('click',e=>{const a=e.target.closest('[data-act]');if(!a)return;const x=a.dataset.act;
 if(x==='theme'){d.dataset.theme=d.dataset.theme==='dark'?'light':'dark';set('bible-theme',d.dataset.theme)}
 if(x==='verses'){d.dataset.verses=d.dataset.verses==='off'?'on':'off';set('bible-verses',d.dataset.verses)}
 if(x==='smaller'||x==='larger'){size=Math.min(1.6,Math.max(.95,size+(x==='larger'?.07:-.07)));set('bible-size',size);apply()}});
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[._-]+/g,' ').replace(/\s+/g,' ').trim();
const map=new Map();(window.BOOKS||[]).forEach(x=>{[x.name,x.slug,x.code,...x.aliases].forEach(a=>map.set(norm(a),x))});
function goRef(q){q=q.trim();let m=q.match(/^(.+?)\s+(\d+)(?:\s*[:.]\s*(\d+))?$/i)||q.match(/^(\d?\s*[a-zæ ]+?)(\d+)(?:\s*[:.]\s*(\d+))?$/i);
 if(!m){const x=map.get(norm(q));if(x)location.href=root+mode+'/'+x.slug+'/';return !!x}
 let x=map.get(norm(m[1]));if(!x)return false;let ch=+m[2],v=m[3];
 if(x.chapters===1&&!v&&ch>1){v=ch;ch=1} if(ch<1||ch>x.chapters)return false;
 location.href=root+mode+'/'+x.slug+'/'+ch+'.html'+(v?'#v'+v:'');return true}
document.querySelectorAll('form.ref').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const i=f.querySelector('input');if(!goRef(i.value)){i.setAttribute('aria-invalid','true');i.title='Try John 1:14, Ps 22, or 1 Maccabees 2';i.reportValidity&&i.focus()}}));
const bs=document.querySelector('#book-picker'),cs=document.querySelector('#chapter-picker');
if(bs)bs.addEventListener('change',()=>location.href=root+mode+'/'+bs.value+'/');
if(cs)cs.addEventListener('change',()=>location.href=cs.value+'.html');
document.addEventListener('keydown',e=>{if(e.target.matches('input,select,textarea'))return;
 if(e.key==='ArrowLeft'){const a=document.querySelector('[rel=prev]');if(a)location.href=a.href}
 if(e.key==='ArrowRight'){const a=document.querySelector('[rel=next]');if(a)location.href=a.href}});
// Search page
const sf=document.querySelector('#search-form');
if(sf){const params=new URLSearchParams(location.search),q=params.get('q')||'',lang=params.get('lang')||'english';
 sf.q.value=q;sf.lang.value=lang;const out=document.querySelector('#results');
 if(q){out.textContent='Searching…';fetch(root+'assets/search-'+(lang==='latin'?'la':lang==='spanish'?'es':'en')+'.json').then(r=>r.json()).then(rows=>{
  const terms=norm(q).split(' ').filter(Boolean),hits=[];
  for(const r of rows){const t=norm(r[3]);if(terms.every(x=>t.includes(x))){hits.push(r);if(hits.length>=200)break}}
  out.innerHTML='<p class="note">'+(hits.length===200?'First 200 results':hits.length+' result'+(hits.length===1?'':'s'))+' for “'+q.replace(/[<>&"]/g,'')+'”</p>'+hits.map(r=>{const x=BOOKS[r[0]];return '<div class="result"><a href="'+root+lang+'/'+x.slug+'/'+r[1]+'.html#v'+r[2]+'">'+x.name+' '+r[1]+':'+r[2]+'</a><div>'+r[3].replace(/[<>&]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;'}[c]))+'</div></div>'}).join('');
 }).catch(()=>out.textContent='Search index could not be loaded. Serve the folder over HTTP rather than opening it as a file.');}}
})();

/* The house ribbon, from the estate kit (2026-12-28): estate.js injects the
   band into the placeholder below; estate.css carries its styling. The
   <noscript> fallback on the index/search/about pages is styled by the same sheet. */
(function(){
  if(!document.querySelector('link[href*="assets/estate/estate.css"]')){
    var l=document.createElement('link');l.rel='stylesheet';l.href='https://robertmcatee.net/assets/estate/estate.css';document.head.appendChild(l);
  }
  function add(){
    if(document.querySelector('.estate-ribbon,[data-estate-ribbon]'))return;
    var d=document.createElement('div');d.setAttribute('data-estate-ribbon','');d.setAttribute('data-font','georgia');
    document.body.insertBefore(d,document.body.firstChild);
    var s=document.createElement('script');s.src='https://robertmcatee.net/assets/estate/estate.js';document.head.appendChild(s);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',add);else add();
})();
