"""Fresh Goussainville acquisition, independent of bundled address/city feeds."""
import hashlib,html,json,re,sys,time,urllib.parse
from datetime import datetime,timezone
from pathlib import Path
import requests,fitz
from annual import calendar
from notices import inspect

def run(root):
 root=Path(root);root.mkdir(exist_ok=False,parents=True)
 events=[]
 def get(url,name,year=None,published=None):
  host=urllib.parse.urlparse(url).hostname
  if host not in {'www.ville-goussainville.fr','www.sigidurs.fr','geo.api.gouv.fr','ps.calameoassets.com','d.calameo.com','adresse.data.gouv.fr'} or not url.startswith('https://'):raise ValueError(host)
  for attempt in range(3):
   r=None;data=bytearray()
   try:
    with requests.get(url,timeout=(8,45),stream=True,allow_redirects=False) as r:
     for block in r.iter_content(65536):
      data.extend(block)
      if len(data)>60000000:raise ValueError('limite')
     if r.status_code!=200:raise ValueError(r.status_code)
    (root/name).write_bytes(data)
    return bytes(data)
   except (ValueError,requests.RequestException) as exc:
    if attempt==2:raise ValueError(name+' HTTP '+str(r.status_code if r is not None else type(exc).__name__)) from None
    time.sleep(2**attempt)
   finally:
    events.append(dict(name=name,code='95280',issuer=host,url=url.split('?_token_')[0],download=datetime.now(timezone.utc).isoformat(),published=published,year=year,http=r.status_code if r is not None else None,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),modified=r.headers.get('Last-Modified') if r is not None else None,etag=r.headers.get('ETag') if r is not None else None))
    (root/'audit.json').write_text(json.dumps(events,indent=2))
 def attempt(name,func):
  try:return func()
  except Exception as e: print(name,type(e).__name__,str(e)[:80],flush=True)
 town='https://www.ville-goussainville.fr'
 geo=json.loads(get('https://geo.api.gouv.fr/communes/95280?fields=nom,codeEpci','geo.json'))
 home=get(town+'/','home').decode()
 link=re.search('href="(/[^"]*proprete.htm)"',home)[1]
 page=get(town+link,'proprete').decode()
 if geo['nom']!='Goussainville' or not re.search('calendrier complet Sigidurs',page,re.I):raise ValueError('autorité')
 print('Autorité Sigidurs',geo,flush=True)
 def annex():
  u=html.unescape(re.search('href="([^"]*Collecte-Mensuelle[^"]+pdf)"',page)[1])
  get(town+u,'liste.pdf')
 attempt('liste',annex)
 wp='https://www.sigidurs.fr/wp-json/wp/v2/'
 def pdf():
  media=json.loads(get(wp+'media?search=goussainville&per_page=100&_fields=source_url,date','media.json'))
  for y in (2026,2027):
   matches=[m for m in media if re.search('calendrier.*'+str(y)+'.*goussainville.*pdf$',m['source_url'],re.I)]
   if not matches:continue
   m=max(matches,key=lambda m:m['date'])
   raw=get(m['source_url'],str(y)+'.pdf',y,m['date'])
   year,reports=inspect(raw)
   if year!=y:raise ValueError('millésime')
   print('PDF',year,reports,flush=True)
 attempt('pdf',pdf)
 def books():
  posts=json.loads(get(wp+'posts?search=calendrier&per_page=20&_fields=link,date,content','posts.json'))
  def dense():
   from dense import parse
   url=next(u for post in posts for u in re.findall(r'https://www[.]sigidurs[.]fr/[^" ]+Collectifs_denses_2027.pdf',post['content']['rendered']))
   result=parse(get(url,'dense.pdf',2027),url)
   (root/'dense.json').write_text(json.dumps(result,ensure_ascii=False))
   print('collectifs',[(s['page'],len(s['roads'])) for s in result['sectors']],flush=True)
  attempt('collectifs',dense)
  for sub in sorted(set(re.findall(r'https://www\.calameo\.com/subscriptions/(\d{1,10})',str(posts)))):
   try:
    items=json.loads(get('https://d.calameo.com/public/account/book/get?step=100&account=5578286&subscription='+sub,sub+'.json'))['content']['list']
   except ValueError as exc:
    from goussainville import BOOK
    print('::warning::Catalogue indisponible',exc,'Contrôle du dernier lien éditeur connu uniquement.',flush=True)
    items=[dict(name='Goussainville',date=None,url=dict(read=BOOK))]
   for b in items:
    if b['name'].strip().casefold()!='goussainville':continue
    print('livre',b['date'],b['url']['read'],flush=True)
    key=b['url']['read'].split('/')[-1]
    if not re.fullmatch('005578286[a-f0-9]{12}',key):continue
    meta=json.loads(get('https://d.calameo.com/viewer/book/get?bkcode='+key,'meta.json'))['content']
    token=meta['features']['urlsigning']
    year=None
    for i in [1,5,6,8,4,2,3,7]:
     url='https://ps.calameoassets.com/'+meta['key']+f'/p{i}.svgz?_token_=exp={token["expires"]}~acl={token["path"]}~hmac={token["signature"]}'
     raw=get(url,f'p{i}.svg',year,b['date']).decode()
     if i==1:
      cover=re.findall('<text[^>]+>([^<]+)',raw)
      if cover[1:]!=['Calendrier','de','collecte','GOUSSAINVILLE']:raise ValueError('couverture')
      year=int(cover[0]);events[-1]['year']=year
     if i==5:
      days=calendar(raw,year);print('végétaux',year,days,flush=True)
      (root/'green.json').write_text(json.dumps({year:days}))
 attempt('livre',books)
 attempt('arrêtés',lambda:get(town+'/16955-les-arretes-de-voirie.htm','arretes'))
 attempt('parking',lambda:get(town+'/14729-stationnement-et-deplacements.htm','parking'))
 get('https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/adresses-95.csv.gz','ban.gz')
if __name__=='__main__':run(sys.argv[1])
