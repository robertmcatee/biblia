#!/usr/bin/env python3
"""Convert the Sacra73 Torres Amat JSON (CC0) into the reader's data schema."""
import gzip, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from books import BOOKS
NAMES = {"GEN":"Génesis","EXO":"Éxodo","LEV":"Levítico","NUM":"Números","DEU":"Deuteronomio","JOS":"Josué","JDG":"Jueces","RUT":"Rut","1SA":"I Samuel","2SA":"II Samuel","1KI":"I Reyes","2KI":"II Reyes","1CH":"I Crónicas","2CH":"II Crónicas","EZR":"Esdras","NEH":"Nehemías","TOB":"Tobías","JDT":"Judit","EST":"Ester","1MA":"I Macabeos","2MA":"II Macabeos","JOB":"Job","PSA":"Salmos","PRO":"Proverbios","ECC":"Eclesiastés","SNG":"Cantar de los Cantares","WIS":"Sabiduría","SIR":"Eclesiástico","ISA":"Isaías","JER":"Jeremías","LAM":"Lamentaciones","BAR":"Baruc","EZK":"Ezequiel","DAN":"Daniel","HOS":"Oseas","JOL":"Joel","AMO":"Amós","OBA":"Abdías","JON":"Jonás","MIC":"Miqueas","NAM":"Nahúm","HAB":"Habacuc","ZEP":"Sofonías","HAG":"Ageo","ZEC":"Zacarías","MAL":"Malaquías","MAT":"Mateo","MRK":"Marcos","LUK":"Lucas","JHN":"Juan","ACT":"Hechos de los Apóstoles","ROM":"Romanos","1CO":"I Corintios","2CO":"II Corintios","GAL":"Gálatas","EPH":"Efesios","PHP":"Filipenses","COL":"Colosenses","1TH":"I Tesalonicenses","2TH":"II Tesalonicenses","1TI":"I Timoteo","2TI":"II Timoteo","TIT":"Tito","PHM":"Filemón","HEB":"Hebreos","JAS":"Santiago","1PE":"I Pedro","2PE":"II Pedro","1JN":"I Juan","2JN":"II Juan","3JN":"III Juan","JUD":"Judas","REV":"Apocalipsis"}
POETRY = {"PSA","SNG","PRO","JOB","WIS","SIR","ECC"}
SRC = "La Sagrada Biblia, traducida por Félix Torres Amat, Montaner y Simón, Barcelona 1883–1884"
d = json.load(gzip.open('/tmp/torres.json.gz'))
by_code = {b['code']: b for b in d['books']}
out = []
for code, slug, _en in BOOKS:
    b = by_code[code]; chapters = []
    for ch in b['chapters']:
        verses = {str(v[0]): v[1].strip() for v in ch['verses']}
        items_all = [{'v': v, 't': t} for v, t in verses.items()]
        if code in POETRY:
            blocks = [{'style': 'q1', 'items': [i]} for i in items_all]
        else:
            blocks = [{'style': 'p', 'items': items_all[i:i+5]} for i in range(0, len(items_all), 5)]
        chapters.append({'n': int(ch['label']), 'blocks': blocks, 'verses': verses})
    out.append({'code': code, 'slug': slug, 'name': NAMES[code], 'source_name': SRC, 'chapters': chapters})
p = Path('/tmp/biblia-audit/data/torres-amat.json')
p.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print('torres-amat.json:', len(out), 'books', sum(len(b['chapters']) for b in out), 'chapters', sum(len(c['verses']) for b in out for c in b['chapters']), 'verses')
