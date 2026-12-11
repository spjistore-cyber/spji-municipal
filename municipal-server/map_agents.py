"""Map evidence adapter. Requires reviewed legend and geographic control points.
Never infers a collection date from a color alone."""
import hashlib
from datetime import date
import numpy as np
import cv2
import fitz

def map_inventory(raw):
    out=[]
    with fitz.open(stream=raw,filetype='pdf') as doc:
        for i,p in enumerate(doc):
            pix=p.get_pixmap(matrix=fitz.Matrix(1,1),colorspace=fitz.csRGB,alpha=False)
            rgb=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3)
            hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
            mask=(hsv[:,:,1]>65)&(hsv[:,:,2]>65)
            counts=np.bincount((hsv[:,:,0][mask]//10).astype(int),minlength=18)
            out.append({'page':i+1,'width':pix.width,'height':pix.height,'color_candidates':[{'hue_band':int(j)*10,'pixels':int(counts[j])} for j in np.argsort(counts)[::-1][:6] if counts[j]>100], 'labels':[{'text':w[4],'box':list(w[:4])} for w in p.get_text('words')][:3000]})
    return out

def map_records(raw, profile, source):
    if profile.get('sha256')!=hashlib.sha256(raw).hexdigest(): return []
    controls=profile['controls']; xy=np.array([c['pixel'] for c in controls],float); ll=np.array([c['lonlat'] for c in controls],float)
    if len(controls)<4 or np.linalg.matrix_rank(np.c_[xy,np.ones(len(xy))])!=3: return []
    # Fit geographic coordinates -> pixels; independent holdout checks calibration.
    a=np.c_[ll[:-1],np.ones(len(ll)-1)]
    if np.linalg.matrix_rank(a)!=3:return []
    transform=np.linalg.lstsq(a,xy[:-1],rcond=None)[0]
    if np.max(np.linalg.norm(np.c_[ll,np.ones(len(ll))]@transform-xy,axis=1))>3:return []
    with fitz.open(stream=raw,filetype='pdf') as doc:
        p=doc[profile['page']-1]; pix=p.get_pixmap(colorspace=fitz.csRGB,alpha=False)
        rgb=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3).astype(float)
    rows=[]
    for address in profile['addresses']:
        if str(address['code_insee'])!=str(profile['code_insee']):continue
        lon,lat=address['lonlat']
        if cv2.pointPolygonTest(cv2.convexHull(ll.astype('float32')), (float(lon),float(lat)),False)<0:continue
        x,y=np.rint(np.array([lon,lat,1])@transform).astype(int)
        if not (5<=x<pix.width-5 and 5<=y<pix.height-5):continue
        patch=rgb[y-5:y+6,x-5:x+6]; matches=[]
        for sector in profile['sectors']:
            if np.mean(np.linalg.norm(patch-np.array(sector['rgb']),axis=2)<25)>.95:matches.append(sector)
        if len(matches)!=1:continue
        for event in matches[0]['events']:
            dates=sorted(set(date.fromisoformat(d).isoformat() for d in event['dates']))
            if not dates or any(not profile['valid_from']<=d<=profile['valid_until'] for d in dates):continue
            rows.append(dict(code_insee=profile['code_insee'],rue=address['rue'],numero=address['numero'],scope='address',type_bac=event['type_bac'],couleur=event['couleur'],dates=dates,valid_from=profile['valid_from'],valid_until=profile['valid_until'],source=source,source_page=profile['page']))
    return rows
