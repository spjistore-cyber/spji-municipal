import re, json
from urllib.parse import urlencode
DEPTS=tuple(f'{n:02d}' for n in range(1,96) if n!=20)+('2A','2B','971','972','973','974','976')
def department(code):
 code=str(code)
 return code[:3] if code.startswith('97') else code[:2]
def directory(fetch):
 out={}; failures=[]
 try:
  rows=json.loads(fetch('https://geo.api.gouv.fr/communes?fields=nom,code&format=json'))
  if not isinstance(rows,list): raise ValueError('invalid directory')
  for r in rows:
   if isinstance(r,dict) and re.fullmatch(r'(?:[0-9]{2}|2[AB])[0-9]{3}',str(r.get('code',''))) and department(r['code']) in DEPTS and r.get('nom'):
    out[r['code']]={'name':r['nom'],'department':department(r['code'])}
  if len(out)>30000 and set(v['department'] for v in out.values())==set(DEPTS): return out,[]
 except Exception: pass
 for dept in DEPTS:
  try:
   rows=json.loads(fetch('https://geo.api.gouv.fr/departements/'+dept+'/communes?fields=nom,code&format=json'))
   if not isinstance(rows,list) or not rows: raise ValueError('empty directory')
   for r in rows:
    if isinstance(r,dict) and re.fullmatch(r'(?:[0-9]{2}|2[AB])[0-9]{3}',str(r.get('code',''))) and department(r['code'])==dept: out[r['code']]={'name':r['nom'],'department':dept}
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
 for c in directory:
  if department(c) in out: out[department(c)]['communes']+=1
 for r in records:
  d=department(r.get('code_insee',''))
  if d in out:
   if r.get('stationnement') in ('alterne_standard','sans_alternance'): out[d]['parking_records']+=1
   if r.get('dates'): out[d]['waste_records']+=1
 return out
