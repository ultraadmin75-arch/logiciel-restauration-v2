"""Archiver puis récupérer une fiche de chaque type, et ouvrir tous les écrans à chaque fois : aucune erreur ne doit sortir. Usage : python3 tests/archives.py"""
import asyncio, os, pathlib, sys
from playwright.async_api import async_playwright
FILE=pathlib.Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri();ko=[]
def ok(n,c,i=''):
    print(('  ok  ' if c else 'ÉCHEC ')+n+('' if c else f'  → {str(i)[:300]}'))
    if not c: ko.append(n)
TOUR="""async()=>{const cl=(a,x)=>{const b=document.createElement('button');b.dataset.a=a;if(x!=null)b.dataset.x=x;document.querySelector('#app').append(b);b.click()};const w=()=>new Promise(r=>setTimeout(r,0));let n=0;
 for(const t of ['home','modules','fiches','compte']){cl('nav',t);await w();n++}
 for(const m of ['caisse','cuisine','carte','achats','equipe','fidelite','finance'])for(const k of ['dash','interfaces','fiches','reglages']){cl('nav','modules');cl('mod',m);if(document.querySelector('[data-a=mt]')){cl('mt',k);await w();n++;if(k==='interfaces')for(const x of [...document.querySelectorAll('.tool')].map(b=>b.dataset.x)){cl('nav','modules');cl('mod',m);cl('mt','interfaces');const b=document.querySelector(`.tool[data-x="${x}"]`);if(b){b.click();await w();n++}}}}
 cl('nav','fiches');for(const f of ['ing','fourn','prep','plat','menu','fsr','perso','client','app','dep']){cl('ft',f);await w();for(const r of [...document.querySelectorAll('tr.cl[data-a=fiche]')].map(r=>r.dataset.x)){cl('fiche',r);for(const o of [...document.querySelectorAll('#modal [data-a=ftab]')].map(b=>b.dataset.x)){document.querySelector(`#modal [data-a=ftab][data-x=${o}]`).click();n++}await w();document.querySelector('#modal .x')?.click()}cl('ftNew',f);await w();document.querySelector('#modal .x')?.click()}
 cl('tab4');await w();document.querySelector('#modal .x')?.click();cl('nav','home');return n}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg=await b.new_page(viewport={'width':1180,'height':820},locale='fr-FR',timezone_id='Europe/Paris');er=[];pg.on('pageerror',lambda e:er.append(str(e.stack)[:400]))
        await pg.goto(FILE,wait_until='domcontentloaded');n=await pg.evaluate(TOUR);ok(f'départ : {n} écrans sans erreur',not er,er)
        async def c(s): await pg.click(s+' >> visible=true',timeout=2500);await pg.wait_for_timeout(50)
        tout=[('ing','coca'),('ing','oeufs'),('ing','huile'),('fourn','boite'),('prep','sauceb'),('plat','poulet'),('menu','midi'),('fsr','Metro'),('fsr','b1'),('perso','lea'),('client','cl0'),('app','tab1'),('dep','0')]
        CA="document.querySelector('.main').innerText.match(/[\\d\\s\\u202f]+€/g)?.slice(0,2).join('|')"
        await c('[data-a=nav][data-x=home]');ca0=await pg.evaluate(CA)
        for t,i in tout:
            er.clear();await c('[data-a=nav][data-x=fiches]');await c(f'[data-a=ft][data-x={t}]');n0=await pg.locator('tr.cl').count();nom=(await pg.inner_text(f'tr.cl[data-x="{t}|{i}"] td >> nth=0')).strip()
            await c(f'tr.cl[data-x="{t}|{i}"]');await c('#modal [data-a=arQ]');await c('[data-a=arGo]')
            if await pg.locator('#modal .x').count(): ok(f'{t} {i} archivé',False,await pg.inner_text('#toast'));await c('#modal .x');continue
            await c('[data-a=nav][data-x=home]');ca=await pg.evaluate(CA);n=await pg.evaluate(TOUR);ok(f'{t} « {nom} » archivé : {n} écrans sans erreur',not er,er);ok('  les ventes ne bougent pas',ca==ca0,[ca0,ca]);er.clear()
            await c('[data-a=nav][data-x=fiches]');await c(f'[data-a=ft][data-x={t}]');ok('  absent de la liste',await pg.locator('tr.cl').count()<n0);await c('[data-a=ftNew]')
            if t=='fsr' and i=='b1': await c('[data-a=crF][data-x=Finances]')
            await c('[data-a=crS][data-x=arch]');await c('[data-a=arR]');await pg.wait_for_timeout(60);ok('  récupéré, fiche ouverte',nom in await pg.inner_text('#modal h2'),await pg.inner_text('#modal'));await c('#modal .x');ok('  de retour dans la liste',await pg.locator('tr.cl').count()==n0,[n0,await pg.locator('tr.cl').count()]);n=await pg.evaluate(TOUR);ok('  écrans sans erreur',not er,er)
        await b.close()
    print('\n'+('tout est bon' if not ko else f'{len(ko)} échec(s)'));sys.exit(1 if ko else 0)
asyncio.run(main())
