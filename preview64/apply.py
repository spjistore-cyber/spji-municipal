"""Generate a patched private Expo copy without publishing the original archive."""
from pathlib import Path
import gzip, hashlib, json, shutil, sys, zipfile

HERE=Path(__file__).resolve().parent
DIGEST='b2629142f8e7ccf8543cc337b1d1f63db40885db0a4a3f5d75427e8d2a2c20d5'


def patch(root):
    raw=gzip.decompress((HERE.parent/'data/95280.json.gz').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=(HERE.parent/'data/95280.sha256').read_text().strip():
        raise ValueError('Flux incorrect')
    (root/'city95280.json').write_bytes(raw)
    shutil.copyfile(HERE/'localGoussainville.js',root/'localGoussainville.js')
    shutil.copyfile(HERE/'bridge.test.cjs',root/'localGoussainville.test.cjs')
    def replace(name,old,new):
        path=root/name
        text=path.read_text(encoding='utf8')
        if text.count(old)!=1:
            raise ValueError(name+' incompatible')
        path.write_text(text.replace(old,new),encoding='utf8')
    replace('App.js','minimumInterval:2880','minimumInterval:360')
    replace('municipal.js','async function lookup(address,fetcher=fetch,options={}){', '''async function lookup(address,fetcher=fetch,options={}){
      if(address?.code==='95280'&&typeof navigator!=='undefined'&&navigator.product==='ReactNative'){
        await require('./localGoussainville').refreshLocal(address,fetcher,require('@react-native-async-storage/async-storage').default)
      }
    ''')
    replace('rules.js','for(const b of bins){','for(const b of bins){if(b.estimated)continue;')
    replace('collectionStatus.js','automatic:!!b.automatic','estimated:!!b.estimated,automatic:!!b.automatic')
    replace('collectionStatus.js',"dates.some(x=>x.automatic)?","dates.some(x=>x.d===dates[0].d&&x.estimated)?'estimated':dates.some(x=>x.automatic)?")
    replace('CollectionStatusCard.jsx','const title={address:',"const title={estimated:t('Secteur estimé · à vérifier','Estimated sector · check locally'),address:")
    replace('App.js',"setSearching(true);let deadline;", """const local=require('./localGoussainville').searchLocal(query);
if(local.length){R(local);return}
setSearching(true);let deadline;""")
    replace('App.js',"from './Premium';","from './SecurePilot';")
    replace('App.js','enabled={premium.loaded&&!premium.premium','enabled={false&&premium.loaded&&!premium.premium')
    (root/'SecurePilot.js').write_text("""import React from 'react'
import {Text} from 'react-native'
export function usePremium(){return {premium:false,loaded:true,ads:false}}
export function CityAd(){return null}
export function PremiumPanel({fr,s}){return <Text style={s.text}>{fr?'Pilote gratuit · achats désactivés':'Free pilot · purchases disabled'}</Text>}
""",encoding='utf8')
    config=json.loads((root/'app.json').read_text())['expo']
    config['android']['versionCode']=41900
    config['version']='4.19.0'
    config['plugins']=[x for x in config['plugins'] if x!='react-native-iap']
    (root/'app.json').write_text(json.dumps({'expo':config},indent=2))
    (root/'app.config.js').write_text('module.exports=({config})=>config;\n')
    package=json.loads((root/'package.json').read_text())
    for name in ['react-native-iap','react-native-google-mobile-ads','react-native-nitro-modules']:
        package['dependencies'].pop(name,None)
    package['version']='4.19.0'
    (root/'package.json').write_text(json.dumps(package,indent=2))


if __name__=='__main__':
    source,dest=map(Path,sys.argv[1:])
    if hashlib.sha256(source.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Archive Preview 64 attendue')
    dest.mkdir(exist_ok=False)
    with zipfile.ZipFile(source) as z:
        z.extractall(dest)
    patch(dest)
