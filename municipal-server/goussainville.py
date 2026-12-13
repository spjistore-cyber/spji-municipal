"""Generate the compact, offline Goussainville feed from BAN and Sigidurs."""
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

import fitz
import numpy as np

PDF = 'https://www.sigidurs.fr/wp-content/uploads/2025/12/CALENDRIER-2026-8p-GOUSSAINVILLE.pdf'
BOOK = 'https://www.calameo.com/read/005578286d80408b7a5de'
DIGEST = '99638276d67d7573a0d2a114d7fc4d463f2ab7c4e0f47ae9a6bd266e9f90fd40'

# Monthly columns from Sigidurs 2026 (PDF page 5) and 2027 (book page 5).
GREEN = {
    2026: '8;5;5 19 26;2 9 16 23 30;7 14 21 28;4 11 18 25;2 16 30;13 27;3 10 17 24;1 8 15 22 29;5 12 19 26;3',
    2027: '7;4;4 18 25;1 8 15 22 29;6 13 20 27;3 10 17 24;8 22;5 19;2 9 16 23 30;7 14 21 28;4 11 18 25;2',
}
BULKY = ['9 5 5 2 7 4 2 6 3 1 5 3', '8 12 12 9 14 11 9 13 10 8 12 10',
         '15 19 19 16 21 18 16 20 17 15 19 17']


def schedules(extra=None):
    years={**GREEN,**(extra or {})}
    days = [date(2026, 1, 1) + timedelta(days=i) for i in range((date(max(years)+1,1,1)-date(2026,1,1)).days)]
    def monthly(year, groups):
        return [date(year, m, int(d)).isoformat()
                for m, group in enumerate(groups, 1) for d in group.split()]
    return {
        'green': sum((monthly(y, text.split(';')) for y, text in sorted(years.items())), []),
        'bulky': [monthly(2026, group.split()) for group in BULKY],
        'weekly': [[d.isoformat() for d in days if d.weekday() in rule]
                   for rule in [(0,), (2,), (4,), (0, 3), (0, 3), (0, 2, 4), (1,)]]
    }


# Local affine fits from BAN street centroids and PDF labels, in PDF points.
# Palette order corresponds to legend order. 2027 maps pp. 8 and 6 retain
# the weekly sectors. Encombrants map only applies to 2026.
MAPS = [
    (2, [[.99788,.01086,318.347],[-.00261,-1.5056,482.605]],
     ['64b87c','dcbf7c','3da0da','eb6661','eaa1c7','f39c2c'], [0,1,2,3,4,5]),
    (2, [[.92366,.01003,908.273],[.00175,-1.39432,493.931]],
     ['ef86b5','b8b5db','fdcb66'], [0,6,1]),
    (3, [[.92948,.00251,907.586],[.00057,-1.40835,510.738]],
     ['579ed6','ef86b5','8c97cc'], [0,1,2]),
]


def sectors(doc, points, profile):
    import cv2
    page, transform, colors, codes = profile
    pix = doc[page].get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csRGB)
    rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
    x, y = np.rint(points @ np.array(transform).T * 2).astype(int).T
    valid = (x >= 0) & (x < pix.width) & (y >= 0) & (y < pix.height)
    distances = []
    for color in colors:
        c = np.array(list(bytes.fromhex(color)), dtype=int)
        mask = cv2.inRange(rgb, tuple(map(int,c-12)), tuple(map(int,c+12)))
        dist = cv2.distanceTransform(255-mask, cv2.DIST_L2, 5)
        distances.append(dist[y.clip(0,pix.height-1), x.clip(0,pix.width-1)])
    return classify(np.array(distances), codes, valid)


def classify(distances, codes, valid):
    # Reject remote points and boundaries with two plausible street colours.
    first, second = np.sort(distances, axis=0)[:2]
    selected = np.array(codes)[distances.argmin(axis=0)]
    return np.where(valid & (first <= 13) & (second > 20), selected, -1).tolist()


def generate(rows, raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Carte Sigidurs modifiée, recalibrage nécessaire')
    rows = [r for r in rows if r['code_insee'] == '95280']
    if not rows:
        raise ValueError('BAN vide')
    xy = (np.array([r['lonlat'] for r in rows]) - [2.47, 49.03]) * 10000
    with fitz.open(stream=raw, filetype='pdf') as doc:
        from notices import inspect
        year, reports = inspect(raw)
        if year!=2026: raise ValueError("Millésime inattendu")
        maps = [sectors(doc, np.c_[xy, np.ones(len(rows))], p) for p in MAPS]
    maps = [crosscheck(rows, v) for v in maps]
    addresses = [[r['numero']+' '+r['rue'], *values, *r['lonlat']] for r, *values in zip(rows, *maps)]
    from datetime import datetime, timezone
    return dict(schema=2, code='95280', validUntil='2027-12-31',
                generated=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                colors=['#475663','#f4c21c','#236dd2','#627381'],
                colorOrigin=['Sigidurs','Sigidurs','Propriétaire SPJI, à confirmer localement','Neutre'],
                reports=reports, sources=[PDF, BOOK], addresses=sorted(addresses), **schedules())


def export_city(target, rows, raw):
    result = generate(rows, raw)
    from feed_guard import check_feed
    check_feed(result)
    tmp = Path(target)/'95280.tmp'
    tmp.write_text(json.dumps(result, ensure_ascii=False, separators=(',',':')),encoding='utf8')
    tmp.replace(Path(target)/'95280.json')
    print('BAN', len(result['addresses']), 'couverture par flux',
          [sum(r[i]>=0 for r in result['addresses']) for i in (1,2,3)])


def crosscheck(rows, values):
    """Compare only immediate neighbours on the same road, within 55 metres."""
    from collections import defaultdict
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row['rue']].append(i)
    out = list(values)
    for ids in groups.values():
        pos = np.array([rows[i]['lonlat'] for i in ids]) * [73000,111200]
        for j,i in enumerate(ids):
            dist = np.linalg.norm(pos-pos[j], axis=1)
            near = [values[ids[k]] for k in np.argsort(dist)[:9]
                    if k!=j and dist[k]<55 and values[ids[k]]>=0]
            if len(near)>=3 and values[i]>=0 and values[i] not in near:
                out[i] = -1
    return out


if __name__ == '__main__':
    import sys
    from ban_addresses import download
    from server import fetch
    export_city(sys.argv[1], download('95280'), fetch(PDF, {'www.sigidurs.fr'}))


