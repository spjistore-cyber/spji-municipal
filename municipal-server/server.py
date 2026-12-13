import os, json, sqlite3, re, hashlib, threading, time, unicodedata
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse, urljoin
import requests, fitz
from goussainville import PDF, BOOK, export_city
from map_agents import map_inventory, map_records
from calendar_agents import read_agent, validation_agent
from municipal_coverage import directory, candidates, status, DEPTS
from fastapi import Query
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
ROOT=Path(os.environ.get('DATA_DIR','data')); ROOT.mkdir(parents=True,exist_ok=True)
DB=ROOT/'municipal.sqlite'; CONFIG=Path(os.environ.get('SOURCE_CONFIG','sources.json'))
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',str(s).lower()) if not unicodedata.combining(c))
def db():
 c=sqlite3.connect(DB,timeout=30); c.execute('create table if not exists sources(url text primary key, updated text, payload text)'); return c
def fetch(url,hosts):
 if urlparse(url).scheme!='https' or urlparse(url).hostname not in hosts: raise ValueError('host not allowed')
 for attempt in range(5):
  if urlparse(url).scheme!='https' or urlparse(url).hostname not in hosts: raise ValueError('redirect host not allowed')
  with requests.get(url,timeout=(10,45),stream=True,allow_redirects=False,headers={'User-Agent':'SPJI-Municipal/2.1 (public data)'}) as r:
   if r.status_code in (301,302,303,307,308):
    if not r.headers.get('Location'): raise ValueError('missing redirect location')
    url=urljoin(url,r.headers['Location']); continue
   if r.status_code!=200: raise ValueError(f'HTTP {r.status_code}')
   out=bytearray()
   for chunk in r.iter_content(65536):
    out.extend(chunk)
    if len(out)>25_000_000: raise ValueError('document too large')
   return bytes(out)
 raise ValueError('too many redirects')

def extract_pdf(raw):
 pages=[]
 with fitz.open(stream=raw,filetype='pdf') as doc:
  for i,p in enumerate(doc):
   text=p.get_text(); method='text'
   if len(text.strip())<80:
    try: text=p.get_text(textpage=p.get_textpage_ocr(language='fra',dpi=180,full=True)); method='ocr'
    except Exception: method='ocr_unavailable'
   pages.append({'page':i+1,'text':text,'method':method,'drawings':len(p.get_drawings())})
 return pages
def valid_records(payload):
 if payload.get('schema')!=1: raise ValueError('schema')
 rows=payload['records']; assert isinstance(rows,list)
 for r in rows:
  if not re.fullmatch(r'(?:[0-9]{2}|2[AB])[0-9]{3}',str(r.get('code_insee',''))) or not r.get('rue') or r.get('scope') not in ('street','address') or (r['scope']=='address' and r.get('numero') is None) or (r['scope']=='street' and r.get('numero') is not None): raise ValueError('scope')
  if urlparse(r.get('source','')).scheme!='https': raise ValueError('source')
  start=datetime.strptime(r['valid_from'],'%Y-%m-%d'); end=datetime.strptime(r['valid_until'],'%Y-%m-%d')
  if start>end: raise ValueError('period')
  for d in r.get('dates',[]):
   if not start<=datetime.strptime(d,'%Y-%m-%d')<=end: raise ValueError('date')
 return rows
