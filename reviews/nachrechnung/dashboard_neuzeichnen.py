"""Handprobe zu Befund 1 (B-01): Bleiben die Diagramme nach geaenderter Auswahl sichtbar?

Voraussetzung: Dashboard laeuft (python -m teil2.app), Paket playwright und Chrome sind installiert.
Aufruf:  python reviews/nachrechnung/dashboard_neuzeichnen.py [bild.png]
Zaehlt die gezeichneten Diagrammelemente nach jedem Schritt. 0 heisst: Diagramm leer.
Den Pfad zu Chrome unten bei Bedarf anpassen. Kein Teil der automatischen Tests.
KI-Unterstuetzung: siehe KI_NUTZUNG.md.
"""
import asyncio, sys
from playwright.async_api import async_playwright
async def count(pg, sel):
    return await pg.evaluate("s => document.querySelectorAll(s+' .point, '+s+' path.js-line, '+s+' .trace').length", sel)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server'])
        pg=await b.new_page(viewport={'width':1280,'height':900}); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('http://127.0.0.1:5000/'); await pg.wait_for_timeout(1500)
        out=[('f-chart nach Laden',await count(pg,'#f-chart'))]
        await pg.fill('#f-schwelle','15'); await pg.dispatch_event('#f-schwelle','change'); await pg.wait_for_timeout(1000)
        out.append(('f-chart nach Schwelle 15',await count(pg,'#f-chart')))
        await pg.fill('#f-schwelle','10'); await pg.dispatch_event('#f-schwelle','change'); await pg.wait_for_timeout(1000)
        out.append(('f-chart nach Schwelle 10',await count(pg,'#f-chart')))
        await pg.click('#f-tabelle tr.waehlbar >> nth=0'); await pg.wait_for_timeout(1000)
        out.append(('detail 1. Tag',await count(pg,'#f-detail-chart')))
        opts=await pg.eval_on_selector_all('#f-detail-tag option','o=>o.map(x=>x.value)')
        await pg.select_option('#f-detail-tag',opts[0]); await pg.wait_for_timeout(1000)
        out.append(('detail anderer Tag',await count(pg,'#f-detail-chart')))
        await pg.click('nav button[data-tab=verlauf]'); await pg.wait_for_timeout(1000)
        out.append(('v-chart erster Aufruf',await count(pg,'#v-chart')))
        await pg.select_option('#v-art','Samstag'); await pg.wait_for_timeout(1000)
        out.append(('v-chart nach Tagesart',await count(pg,'#v-chart')))
        await pg.click('nav button[data-tab=profile]'); await pg.wait_for_timeout(1000)
        out.append(('p-chart erster Aufruf',await count(pg,'#p-chart')))
        await pg.fill('#p-start','2024-06-01'); await pg.dispatch_event('#p-start','change'); await pg.wait_for_timeout(1000)
        out.append(('p-chart nach Datum',await count(pg,'#p-chart')))
        await pg.click('nav button[data-tab=fenster]'); await pg.wait_for_timeout(1000)
        out.append(('f-chart nach Tabwechsel zurueck',await count(pg,'#f-chart')))
        for o in out: print('%-34s %5d'%o)
        print('Fehler:',errs or 'keine')
        if len(sys.argv)>1: await pg.screenshot(path=sys.argv[1])
        await b.close()
asyncio.run(main())
