"""Download official BAN addresses for a commune."""
import csv,gzip,io,re,json,os,time,math
from pathlib import Path
import requests

def download(code):
 if not re.fullmatch(r'(?:\d{5}|2[AB]\d{3})',code): raise ValueError('INSEE')
 dept=code[:3] if code.startswith(('97','98')) else code[:2]
 errors=[]
 for base in ('https://files.data.gouv.fr/geo-datasets/ban/adresses/latest/csv/','https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/'):
  try:
   with requests.get(base+'adresses-'+dept+'.csv.gz',timeout=(10,45),stream=True) as response:
    response.raise_for_status()
    raw=bytearray()
    for chunk in response.iter_content(65536):
     raw.extend(chunk)
     if len(raw)>150000000: raise ValueError('download too large')
   data=gzip.decompress(raw).decode('utf-8-sig')
   reader=csv.DictReader(io.StringIO(data),delimiter=';' if ';' in data.splitlines()[0] else ',')
   if not {'code_insee','nom_voie','numero','lon','lat'}.issubset(reader.fieldnames or []): raise ValueError('schema')
   rows={}
   conflicts=set()
   for row in reader:
    if row['code_insee']!=code: continue
    street=row['nom_voie'].strip()
    number=row['numero'].strip()
    if not street or not number.isdigit() or int(number)<1: continue
    try: lon,lat=float(row['lon']),float(row['lat'])
    except (ValueError,TypeError): continue
    if not (math.isfinite(lon) and math.isfinite(lat) and -180<=lon<=180 and -90<=lat<=90): continue
    number=' '.join(filter(None,[number,(row.get('rep') or '').strip()]))
    key=(street.casefold(),number.casefold())
    value=dict(code_insee=code,rue=street,numero=number,lonlat=[lon,lat])
    if key in rows and rows[key]!=value: conflicts.add(key)
    rows[key]=value
   result=[v for k,v in rows.items() if k not in conflicts]
   if result:return result
   raise ValueError('empty commune')
  except Exception as e: errors.append(str(e))
 raise RuntimeError('; '.join(errors))

if __name__=='__main__':
 import sys
 code=sys.argv[1]
 rows=download(code)
 path=Path(sys.argv[2])/'ban'/f'{code}.json'
 path.parent.mkdir(parents=True,exist_ok=True)
 tmp=path.with_suffix('.tmp')
 tmp.write_text(json.dumps(dict(downloaded_at=time.time(),rows=rows),ensure_ascii=False))
 os.replace(tmp,path)
 print(f'BAN {code}: {len(rows)} addresses')
