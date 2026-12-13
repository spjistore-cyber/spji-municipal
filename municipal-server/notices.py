"""Read published Sigidurs calendars. Never infer postponements from public holidays."""
import hashlib,json,re
from datetime import date
from pathlib import Path
import fitz

CATALOG='https://www.sigidurs.fr/wp-json/wp/v2/media?search=goussainville&per_page=100&_fields=source_url'
MONTHS='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
DAYS='lundi mardi mercredi jeudi vendredi samedi dimanche'.split()
DATE=r'(?:(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche) )?(\d{1,2})(?:er)? ([a-zéû]+) (20\d\d)'
MOVE=re.compile(r'(?:se fera|aura lieu|est décalée|est reportée) (?:le|au) '+DATE+r' au lieu du '+DATE)
def parsed(parts):
    day,n,m,y=parts
    d=date(int(y),MONTHS.index(m)+1,int(n))
    if day and day!=DAYS[d.weekday()]: raise ValueError('Jour incohérent')
    return d

def changes(text,year):
    text=' '.join(text.lower().split())
    out=[]
    for hit in MOVE.finditer(text):
        new,old=parsed(hit.groups()[:4]),parsed(hit.groups()[4:])
        if old.year!=year or not 1<=abs((new-old).days)<=21: raise ValueError('Report incohérent')
        before=text[:hit.start()]
        if 'encombrants' not in before: continue
        table=before.rsplit('encombrants',1)[1].split('déc.')[-1]
        cells=re.findall(r'\b\d{1,2}\b',table)
        if len(cells)!=36: continue
        sectors=[i for i in range(3) if int(cells[12*i+new.month-1])==new.day]
        if len(sectors)!=1: raise ValueError('Secteur ambigu')
        out.append(dict(stream='bulky',sector=sectors[0],original=str(old),replacement=str(new)))
    return out

def inspect(raw):
    if not raw.startswith(b'%PDF-'): raise ValueError('Format')
    with fitz.open(stream=raw,filetype='pdf') as doc:
        if doc.needs_pass or not 2<=len(doc)<=20: raise ValueError('Document inaccessible')
        cover=' '.join(doc[0].get_text().lower().split())
        match=re.search(r'\b(20\d\d) calendrier de collecte goussainville\b',cover)
        if not match: raise ValueError('Couverture')
        year=int(match[1]); found={}
        for page in doc:
            for move in changes(page.get_text(),year):
                key=move['sector'],move['original']
                if key in found and found[key]!=move: raise ValueError('Reports contradictoires')
                found[key]=move
        return year,list(found.values())

def scan(folder,get):
    root=Path(folder);root.mkdir(parents=True,exist_ok=True)
    records=[]
    for item in json.loads(get(CATALOG,{'www.sigidurs.fr'})):
        url=item.get('source_url','')
        if not re.fullmatch(r'https://www\.sigidurs\.fr/wp-content/uploads/20\d\d/\d\d/[\w.-]*goussainville[\w.-]*\.pdf',url,re.I): continue
        if 'calendrier' not in url.lower() and not url.lower().endswith('/goussainville.pdf'): continue
        raw=get(url,{'www.sigidurs.fr'})
        digest=hashlib.sha256(raw).hexdigest()
        if not raw.startswith(b'%PDF-'): continue
        file=root/(digest+'.pdf')
        if not file.exists(): file.write_bytes(raw)
        try: year,moves=inspect(raw)
        except ValueError:
            records.append(dict(url=url,sha256=digest,status='review'))
            continue
        records.append(dict(url=url,sha256=digest,year=year,reports=moves,status='read'))
    if not records: raise ValueError('Catalogue vide')
    (root/'index.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
    return records
if __name__=='__main__':
    from server import fetch
    print(json.dumps(scan('data/sigidurs',fetch),ensure_ascii=False,indent=2))
