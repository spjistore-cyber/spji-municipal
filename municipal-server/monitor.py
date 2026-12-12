"""Check the digital collection announced by Sigidurs without trusting external links."""
import json,re
from server import fetch
from goussainville import BOOK

NEWS = 'https://www.sigidurs.fr/2026/11/30/distribution-tout-le-mois-de-decembre/'
def check(get=fetch):
    page=get(NEWS,{'www.sigidurs.fr'}).decode('utf8')
    match=re.search(r'https://www.calameo.com/subscriptions/([0-9]{1,10})',page)
    if not match:
        raise ValueError('Annonce Sigidurs modifiée')
    url='https://d.calameo.com/public/account/book/get?step=100&account=5578286&subscription='+match[1]
    result=json.loads(get(url,{'d.calameo.com'}))['content']
    books=[v for v in result['list'] if v['name'].strip().casefold()=='goussainville']
    if len(books)!=1 or books[0]['url']['read']!=BOOK or books[0]['document']['pages']!=8 or books[0]['date']!='2026-11-26':
        raise ValueError('Publication 2027 modifiée, nouvelle analyse nécessaire')
    return BOOK

if __name__=='__main__':
    print(check())
