import re, sys
from pathlib import Path
sys.path.insert(0, '/tmp/biblia-audit/scripts')
from books import BOOKS

# Standard chapter counts (Vulgate/Douay arrangement)
CH = {"GEN":50,"EXO":40,"LEV":27,"NUM":36,"DEU":34,"JOS":24,"JDG":21,"RUT":4,"1SA":31,"2SA":24,
"1KI":22,"2KI":25,"1CH":29,"2CH":36,"EZR":10,"NEH":13,"TOB":14,"JDT":16,"EST":16,"1MA":16,"2MA":15,
"JOB":42,"PSA":150,"PRO":31,"ECC":12,"SNG":8,"WIS":19,"SIR":51,"ISA":66,"JER":52,"LAM":5,"BAR":6,
"EZK":48,"DAN":14,"HOS":14,"JOL":3,"AMO":9,"OBA":1,"JON":4,"MIC":7,"NAM":3,"HAB":3,"ZEP":3,"HAG":2,
"ZEC":14,"MAL":4,"MAT":28,"MRK":16,"LUK":24,"JHN":21,"ACT":28,"ROM":16,"1CO":16,"2CO":13,"GAL":6,
"EPH":6,"PHP":4,"COL":4,"1TH":5,"2TH":3,"1TI":6,"2TI":4,"TIT":3,"PHM":1,"HEB":13,"JAS":5,"1PE":5,
"2PE":3,"1JN":5,"2JN":1,"3JN":1,"JUD":1,"REV":22}

BASE = Path('/tmp/biblia-audit/site')
problems = []
totals = {}
for lang in ['english', 'latin', 'spanish', 'parallel']:
    root = BASE / lang
    books_seen = {d.name for d in root.iterdir() if d.is_dir()}
    want = {slug for _, slug, _ in BOOKS}
    for missing in sorted(want - books_seen):
        problems.append(f'{lang}: MISSING BOOK {missing}')
    for extra in sorted(books_seen - want):
        problems.append(f'{lang}: extra dir {extra}')
    tv = 0
    for code, slug, name in BOOKS:
        d = root / slug
        if not d.exists(): continue
        pages = sorted((p for p in d.glob('*.html')), key=lambda p: int(p.stem) if p.stem.isdigit() else 0)
        nums = [int(p.stem) for p in pages if p.stem.isdigit()]
        exp = CH[code]
        if lang != 'parallel' and len(nums) != exp:
            problems.append(f'{lang}: {name} has {len(nums)} chapters, expected {exp}')
        if nums and nums != list(range(1, max(nums) + 1)):
            problems.append(f'{lang}: {name} chapter sequence broken: {nums[:20]}')
        if lang == 'parallel': continue
        for n in nums:
            html = (d / f'{n}.html').read_text(errors='replace')
            vs = [int(x) for x in re.findall(r'<sup class="vno">(\d+)</sup>', html)]
            if not vs:
                problems.append(f'{lang}: {name} {n} has NO verse markers'); continue
            tv += len(vs)
            if vs != list(range(1, len(vs) + 1)):
                dup = sorted({v for v in vs if vs.count(v) > 1})
                gaps = [v for v in range(1, max(vs) + 1) if v not in vs]
                problems.append(f'{lang}: {name} {n} verse sequence: gaps={gaps[:8]} dupes={dup[:8]} last={vs[-1]}')
    totals[lang] = tv
print('verse totals (numbered verses):', totals)
print('problems:', len(problems))
for p in problems: print(' -', p)
