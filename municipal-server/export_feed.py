"""Export public municipal data for static HTTPS hosting; no personal addresses submitted by users."""
import json, sys
from pathlib import Path
from server import refresh, feed, coverage_report, health

def export(target, editions=None):
    target=Path(target); target.mkdir(parents=True,exist_ok=True)
    payload=feed()
    from server import goussainville_feed
    city = goussainville_feed()
    from feed_guard import check_feed
    from goussainville import schedules
    editions=editions or {}
    if editions:
        city=dict(city,validUntil=f"{max(editions)}-12-31",
                  sources=city['sources']+[editions[y][0] for y in sorted(editions)])
        city.update(schedules({y:v[1] for y,v in editions.items()}))
    check_feed(city,editions=editions)
    for name,value in [('95280.json',city),('feed.json',payload),('coverage.json',coverage_report()),('health.json',health())]:
        tmp=target/(name+'.tmp'); tmp.write_text(json.dumps(value,ensure_ascii=False),encoding='utf-8'); tmp.replace(target/name)
    import hashlib
    digest = hashlib.sha256((target/"95280.json").read_bytes()).hexdigest()
    (target/"95280.sha256").write_text(digest)
    (target/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>SPJI municipal</title><h1>SPJI municipal</h1><p>Consultez coverage.json pour la couverture effective.</p>',encoding='utf-8')
    return len(payload['records'])
if __name__=='__main__':
    from annual import discover
    from notices import scan
    from server import fetch
    from goussainville import DIGEST
    try:
        inventory=scan("data/sigidurs",fetch)
    except Exception as error:
        print("::warning::PDF catalog unavailable",type(error).__name__)
        inventory=[]
    print("Sigidurs PDF",[(r.get("year"),r["status"],len(r.get("reports",[]))) for r in inventory])
    for r in inventory:
        if r.get("year",0)>=2026 and r["sha256"]!=DIGEST:
            print("::warning::New PDF awaiting sector validation",r["url"])
    cache=Path('data/editions.json')
    editions={int(k):v for k,v in json.loads(cache.read_text()).items()} if cache.exists() else {}
    for year,record in discover().items():
        if year>2027: editions[year]=record
    refresh()
    print('Records exported:',export(sys.argv[1],editions))
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(editions))