def refresh():
 config=json.loads(CONFIG.read_text()); hosts=set(config['allowed_hosts']); sources=[s for s in config['sources'] if s['kind'] not in ('nantes_weekly','nantes_parking_zones') or config.get('enable_nantes',False)]; year=datetime.now(ZoneInfo('Europe/Paris')).year
 for city in config.get('sigidurs_cities',[]):
  for y in (year,year+1):
   try:
    from urllib.parse import urlencode
    url='https://www.sigidurs.fr/wp-json/wp/v2/media?'+urlencode({'per_page':50,'search':f'calendrier {y} {city}'})
    for item in json.loads(fetch(url,hosts)):
     u=item.get('source_url',''); name=norm(urlparse(u).path)
     if urlparse(u).hostname in hosts and name.endswith('.pdf') and str(y) in name and norm(city).replace(' ','-') in name and 'calendrier' in name: sources.append({'url':u,'kind':'pdf'})
   except Exception as e: print('discovery:',city,str(e),flush=True)
   try:
    from urllib.parse import urlencode
    from html.parser import HTMLParser
    class Links(HTMLParser):
     def __init__(self): super().__init__(); self.urls=[]
     def handle_starttag(self,tag,attrs):
      if tag=='a': self.urls.append(dict(attrs).get('href',''))
    search='https://www.sigidurs.fr/?'+urlencode({'s':f'calendrier {y} {city}'})
    parser=Links(); parser.feed(fetch(search,hosts).decode('utf-8',errors='replace'))
    for href in parser.urls:
     u=urljoin(search,href); name=norm(urlparse(u).path)
     if urlparse(u).hostname=='www.sigidurs.fr' and name.endswith('.pdf') and str(y) in name and norm(city).replace(' ','-') in name and 'calendrier' in name:
      sources.append({'url':u,'kind':'pdf'})
   except Exception as e: print('HTML discovery:',city,str(e),flush=True)
 unique={}
 for s in sources: unique.setdefault(s['url'],s)
 for s in unique.values():
  try:
   if s['kind'] in ('nantes_weekly','nantes_parking_zones'):
    if s['kind']=='nantes_weekly':
     from nantes_open_data import download, records
     result={'kind':s['kind'],'status':'partial_weekly','records':valid_records({'schema':1,'records':records(download(fetch,hosts),datetime.now(ZoneInfo('Europe/Paris')).date())})}
    else:
     from parking_zones import download
     result={'kind':s['kind'],'status':'informational_zones','zones':download(fetch,hosts),'records':[]}
    with db() as c: c.execute('insert or replace into sources values(?,?,?)',(s['url'],datetime.now(ZoneInfo('Europe/Paris')).isoformat(),json.dumps(result,ensure_ascii=False)))
    continue
   raw=fetch(s['url'],hosts); digest=hashlib.sha256(raw).hexdigest()
   if s['kind']=='pdf':
    if s['url']==PDF:
     try:
      ban=ROOT/'ban/95280.json'
      if ban.exists() and 0 <= time.time()-json.loads(ban.read_text())['downloaded_at'] < 86400:
       addresses=json.loads(ban.read_text())['rows']
      else:
       from ban_addresses import download
       try: addresses=download('95280')
       except Exception:
        if not ban.exists() or not 0 <= time.time()-json.loads(ban.read_text())['downloaded_at'] < 604800: raise
        addresses=json.loads(ban.read_text())['rows']
      export_city(ROOT,addresses,raw)
     except Exception as e: print('Goussainville:',str(e),flush=True)
    pages=extract_pdf(raw); result={'kind':'pdf','sha256':digest,'pages':pages,'map_inventory':map_inventory(raw),'status':'requires_sector_validation'}
    if s.get('format')=='explicit_street_table' and s.get('code_insee') and s.get('year'):
     records=validation_agent(read_agent(pages,s['code_insee'],int(s['year']),s['url'])); result['records']=valid_records({'schema':1,'records':records}); result['status']='explicit_rows' if records else 'requires_sector_validation'
    if s.get('map_profile'):
     records=validation_agent(map_records(raw,s['map_profile'],s['url'])); result['records']=valid_records({'schema':1,'records':records}); result['status']='calibrated_map' if records else 'requires_sector_validation'
   elif s['kind']=='structured': result={'kind':'structured','sha256':digest,'records':valid_records(json.loads(raw))}
   else: continue
   with db() as c: c.execute('insert or replace into sources values(?,?,?)',(s['url'],datetime.now(ZoneInfo('Europe/Paris')).isoformat(),json.dumps(result,ensure_ascii=False)))
  except Exception as e: print('source failure:',s['url'],str(e),flush=True)
def refresh_directory():
 cities,failed=directory(lambda u:fetch(u,{"geo.api.gouv.fr"}));
 if cities:
  path=ROOT/"directory.json"; previous=json.loads(path.read_text())["communes"] if path.exists() else {}; previous.update(cities); tmp=path.with_suffix(".tmp"); tmp.write_text(json.dumps({"communes":previous,"failed":failed},ensure_ascii=False)); tmp.replace(path)
def loop(stop):
 while not stop.is_set():
  try: refresh()
  except Exception as e: print('refresh failure:',str(e),flush=True)
  try: refresh_directory()
  except Exception as e: print('directory failure:',str(e),flush=True)
  stop.wait(21600)
@asynccontextmanager
async def lifespan(app):
 stop=threading.Event(); threading.Thread(target=loop,args=(stop,),daemon=True).start(); yield; stop.set()
app=FastAPI(title='SPJI Municipal',version='4.12',lifespan=lifespan)
@app.get('/95280.json')
def goussainville_feed():
 path=ROOT/'95280.json'
 if not path.exists(): raise HTTPException(503,'Calendrier en préparation')
 return json.loads(path.read_text(encoding='utf8'))

@app.get('/')
def root():
 return {'service':'SPJI Municipal','docs':'/docs','health':'/health'}
