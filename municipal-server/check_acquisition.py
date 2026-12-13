"""Stop a monitor run if a source, a map or the table changed. No addresses in logs."""
from pathlib import Path
import json,sys,hashlib,gzip,csv
from annual import MAPS
from goussainville import DIGEST,GREEN
from dense import parse

def check(root,core=False):
 root=Path(root)
 latest={e['name']:e for e in json.loads((root/'audit.json').read_text())}
 hashes={'2026.pdf':DIGEST,**{f'p{i}.svg':h for i,h in MAPS.items()}}
 for name in ['proprete','geo.json','parking','arretes','ban.gz','liste.pdf','dense.pdf','2026.pdf',*([] if core else [f'p{i}.svg' for i in range(1,9)])]:
  if name not in latest:raise ValueError('Document indisponible '+name)
  e=latest[name]
  digest=hashlib.sha256((root/name).read_bytes()).hexdigest()
  if e['http']!=200 or digest!=e['sha256'] or digest!=hashes.get(name,digest):raise ValueError('Révision ou téléchargement invalide '+name)
 if not core and json.loads((root/'green.json').read_text())!={'2027':GREEN[2027]}:raise ValueError('Dates végétaux modifiées')
 dense=parse((root/'dense.pdf').read_bytes(),latest['dense.pdf']['url'])
 if dense!=json.loads((root/'dense.json').read_text()):raise ValueError('Collectifs')
 with gzip.open(root/'ban.gz','rt',encoding='utf-8-sig') as f:
  n=sum(r['code_insee']=='95280' for r in csv.DictReader(f,delimiter=';'))
 if not n:raise ValueError('BAN vide')
 print('95280',n,'lignes BAN. PDF 2026 et 2 secteurs collectifs 2027 contrôlés.')
 if not core:print('Calendrier Calaméo vérifié par empreintes et dates végétaux.')
 for name in ['2026.pdf','dense.pdf','ban.gz','arretes','parking']:
  print(name,latest[name]['sha256'])
if __name__=='__main__':check(sys.argv[1],'--core' in sys.argv)
