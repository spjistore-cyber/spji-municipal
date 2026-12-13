"""Build Preview 78 from the owner's private Preview 76 source."""
from pathlib import Path
import hashlib,sys,zipfile,urllib.request
HASHES={'civis.js': '3b21706f4fa75c98bb23058c45c18207e838cbfd12940e01e9f4c6598437ad27', 'national.js': '060eeccd4bbb672124c1271301be62eb4bb0768bb7d0b6cd090fcdae17b44db8', 'territories.js': '4eb750e63dd33af4d394ebe788cbb75446f53b81482c12620f02f266a1991b94', 'national.test.cjs': 'a65ac84a60a3dd9e20aeee4601f9c276df111e6324402e81f9909e47675c4823', 'catalogue.json': '7f716b91b2ad513b226abe1937bddd893a6c6cf78d0d3b7f6001cfe4fab47b6e', 'online.js': 'be2e673495b657339057826c734870ab30a3df6441db0aa1436f82af5cde460f', 'online.test.cjs': 'e873cc73bded2da3c412fd3636f83ded71d95253718198a14335e66e5e29c1f0'}
HERE=Path(__file__).resolve().parent
def patch(root):
    def edit(name,old,new):
        path=root/name
        text=path.read_text()
        if text.count(old)!=1: raise ValueError(name)
        path.write_text(text.replace(old,new))
    for name,digest in HASHES.items():
        local=HERE/name
        if local.exists():
            raw=local.read_bytes()
        else:
            version='daac952b4e287e7cba29d56c49e5f0ce3b8f4344/preview77' if name in ['civis.js','national.test.cjs'] else '4b85b5416e7c905c0d1e9bedec780140b565365c/preview78'
            url='https://raw.githubusercontent.com/spjistore-cyber/spji-municipal/'+version+'/'+name
            with urllib.request.urlopen(url,timeout=30) as response:
                raw=response.read(100000)
        if hashlib.sha256(raw).hexdigest()!=digest:
            raise ValueError('Empreinte invalide '+name)
        (root/name).write_bytes(raw)
    for name in ['app.json','package.json']:
        edit(name,'"4.12.0"','"4.12.2"')
    edit('app.json','"versionCode": 90','"versionCode": 92')
    edit('package.json','calendarConfirm.test.cjs','calendarConfirm.test.cjs national.test.cjs online.test.cjs')
    edit('municipal.js','const feedPromise=',"""const nationalTask=require('./national').national(address,fetcher);
 const feedPromise=""")
    edit('municipal.js','for(const ds of [...w,...p].filter', '''const extra=await nationalTask;
for(const ds of [...extra.publications,...w,...p].filter''')
    edit('municipal.js','try{const result=await idf(address,fetcher);regionalLinks.push(...result.links)}catch{}','')
    edit('municipal.js',"let regionalLinks=[];", """
 let regionalLinks=extra.links;
 bins.push(...extra.bins);""")
    edit('municipal.js','regionalLinks=await calendars(address,fetcher)','regionalLinks.push(...await calendars(address,fetcher))')
    edit('municipal.js','&&!regionalLinks.length&&!municipalHint','&&!regionalLinks.length&&!extra.zone&&!extra.parkingLinks.length&&!municipalHint')
    edit('municipal.js','return {parkingZone:await zonePromise,agent,',"""if(extra.zone||extra.bins.length||extra.links.length||extra.parkingLinks.length){
    if(agent.status==='offline')agent={...agent,status:'sources_found'};
    agent.authority=extra.authority;
 }
 return {parkingZone:extra.zone||await zonePromise,agent,""")
    edit('municipal.js','parkingDatasets:[','parkingDatasets:[...extra.parkingLinks,')
    edit('sync.js','reconcile(d.bins,r.bins)',"""reconcile((d.bins||[]).filter(old=>!old.id?.startsWith('auto:alm:')||!r.bins?.some(b=>b.id===old.id)),r.bins)""")
    # Keep the existing status text element and all its styling.
    edit('CollectionStatusCard.jsx',"{t('Aucune date future enregistrée.", """{require('./national').summary(data)||t('Aucune date future enregistrée.""")
    edit('CollectionStatusCard.jsx',"{v.kind==='missing'&&<Text style={s.text}>","""{v.kind==='missing'&&<Text style={s.text} onPress={require('./civis').link(data)?()=>require('react-native').Linking.openURL(require('./civis').link(data).url).catch(()=>{}):undefined}>""")
if __name__=='__main__':
    source,dest=map(Path,sys.argv[1:])
    if hashlib.sha256(source.read_bytes()).hexdigest()!='a672e570bcc05b4ebdee1f27bc2f92aafbdd8da859743d587e172e0fb4df0986':
        raise ValueError('Archive Preview 76 attendue')
    if Path(str(dest.resolve())+".zip").exists():raise FileExistsError(dest)
    dest.mkdir(exist_ok=False)
    with zipfile.ZipFile(source) as z:z.extractall(dest)
    patch(dest)
    from shutil import make_archive
    print(make_archive(str(dest.resolve()),"zip",dest))
