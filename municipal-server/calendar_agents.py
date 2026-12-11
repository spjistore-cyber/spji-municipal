"""Conservative text adapter: only explicit, complete street-scoped tables.
Unstructured maps and ambiguous prose are not published.
"""
import re
from datetime import date

def read_agent(pages, code, year, source):
    rows=[]
    # Supported format: Rue | Numéro (or TOUS) | Bac | Couleur | Dates
    for page in pages:
        for line in page['text'].splitlines():
            parts=[p.strip() for p in line.split('|')]
            if len(parts)!=5: continue
            street,number,kind,color,dates=parts
            if not re.match(r'^(rue|avenue|boulevard|impasse|allée|chemin|place)\s+\S',street,re.I): continue
            if number!='TOUS' and not re.fullmatch(r'\d+[a-zA-Z]?',number): continue
            if not kind or not color: continue
            try:
                ds=[date.fromisoformat(x.strip()) for x in dates.split(',')]
                if not ds or any(d.year!=year for d in ds): continue
            except ValueError: continue
            rows.append(dict(code_insee=code,rue=street,numero=None if number=='TOUS' else number,scope='street' if number=='TOUS' else 'address',type_bac=kind,couleur=color,dates=sorted({d.isoformat() for d in ds}),valid_from=f'{year}-01-01',valid_until=f'{year}-12-31',source=source,source_page=page['page']))
    return rows

def validation_agent(rows):
    groups={}
    for r in rows:
        key=(r['code_insee'],r['rue'].casefold(),r['numero'],r['type_bac'].casefold(),r['valid_from'])
        groups.setdefault(key,[]).append(r)
    return [rs[0] for rs in groups.values() if all((r['dates'],r['couleur'])==(rs[0]['dates'],rs[0]['couleur']) for r in rs)]
