from datetime import date,timedelta
from urllib.parse import urlencode
import json,re,unicodedata
BASE='https://data.nantesmetropole.fr/api/explore/v2.1/catalog/datasets/244400404_jours-collectes-dechets-nantes/records'
DAYS={'lundi':0,'mardi':1,'mercredi':2,'jeudi':3,'vendredi':4,'samedi':5,'dimanche':6}
def norm(s):
 return ' '.join(re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()))
def download(fetch,hosts):
 rows=[]; offset=0; expected=None; seen=set()
 while True:
  p=json.loads(fetch(BASE+'?'+urlencode({'limit':100,'offset':offset,'order_by':'rivoli,libelle'}),hosts))
  batch=p['results']; total=p['total_count']
  if not isinstance(batch,list) or type(total) is not int or not 0<=total<=10000 or (not batch and offset<total) or offset+len(batch)>total: raise ValueError('incomplete Nantes dataset')
  if expected is not None and total!=expected: raise ValueError('Nantes dataset changed during download')
  expected=total
  fingerprint=json.dumps(batch,sort_keys=True)
  if batch and fingerprint in seen: raise ValueError('repeated Nantes page')
  seen.add(fingerprint)
  rows.extend(batch); offset+=len(batch)
  if offset==total:return rows
def records(rows,today):
 groups={}
 for r in rows:
  if isinstance(r,dict) and norm(r.get('commune',''))=='nantes' and r.get('libelle'):groups.setdefault(norm(r['libelle']),[]).append(r)
 def easter(y):
  a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4;l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;n=h+l-7*m+114
  return date(y,n//31,n%31+1)
 end=today+timedelta(days=28); holidays=set()
 for y in range(today.year,end.year+1):
  holidays.update(date(y,m,d) for m,d in [(1,1),(5,1),(5,8),(7,14),(8,15),(11,1),(11,11),(12,25)])
  holidays.update(easter(y)+timedelta(days=n) for n in (1,39,50))
 weeks={d-timedelta(days=d.weekday()) for d in holidays}; out=[]
 for group in groups.values():
  if len(group)!=1:continue
  r=group[0]
  if norm(r.get('type_collecte',''))!='unique' or norm(r.get('mode_collecte',''))!='bacs' or norm(r.get('prestation_collecte',''))!='bacs bleus et bacs jaunes' or any(r.get(k) for k in ('obs_prestation_collecte','obs_jour_collecte','obs_quartier')):continue
  for field,color in [('bleu_jour_collecte','bleu'),('jaune_jour_collecte','jaune')]:
   day=DAYS.get(norm(r.get(field,'')))
   if day is None:continue
   dates=[str(d) for n in range(29) if (d:=today+timedelta(days=n)).weekday()==day and d-timedelta(days=d.weekday()) not in weeks]
   if dates:out.append(dict(code_insee='44109',rue=r['libelle'],scope='street',type_bac='Bac '+color,couleur=color,dates=dates,valid_from=str(today),valid_until=str(end),source=BASE))
 return out
