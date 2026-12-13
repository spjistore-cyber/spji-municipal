"""Restrict cached weekly estimates to mutually consistent map candidates."""
import csv,gzip,json,sys
from pathlib import Path
from control import measure

def restrict(root,source,target):
 root=Path(root)
 values=measure(root)
 city=json.loads(Path(source).read_text())
 with gzip.open(root/'ban.gz','rt',encoding='utf-8-sig') as f:
  rows=[r for r in csv.DictReader(f,delimiter=';') if r['code_insee']=='95280']
 lookup={}
 for i,r in enumerate(rows):
  key=(' '.join(filter(None,[r['numero'],r['rep'],r['nom_voie']])),r['lon'],r['lat'])
  lookup[key]=i if key not in lookup else None
 for row in city['addresses']:
  key=(row[0],str(row[4]),str(row[5]))
  i=lookup.get(key)
  for j,(kind,codes) in enumerate([('gris',range(6)),('jaune',[0,6,1])],1):
   if i is None:row[j]=-1;continue
   a,b=[values[str(y)+'-'+kind][i] for y in (2026,2027)]
   if a<0 or a!=b or row[j]!=codes[a]:row[j]=-1
 print('retained',*[sum(r[i]>=0 for r in city['addresses']) for i in [1,2]])
 Path(target).write_text(json.dumps(city,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':restrict(*sys.argv[1:])
