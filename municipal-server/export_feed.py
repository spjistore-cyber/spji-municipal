"""Export public municipal data for static HTTPS hosting; no personal addresses submitted by users."""
import json, sys
from pathlib import Path
from server import refresh, feed, coverage_report, health

def export(target):
    target=Path(target); target.mkdir(parents=True,exist_ok=True)
    payload=feed()
    from server import goussainville_feed
    city = goussainville_feed()
    from feed_guard import check_feed
    check_feed(city)
    for name,value in [('95280.json',city),('feed.json',payload),('coverage.json',coverage_report()),('health.json',health())]:
        tmp=target/(name+'.tmp'); tmp.write_text(json.dumps(value,ensure_ascii=False),encoding='utf-8'); tmp.replace(target/name)
    import hashlib
    digest = hashlib.sha256((target/"95280.json").read_bytes()).hexdigest()
    (target/"95280.sha256").write_text(digest)
    (target/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>SPJI municipal</title><h1>SPJI municipal</h1><p>Consultez coverage.json pour la couverture effective.</p>',encoding='utf-8')
    return len(payload['records'])
if __name__=='__main__':
    from monitor import check
    check()
    refresh(); print('Records exported:',export(sys.argv[1]))
