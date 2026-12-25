"""Test des fiches en cartes, dans la vraie appli. Usage : python3 tests/fiches.py [largeur] [hauteur]"""
import asyncio, os, pathlib, sys
from playwright.async_api import async_playwright
FILE=pathlib.Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
W=int(sys.argv[1]) if len(sys.argv)>1 else 1180;H=int(sys.argv[2]) if len(sys.argv)>2 else 820
SHOT=os.environ.get('CAPTURES');FONT=os.environ.get('POLICES');ko=[];ouvert=[]
def ok(nom,cond,info=''):
    print(('  ok  ' if cond else 'ÉCHEC ')+nom+('' if cond else f'  → {info}'))
    if not cond: ko.append(nom)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        pg=await b.new_page(viewport={'width':W,'height':H},locale='fr-FR',timezone_id='Europe/Paris')
        pg.on('pageerror',lambda e:ok('aucune erreur JS',False,str(e)))
        await pg.goto(FILE,wait_until='domcontentloaded')
        if FONT: await pg.add_style_tag(content=open(FONT).read())
        async def vers(s):
            # ouvre l'onglet de la fiche où se trouve ce champ
            if await pg.locator('#modal .fts').count()==0 or not (s.startswith('#modal') or s.startswith('[data-')): return
            if await pg.locator(s).count(): return
            for k in await pg.evaluate("[...document.querySelectorAll('#modal .fts [data-a=ftab]')].map(b=>b.dataset.x)"):
                await pg.click(f'#modal .fts [data-a=ftab][data-x={k}]');await pg.wait_for_timeout(50)
                if await pg.locator(s).count(): return
        async def c(s): await vers(s);await pg.click(s+' >> visible=true',timeout=2500);await pg.wait_for_timeout(70)
        async def fiche(t,i,tab=None):
            if await pg.locator('#modal .x').count(): await c('#modal .x')
            await c('[data-a=nav][data-x=fiches]');await c(f'[data-a=ft][data-x={t}]')
            await pg.click(f'tr.cl[data-x="{t}|{i}"]');await pg.wait_for_timeout(60);ouvert.append(await pg.get_attribute('#modal .fts .on','data-x'));await c(f'#modal [data-a=ftab][data-x={tab}]') if tab else None
        async def met(x,v,typ='c'):
            s=f'#modal [data-c="{x[0]}"][data-x="{x[1]}"]'
            await vers(s)
            if typ=='s': await pg.select_option(s,v)
            else: await pg.fill(s,v);await pg.press(s,'Tab')
            await pg.wait_for_timeout(90)
        async def val(n):
            js="n=>[...document.querySelectorAll('#modal .k4b')].find(b=>b.querySelector('.k4l').firstChild.textContent===n)?.querySelector('.k4v').innerText.trim()"
            v=await pg.evaluate(js,n)
            if v is None:
                for k in await pg.evaluate("[...document.querySelectorAll('#modal .fts [data-a=ftab]')].map(b=>b.dataset.x)"):
                    await pg.click(f'#modal .fts [data-a=ftab][data-x={k}]');await pg.wait_for_timeout(40);v=await pg.evaluate(js,n)
                    if v is not None: break
            return v
        async def champ(c,x):
            q=f'#modal [data-c="{c}"][data-x="{x}"]';await vers(q);return await pg.input_value(q)
        toast=lambda:pg.inner_text('#toast');dans=lambda k:f'#modal .k4:not(.k4mt)[data-k="{k}"]'
        async def carte(k): await vers(dans(k));return await pg.locator(dans(k)).count()
        async def txt(k): await vers(dans(k));return await pg.inner_text(dans(k))
        async def cap(n):
            if SHOT: await pg.evaluate("document.querySelector('#toast').innerHTML=''");await pg.screenshot(path=f'{SHOT}/fiches-{W}-{n}.png')
        # règles générales
        for t,i in [('ing','coca'),('ing','burrata'),('fourn','boite'),('fourn','vaisselle'),('plat','burger'),('menu','midi'),('fsr','Metro'),('fsr','b1'),('dep','0'),('prep','sauceb'),('perso','lea'),('app','caisse1')]:
            await fiche(t,i)
            ong=await pg.evaluate("[...document.querySelectorAll('#modal .fts [role=tab]')].map(b=>b.textContent)")
            ok(f'{t} {i} : les onglets, dans l’ordre',ong==['Info']+(['Composition'] if t in ('plat','prep','menu') else [])+['Format','Prix','Stock Actif','Stock Réserve','Hygiène','Statistiques','Litige'] and ouvert[-1]=='info',ong)
            vus={};zi=0
            for k in await pg.evaluate("[...document.querySelectorAll('#modal .fts [data-a=ftab]')].map(b=>b.dataset.x)"):
                await c(f'#modal .fts [data-a=ftab][data-x={k}]')
                r=await pg.evaluate("()=>{const k=[...document.querySelectorAll('#modal .k4')].map(k=>[k.dataset.k,[...k.querySelectorAll('.k4l')].map(l=>l.firstChild.textContent)]);return{k,hors:[...document.querySelectorAll('#modal .k4s>*')].filter(e=>!e.matches('.k4,.k4ad')).length}}")
                vus[k]=[x[0] for x in r['k']]
                sans=await pg.evaluate("[...document.querySelectorAll('#modal .k4b.z')].filter(b=>!b.querySelector('.k4i')).map(b=>b.querySelector('.k4l').textContent)");zi=zi+await pg.locator('#modal .k4b.z').count()
                if sans: ok(f'{t}/{k} : un (i) sur chaque case calculée',False,sans)
                if len(r['k'])>4 or r['hors'] or any(len(x[1])>4 for x in r['k']): ok(f'{t}/{k} : 4 au plus, rien hors des cartes',False,r)
            att={'info':['1','2','23','27'],**({'rec':['19','24','25','26']} if (t,i) in [('plat','burger'),('prep','sauceb'),('menu','midi')] else {}),'format':['28','3','4','5'],'prix':['6','18','7','8'],'stock':['22','9','10'],'res':['29','11','12'],'hygiene':['30','13','14'],'stat':['16','17','15','32'],'lit':['33','34','35','36']}
            if (t,i)==('fsr','b1'): att['stat']=['16','15','32']
            elif t=='fsr': att['stat']=['16','15','31','32']
            ok(f'{t} {i} : mêmes cartes, mêmes places, 4 par onglet au plus',vus==att,vus)
            ok(f'{t} {i} : (i) présent sur {zi} cases calculées',zi>0 or t in ('dep',),zi)
            ok(f'{t} {i} : plus de ligne « écrans qui utilisent »','crans qui' not in await pg.inner_text('body'))
        await fiche('fourn','boite');bx0=float((await champ('stk4','boite|stock')).replace(',','.'))
        # i
        await fiche('ing','coca');await c('#modal .k4:not(.k4mt)[data-k="7"] .k4b .k4i');ok('le (i) explique la caractéristique',await pg.locator('.k4n').count()==1);await cap('info')
        # nom, famille à la volée
        await vers('#modal [data-x="fi~coca|fam"]');await pg.select_option('#modal [data-x="fi~coca|fam"]','__+');await pg.wait_for_timeout(90);await pg.fill('.k4la','Sodas');await pg.press('.k4la','Enter');await pg.wait_for_timeout(120);ok('nouvelle famille ajoutée depuis la liste',await champ('ls4','fi~coca|fam')=='Sodas')
        # colis, unité, portion
        ok('portion désactivée au départ',await carte(5)==0);await c('[data-a=on4][data-x="coca|pon|1"]');ok('« Utilisation en portion » active la carte',await carte(5)==1)
        await met(('por','coca|t'),'unite','s');ok('portion = unité',(await val('Prix payé pour une portion (€ HT)')).startswith('0,62'),await val('Prix payé pour une portion (€ HT)'))
        await met(('colP','coca'),'15,60');ok('prix du colis : prix unité recalculé',(await val('Prix payé pour 1 unité (€ HT)')).startswith('0,65') and '+' in await val('Historique prix achat'),await val('Prix payé pour 1 unité (€ HT)'))
        # stock et réserve
        a=float((await champ('stk4','coca|stock')).replace(',','.'));await met(('stk4','coca|stock'),'10');ok('stock actif corrigé, motif gardé','régulation d’inventaire' in await toast(),await toast());ok('la réserve ne bouge pas',await champ('stk4','coca|res')=='24')
        await met(('pr4','coca'),'30');ok('prendre plus que la réserve : refusé','ne contient que' in await toast());await met(('pr4','coca'),'6');ok('prendre 6 : 18 en réserve, 16 en actif',await champ('stk4','coca|res')=='18' and await champ('stk4','coca|stock')=='16')
        await c('[data-a=rz4]');await cap('reserve');await c('[data-a=rzA]');ok('réserve envoyée en actif, retour à la fiche',await champ('stk4','coca|stock')=='34' and await champ('stk4','coca|res')=='0')
        await met(('stk4','coca|res'),'5');await c('[data-a=zer4]');await c('[data-a=zAll][data-x=nsp]');await c('[data-a=zDo]');ok('mise à zéro : revient sur la fiche, réserve intacte',await champ('stk4','coca|stock')=='0' and await champ('stk4','coca|res')=='5')
        # historiques, Accueil
        await c('[data-a=dt4][data-x*=":Historique des pertes"]');ok('historique des pertes : motif visible','Régulation d’inventaire' in await txt(15));await met(('per4','h'),'dates','s');ok('période libre : deux dates',await pg.locator('[data-c=per4][type=date]').count()==2)
        await c('#modal .k4:not(.k4mt)[data-k="15"] [data-a=pin4]');await cap('historique')
        # prix par canal
        await c('[data-a=on4][data-x="p:coca|pu|0"]');await met(('pv4','p:coca|pve'),'3,50');await c('[data-a=dt4][data-x*=":Tous les prix"]');t=await txt(18);ok('marges par canal, TVA 5,5 % à emporter','5,5 %' in t and '3,50' in t and '10 %' in t,t);await cap('marges')
        await met(('pv4','p:coca|pve'),'0,50');ok('prix anormal signalé','vendu à perte' in await txt(8));await met(('pv4','p:coca|pve'),'3,50')
        await c('#modal .x');await c('[data-a=nav][data-x=home]');ok('historique affiché sur l’Accueil',await pg.locator('.wgrid [data-a=pin4]').count()==1)
        # vente à la caisse, stock pris dans la réserve
        async def caisse():
            await c('[data-a=nav][data-x=modules]');await c('[data-a=mod][data-x=caisse]');await c('[data-a=mt][data-x=interfaces]');await c('.tool[data-x="caisse.pos1"]')
        await caisse();await c('[data-a=posCat][data-x=Boissons]');ok('caisse : 4,50 € sur place','4,50' in await pg.inner_text('[data-a=posAdd][data-x="p:coca"]'));await pg.select_option('[data-c=posTable]','À emporter');await pg.wait_for_timeout(80);ok('caisse : 3,50 € à emporter','3,50' in await pg.inner_text('[data-a=posAdd][data-x="p:coca"]'))
        await c('[data-a=posAdd][data-x="p:coca"]');await c('[data-a=posCat][data-x=Plats]');await c('[data-a=posAdd][data-x="p:burger"]');await c('[data-a=posPay]');await c('#modal .md button[data-a]:not(.x):not(.g)')
        async def sortir():
            for s in ['[data-a=closeIf]','[data-a=mod][data-x=""]']:
                if await pg.locator(s+' >> visible=true').count(): await c(s)
            if not await pg.locator('[data-a=nav][data-x=fiches] >> visible=true').count(): await pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.a='nav';b.dataset.x='fiches';document.querySelector('#app').append(b);b.click()})()")
        await sortir();await fiche('ing','coca');ok('vente : stock actif négatif, la réserve baisse toute seule',await champ('stk4','coca|stock')=='0' and await champ('stk4','coca|res')=='4',[await champ('stk4','coca|stock'),await champ('stk4','coca|res')])
        await fiche('fourn','boite');bx=await champ('stk4','boite|stock');ok('à emporter : une boîte décomptée',float(bx.replace(',','.'))==bx0-1,[bx0,bx]);ok('norme OK',await val('Norme')=='NORME OK');await met(('fi','boite|fch'),'');ok('sans fiche technique : PAS OK',await val('Norme')=='NORME PAS OK');await cap('fourniture')
        await met(('fi','boite|tu'),'interne','s');ok('pour l’interne : ventes et listes désactivées',not(await carte(7) or await carte(8) or await carte(16) or await carte(17)));await met(('fi','boite|tu'),'vente','s')
        await c('#modal .x');await c('[data-a=nav][data-x=home]');ok('alerte norme sur l’Accueil','norme' in (await pg.inner_text('#app')).lower())
        # ingrédient vendu tel quel
        await fiche('ing','citron');ok('citron : pas de prix de vente',await carte(8)==0);await c('[data-a=on4][data-x="v:citron|ind|1"]');ok('indépendante : la carte prix apparaît',await carte(8)==1);await met(('pv4','p:vcitron|prix'),'1,50');await c('#modal .x');await caisse();await c('[data-a=posCat][data-x=Desserts]');ok('citron en vente à la caisse',await pg.locator('[data-a=posAdd][data-x="p:vcitron"]').count()==1);await sortir()
        # plat acheté tout prêt
        await fiche('plat','tiramisu');ok('fait maison : cartes d’achat désactivées',await carte(3)==0 and await carte(11)==0);await met(('four4',''),'Metro','s');ok('acheté : cartes colis et stock actives',await carte(3)==1 and await carte(9)==1);await cap('plat-achete');await met(('four4',''),'Fait maison','s');ok('retour au fait maison : recette retrouvée','5 produits' in await val('Ingrédients de la recette 1'));await c('#modal .mf [data-a=closeM]')
        ok('annuler ne laisse rien derrière',await pg.locator('tr.cl',has_text='acheté').count()==0)
        # recette
        await fiche('plat','burger','rec');await c('[data-a=dt4][data-x*=":Ingrédients de la recette 1"]');await c('[data-a=r4A][data-x="ed|0"]');ok('recette : une ligne de plus','10 produits' in await val('Ingrédients de la recette 1'));await c('[data-a=edSave]')
        # menu : compositions, choix, conditions, prix
        await fiche('menu','midi');ok('composition du menu 1',await val('Composition du menu 1')=='2 plats');pmi,pma=await val('Prix min payé pour ce menu (€ HT)'),await val('Prix max payé pour ce menu (€ HT)');ok('prix d’achat min et max',pmi!=pma,[pmi,pma])
        await c('[data-a=dt4][data-x*=":Composition du menu 1"]');await c('[data-a=m4A][data-x="0"]');ok('un plat ajouté',await val('Composition du menu 1')=='3 plats');await c('[data-a=m4D][data-x="0|2"]')
        await c('[data-x="ed|ra1|1"]');ok('composition vide : refusée','vide' in await toast());await c('[data-a=dt4][data-x*=":Composition du menu 2"]');await c('[data-a=m4A][data-x="1"]');await c('[data-x="ed|ra1|1"]');ok('menu 2 actif, menu 1 gardé',await pg.get_attribute('#modal [data-x="ed|ra1|1"]','aria-pressed')=='true' and await val('Composition du menu 1')=='2 plats');await c('[data-x="ed|ra0|1"]');await cap('menu')
        PA='Promotion appliquée aujourd’hui';ok('prix fixe','Prix fixe à 22,00' in await val(PA),await val(PA));await met(('ed','pt'),'','s');z=await val(PA);ok('aucune promotion : somme des plats','27,00' in z and 'Aucune promotion' in z,z);await vers('#modal .k4[data-k="8"]');ok('prix de vente non modifiable',await pg.locator('#modal .k4[data-k="8"] input:not([disabled])').count()==0)
        await met(('ed','pt'),'pct','s');await met(('pv4','ed|pv'),'10');z=await val(PA);ok('pourcentage : −10 % sur la somme','24,30' in z and 'Promo de 10 %' in z,z)
        await met(('ed','pt'),'reduc','s');await met(('pv4','ed|pv'),'3');z=await val(PA);ok('réduction de 3 €','24,00' in z and 'Prix réduit de 3,00' in z,z)
        await met(('ed','pt'),'offre','s');await met(('ed','po'),'grecque','s');z=await val(PA);ok('offre : le plat passe à 0','16,00' in z and 'Offre de Salade grecque' in z,z);await c('[data-a=dt4][data-x*=":Détail TVA si vente sur place"]');z=await txt(18);ok('TVA plat par plat, plat offert','offert' in z,z)
        await met(('ed','vt'),'sp','s');ok('sur place exclusivement : à emporter désactivé','Désactivé' in await val('Tous les prix de ventes et marges à emporter') and 'Désactivé' not in await val('Tous les prix de ventes et marges sur place'));await met(('ed','vt'),'emp','s');ok('à emporter exclusivement : sur place désactivé','Désactivé' in await val('Détail TVA si vente sur place (€ HT)'));await met(('ed','vt'),'deux','s')
        await c('[data-a=dt4][data-x*=":Tous les prix de ventes et marges à emporter"]');z=await pg.locator(dans(18)).text_content();ok('tableau : plat min, plat max, sans coefficient','Plat min' in z and 'Plat max' in z and 'Coefficient' not in z,z)
        await c('[data-x="ed|cCo|1"]');await c('[data-a=cpQ][data-x="Plats|1"]');await c('[data-a=cpQ][data-x="Plats|1"]');z=await txt(2);ok('condition de composition : écart signalé','il manque 1 Plats' in z,z);await cap('menu-composition');await c('[data-a=cpQ][data-x="Plats|-1"]');await c('[data-a=cpQ][data-x="Entrées|1"]');ok('composition conforme','correspond' in await txt(2) and 'manque' not in await txt(2));await c('[data-x="ed|cCo|0"]');await met(('ed','pt'),'fixe','s');await met(('pv4','ed|pv'),'22')
        await c('[data-x="ed|cPer|1"]');await c('[data-a=mPa]');an=await pg.evaluate("new Date().getFullYear()");await met(('mPe','0|a'),f'{an}-01-01');await met(('mPe','0|b'),f'{an}-12-31');await met(('pv4','ed|pxp'),'19');z=await val(PA);ok('période en cours : son prix','19,00' in z,z);await cap('menu-type');ok('conditions reprises dans Composition','1 janvier' in await val('Conditions du menu 1'));await c('[data-x="ed|cPer|0"]')
        await c('[data-x="ed|cAcc|1"]');await met(('ls4','ed~cal'),'Étudiant','s');await c('[data-a=mSave]');ok('menu enregistré','enregistré' in await toast())
        await caisse();await c('[data-a=posCat][data-x=Formules]');await c('[data-a=posAdd][data-x="m:midi"]');ok('caisse : le client choisit',await pg.locator('[data-a=mcS]').count()==4);await c('[data-a=mcS][data-x="0|cesar"]');await cap('choix');await c('[data-a=mcOk]');z=await pg.inner_text('#app');ok('le choix est sur le ticket, avec le rappel de condition','Salade César' in z and 'Étudiant' in await toast(),await toast());await sortir()
        # bureau
        await c('[data-a=nav][data-x=fiches]');await c('[data-a=ft][data-x=fsr]');ok('bureau : les quatre familles',(await pg.locator('[data-a=fam]').all_inner_texts())[1:5]==['Fournisseurs','Finances','Outils','Service']);await c('[data-a=fam][data-x=Finances]');await c('[data-a=ftNew]');ok('créer : quatre choix',await pg.locator('.crc').count()==4);await cap('creer');await c('[data-a=crN]');ok('nouvelle fiche dans la famille ouverte',await pg.input_value('#modal select[data-c=fsx][data-x$="|fam"]')=='Finances')
        k=(await pg.get_attribute('#modal [data-c=fsx][data-x$="|nom"]','data-x')).split('|')[0];await met(('fsx',k+'|nom'),'Metro');ok('nom déjà pris : refusé','déjà pris' in await toast());await met(('fsx',k+'|nom'),'Prêt cuisine');await met(('fsn',k+'|mt'),'100');await met(('fsx',k+'|frq'),'12','s');ok('coût sur un an calculé','1 200,00' in (await val('Coût sur un an (€ HT)')).replace('\u202f',' ').replace('\xa0',' '));ech=await pg.evaluate("(()=>{const d=new Date(Date.now()+20*864e5);return d.toISOString().slice(0,10)})()");await met(('fsx',k+'|ech'),ech);await cap('bureau');await c('#modal .x');await c('[data-a=nav][data-x=home]');v=pg.get_by_role('button',name='Voir les')
        if await v.count(): await v.first.click();await pg.wait_for_timeout(80)
        z=await pg.inner_text('body');ok('échéance proche : alerte sur l’Accueil','Contrat Prêt cuisine : préavis à donner' in z,z[-900:])
        if await pg.locator('#modal .x').count(): await c('#modal .x')
        await c('[data-a=nav][data-x=fiches]');await c('[data-a=ft][data-x=fsr]');await c('[data-a=fam][data-x=""]')
        await fiche('fsr','Metro','format');ok('pas de livraison : cartes suivantes désactivées',(await pg.inner_text('#modal .k4s')).count('Désactivée : pas de livraison')==3);await c('#modal .x');await c('[data-a=ft][data-x=ing]');ok('préparations visibles avec les ingrédients',await pg.locator('tr.cl[data-x="ing|sauceb"]').count()==1);await fiche('fsr','Metro');ok('fournisseur : ses produits','produits' in await val('Nombre de références actives'))
        # fournisseur : approvisionnement, prix, stock, hygiène, statistiques
        G='Grossiste Rungis';await fiche('fsr',G,'format');await c('[data-a=dt4][data-x*=":Format de livraison"]');await c('[data-a=dt4][data-x*=":Planning habituel de livraison"]');await met(('lvV',G+'|f2'),'1','s');ok('trop de jours : prévenu','Le contrat prévoit' in await txt(28));await met(('lvV',G+'|f2'),'3','s');await cap('appro')
        await pg.check('#modal [data-c=lvC][data-x$="|prep"]');await pg.wait_for_timeout(90);ok('préparation sans livraison : planning de livraison coupé','Désactivé' in await val('Planning habituel de livraison') and 'Désactivé' not in await val('Planning habituel de commande'));await pg.uncheck('#modal [data-c=lvC][data-x$="|prep"]');await pg.wait_for_timeout(90)
        await met(('fsx',G+'|reg'),'intra','s');ok('régime de TVA : taux prérempli',await champ('fsn',G+'|tvd')=='0');await met(('fsx',G+'|reg'),'fr','s');ok('France : 5,5',await champ('fsn',G+'|tvd')=='5,5')
        await c(f'[data-x="f:{G}|ddr|1"]');ok('réserve directe : onglet Stock actif coupé',await pg.locator('#modal .k4td').count()==1);await c(f'[data-x="f:{G}|ddr|0"]')
        await fiche('fsr',G,'stat');await c('[data-a=dt4][data-x*=":Comparaison et variation"]');ok('comparaison avec tous les fournisseurs',await pg.locator('#modal .k4[data-k="32"] tbody tr').count()==10);await c('[data-a=dt4][data-x*=":Hit-parade"]');await met(('hitC',G+'|n'),'3','s');await met(('fsn',G+'|sla'),'99');ok('sous l’objectif : alerte','Sous l’objectif' in await txt(31));await c('[data-a=dt4][data-x*=":Historique des litiges"]');await pg.fill('#anx','Grève des transports');await c('[data-a=anA]');ok('note de litige gardée','Grève des transports' in await txt(15) and '1 note' in await val('Historique des litiges'));await c('[data-a=dt4][data-x*=":Historique des volumes"]');ok('quantités reçues par mois','kg' in await txt(15));await cap('stats-fournisseur')
        await met(('fsx',G+'|nom'),'Rungis Express');await c('#modal .x');await fiche('ing','feta');ok('nom changé : repris dans les produits',await champ('ls4','fi~feta|fourn')=='Rungis Express');await fiche('fsr',G);await met(('fsx',G+'|nom'),G)
        # prix imposé, coefficient
        fc=await pg.evaluate("1");await fiche('ing','coca');F=await champ('ls4','fi~coca|fourn');await fiche('fsr',F);await met(('fsx',F+'|pvc'),'imp','s');await fiche('ing','coca');ok('prix conseillé par le fournisseur : modifiable',await champ('pvcI','coca') is not None);await met(('pvcI','coca'),'5');ok('imposé : carte Prix de vente désactivée',await carte(8)==0);await c('#modal .x');await caisse();await c('[data-a=posCat][data-x=Boissons]');ok('imposé : appliqué à la caisse','5,00' in await pg.inner_text('[data-a=posAdd][data-x="p:coca"]'));await sortir()
        await fiche('fsr',F);await met(('fsx',F+'|pvc'),'sug','s');await met(('fsn',F+'|coef'),'3');ok('liste des produits à PVC','1 avec un PVC' in await val('Références actives et liste de tous les produits à PVC'));ok('suggéré : écart calculé','%' in await val('Écart moyen PVC / Prix pratiqué (%)'),await val('Écart moyen PVC / Prix pratiqué (%)'));await fiche('ing','coca');ok('coefficient : prix conseillé = achat × 3','2,00' in await val('Prix conseillé'),await val('Prix conseillé'));await fiche('fsr',F);await met(('fsn',F+'|coef'),'0');await met(('fsx',F+'|pvc'),'','s')
        # réglages de réception
        await c('#modal .x');await c('[data-a=nav][data-x=modules]');await c('[data-a=mod][data-x=achats]');await c('[data-a=mt][data-x=reglages]');await c('[data-a=rcS][data-x=Roll]');await pg.check('[data-c=rcC][data-x="haut|on"]');await pg.wait_for_timeout(90);await pg.fill('[data-c=rcC][data-x="haut|v"]','1,8');await pg.press('[data-c=rcC][data-x="haut|v"]','Tab');await pg.wait_for_timeout(90);await cap('reglages-reception');await sortir();await fiche('fsr',G);ok('contraintes reprises dans la fiche',await val('Contrainte de support de livraison')=='Roll' and await val('Contraintes de zone')=='1 contrainte')
        # archives
        await fiche('ing','burrata');await c('[data-a=arQ]');z=await pg.inner_text('#modal');ok('archiver : dit où la fiche sert','Burrata, tomates' in z,z);await cap('archiver');await c('[data-a=arGo]');ok('archivée : absente de la liste',await pg.locator('tr.cl[data-x="ing|burrata"]').count()==0)
        for q in ['home','modules','compte','fiches']: await c(f'[data-a=nav][data-x={q}]')
        await fiche('plat','burrata','rec');z=await val('Ingrédients de la recette 1');await c('#modal .mf [data-a=closeM]');await c('[data-a=ft][data-x=ing]');await c('[data-a=ftNew]');await c('[data-a=crS][data-x=arch]');await cap('archives');await c('[data-a=arR]');ok('récupérée : la fiche s’ouvre','Burrata' in await pg.inner_text('#modal h2'));await fiche('plat','burrata','rec');ok('et revient dans la recette',await val('Ingrédients de la recette 1')!=z);await c('#modal .mf [data-a=closeM]')
        await fiche('ing','feta');await c('[data-a=ftNew]') if False else None;await c('#modal .x');await c('[data-a=ftNew]');await c('[data-a=crS][data-x=copie]');await c('[data-a=crC][data-x=feta]');ok('copie : la fiche s’ouvre','Feta AOP (copie)' in await pg.inner_text('#modal h2'));await c('[data-a=arD]');await c('[data-a=arGo]');ok('supprimée définitivement','définitivement' in await toast())
        await fiche('perso','karim');await c('[data-a=arQ]');ok('dernier patron : protégé','seul compte Patron' in await toast())
        # type de fiche à composer
        await c('#modal .x');await c('[data-a=typeNew]');await pg.fill('[data-c=nt][data-x=n]','Coffret');await pg.check('[data-c=nt][data-x=c]');await c('[data-a=typeSave]');await c('[data-a=ftNew]');await c('[data-a=crN]')
        if await pg.locator('#modal .fts').count()==0: await c('tr.cl[data-a=fiche]')
        ok('type avec « élément à composer » : onglet Composition','Composition' in await pg.inner_text('#modal .fts'));await c('#modal [data-a=ftab][data-x=rec]');await c('[data-a=dt4][data-x*=":Ingrédients de la recette 1"]');await c('#modal [data-a=r4A]');ok('on y met des ingrédients',await val('Ingrédients de la recette 1')=='1 produit');await cap('coffret');await c('#modal .x')
        # noms : mot pour mot ceux de l'associé
        LU={'ing':[['Nom de l’ingrédient','Famille de l’ingrédient','Fournisseur ingrédient','Produit alimentaire'],['Type d’ingrédient','Type de forme à l’achat','Type de conservation','Degré d’alcool (%)'],['Quantité dans un colis','Colis en','Prix moyen payé pour 1 colis (€ HT)'],['Quantité dans une unité','Unité en','Utilisation en portion','Prix payé pour 1 unité (€ HT)'],['Prix payé pour ce colis (€ HT)','TVA à l’achat (%)','Historique prix achat','Valeur totale du stock actuel (€ HT)'],['Indépendante','Additionnelle','À emporter','Consommation différée'],['Prix unique','Prix de vente sur place (borne)','Prix de vente sur site','Prix de vente à emporter'],['Stock actif réel','Mise à zéro stock actif','Option stockage réserve','Stock réserve théorique'],['Allergènes','DLC interne','DLC externe','Affichage obligatoire pour client'],['Cuisson de l’ingrédient','Rappel des règles T°C de cuisson et/ou conservation'],['Période historique','Historique prix achat','Historique des entrées de stock','Historique des pertes'],['Liste des plats utilisant cet ingrédient','Liste des préparations utilisant cet ingrédient','Liste des menus utilisant cet ingrédient'],['Période de vente','Statistiques de ventes de cet ingrédient']]}
        await fiche('ing','biere');k=[]
        for o in ['info','format','prix','stock','res','hygiene','stat','lit']:
            await c(f'#modal .fts [data-a=ftab][data-x={o}]');k+=await pg.evaluate("[...document.querySelectorAll('#modal .k4:not(.k4mt)')].map(k=>[...k.querySelectorAll('.k4l')].map(l=>l.firstChild.textContent))")
        for x in LU['ing']: ok('carte « '+x[0]+' » conforme',x in k,k)
        # ventes par canal, N-1
        await fiche('plat','burger');await c('[data-a=dt4][data-x*=":Statistiques"]');t=await txt(17);ok('ventes : par canal et comparées à l’an dernier','À emporter' in t and 'Site internet' in t and 'sur un an' in t,t)
        som=await pg.evaluate("[...document.querySelectorAll('#modal .k4:not(.k4mt)[data-k=\"17\"] tbody tr')].map(r=>+r.children[1].textContent.replace(/\\D/g,'')).reduce((a,b)=>a+b)");tot=await pg.evaluate("+document.querySelector('#modal .k4:not(.k4mt)[data-k=\"17\"] .kpi b').textContent.replace(/\\D/g,'')");ok('la somme des canaux = le total',som==tot,[som,tot]);await cap('ventes');await c('#modal .mf [data-a=closeM]')
        # fiche technique importée
        await fiche('fourn','boite');await vers('#modal [data-c=ff4]');await pg.set_input_files('[data-c=ff4]',{'name':'norme.pdf','mimeType':'application/pdf','buffer':b'%PDF-1.4'});await pg.wait_for_timeout(100);ok('fiche technique importée : norme OK','norme.pdf' in await txt(14) and await val('Norme')=='NORME OK');await cap('norme')
        # info libre sur une zone
        await fiche('ing','feta');await vers(dans(10));await pg.click('#modal .k4:not(.k4mt)[data-k="10"] .k4b >> nth=0 >> .k4i');await met(('zi4','Chambre froide'),'Clé au bar');await fiche('ing','burrata');await vers(dans(10));await pg.click('#modal .k4:not(.k4mt)[data-k="10"] .k4b >> nth=0 >> .k4i');ok('info ajoutée à la zone, retrouvée ailleurs',await champ('zi4','Chambre froide')=='Clé au bar')
        # personnel
        await fiche('perso','lea');n=await val('Modules autorisés');await c('[data-a=dt4][data-x*=":Modules"]');await c('[data-a=stm4][aria-pressed=false]');ok('personnel : module ajouté',await val('Modules autorisés')!=n);await cap('personnel')
        # caractéristiques et tableau
        await fiche('ing','burrata');await c('[data-a=caracNew]');await pg.fill('[data-c=nc][data-x=n]','TYPE d’unite');await pg.press('[data-c=nc][data-x=n]','Tab');await pg.wait_for_timeout(90);await c('[data-a=caracSave]');ok('nom déjà pris : refusé','existe déjà' in await toast());await cap('caracteristique')
        op=await pg.locator('[data-c=nc][data-x=k] option').all_inner_texts();ok('cartes pleines non proposées',not any(o.startswith('Base') for o in op) and any(o.startswith('Colis') for o in op),op)
        await pg.fill('[data-c=nc][data-x=n]','Origine');await pg.press('[data-c=nc][data-x=n]','Tab');await pg.wait_for_timeout(80);await pg.select_option('[data-c=nc][data-x=k]','3');await pg.wait_for_timeout(80);await c('[data-a=caracSave]');await vers(dans(3));ok('ajoutée dans Colis',await pg.locator('#modal .k4:not(.k4mt)[data-k="3"] .k4b').count()==4)
        await c('#modal .x');await c('[data-a=tab4]');ok('tableau : Origine visible','Origine' in await pg.inner_text('.k4tb'));await cap('tableau');await c('[data-a=carDel]:near(:text("Origine"))');ok('retirée du tableau','retirée' in await toast(),await toast())
        # onglet Recette : 4 recettes, une seule active, seulement en « Fait maison »
        actif=lambda n:pg.get_attribute(f'#modal [data-x$="|ra{n}|1"]','aria-pressed')
        await fiche('plat','burger','rec');await c('[data-x="ed|ra0|0"]');ok('la recette active ne se coupe pas seule',await actif(0)=='true' and 'recette active' in await toast());await c('[data-x="ed|ra1|1"]');ok('recette vide : refusée','vide' in await toast() and await actif(0)=='true')
        c1=await val('Coût de la recette 1');await c('[data-a=dt4][data-x*=":Ingrédients de la recette 2"]');await c('[data-a=r4A][data-x="ed|1"]');await pg.select_option('[data-c=r4I][data-x="ed|1|0"]','sauceb');await pg.wait_for_timeout(80);await met(('r4Q','ed|1|0'),'0.2');await c('[data-x="ed|ra1|1"]');ok('activer la 2 désactive la 1',await actif(1)=='true' and await actif(0)=='false');ok('la recette 1 est gardée',await val('Coût de la recette 1')==c1);await cap('recettes');await c('[data-a=edSave]')
        await fiche('plat','burger','rec');ok('recette 2 active après enregistrement',await actif(1)=='true' and await val('Ingrédients de la recette 2')=='1 produit');await c('[data-x="ed|ra0|1"]');await c('[data-a=edSave]')
        await fiche('ing','burrata');ok('ingrédient : pas d’onglet Composition','Composition' not in await pg.inner_text('#modal .fts'))
        await fiche('plat','tiramisu');await met(('four4',''),'Metro','s');ok('plat acheté : onglet Composition inactif',await pg.locator('#modal .k4td').count()==1);await pg.click('#modal .k4td',force=True);await pg.wait_for_timeout(70);ok('il dit pourquoi','Fait maison' in await toast());await c('#modal .mf [data-a=closeM]')
        # préparation
        await fiche('prep','sauceb');a=float((await champ('stk4','sauceb|stock')).replace(',','.'));await fiche('ing','oignon');o0=float((await champ('stk4','oignon|stock')).replace(',','.'));await fiche('prep','sauceb');await met(('pr5','sauceb'),'1');ok('1 kg préparé : stock en hausse',abs(float((await champ('stk4','sauceb|stock')).replace(',','.'))-a-1)<.02,await toast());await fiche('ing','oignon');ok('ingrédients sortis du stock',abs(float((await champ('stk4','oignon|stock')).replace(',','.'))-o0+.15)<.02);ok('ingrédient : liste des préparations','1' in await val('Liste des préparations utilisant cet ingrédient'))
        await fiche('prep','sauceb');await met(('pr5','sauceb'),'900');ok('trop : refusé, avec ce qui manque','Pas assez' in await toast());ok('allergènes tirés de la recette',await val('Allergènes de la préparation')=='Œufs');await c('[data-x="sauceb|ra1|1"]');ok('changer de recette change les allergènes',await val('Allergènes de la préparation')=='Lait');await c('[data-x="sauceb|ra0|1"]')
        CR='Ingrédients de la recette 1';k0=await val(CR);await met(('ry4','sauceb|0'),'2');ok('quantité obtenue doublée : coût au kilo divisé par deux',await val(CR)!=k0,await val(CR));await met(('fi','sauceb|pt'),'louche');await met(('pnP','sauceb'),'40');ok('portions : reprises dans Composition',await val('Nombre de portions obtenues, recette 1')=='40 louche',await val('Nombre de portions obtenues, recette 1'));await c('[data-a=dt4][data-x*=":Ingrédients de la recette 1"]');ok('une préparation ne se contient pas elle-même',await pg.locator('[data-c=r4I] option[value=sauceb]').count()==0);await cap('preparation')
        await met(('fi','sauceb|fourn'),'Metro','s');ok('achetée : Recette inactif, Colis actif',await pg.locator('#modal .k4td').count()==1 and await carte(3)==1);await met(('fi','sauceb|fourn'),'Fait maison','s')
        await c('#modal .x');await c('[data-a=nav][data-x=fiches]');await c('[data-a=ft][data-x=prep]');await c('[data-a=ftNew]');await c('[data-a=crN]');ok('nouvelle préparation créée',await val('Fournisseur de la préparation') is not None and 'Nouvelle préparation' in await pg.inner_text('#modal h2'))
        # nommer et ajouter une carte : partout au même endroit
        await c('#modal .x');nom=lambda k:pg.inner_text(f'#modal .k4[data-k="{k}"] h3')
        await fiche('ing','burrata','hygiene');await c('[data-a=nomC][data-x="13"]');await pg.fill('#cnom','Unité');await c('[data-a=cartS]');ok('nom de carte déjà pris : refusé','existe déjà' in await toast())
        await pg.fill('#cnom','Sécurité client');await cap('renommer');await c('[data-a=cartS]');ok('carte renommée',await nom(13)=='Sécurité client')
        await c('[data-a=cartN]');await pg.fill('#cnom','Traçabilité');await pg.press('#cnom','Enter');await pg.wait_for_timeout(100);ok('carte ajoutée dans l’onglet','ajoutée dans l’onglet Hygiène' in await toast());await cap('carte-ajoutee')
        ok('après l’ajout : on remplit la carte tout de suite',await pg.locator('#modal [data-a=caA]').count()==1)
        async def champ2(x,v): await pg.fill(f'[data-c=nc][data-x={x}]',v);await pg.press(f'[data-c=nc][data-x={x}]','Tab');await pg.wait_for_timeout(80)
        await champ2('n','Numéro de lot');await cap('param');await c('[data-a=caA]');ok('caractéristique ajoutée depuis la carte','Numéro de lot' in await pg.inner_text('.k4li'))
        await c('[data-a=caF][data-x="1"]');await champ2('n','Score sanitaire');await champ2('i','Note sur 10');await pg.uncheck('[data-c=nc][data-x=mod]');await pg.wait_for_timeout(80);await c('[data-a=caA]');await cap('param2');await c('[data-a=cartS]')
        z=await pg.evaluate("[...document.querySelectorAll('#modal .k4b')].map(b=>[b.querySelector('.k4l').firstChild.textContent,b.classList.contains('z'),!!b.querySelector('.k4i')])")
        ok('modifiable, sans (i) si vide',['Numéro de lot',False,False] in z,z);ok('non modifiable : grisée, avec son (i)',['Score sanitaire',True,True] in z,z)
        await c('#modal .k4:not(.k4mt):has-text("Numéro de lot") [data-a=nomC]');await c('.k4li [data-a=caE]');await champ2('i','Écrit sur le colis');await c('[data-a=caA]');await c('[data-a=cartS]');z=await pg.evaluate("[...document.querySelectorAll('#modal .k4b')].map(b=>[b.querySelector('.k4l').firstChild.textContent,!!b.querySelector('.k4i')])");ok('(i) ajouté après coup',['Numéro de lot',True] in z,z);ok('caractéristique dans la nouvelle carte','Numéro de lot' in await pg.inner_text('#modal .k4s'))
        await c('[data-a=nomC][data-x="14"]');await pg.fill('[data-c=ca][data-x=i]','');await c('[data-a=cartS]');ok('(i) de carte vidé : il disparaît',await pg.locator('#modal .k4[data-k="14"] > header .k4i').count()==0);await cap('carte-remplie')
        ok('4 cartes : plus de bouton pour en ajouter',await pg.locator('[data-a=cartN]').count()==0)
        for t,i in [('fourn','boite'),('plat','burger'),('client','cl0'),('prep','vinai')]:
            await fiche(t,i,'hygiene');z=await pg.inner_text('#modal .k4s');ok(f'{t} : mêmes cartes, contenu à part',all(n in z for n in ['Sécurité client','Traçabilité']) and 'Numéro de lot' not in z,z)
        await cap('client-vide');await c('#modal .x');await pg.reload(wait_until='domcontentloaded')
        if FONT: await pg.add_style_tag(content=open(FONT).read())
        await fiche('ing','burrata','hygiene');z=await pg.inner_text('#modal .k4s');ok('gardé après rechargement','Sécurité client' in z and 'Numéro de lot' in z,z)
        await c('#modal .x');await c('[data-a=nav][data-x=fiches]');await c('[data-a=tab4]');ok('tableau : 9 onglets',await pg.locator('.k4on').count()==9 and 'Traçabilité' in await pg.inner_text('.k4tb'));await cap('tableau2')
        await b.close()
    print('\n'+('tout est bon' if not ko else f'{len(ko)} échec(s) : '+' ; '.join(ko)));sys.exit(1 if ko else 0)
asyncio.run(main())
