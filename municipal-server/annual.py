"""Read the public Sigidurs viewer. Only accept the verified Goussainville layout."""
from datetime import date
import hashlib,json,re
# Imports du serveur différés pour le lecteur autonome.
def fetch(*args):
    from server import fetch as download
    return download(*args)

NEWS='https://www.sigidurs.fr/wp-json/wp/v2/posts?search=calendrier&per_page=20&_fields=link,date,content'
MAPS={
 4:'6720b77a5eea45faba0cad0973bf3c3cf8642b6167de410afaf4f93eb70fa135',
 6:'a53a3f842ea50407804210526c95c4e214f2444bc0ed35528e079c793db5459e',
 8:'7382853b7b5e42283e963a9e45b39eac451b3e9be4b8d7d53695b7e7280bd4c8'}
def calendar(page,year):
    if 'DÉCHETS VÉGÉTAUX' not in page or '>JEUDI<' not in page:
        raise ValueError('Légende végétaux')
    rows=re.findall(r'<text class="ff3 fc4" transform="matrix\([^)]*? ([\d.]+) ([\d.]+)\)" dx="([^"]+)">([/\d]+)</text>',page)
    if len(rows)!=5:
        raise ValueError('Tableau végétaux')
    months=[[] for _ in range(12)]
    for i,(x,y,dx,text) in enumerate(rows):
        offsets=list(map(float,dx.split()))
        if len(offsets)!=len(text) or abs(float(y)-756-i*48.5)>3:
            raise ValueError('Alignement')
        # Digit advances are 6-12 font units. Column pitch is 64 pixels at 1.66x.
        cells={}
        m=round((float(x)-230)/64)
        if abs(float(x)-230-64*m)>15:
            raise ValueError('Origine')
        for gap,c in zip(offsets,text):
            if gap>10:
                jump=round((gap+9*len(cells[m]))*1.66/64)
                if jump<1 or (i<4 and jump!=1):
                    raise ValueError('Espacement')
                m+=jump
            cells[m]=cells.get(m,'')+c
        if (i<4 and list(cells)!=list(range(12))) or min(cells)<0 or max(cells)>11:
            raise ValueError('Colonnes')
        for m,v in cells.items():
            if v=='/': continue
            d=date(year,m+1,int(v))
            if d.weekday()!=3 or (months[m] and int(v)<=int(months[m][-1])):
                raise ValueError('Jour incohérent')
            months[m].append(v)
    if not all(months) or not 25<=sum(map(len,months))<=45:
        raise ValueError('Couverture')
    return ';'.join(' '.join(month) for month in months)

def read(book,get=fetch):
    if not re.fullmatch(r'https://www\.calameo\.com/read/005578286[a-f0-9]{12}',book):
        raise ValueError('Éditeur')
    meta=json.loads(get('https://d.calameo.com/viewer/book/get?bkcode='+book.split('/')[-1],{'d.calameo.com'}))['content']
    token=meta['features']['urlsigning']
    def page(n):
        url='https://ps.calameoassets.com/'+meta['key']+f'/p{n}.svgz?_token_=exp={token["expires"]}~acl={token["path"]}~hmac={token["signature"]}'
        try: return get(url,{'ps.calameoassets.com'})
        except Exception: raise ValueError('Page indisponible') from None
    cover=re.findall('<text[^>]+>([^<]+)',page(1).decode())
    if cover[1:]!=['Calendrier','de','collecte','GOUSSAINVILLE']:
        raise ValueError('Couverture')
    year=int(cover[0])
    for n,digest in MAPS.items():
        if hashlib.sha256(page(n)).hexdigest()!=digest:
            raise ValueError('Carte ou légende modifiée')
    return year,calendar(page(5).decode(),year)

def discover(get=fetch):
    from goussainville import GREEN, BOOK
    result={}
    posts=json.loads(get(NEWS,{'www.sigidurs.fr'}))
    for sub in sorted(set(re.findall(r'https://www\.calameo\.com/subscriptions/(\d{1,10})',str(posts)))):
        url='https://d.calameo.com/public/account/book/get?step=100&account=5578286&subscription='+sub
        for item in json.loads(get(url,{'d.calameo.com'}))['content']['list']:
            if item['name'].strip().casefold()!='goussainville' or item['date']<'2026-11-26': continue
            book=item['url']['read']
            year,days=read(book,get)
            if year==2027 and (days!=GREEN[year] or book!=BOOK):
                raise ValueError('Révision 2027')
            if year in result or not 2027<=year<=date.today().year+1:
                raise ValueError('Millésime ambigu')
            result[year]=(book,days)
    if not result: raise ValueError('Aucune publication')
    return result
if __name__=='__main__': print(discover())
