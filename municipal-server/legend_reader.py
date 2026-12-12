"""Extract explicit weekday labels, excluding prose and street names."""
import re
import unicodedata

DAYS = ('lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche')
PATTERN = re.compile(r'(?:'+'|'.join(DAYS)+r')(?:\s*(?:&|et|,)\s*(?:'+'|'.join(DAYS)+r'))*',re.I)

def weekday_labels(page, region):
    result=[]
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines',[]):
            value=' '.join(s['text'] for s in line['spans'])
            value=unicodedata.normalize('NFKC',value).strip().lower()
            box=line['bbox']
            if not (region[0]<=box[0]<=box[2]<=region[2] and region[1]<=box[1]<=box[3]<=region[3]):
                continue
            if not PATTERN.fullmatch(value):
                continue
            days=[i for i,d in enumerate(DAYS) if re.search(r'\b'+d+r'\b',value)]
            result.append({'weekdays':days,'box':list(box),'label':value})
    return result


def swatch_candidates(page, region, radius=45):
    """Return nearby colored vector shapes; never infer bin colors."""
    result=[]
    drawings=page.get_drawings()
    for label in weekday_labels(page,region):
        x0,y0,x1,y1=label['box']
        candidates=[]
        for d in drawings:
            r=d['rect']
            if not (region[0]<=r.x0<=r.x1<=region[2] and region[1]<=r.y0<=r.y1<=region[3]): continue
            if not (2<=r.width<=60 and 1<=r.height<=35): continue
            dx=max(x0-r.x1,r.x0-x1,0)
            dy=max(y0-r.y1,r.y0-y1,0)
            distance=(dx*dx+dy*dy)**.5
            if distance>radius: continue
            for kind in ('fill','color'):
                c=d.get(kind)
                if c and len(c)==3 and max(c)-min(c)>.15:
                    candidates.append(dict(rgb=[round(v*255) for v in c],distance=round(distance,2),box=list(r),kind=kind))
        result.append(dict(label,swatches=sorted(candidates,key=lambda x:x['distance'])[:8],verified=False))
    return result


def resolve_swatches(page, region):
    """Match a weekday label to a unique aligned symbol on its left."""
    rows=[]
    for label in swatch_candidates(page,region):
        x0,y0,x1,y1=label['box']
        eligible=[]
        for s in label['swatches']:
            a,b,c,d=s['box']
            if 0<=x0-c<=15 and abs((b+d-y0-y1)/2)<=5 and 6<=c-a<=16 and 6<=d-b<=16:
                eligible.append(s)
        colors={tuple(s['rgb']) for s in eligible}
        if len(colors)==1:
            rows.append(dict(weekdays=label['weekdays'],rgb=list(next(iter(colors))),label=label['label'],status='candidate_only'))
    return rows
