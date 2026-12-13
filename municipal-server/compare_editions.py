"""Diagnostic only. Compare weekly labels with the rendered Sigidurs 2027 maps."""
import sys
import json
from pathlib import Path
import numpy as np
from goussainville import MAPS

# Colours of traced roads in the 2027 booklet, not bin lids.
PALETTES = [
    (8, ['86c1ba','f8d14d','459dd1','e16966','e6a2c5','e99d38']),
    (6, ['e789b3','b8b5d6','f7d04f'])
]


def compare(addresses, folder):
    import cv2
    points = (np.array([a[4:] for a in addresses])-[2.47,49.03])*10000
    for i,(page,palette) in enumerate(PALETTES):
        rgb = cv2.imread(str(Path(folder)/f'p{page}.png'))
        if rgb is None or rgb.shape[:2]!=(1600,1131):
            raise ValueError('Expected 1131 × 1600 Sigidurs page')
        _,matrix,_,codes=MAPS[i]
        projected=np.c_[points,np.ones(len(points))] @ np.array(matrix).T
        x,y=np.rint((projected-[595*i,0])*1.9).astype(int).T
        distances=[]
        for color in palette:
            c=np.array(list(bytes.fromhex(color))[::-1])
            mask=cv2.inRange(rgb,tuple(map(int,c-18)),tuple(map(int,c+18)))
            dist=cv2.distanceTransform(255-mask,cv2.DIST_L2,5)
            distances.append(dist[y.clip(0,1599),x.clip(0,1130)])
        first,second=np.sort(distances,axis=0)[:2]
        new=np.array(codes)[np.argmin(distances,axis=0)]
        old=np.array([r[i+1] for r in addresses])
        usable=(old>=0)&(first<=12)&(second>19)&(x>0)&(x<1131)&(y>500)&(y<1600)
        print('Page',page,'comparables',int(usable.sum()),'accords',int((usable&(new==old)).sum()),
              'écarts',int((usable&(new!=old)).sum()))


if __name__=='__main__':
    compare(json.loads(Path(sys.argv[1]).read_text())['addresses'],sys.argv[2])
