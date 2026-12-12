"""Export public municipal data for static HTTPS hosting; no personal addresses submitted by users."""
import json, sys
from pathlib import Path
from server import refresh, feed, coverage_report, health

def export(target):
    target=Path(target); target.mkdir(parents=True,exist_ok=True)
    payload=feed()
    from server import ROOT, fetch
    from goussainville import export_city, PDF
    ban = ROOT / "ban/95280.json"
    if ban.exists():
        export_city(target, json.loads(ban.read_text())["rows"], fetch(PDF, {"www.sigidurs.fr"}))
    for name,value in [('feed.json',payload),('coverage.json',coverage_report()),('health.json',health())]:
        tmp=target/(name+'.tmp'); tmp.write_text(json.dumps(value,ensure_ascii=False),encoding='utf-8'); tmp.replace(target/name)
    (target/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>SPJI municipal</title><h1>SPJI municipal</h1><p>Consultez coverage.json pour la couverture effective.</p>',encoding='utf-8')
    return len(payload['records'])
if __name__=='__main__':
    refresh(); print('Records exported:',export(sys.argv[1]))
