import re, json
from urllib.parse import urlencode
DEPTS=('75','77','78','91','92','93','94','95')
def directory(fetch):
 out={}; failures=[]
 for dept in DEPTS:
  try:
   rows=json.loads(fetch('https://geo.api.gouv.fr/departements/'+dept+'/communes?fields=nom,code&format=json'))
   if not isinstance(rows,list) or not rows: raise ValueError('empty directory')
   for r in rows:
    if re.fullmatch(dept+r'\d{3}',str(r.get('code',''))): out[r['code']]={'name':r['nom'],'department':dept}
  except Exception: failures.append(dept)
 return out,failures

def candidates(city,fetch):
 result=[]
 for kind,query in [('parking','stationnement '+city),('waste','collecte déchets '+city)]:
  data=json.loads(fetch('https://www.data.gouv.fr/api/1/datasets/?'+urlencode({'q':query,'page_size':20})))
  for ds in data.get('data',[]):
   if any(b.get('kind')=='public-service' for b in (ds.get('organization') or {}).get('badges',[])):
    result.append({'kind':kind,'title':ds.get('title'),'url':ds.get('page'),'status':'candidate'})
 return result

def status(directory,records):
 out={d:{'communes':0,'parking_records':0,'waste_records':0} for d in DEPTS}
 for c in directory: out[c[:2]]['communes']+=1
 for r in records:
  d=str(r.get('code_insee',''))[:2]
  if d in out:
   if r.get('stationnement') in ('alterne_standard','sans_alternance'): out[d]['parking_records']+=1
   if r.get('dates'): out[d]['waste_records']+=1
 return out
