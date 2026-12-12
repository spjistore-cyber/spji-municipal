"""Conservative affine calibration candidates, never automatically published."""
import numpy as np
import cv2
import re, unicodedata

def norm(s):
 return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()))

def propose(labels,streets,threshold=5):
 if not np.isfinite(threshold) or threshold<=0:return None
 by={}; geo={}
 for l in labels:by.setdefault(norm(l['text']),[]).append(l)
 for s in streets:geo.setdefault(norm(s['rue']),[]).append(s)
 pairs=[]
 for name in sorted(by.keys() & geo.keys()):
  if not name or len(by[name])!=1 or len(geo[name])!=1:continue
  b=by[name][0]['box']; a=geo[name][0]['lonlat']
  if len(a)!=2 or len(b)!=4 or not np.isfinite(list(a)+list(b)).all():continue
  pairs.append((a,[(b[0]+b[2])/2,(b[1]+b[3])/2]))
 if len(pairs)<8:return None
 ll=np.array([p[0] for p in pairs]); xy=np.array([p[1] for p in pairs]); center=ll.mean(0); scale=ll.std(0)
 if np.any(scale<1e-8):return None
 x=(ll-center)/scale; design=np.c_[x,np.ones(len(x))]
 if np.linalg.matrix_rank(design)!=3:return None
 m,mask=cv2.estimateAffine2D(x,xy,method=cv2.RANSAC,ransacReprojThreshold=threshold)
 if m is None or mask is None:return None
 good=np.flatnonzero(mask.ravel()); n=len(good)
 if n<8 or n/len(pairs)<.8:return None
 errors=[]
 for i in good:
  train=good[good!=i]; a=design[train]
  if np.linalg.matrix_rank(a)!=3 or np.linalg.cond(a)>100:return None
  fit=np.linalg.lstsq(a,xy[train],rcond=None)[0]
  errors.append(float(np.linalg.norm(design[i]@fit-xy[i])))
 if max(errors)>threshold:return None
 return {'reviewed':False,'status':'candidate_only','controls':[{'lonlat':pairs[i][0],'pixel':pairs[i][1]} for i in good],'max_holdout_error':max(errors),'matched_count':len(pairs),'inlier_count':n,'validation':'leave_one_out_inliers'}
