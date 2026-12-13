"""Run against the signed APK with Playwright and Chromium."""
import tempfile
import zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright

with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    with zipfile.ZipFile('SPJI.apk') as apk:
        for name in ['assets/streets.js','assets/street_even.png','assets/street_odd.png','assets/index.html','assets/data.js','assets/street.png','assets/icon.png']:
            apk.extract(name,folder)
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    p = browser.new_page(viewport=dict(width=360,height=800))
    errors = []
    p.on('pageerror', lambda e: errors.append(e.stack))
    p.route("https://app.test/**", lambda route: route.fulfill(path=Path(folder)/"assets"/route.request.url.split("/")[-1]))
    p.route('https://tile.openstreetmap.org/**',lambda r:r.abort())
    p.goto("https://app.test/index.html")
    assert p.locator('#cards article').count()==1
    row=p.evaluate("city.addresses.find(a=>a[0].toLowerCase()==='3 bis rue louis blanc')")
    p.fill('#address','3bis rue Louis Blanc 95190 Goussainville')
    p.get_by_role('button',name=row[0],exact=True).first.click()
    assert p.locator('#cards article').count()==4
    p.fill('#day','2026-12-31')
    assert '7 janvier 2027' in p.inner_text('#cards')
    p.fill('#day','2027-01-07')
    assert 'Jour J' in p.inner_text('#cards') and 'rendez-vous' in p.inner_text('#cards')
    assert p.evaluate('document.documentElement.scrollWidth<=360')
    p.reload()
    assert p.input_value('#address')==row[0]
    p.evaluate('page(1)')
    assert p.is_visible('#map')
    p.evaluate('page(2)')
    assert p.locator('#monthgrid span').count()>=35
    p.evaluate("page(3)")
    assert not p.locator('#sign').count()
    assert 'Pair → impair' in p.evaluate("parking('2027-01-16');document.querySelector('#rule').innerText")
    assert 'Impair → pair' in p.evaluate("parking('2027-01-15');document.querySelector('#rule').innerText")
    assert 'pair · 2' in p.evaluate("sides('2028-02-29',36000)[0]")
    assert 'impair · 1' in p.evaluate("sides('2028-02-29',75600)[0]")
    assert '01/03/2028' in p.evaluate("parking('2028-02-29');document.querySelector('#rule').innerText")
    p.evaluate('page(1)')
    p.fill('#address','xyzxyzxyz')
    assert p.locator('#cards article').count()==1
    p.click('#endSearch')
    p.evaluate('page(1)')
    p.click('#pin')
    p.set_viewport_size(dict(width=320,height=300))
    p.fill('#address','34 av gamb')
    assert not p.is_visible('nav')
    choice=p.locator('#matches button').first
    assert choice.bounding_box()['y']+choice.bounding_box()['height']<300
    choice.click()
    assert p.is_visible('nav')
    assert 'Ordures mercredi' in p.inner_text('#sector')
    assert 'Tri mardi' in p.inner_text('#sector')
    p.evaluate('page(1)')
    p.click('#pin')
    p.reload()
    p.evaluate('page(1)')
    assert p.locator('#homes small').count()==2
    p.locator('#homes button').first.click()
    assert p.input_value('#address')==row[0]
    ics=p.evaluate("ical('2027-01')")
    assert 'DTSTART;VALUE=DATE:20270107' in ics and 'DTEND;VALUE=DATE:20270108' in ics
    assert 'Louis' not in ics and 'Encombrants' not in ics
    assert ics.count('BEGIN:VEVENT')==9
    assert not p.evaluate("ical('2028-01')")
    assert p.evaluate('valid(city)')
    p.evaluate("refreshCity(JSON.stringify({...city,green:['2027-02-31']}))")
    assert p.evaluate('city.green.length>50')
    assert not p.evaluate('valid({...city,code:"12345"})')
    assert not p.evaluate('valid({...city,addresses:city.addresses.slice(1).concat([city.addresses[1]])})')
    p.evaluate('page(1)')
    p.locator('#homes button').nth(1).click()
    assert p.locator('#homes small').count()==1
    assert not errors, errors
    print('OK 320px, favoris, retour à la première adresse, export ICS, contrôles du flux')
    print('OK APK: recherche BAN, 4 flux, changement année, rendez-vous, Jour J, largeur 360, persistance, saisie inconnue')
    # Simulate the following December without shipping any future dates.
    p.clock.set_fixed_time('2027-12-01T10:00:00Z')
    p.evaluate("""()=>{
      const next=JSON.parse(JSON.stringify(city))
      next.generated=new Date().toISOString()
      next.validUntil='2028-12-31'
      next.sources.push('https://www.calameo.com/read/005578286000000000000')
      for(let t=Date.parse('2028-01-01');t<=Date.parse(next.validUntil);t+=86400000){
        const dt=new Date(t),v=dt.toISOString().slice(0,10)
        if(dt.getUTCDay()===4&&dt.getUTCDate()<=21)next.green.push(v)
        ;[[1],[3],[5],[1,4],[1,4],[1,3,5],[2]].forEach((days,i)=>{
          if(days.includes(dt.getUTCDay()))next.weekly[i].push(v)
        })
      }
      if(valid({...next,sources:city.sources}))throw Error('missing source')
      refreshCity(JSON.stringify(next))
    }""")
    assert p.evaluate("day.max==='2028-12-31'&&ical('2028-02').includes('20280203')")
    assert not p.evaluate('valid(bundled)')
    print('OK extension simulée 2028, export, refus du retour en arrière')

    for t,r,w,advice in [(1,1,1,'Pluie'),(-1,0,2,'gel'),(32,0,1,'Chaleur'),(12,1,16,'Vent fort'),(12,0,1,'Temps sec')]:
        p.evaluate(f"document.getElementById('wx').checked=true;forecast({t},{r},{w})")
        assert advice in p.inner_text('#advice')
    p.evaluate("document.getElementById('wx').checked=false;weather();forecast(0,0,0)")
    assert not p.inner_text('#advice')
    p.evaluate("page(1);document.getElementById('national').open=true")
    for n in range(1,25):
        p.evaluate(f"franceResults(0,[['Commune','974{n:02}','La Réunion']])")
        p.locator('#fr button').first.click()
        assert 'Collecte ·' in p.inner_text('#fr') and 'non vérifié' in p.inner_text('#fr')
    p.evaluate("franceResults(0,[['Nantes','44109','Loire-Atlantique']])")
    p.locator('#fr button').first.click()
    assert 'Collecte ·' not in p.inner_text('#fr')
    assert not errors,errors
    print('OK météo, consentement, stationnement conditionnel, 24 communes 974 et absence de règle hors zone')
    p.set_viewport_size(dict(width=320,height=720))
    p.evaluate("page(2);goMonth('2026-12')")
    assert p.locator('.dateCell').count()==31
    p.click('[aria-label="2026-12-15"]')
    assert 'Stationnement' in p.inner_text('#events')
    p.click('#next')
    assert p.input_value('#month')=='2027-01'
    p.click('#prev')
    assert p.evaluate('document.documentElement.scrollWidth<=320')
    p.evaluate("""page(4);const firstPicker=document.querySelector('#palette input');firstPicker.value='#bb3399';firstPicker.onchange();page(2)""")
    assert p.locator('#monthgrid [fill="#bb3399"]').count()>0
    p.reload()
    assert p.evaluate("colors[0]==='#bb3399'")
    assert p.is_visible('#parkRing') and ':' in p.inner_text('#parkTime')
    p.evaluate('page(3)')
    print('Points BAN avec avertissement OSM',p.evaluate('city.addresses.filter(streetWarning).length'))
    assert p.evaluate("city.addresses.some(streetWarning)")
    p.evaluate("choose(city.addresses.find(streetWarning))")
    p.evaluate('page(0)')
    assert 'Voir le panneau' in p.inner_text('#parkTime')
    assert not errors,errors
    print('OK 320 px, mois, voiture, détails, couleur persistante et inhibition du compteur')

    p.evaluate("page(1)")
    assert p.locator('#tiles img').count()>0
    p.click('[aria-label="Zoom avant"]')
    assert '/17/' in p.locator('#tiles img').first.get_attribute('src')
    p.add_init_script('''window.SPJI={widget(){},schedule(){},sync(){},weather(){},localData(){},searchFrance(q,id){window.calls=(window.calls||0)+1;franceResults(id,[[q,'97411','La Réunion','',null,[55.44,-20.91]]])}}''')
    p.reload()
    p.evaluate('page(1)')
    p.fill('#fq','Saint')
    p.fill('#fq','Saint-Denis 97400')
    p.locator('#fr button').first.click(timeout=5000)
    assert p.evaluate('window.calls===1&&point[0]===55.44')
    assert 'CINOR' in p.inner_text('#fr')
    assert not errors,errors
    print('OK zoom, autocomplétion simulée, sélection 974 et coordonnées')
    p.evaluate("choose(city.addresses.find(a=>a[3]===0));page(2);goMonth('2026-01')")
    p.click('[aria-label="2026-01-09"]')
    assert 'report du 01/01/2026' in p.inner_text('#events')
    p.evaluate("choose(city.addresses.find(a=>a[3]===1));page(2);goMonth('2026-01')")
    p.click('[aria-label="2026-01-09"]')
    assert 'report du' not in p.inner_text('#events')
    assert not errors,errors
    print('OK report PDF affiché uniquement pour le secteur concerné')
