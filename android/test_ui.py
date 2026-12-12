"""Run against the signed APK with Playwright and Chromium."""
import tempfile
import zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright

with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    with zipfile.ZipFile('SPJI.apk') as apk:
        for name in ['assets/index.html','assets/data.js']:
            apk.extract(name,folder)
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    p = browser.new_page(viewport=dict(width=360,height=800))
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.route("https://app.test/**", lambda route: route.fulfill(path=Path(folder)/"assets"/route.request.url.split("/")[-1]))
    p.goto("https://app.test/index.html")
    assert p.locator('article').count()==1
    row=p.evaluate('city.addresses.find(a=>a.slice(1).every(n=>n>=0))')
    p.fill('#address',row[0])
    p.get_by_role('button',name=row[0],exact=True).first.click()
    assert p.locator('article').count()==4
    p.fill('#day','2026-12-31')
    assert '7 janvier 2027' in p.inner_text('#cards')
    p.fill('#day','2027-01-07')
    assert 'Jour J' in p.inner_text('#cards') and 'rendez-vous' in p.inner_text('#cards')
    assert p.evaluate('document.documentElement.scrollWidth<=360')
    p.reload()
    assert p.input_value('#address')==row[0]
    p.fill('#address','xyzxyzxyz')
    assert p.locator('article').count()==1
    assert not errors, errors
    print('OK APK: recherche BAN, 4 flux, changement année, rendez-vous, Jour J, largeur 360, persistance, saisie inconnue')
