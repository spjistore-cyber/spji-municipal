"""Check the two artifacts against the current source, SDK and test signer."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import zipfile
import xml.etree.ElementTree as ET

os.chdir(Path(__file__).parent)
bt=Path(os.environ['BT'])
apk='SPJI.apk'
bundle='SPJI-unsigned.aab'
certificate='1e255593de22ab78db4b4903023b49681d405ff208ab0f334d99af6509dfbd66'


def run(*cmd):
    return subprocess.check_output(cmd,text=True)


def check(ok,message):
    if not ok:
        raise ValueError(message)


with zipfile.ZipFile(apk) as a, zipfile.ZipFile(bundle) as b:
    for archive in (a,b):
        check(archive.testzip() is None, 'CRC mismatch')
        check(not any(p.lower().endswith(('.jks','.pass','.p12','.keystore','.pem')) for p in archive.namelist()),'Unexpected key')
    for name in ['assets/data.js','assets/index.html','classes.dex']:
        other='base/'+('dex/' if name.endswith('.dex') else '')+name
        check(a.read(name)==b.read(other),name)
    check(a.read('assets/index.html')==Path('index.html').read_bytes(),'Stale interface')
    data=json.loads(a.read('assets/data.js').decode().removeprefix('let city='))
    check(data['code']=='95280' and len(data['addresses'])>6000,'BAN data')
    print('BAN',len(data['addresses']),data['generated'])
sig=run(bt/'apksigner','verify','--print-certs',apk)
check(certificate in sig,'Unexpected development signer')
print('Certificat de développement SHA-256',certificate)
run(bt/'zipalign','-c','4',apk)
run('java','-jar',os.environ['BUNDLETOOL'],'validate','--bundle='+bundle)
xml=ET.fromstring(run('java','-jar',os.environ['BUNDLETOOL'],'dump','manifest','--bundle='+bundle))
ns='{http://schemas.android.com/apk/res/android}'
src=ET.parse('AndroidManifest.xml').getroot()
badging=run(bt/'aapt','dump','badging',apk)
for key in ['versionCode','versionName']:
    value=src.get(ns+key)
    check(xml.get(ns+key)==value and key+"='"+value+"'" in badging,key)
    print(key,value)
check(xml.get('package')=='com.spji.cityassistant' and "name='com.spji.cityassistant'" in badging,'Package mismatch')
check(xml.find('uses-sdk').get(ns+'targetSdkVersion')=='36' and "targetSdkVersion:'36'" in badging,'API')
for path in [apk,bundle]:
    print(hashlib.sha256(Path(path).read_bytes()).hexdigest(),path)
