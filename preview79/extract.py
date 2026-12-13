"""Extract collection sectors from the pinned 2026 Est Ensemble map in a private build directory."""
from pathlib import Path
import urllib.request,hashlib
url='https://www.est-ensemble.fr/sites/default/files/est_ensemble_cartecollecte_a4_bobigny_bd.pdf'
raw=urllib.request.urlopen(url,timeout=30).read()
if hashlib.sha256(raw).hexdigest()!='9d6c88b13ea8c882affbff7ba9c7d22670aa2d120cd67e607c2e334a2d48871d':
    raise ValueError('Nouvelle édition du plan à recalibrer')
import fitz, numpy as np,json
doc=fitz.open(stream=raw,filetype="pdf")
palette=[{(190,189,189):0,(245,160,76):1,(235,92,46):1,(254,223,179):2,(212,49,15):3},{(190,189,189):0,(215,185,174):1,(159,85,71):2},{(190,189,189):0,(157,208,180):1,(0,159,74):2,(3,54,17):3},{(190,189,189):0,(118,184,42):1}]
zones=[]
for pg in doc:
 paths=pg.get_drawings();offset=np.array(next(d for d in paths if d['rect'].width>600 and d['dashes'])['rect'][:2])-[22.476776,212.3132]
 polys=[]
 def save(pts):
  if len(pts)>2:polys.append([code, np.round((np.array(pts)-offset)*10).astype(int).flatten().tolist()])
 for d in paths:
  if not d['fill'] or d['rect'].y0<185 or d['rect'].x0>665:continue
  color=tuple(round(c*255) for c in d['fill'])
  if color not in palette[pg.number]:continue
  code=palette[pg.number][color];pts=[]
  for seg in d['items']:
   if seg[0]=='re':
    r=seg[1];save([r.tl,r.tr,r.br,r.bl]);continue
   if not pts or seg[1]!=pts[-1]:
    save(pts);pts=[seg[1]]
   if seg[0]=='c':
    a,b,c,e=seg[1:]
    for t in [.25,.5,.75]:
     pts.append(a*((1-t)**3)+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+e*(t**3))
   pts.append(seg[-1])
  save(pts)
 zones.append(polys)
print([len(x) for x in zones])
json.dump(zones,open('sectors.json','w'),separators=(',',':'))