@app.get('/health')
def health():
 with db() as c: rows=c.execute('select url,updated,payload from sources').fetchall()
 return {'sources':[{'url':u,'updated':t,'kind':json.loads(p)['kind'],'status':json.loads(p).get('status','structured')} for u,t,p in rows]}
@app.get('/feed.json')
def feed(code: str|None=None):
 with db() as c: rows=c.execute('select payload from sources').fetchall()
 records=[r for (p,) in rows for r in json.loads(p).get('records',[]) if code is None or str(r['code_insee'])==code]
 return {'schema':1,'records':records}

@app.get('/coverage')
def coverage_report():
 path=ROOT/'directory.json'
 data=json.loads(path.read_text()) if path.exists() else {'communes':{},'failed':list(DEPTS)}
 return {'departments':status(data['communes'],feed()['records']),'directory_failures':data['failed'],'exhaustive':False}
@app.get('/discover/{code}')
def discover_city(code: str):
 if not re.fullmatch(r'(?:[0-9]{2}|2[AB])[0-9]{3}',code): raise HTTPException(400,'Invalid code')
 path=ROOT/'directory.json'
 if not path.exists(): raise HTTPException(503,'Directory not available')
 city=json.loads(path.read_text())['communes'].get(code)
 if not city: raise HTTPException(404,'Unknown commune')
 try: return {'code':code,'sources':candidates(city['name'],lambda u:fetch(u,{'www.data.gouv.fr'})),'verified':False}
 except Exception: raise HTTPException(503,'Discovery unavailable')

@app.get('/parking-zones/{code}')
def parking_zones(code: str, lon: float=Query(...,ge=-180,le=180), lat: float=Query(...,ge=-90,le=90)):
 from parking_zones import lookup, SOURCE, BASE
 if code!='44109': return {'status':'unsupported','zones':[]}
 with db() as c: row=c.execute('select updated,payload from sources where url=?',(BASE,)).fetchone()
 if not row: return {'status':'unavailable','zones':[]}
 try:
  stamp=datetime.fromisoformat(row[0]); age=(datetime.now(ZoneInfo('Europe/Paris'))-stamp).total_seconds()
  if not 0<=age<=86400: return {'status':'stale','zones':[]}
 except (ValueError,TypeError): return {'status':'stale','zones':[]}
 zones=lookup(json.loads(row[1]).get('zones',{}),lon,lat)
 return {'status':'informational' if len(zones)==1 else 'ambiguous' if zones else 'unknown','zones':zones,'source':SOURCE,'updated':row[0],'permission_to_park':None}

@app.get('/municipal-guidance/{code}')
def municipal_guidance(code: str):
 if code!='95280': return {'status':'unsupported','parking':None,'collection':None}
 return {'status':'partial','parking':{'scope':'commune_information','street_verified':False,'rule':'alterne_standard','first_half':'odd','second_half':'even','source':'https://www.ville-goussainville.fr/14729-stationnement-et-deplacements.htm','orders':'https://www.ville-goussainville.fr/16955-les-arretes-de-voirie.htm'},'collection':{'year':2026,'years':[2026,2027],'sources':[PDF,BOOK],'feed':'/95280.json','sector_required':True,'source':'https://www.sigidurs.fr/wp-content/uploads/2025/12/CALENDRIER-2026-8p-GOUSSAINVILLE.pdf'}}

@app.get('/sector-review/{code}')
def sector_review(code: str):
 if code!='95280': raise HTTPException(404,'No configured sector review')
 with db() as c:
  rows=c.execute('select url,updated,payload from sources').fetchall()
 documents=[]
 for url,updated,payload in rows:
  if urlparse(url).hostname!='www.sigidurs.fr' or 'goussainville' not in url.lower(): continue
  p=json.loads(payload)
  if p.get('kind')!='pdf': continue
  documents.append({'source':url,'updated':updated,'sha256':p.get('sha256'),'status':p.get('status'),'pages':p.get('pages',[]),'map_inventory':p.get('map_inventory',[])})
 return {'code':code,'documents':documents,'sector_verified':False}

@app.get('/collection-policy/{code}')
def collection_policy(code: str):
 if code!='95280': return {'status':'unknown'}
 return {'status':'verified_general_policy','effective_from':'2027-01-01','bulky_waste':{'house':'appointment','small_collective':'appointment','large_collective':'address_verification_required','unknown_housing':'unknown','max_appointments_per_year':12,'source':'https://www.sigidurs.fr/2026/09/25/nouveau-des-janvier-2027/'},'calendar_announcement':'https://www.sigidurs.fr/2026/11/30/distribution-tout-le-mois-de-decembre/'}
