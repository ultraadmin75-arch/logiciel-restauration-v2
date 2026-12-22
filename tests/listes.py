"""Test des listes de courses : chaque action, dans la vraie appli. Usage : python3 tests/listes.py [largeur] [hauteur]"""
import asyncio, os, pathlib, sys
from playwright.async_api import async_playwright
FILE=pathlib.Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
W=int(sys.argv[1]) if len(sys.argv)>1 else 1180;H=int(sys.argv[2]) if len(sys.argv)>2 else 820
TEL=W<=640;SHOT=os.environ.get('CAPTURES');FONT=os.environ.get('POLICES')
ko=[]
def ok(nom,cond,info=''):
    print(('  ok  ' if cond else 'ÉCHEC ')+nom+('' if cond else f'  → {info}'))
    if not cond: ko.append(nom)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        cx=await b.new_context(viewport={'width':W,'height':H},has_touch=TEL,is_mobile=TEL,locale='fr-FR',timezone_id='Europe/Paris');pg=await cx.new_page()
        pg.on('pageerror',lambda e:ok('aucune erreur JS',False,str(e)))
        async def ouvre():
            await pg.goto(FILE)
            if FONT: await pg.add_style_tag(content=open(FONT).read())
            await pg.wait_for_timeout(200)
        await ouvre()
        async def c(s): await pg.click(s+' >> visible=true',timeout=2500);await pg.wait_for_timeout(60)
        async def outil(t):
            await c('[data-a=nav][data-x=modules]') if not await pg.locator('.shell.inmod .mnav >> visible=true').count() else await c('[data-a=mt][data-x=interfaces]')
            if await pg.locator('.main [data-a=mod][data-x=achats] >> visible=true').count(): await c('.main [data-a=mod][data-x=achats]')
            await c('[data-a=mt][data-x=interfaces]');await c(f'.tool[data-x="achats.{t}"]')
        ids=lambda:pg.evaluate("[...document.querySelectorAll('.lr')].map(e=>e.dataset.r.slice(2))")
        toast=lambda:pg.evaluate("document.querySelector('#toast').innerText")
        vis=lambda s:pg.locator(s+' >> visible=true').count()
        async def cap(n):
            if SHOT:
                await pg.evaluate("document.querySelector('#toast').innerHTML=''") if n[-1]!='+' else None
                await pg.wait_for_timeout(80);await pg.screenshot(path=f'{SHOT}/{W}-{n.strip("+")}.png')
        # création, plusieurs fournisseurs
        await outil('li1');await cap('creer');ok('quatre choix de départ',await vis('[data-a=ldGen]') and await vis('[data-a=ldMan]') and await vis('[data-a=ldEdit]') and await vis('[data-a=lBack][data-x=anc]'))
        await c('[data-a=lMag][data-x="Metro"]')
        # première liste
        await c('[data-a=ldMan]');l=await ids();ok('liste manuelle : tous les produits de Metro',len(l)==13,l)
        q=await pg.evaluate("[...document.querySelectorAll('.stp input')].map(e=>e.value)");ok('liste manuelle : un colis de chaque',set(q)=={'1'},q)
        ok('fiche « première liste » affichée',await vis('.lpr')==1);await cap('premiere')
        await c('[data-a=lCat][data-x="p|0|1"]');l2=await ids();ok('changer l’ordre des zones range la liste',l2[0]!=l[0] and sorted(l2)==sorted(l),l2)
        await c('[data-a=lPok]');ok('la fiche disparaît',await vis('.lpr')==0);await cap('manuelle')
        # flèches
        if TEL: await c('[data-a=lRg]');await cap('ranger')
        a=await ids();await c(f'[data-a=lMv][data-x="p|{a[0]}|1"]');d=await ids();ok('flèche : descend d’une place',d[:2]==[a[1],a[0]],d)
        await pg.evaluate(f"document.querySelector('[data-r=\"p|{d[4]}\"]').scrollIntoView({{block:'center'}})")
        bx=await pg.locator(f'[data-a=lMv][data-x="p|{d[4]}|-1"]').bounding_box();await pg.mouse.move(bx['x']+20,bx['y']+20);await pg.mouse.down();await pg.wait_for_timeout(1500);await pg.mouse.up();await pg.wait_for_timeout(150);e=await ids();ok('appui long : monte jusqu’en haut, hors de sa zone',e[0]==d[4],e)
        await c(f'[data-a=lMv][data-x="p|{e[0]}|1"]');e=await ids();ok('un appui simple après un appui long marche',e[1]==d[4],e)
        if TEL: await c('[data-a=lRg]')
        # retirer, remettre
        await c(f'[data-a=lDx][data-x="p|{e[2]}"]');ok('croix : retire sans confirmation',e[2] not in await ids());await c('[data-a=lUndo]');ok('« Remettre » remet à la même place',await ids()==e)
        # quantité
        await c('[data-a=lQ][data-x="p|coca|1"]');ok('plus : 2 colis',await pg.input_value('[data-c=lQt][data-x="p|coca"]')=='2')
        await pg.fill('[data-c=lQt][data-x="p|coca"]','6');await pg.press('[data-c=lQt][data-x="p|coca"]','Enter');await pg.wait_for_timeout(80);ok('quantité tapée au clavier',await pg.input_value('[data-c=lQt][data-x="p|coca"]')=='6')
        # ajouter
        await c('[data-a=lNa]');await pg.fill('#lnom','Basilic frais');await cap('ajouter');await c('[data-a=lNow]');z=await ids();ok('ajout immédiat en bas de liste',len(z)==14,z);ok('signalé « Fiche incomplète »',await vis('.nm .inc')==1);await cap('ajoute')
        await c('[data-a=lNa]');await pg.fill('#lnom','tomates anciennes');await pg.press('#lnom','Enter');await pg.wait_for_timeout(80);ok('un produit connu arrive avec sa fiche',(await ids())[-1]=='tomate' and await vis('.nm .inc')==1,await ids())
        await c('[data-a=lNa]');await pg.fill('#lnom','Serviettes cocktail');await c('[data-a=lFic]');ok('nouvelle fiche : ouverte sur toutes les infos',await vis('#modal .fts .on')==1 and 'Toutes' in await pg.inner_text('#modal .fts .on'));ok('fiche : infos manquantes listées',await vis('#modal .incb')==1);await cap('fiche');await c('[data-a=closeM]')
        await c('[data-a=lDx][data-x="p|tomate"]')
        # enregistrer avec un nom
        ordre=await ids();await pg.fill('#ldnom','Test du mardi');await c('[data-a=ldSave]');ok('liste enregistrée',"L’appli garde cet ordre" in await toast(),await toast())
        await c('[data-a=ldMan]');m=await ids();ok('l’ordre est gardé pour la liste suivante',[x for x in ordre if x in m]==m,(ordre,m));ok('la fiche « première liste » ne revient pas',await vis('.lpr')==0)
        await c('[data-a=lBack]');await c('[data-a=ldGen]');g=await ids();ok('liste automatique : même ordre',[x for x in ordre if x in g]==g,(ordre,g));await cap('auto')
        # stock
        n0=await pg.input_value('[data-c=lQt][data-x="p|cheddar"]')
        if TEL: await c('[data-a=lEd][data-x="p|cheddar"]');await cap('stock-saisie')
        S='[data-c=lStk][data-x=cheddar] >> visible=true';s0=await pg.input_value(S);await pg.fill(S,'0,2');await pg.press(S,'Enter');await pg.wait_for_timeout(120);t=await toast();ok('stock corrigé, motif automatique','régulation d’inventaire' in t,t)
        n1=await pg.input_value('[data-c=lQt][data-x="p|cheddar"]');ok('colis recalculés',int(n1)>int(n0),(n0,n1));await cap('stock+')
        await c('[data-a=lUndo]');ok('« Remettre » annule la correction',await pg.input_value('[data-c=lQt][data-x="p|cheddar"]')==n0)
        if TEL: await c('[data-a=lEd][data-x="p|cheddar"]')
        ok('stock revenu',await pg.input_value(S)==s0);await pg.fill(S,'0,2');await pg.press(S,'Enter');await pg.wait_for_timeout(120)
        await c('[data-a=lBack]')
        # dernière liste, anciennes listes
        await c('[data-a=ldEdit]');ok('modifier la dernière liste : la bonne',await ids()==ordre);await c('[data-a=lBack]')
        await c('[data-a=lBack][data-x=anc]');k=await vis('.lan');ok('ancienne liste avec son nom','Test du mardi' in await pg.inner_text('.lan >> nth=0'));await cap('anciennes')
        await c('.lan >> nth=0 >> [data-a=aMv] >> nth=1');ok('flèches sur les listes','Test du mardi' in await pg.inner_text('.lan >> nth=1'))
        await c('.lan >> nth=0 >> [data-a=aAsk]');ok('suppression : demande confirmation',await vis('[data-a=aDel]')==1);await cap('anciennes-supprimer');await c('.lan.ask [data-a=aAsk]');await c('.lan >> nth=3 >> [data-a=aAsk]');await c('[data-a=aDel]');ok('liste supprimée',await vis('.lan')==k-1)
        await c('.lan >> nth=1 >> [data-a=aUse]');await cap('reprise');r=await ids();await c(f'[data-a=lDx][data-x="p|{r[0]}"]');await c('[data-a=lBack]');await c('.lan >> nth=1 >> [data-a=aUse]');ok('l’original ne change pas sans enregistrer',await ids()==r)
        await c(f'[data-a=lDx][data-x="p|{r[0]}"]');await c('[data-a=ldSave]');await c('[data-a=lBack]');await c('.lan >> nth=1 >> [data-a=aUse]');ok('« Enregistrer les modifications » change l’original',await ids()==r[1:]);await c('[data-a=ldShop]')
        # en magasin
        ok('ouverture en magasin',await vis('.lr.ms')==len(r)-1,await vis('.lr.ms'));ok('pas de stock modifiable en magasin',await vis('[data-c=lStk]')==0 and 'Stock' not in ' '.join(await pg.locator('.lr').all_inner_texts()))
        ok('fiche « première fois chez Metro »',await vis('.lpr')==1);await cap('magasin-un');await c('[data-a=lPok]')
        v=await ids();order=[v[6],v[2],v[8]]
        for x in order: await c(f'[data-c=lOk][data-x="{x}"]')
        ok('rien ne bouge pendant les courses',await ids()==v);await cap('magasin')
        if TEL: await c(f'[data-a=lEd][data-x="s|{order[0]}"]')
        P=f'[data-c=lPri][data-x="{order[0]}"] >> visible=true';await pg.fill(P,'9,99');await pg.press(P,'Enter');await pg.wait_for_timeout(80);ok('prix payé corrigé','9,99' in await pg.evaluate(f"[...document.querySelectorAll('[data-r=\"s|{order[0]}\"] input,[data-r=\"s|{order[0]}\"] button')].map(e=>e.value||e.innerText).join(' ')"))
        await c('[data-a=dlVal]');t=await toast();ok('courses validées, passage retenu','3 produits entrés' in t and 'retenu votre passage chez Metro' in t,t)
        await outil('li1');await c('[data-a=lBack][data-x=anc]');await c('.lan >> nth=1 >> [data-a=aUse]');await c('[data-a=ldShop]');w=await ids();po=[w.index(x) for x in order];ok('la fois suivante : dans l’ordre du passage',po==sorted(po) and w[0]==order[0],(order,w));ok('la fiche du magasin ne revient pas',await vis('.lpr')==0);await cap('magasin-suivant')
        # plusieurs magasins
        await c('[data-a=lClose]');await outil('li1')
        await c('[data-a=lMag][data-x=""]');await c('[data-a=ldGen]');await cap('auto-tous');await c('[data-a=ldSave]');await outil('de1');await c('[data-a=lOpen]');n=await vis('[data-a=lMagS]');ok('un onglet par magasin',n>3,n);await cap('magasin-tous')
        i0=(await ids())[0];await c(f'[data-c=lOk][data-x="{i0}"]');await c('[data-a=dlVal]');ok('un magasin validé, les autres restent',await vis('[data-a=lMagS]')==n-1,await vis('[data-a=lMagS]'))
        # facture : complète la fiche
        await outil('ig1');await pg.select_option('[data-c=igF]','Metro');await pg.wait_for_timeout(120);ok('facture : la fiche incomplète est proposée',await vis('.t .incb')>=1)
        await c('[data-a=igSave]');t=await toast();ok('facture : fiche complétée en partie','complétée en partie' in t,t)
        # inventaire
        await outil('inv1');h=await pg.evaluate("[...document.querySelectorAll('.inz tr')].find(r=>r.innerText.includes('Cheddar'))?.innerText");ok('inventaire : l’écart corrigé reste visible',h and ','+s0.split(',')[1]+' kg' in h,(s0,h))
        # mémoire
        await pg.reload();await pg.wait_for_timeout(200);await outil('li1');await c('[data-a=lMag][data-x="Metro"]');await c('[data-a=ldMan]');ok('après rechargement, l’ordre est toujours là',await vis('.lpr')==0 and [x for x in ordre if x in await ids()]==[x for x in await ids() if x in ordre])
        await b.close()
    print(f'\n{W}px : '+('tout est bon' if not ko else f'{len(ko)} échec(s) : '+', '.join(ko)));sys.exit(bool(ko))
asyncio.run(main())
