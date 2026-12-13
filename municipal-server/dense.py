"""Read explicit numbered entries only, never infer apartment type or interpolate ranges."""
import datetime,fitz,re,json,sys
from pathlib import Path
def parse(raw,url):
 months='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
 out={}
 with fitz.open(stream=raw,filetype='pdf') as doc:
  for page in doc:
   text=page.get_text()
   if text.splitlines()[1:2]!=['GOUSSAINVILLE']:continue
   sector=int(re.search(r'SECTEUR ([12])  ·  [12]e[r]? jeudi',text)[1])
   if sector in out or 'DATES DE COLLECTE 2027' not in text:raise ValueError('édition')
   dates=[]
   for n,m in re.findall(r'Jeudi (\d+)(?:er)? (\w+)',text):
    date=datetime.date(2027,months.index(m)+1,int(n))
    if date.weekday()!=3 or (date.day-1)//7+1!=sector or date.month!=len(dates)+1:raise ValueError('date')
    dates.append(date.isoformat())
   if len(dates)!=12:raise ValueError('mois')
   roads=[]
   for block in page.get_text('dict')['blocks']:
    lines=[(l['bbox'][0],''.join(s['text'] for s in l['spans']).strip()) for l in block.get('lines',[])]
    if not lines or len(lines)<2 or abs(lines[0][0]-48.52)>1 or any(abs(x-303.64)>1 for x,t in lines[1:]):continue
    nums=''.join(t for _,t in lines[1:])
    if re.fullmatch(r'[1-9]\d*(?:-[1-9]\d*)*',nums):roads.append([lines[0][1],nums.split('-')])
   if not roads:raise ValueError('table')
   out[sector]=dict(dates=dates,roads=roads,page=page.number+1)
 if set(out)!={1,2}:raise ValueError('secteurs')
 return dict(source=url,sectors=list(out.values()))
if __name__=='__main__':
 root=Path(sys.argv[1])
 url=next(e['url'] for e in json.loads((root/'audit.json').read_text()) if e['name']=='dense.pdf')
 (root/'dense.json').write_text(json.dumps(parse((root/'dense.pdf').read_bytes(),url),ensure_ascii=False))
