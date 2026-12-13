from pathlib import Path
import shutil
def update(root,here):
 def edit(name,old,new):
  p=root/name;s=p.read_text();assert s.count(old)==1,(name,old);p.write_text(s.replace(old,new))
 for name in ['bobigny.js','sectors.json','bobigny.test.cjs']:
  shutil.copyfile(here/name,root/name)
 for f in ['app.json','package.json']:edit(f,'"4.12.2"','"4.12.3"')
 edit('app.json','"versionCode": 92','"versionCode": 93')
 edit('package.json','online.test.cjs','online.test.cjs bobigny.test.cjs')
 edit('municipal.js',"if(searches.every(", """if(address.code==='93008'){
 const {kind}=require('./fallback');
 for(const b of require('./bobigny').bins(address)){
   if(!bins.some(other=>kind(other.name)===kind(b.name)&&other.dates?.some(d=>d.startsWith('2026-'))))bins.push(b);
 }
}
if(searches.every(""")
 edit('sync.js',"(d.bins||[]).filter(old=>!old.id?.startsWith('auto:alm:')", """(d.bins||[]).filter(old=>!old.id?.startsWith('auto:ee26:')||!r.bins?.some(b=>!b.estimated&&require('./fallback').kind(b.name)===require('./fallback').kind(old.name)&&b.dates?.some(x=>x.startsWith('2026-')))).filter(old=>!old.id?.startsWith('auto:alm:')""")
 edit('collectionStatus.js','d,automatic:!!b.automatic','d,estimated:!!b.estimated,automatic:!!b.automatic')
 edit('collectionStatus.js',"dates.some(x=>x.automatic)?","dates.some(x=>x.d===dates[0].d&&x.estimated)?'estimated':dates.some(x=>x.automatic)?")
 edit('CollectionStatusCard.jsx','const title={address:',"const title={estimated:t('Collecte estimée · plan 2026','Estimated collection · 2026 map'),address:")
 edit('App.js','bins:require("./localGoussainville").localBins({code:p.citycode',"""bins:p.citycode==='93008'?require('./bobigny').bins({code:p.citycode,coords:f.geometry.coordinates,street:p.street||p.name,number:p.housenumber}):require("./localGoussainville").localBins({code:p.citycode""")
 edit('App.js','setData({...d,bins:require("./localGoussainville").overrides',"""if(d.address?.code==='93008'&&!d.bins?.some(b=>b.automatic))d.bins=[...(d.bins||[]),...require('./bobigny').bins(d.address)];setData({...d,bins:require("./localGoussainville").overrides""")
