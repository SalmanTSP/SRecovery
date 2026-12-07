"""Chromium integration test of real JS/Python bridge behavior; no USB or writes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from app import Studio
import os
import tempfile
_tmp=tempfile.TemporaryDirectory()
import core as c
c.DATA=Path(_tmp.name)
s=Studio()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':1400,'height':900}); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    methods={'state':s.state,'action':s.action,'restore':s.restore,'agreement':s.agreement,'set_language':s.set_language,'donation':s.donation,'copy_donation':s.copy_donation,'international_donation':s.international_donation,'open_international_donation':s.open_international_donation,'utility':s.utility,'standard_restore':s.standard_restore}
    p.expose_function('bridge',lambda m,a:methods[m](*a))
    p.set_content((Path(__file__).parent/'ui.html').read_text(encoding='utf-8'))
    p.evaluate("window.pywebview={api:Object.fromEntries(['state','action','restore','agreement','set_language','donation','copy_donation','international_donation','open_international_donation','utility','standard_restore'].map(k=>[k,(...a)=>window.bridge(k,a)]))}; window.dispatchEvent(new Event('pywebviewready'))")
    p.wait_for_function("document.querySelector('[data-val=device]').textContent==='Не подключено'")
    assert p.locator('[data-action=demo]').count()==0
    assert p.locator('[data-restore]').first.is_disabled()
    for key in ['device','firmware','logs','recovery','settings','diagnostics','panic','toolbox','backup','center','history','updates','standard','dashboard']:
        p.locator('[data-page='+key+']').click(); assert p.locator('[data-view='+key+']').is_visible()
    p.locator('[data-page=settings]').click();p.locator('[data-agreement]').click();p.wait_for_selector('#agreement[open]');assert 'необратимой потере' in p.locator('#agreement-copy').inner_text();assert not p.locator('#agreement-accept').is_visible();p.locator('#agreement-close').click()
    for lang,label,dir,token in [('en','Settings','ltr','irreversible data loss'),('zh','设置','ltr','不可逆'),('ar','الإعدادات','rtl','لا رجعة فيه'),('ru','Настройки','ltr','необратимой потере')]:
        p.locator('.top [data-lang='+lang+']').click()
        p.wait_for_function("document.documentElement.dir === "+repr(dir))
        assert label in p.locator('[data-page=settings]').inner_text()
        p.locator('[data-agreement]').click();p.wait_for_selector('#agreement[open]');assert token in p.locator('#agreement-copy').inner_text();p.locator('#agreement-close').click()
        p.locator('#support-open').click();p.wait_for_selector('#support[open]');assert not p.locator('#donation-empty').is_visible();assert p.locator('#donation-copy').is_visible();assert p.locator('#donation-phone').input_value()=='+79887869542';assert 'Sberbank' in p.locator('#donation-bank').inner_text();assert p.locator('#donation-international').is_visible();assert 'Boosty' in p.locator('#donation-international').inner_text();p.locator('#support-close').click()
    # Test the browser-launch action without opening an external browser.
    p.evaluate("()=>{window.donationOpened=false;window.pywebview.api.open_international_donation=async()=>{window.donationOpened=true;return {ok:true}}}")
    p.locator('#support-open').click();p.wait_for_selector('#support[open]');p.locator('#donation-international').click();p.wait_for_function('window.donationOpened===true');p.locator('#support-close').click()
    # Verify a configured donation number and copy button via mocked clipboard bridge.
    p.evaluate("window.pywebview.api.donation=async()=>({phone:'+12345678901',bank:'Test bank'}); window.pywebview.api.copy_donation=async()=>({ok:true})")
    p.locator('#support-open').click();p.wait_for_selector('#support[open]');assert p.locator('#donation-phone').input_value()=='+12345678901';p.locator('#donation-copy').click();p.wait_for_function("document.getElementById('donation-status').textContent==='Номер скопирован'");p.locator('#support-close').click()
    p.locator('[data-page=history]').click();p.locator('[data-utility=history]').click();p.wait_for_function("document.querySelector('[data-tool-output=history]').textContent.includes('sessions')");assert p.locator('[data-standard-restore]').is_disabled()
    # Simulate a ready plan without performing any USB or write operation.
    p.locator('[data-page=dashboard]').click();p.evaluate("window.pywebview.api.state=async()=>({...await window.bridge('state',[0]),ready:true,busy:false})");p.wait_for_function("!document.querySelector('[data-restore]').disabled");p.locator('[data-restore]').first.click();p.wait_for_selector('#agreement[open]');assert p.locator('#agreement-accept').is_disabled();p.locator('#agreement-check').check();assert p.locator('#agreement-accept').is_enabled();p.locator('#agreement-close').click();assert not p.locator('#agreement').is_visible()
    # Exercise every tool button through the actual JS dispatch, without any device actions.
    p.evaluate("()=>{window.toolClicks=[];window.pywebview.api.utility=async(name)=>{window.toolClicks.push(name);return {ok:true}}}")
    p.evaluate("window.pywebview.api.state=async()=>({...await window.bridge('state',[0]),ready:false,busy:false})")
    for key in ['diagnostics','panic','toolbox','backup','center','history','updates','standard']:
        p.locator('[data-page='+key+']').click()
        buttons=p.locator('[data-view='+key+'] [data-utility]')
        for i in range(buttons.count()):
            b=buttons.nth(i);name=b.get_attribute('data-utility');b.click();p.wait_for_function("window.toolClicks.includes("+repr(name)+")")
    expected=set(p.locator('[data-utility]').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.utility)'));assert set(p.evaluate('window.toolClicks'))==expected,(expected,p.evaluate('window.toolClicks'))
    p.locator('[data-page=updates]').click()
    p.evaluate("window.pywebview.api.state=async()=>({...await window.bridge('state',[0]),tools:{updates:{latest:'v1.2.3',newer:true,prerelease:true,status:'update_available'}},busy:false})")
    p.wait_for_function("document.getElementById('update-summary').textContent.includes('v1.2.3')")
    for lang,label in [('en','Update available'),('zh','有可用更新'),('ar','يتوفر تحديث'),('ru','Доступно обновление')]:
        p.locator('.top [data-lang='+lang+']').click();p.wait_for_function("document.getElementById('update-summary').textContent.includes("+repr(label)+")")
    p.evaluate("window.releaseOpened=false;window.pywebview.api.open_release_page=async()=>{window.releaseOpened=true;return {ok:true}}")
    p.locator('[data-release-page]').click();p.wait_for_function('window.releaseOpened===true')
    assert not errors,errors
    if os.environ.get('UI_SCREENSHOT'):p.screenshot(path=os.environ['UI_SCREENSHOT'],full_page=True)
    browser.close()
print('UI integration: PASS — 14 sections, live Python bridge, no demo controls, blocked initial restore, agreement view and explicit opt-in, no JS errors')
