import json, math
BASE='https://data.nantesmetropole.fr/api/explore/v2.1/catalog/datasets/244400404_stationnement-nantes-zones/exports/geojson'
SOURCE='https://data.nantesmetropole.fr/explore/dataset/244400404_stationnement-nantes-zones/'
def inside_ring(x,y,ring):
    if len(ring)<4 or ring[0]!=ring[-1]: return False
    inside=False
    for (a,b),(c,d) in zip(ring,ring[1:]):
        if abs((x-a)*(d-b)-(y-b)*(c-a))<1e-12 and min(a,c)<=x<=max(a,c) and min(b,d)<=y<=max(b,d): return None
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: inside=not inside
    return inside
def lookup(payload,lon,lat):
    if not all(math.isfinite(v) for v in (lon,lat)): return []
    zones=set()
    for f in payload.get('features',[]):
        try:
            g=f['geometry']; p=f['properties']; z=str(p.get('zone','')).strip().lower()
            if z not in ('rouge','jaune','bleue','piétonne'): continue
            polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else []
            if any(poly and inside_ring(lon,lat,poly[0]) is True and all(inside_ring(lon,lat,h) is False for h in poly[1:]) for poly in polys): zones.add(z)
        except (KeyError,TypeError,ValueError,IndexError): continue
    return sorted(zones)
def download(fetch,hosts):
    data=json.loads(fetch(BASE,hosts))
    if data.get('type')!='FeatureCollection' or not isinstance(data.get('features'),list) or not data['features']: raise ValueError('invalid parking zones')
    return data
