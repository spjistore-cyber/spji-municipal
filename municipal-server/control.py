"""Diagnostic cartographique. N'émet aucun enregistrement vérifié."""
import base64,csv,gzip,hashlib,io,json,re,sys
from pathlib import Path
from collections import Counter
import fitz,numpy as np
from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
from goussainville import MAPS,DIGEST
from compare_editions import PALETTES

def measure(folder):
 root=Path(folder)
 with gzip.open(root/'ban.gz','rt',encoding='utf-8-sig') as f:
  rows=[r for r in csv.DictReader(f,delimiter=';') if r['code_insee']=='95280']
 assert rows and hashlib.sha256((root/'2026.pdf').read_bytes()).hexdigest()==DIGEST
 doc=fitz.open(root/'2026.pdf')
 def number(v):
  try:return float(v)
  except ValueError:return np.nan
 xy=np.array([[number(r['lon']),number(r['lat'])] for r in rows])
 ok=np.isfinite(xy).all(1)&np.array([r['numero'].isdigit() and int(r['numero'])>0 for r in rows])
 train=ok&np.array([int(hashlib.sha256(r['nom_voie'].encode()).hexdigest(),16)%5!=0 for r in rows])
 hold=ok&~train
 X=np.c_[(np.nan_to_num(xy,nan=0)-[2.47,49.03])*10000,np.ones(len(rows))]
 results={};summary=dict(total=len(rows),holdout=int(hold.sum()),verified=0)
 images={}
 for i,(page,palette) in enumerate(PALETTES):
  idx,initial,colors,codes=MAPS[i]
  for y in [2026,2027]:
   if y==2026:
    pix=doc[idx].get_pixmap(matrix=fitz.Matrix(1.9,1.9),clip=fitz.Rect(i*595,0,595*(i+1),841))
    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
   else:
    s=(root/f'p{page}.svg').read_text()
    im=Image.open(io.BytesIO(base64.b64decode(re.search('data:image/jpeg;base64,([^"]+)',s)[1],validate=True)))
    assert im.size==(1131,1600)
   rgb=np.asarray(im,dtype=np.int16)
   def mask(c):
    yy,xx=np.where((np.abs(rgb-np.array(list(bytes.fromhex(c)),dtype=np.int16))<=(12 if y==2026 else 18)).all(2))
    return np.c_[xx,yy][(yy>510)&(yy<1560)&(xx>35)&(xx<1095)]
   clouds=[mask(c) for c in (colors if y==2026 else palette)]
   assert all(len(t)>50 for t in clouds)
   tree=cKDTree(np.vstack(clouds))
   M=np.array(initial).T*1.9
   M[2,0]-=i*595*1.9
   def err():
    e=tree.query(X[hold]@M)[0]
    return np.percentile(e,[50,90]).round(2).tolist()
   before=err()
   prior=M.copy()
   for _ in range(25):
    ds,ids=tree.query(X@M)
    use=train&(ds<17)
    m=np.linalg.lstsq(X[use],tree.data[ids[use]],rcond=None)[0]
    if np.max(np.linalg.norm(X[ok]@(m-prior),axis=1))>24:break
    M=m
   pt=X@M
   D=np.array([cKDTree(t).query(pt)[0] for t in clouds])
   d,d2=np.sort(D,axis=0)[:2]
   possible=ok&(d<=12)
   values=np.where(possible&(d2>22),D.argmin(0),-1)
   key=str(y)+['-gris','-jaune'][i]
   results[key]=values
   images[key]=(im,pt)
   summary[key]=dict(matrix=M.tolist(),holdout_px_before=before,holdout_px_after=err(),candidate=int((values>=0).sum()),ambiguous=int((possible&(values<0)).sum()),unresolved=int((~possible).sum()),sectors=dict(Counter(map(str,values))))
  a,b=[results[str(year)+['-gris','-jaune'][i]] for year in (2026,2027)]
  summary[['gris','jaune'][i]]=dict(agreement=int(((a==b)&(a>=0)).sum()),conflict=int(((a!=b)&(a>=0)&(b>=0)).sum()))
 ids=[]
 for arr in results.values():
  for val in np.unique(arr):
   group=np.flatnonzero(hold&(arr==val))
   if len(group):ids.append(int(group[len(group)//2]))
 ids=list(dict.fromkeys(ids+list(np.flatnonzero(hold)[::max(1,int(hold.sum()/35))])))[:32]
 with (root/'controle.csv').open('w',encoding='utf8') as f:
  out=csv.writer(f);out.writerow(['id','adresse','insee','lon','lat',*results,'attendu','statut','justification'])
  for n,j in enumerate(ids,1):
   r=rows[j];out.writerow([n,' '.join([r['numero'],r['rep'],r['nom_voie']]),r['code_insee'],*xy[j],*[v[j] for v in results.values()],'inconnu','non vérifié','absence de référence indépendante par numéro'])
 for key,(im,pt) in images.items():
  draw=ImageDraw.Draw(im)
  for n,j in enumerate(ids,1):
   x,z=pt[j];draw.ellipse((x-5,z-5,x+5,z+5),fill='red' if results[key][j]<0 else 'navy',outline='white');draw.text((x+4,z-10),str(n),fill='black',stroke_width=2,stroke_fill='white')
  im.save(root/(key+'.jpg'),quality=92)
 (root/'metrics.json').write_text(json.dumps(summary,indent=2))
 print(summary)
 return results
if __name__=='__main__':measure(sys.argv[1])
