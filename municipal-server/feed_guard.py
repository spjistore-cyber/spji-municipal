"""Refuse incomplete, stale or inconsistent municipal feeds before publication."""
from datetime import datetime, timezone
from math import isfinite
from goussainville import PDF, BOOK, schedules


def check_feed(data, now=None, editions=None):
    editions=editions or {}
    years=sorted(editions)
    if years!=list(range(2028,2028+len(years))): raise ValueError("Année absente")
    now = now or datetime.now(timezone.utc)
    if data.get('code') != '95280' or data.get('schema') != 2 or data.get('sources') != [PDF, BOOK]+[editions[y][0] for y in years]:
        raise ValueError('Commune, version ou origine inattendue')
    stamp = datetime.fromisoformat(data['generated'])
    if stamp.tzinfo is None or not -300 <= (now-stamp).total_seconds() <= 21600:
        raise ValueError('Flux ancien ou date invalide')
    if data.get('validUntil') != f"{2027+len(years)}-12-31" or now.date().isoformat() > data['validUntil']:
        raise ValueError('Calendrier expiré')
    rules = schedules({y:editions[y][1] for y in years})
    if any(data.get(k) != v for k,v in rules.items()):
        raise ValueError('Calendrier incomplet ou modifié')
    for move in data.get("reports",[]):
        if move["stream"]!="bulky" or move["sector"] not in range(3): raise ValueError("Flux du report")
        dates=data["bulky"][move["sector"]]
        if move["original"] in dates or move["replacement"] not in dates: raise ValueError("Report incompatible")
    return check_rows(data['addresses'])


def check_rows(rows):
    if not 6000 < len(rows) < 15000:
        raise ValueError('Volume BAN anormal')
    seen = set()
    counts = [0,0,0]
    for name,om,tri,bulky,lon,lat in rows:
        if not isinstance(name,str) or not name.strip() or len(name)>200 or name.casefold() in seen:
            raise ValueError('Libellé absent ou doublon')
        seen.add(name.casefold())
        if not all(type(v) in (float,int) and isfinite(v) for v in (lon,lat)) or not (2.38<lon<2.56 and 48.95<lat<49.11):
            raise ValueError('Point hors du périmètre de contrôle')
        for i,(sector,allowed) in enumerate(zip((om,tri,bulky),(range(-1,6),(-1,0,1,6),range(-1,3)))):
            if type(sector) is not int or sector not in allowed:
                raise ValueError('Secteur invalide')
            counts[i]+=sector>=0
    # Guard against broad regressions, without certifying individual addresses.
    if any(count/len(rows)<floor for count,floor in zip(counts,(.70,.85,.82))):
        raise ValueError('Baisse de couverture à contrôler')
    return counts
