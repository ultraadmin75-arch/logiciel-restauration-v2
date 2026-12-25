import asyncio, json, sys
from playwright.async_api import async_playwright
import pathlib
FILE=pathlib.Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
CHECK = r"""
() => {
 const out=[]; const vw=document.documentElement.clientWidth;
 const vis=e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.display!=='none'};
 const name=e=>{let s=e.tagName.toLowerCase();if(e.className&&typeof e.className==='string')s+='.'+e.className.trim().split(/\s+/).join('.');const t=(e.textContent||'').trim().replace(/\s+/g,' ').slice(0,40);return s+' «'+t+'»'};
 if(document.documentElement.scrollWidth>vw+1) out.push('PAGE plus large que l’écran : '+document.documentElement.scrollWidth+' > '+vw);
 const scrollers=e=>{let p=e.parentElement;while(p&&p!==document.body){const o=getComputedStyle(p).overflowX;if(o==='auto'||o==='scroll'||o==='hidden'||o==='clip')return p;p=p.parentElement}return null};
 for(const e of document.querySelectorAll('#app *, #modal *, #demo *')){
  if(!vis(e))continue;const cs=getComputedStyle(e);
  // texte qui déborde de sa propre boîte (l'onglet actif est exempté : ses arrondis dépassent exprès de 13 px)
  if(['visible'].includes(cs.overflowX)&&e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&!['TABLE','TBODY','THEAD','TR','svg','path','rect','circle','SELECT'].includes(e.tagName)&&(e.children.length===0||[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))&&!e.closest('.scroll')&&!e.matches('.tb button.on')) out.push('DÉBORDE '+name(e)+' '+e.scrollWidth+'>'+e.clientWidth);
  // élément qui sort de l'écran sans zone de défilement
  const r=e.getBoundingClientRect();if((r.right>vw+1||r.left<-1)&&!scrollers(e)&&!e.closest('.cols')) out.push('HORS ÉCRAN '+name(e)+' right='+Math.round(r.right));
 }
 // frères qui se superposent dans les conteneurs flex et grid
 for(const c of document.querySelectorAll('#app *, #modal *, #demo')){const cs=getComputedStyle(c);if(!/flex|grid/.test(cs.display)||c.classList.contains('cols')||c.classList.contains('col')||c.classList.contains('pile'))continue; // .pile : dossiers qui se chevauchent exprès
  const ch=[...c.children].filter(x=>vis(x)&&!['absolute','fixed','sticky'].includes(getComputedStyle(x).position));
  for(let i=0;i<ch.length;i++)for(let j=i+1;j<ch.length;j++){const a=ch[i].getBoundingClientRect(),b=ch[j].getBoundingClientRect();const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left),oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(ox>2&&oy>2)out.push('SUPERPOSÉS '+name(ch[i])+' / '+name(ch[j]))}}
 return [...new Set(out)];
}"""
async def run(pg,label,acts):
    for a in acts:
        try:
            if a[0]=='c': await pg.click(a[1]+' >> visible=true',timeout=1500)
            elif a[0]=='s': await pg.eval_on_selector(a[1],"(e,v)=>{if(e.tagName==='SELECT'){e.value=v}else{e.value=v}e.dispatchEvent(new Event('change',{bubbles:true}))}",a[2])
            elif a[0]=='p':
                for k in a[1]: await pg.click(f'[data-a=pk][data-x="{k}"]',timeout=1500)
        except Exception as ex:
            return [f'(étape impossible : {a})']
    await pg.wait_for_timeout(120)
    return await pg.evaluate(CHECK)
async def main():
    res={}
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg0=await b.new_page();await pg0.goto(FILE);await pg0.wait_for_timeout(500)
        # liste des écrans à visiter
        S=[]
        LI=[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=achats]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="achats.li1"]')]
        for t in ['home','modules','fiches','compte']: S.append((f'admin/{t}',[('c',f'[data-a=nav][data-x={t}]')]))
        mods=['caisse','cuisine','carte','achats','equipe']
        S.append(('module clients (à découvrir)',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=fidelite]')]))
        for m in mods:
            for mt in ['dash','interfaces','fiches','reglages']:
                S.append((f'module {m}/{mt}',[('c','[data-a=nav][data-x=modules]'),('c',f'[data-a=mod][data-x={m}]'),('c',f'[data-a=mt][data-x={mt}]')]))
        # outils
        tools=['caisse.pos1','caisse.ti1','caisse.tk1','caisse.pl1','cuisine.kds1i','cuisine.pe1','cuisine.ft1','cuisine.hc1','carte.edit1','carte.board1','carte.borne1','carte.cc1','carte.site1','achats.ur1','achats.ig1','achats.li1','achats.inv1','achats.de1','equipe.st1','equipe.dr1','equipe.ap1','equipe.pg1','equipe.jo1']
        for t in tools: S.append((f'outil {t}',[('c','[data-a=nav][data-x=modules]'),('c',f'[data-a=mod][data-x={t.split(".")[0]}]'),('c','[data-a=mt][data-x=interfaces]'),('c',f'.tool[data-x="{t}"]')]))
        # fiches : chaque type, chaque onglet
        for ft,tabs in [(x,['info','format','prix','stock','res','hygiene','stat','lit']) for x in ('ing','prep','plat','fourn','menu','fsr','client','dep')]:
            for tb in tabs: S.append((f'fiche {ft}/{tb}',[('c','[data-a=nav][data-x=fiches]'),('c',f'[data-a=ft][data-x={ft}]'),('c','tr.cl[data-a=fiche]'),('c',f'[data-a=ftab][data-x={tb}]')]))
        # modales
        S+= [('modale déléguer',[('c','[data-a=nav][data-x=home]'),('c','[data-a=deleg]'),('c','[data-a=dgTo][data-x=dash]')]),
             ('modale plus tard',[('c','[data-a=nav][data-x=home]'),('c','[data-a=tst][data-x$="|plus"]')]),
             ('modale caractéristique',[('c','[data-a=nav][data-x=fiches]'),('c','tr.cl[data-a=fiche]'),('c','[data-a=caracNew]')]),
             ('modale ajouter interface',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=carte]'),('c','[data-a=mt][data-x=interfaces]'),('c','[data-a=ifCopy]')]),
             ('modale nouvelle famille',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=famNew]')]),
             ('modale nouveau type',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=typeNew]')]),
             ('fiche personnel',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=perso]'),('c','tr.cl[data-a=fiche]')]),
             ('fiche appareil',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=app]'),('c','tr.cl[data-a=fiche]')]),
             ('tableau des cartes',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=tab4]')]),
             ('fiche fourniture dépliée',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fourn]'),('c','tr.cl[data-x="fourn|boite"]'),('c','[data-a=dt4][data-x*=":Type de zone"]'),('c','[data-a=ftab][data-x=stat]'),('c','[data-a=dt4][data-x*=":Historique des entrées"]'),('c','#modal .k4i')]),
             ('fiche ventes et marges dépliées',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=plat]'),('c','tr.cl[data-x="plat|burger"]'),('c','[data-a=ftab][data-x=prix]'),('c','[data-a=dt4][data-x*=":Tous les prix"]')]),
             ('modale réserve à zéro',[('c','[data-a=nav][data-x=fiches]'),('c','tr.cl[data-x="ing|coca"]'),('c','[data-a=ftab][data-x=res]'),('c','[data-a=rz4]')]),
             ('modale ajouter une carte',[('c','[data-a=nav][data-x=fiches]'),('c','tr.cl[data-a=fiche]'),('c','[data-a=ftab][data-x=hygiene]'),('c','[data-a=cartN]')]),
             ('modale paramétrer une carte',[('c','[data-a=nav][data-x=fiches]'),('c','tr.cl[data-a=fiche]'),('c','[data-a=ftab][data-x=hygiene]'),('c','[data-a=nomC][data-x="14"]'),('c','[data-a=caF][data-x="1"]')]),
             ('modale renommer une carte',[('c','[data-a=nav][data-x=fiches]'),('c','tr.cl[data-a=fiche]'),('c','[data-a=nomC]')]),
             ('fiche plat recettes',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=plat]'),('c','tr.cl[data-x="plat|burger"]'),('c','[data-a=ftab][data-x=rec]'),('c','[data-a=dt4][data-x*=":Ingrédients de la recette 1"]')]),
             ('fiche préparation recettes',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=prep]'),('c','tr.cl[data-x="prep|sauceb"]'),('c','[data-a=ftab][data-x=rec]'),('c','[data-a=dt4][data-x*=":Ingrédients de la recette 1"]')]),
             ('fournisseur approvisionnement',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-x="fsr|Grossiste Rungis"]'),('c','[data-a=ftab][data-x=format]'),('c','[data-a=dt4][data-x*=":Format de commande"]'),('c','[data-a=dt4][data-x*=":Format de livraison"]'),('c','[data-a=dt4][data-x*=":Planning habituel de commande"]'),('c','[data-a=dt4][data-x*=":Planning habituel de livraison"]')]),
             ('fournisseur hygiène dépliée',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-x="fsr|Grossiste Rungis"]'),('c','[data-a=ftab][data-x=hygiene]'),('c','[data-a=dt4][data-x*=":Certifications"]'),('c','[data-a=dt4][data-x*=":Exigence"]'),('c','[data-a=ceA]')]),
             ('fournisseur statistiques dépliées',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-x="fsr|Grossiste Rungis"]'),('c','[data-a=ftab][data-x=stat]'),('c','[data-a=dt4][data-x*=":Hit-parade"]'),('c','[data-a=dt4][data-x*=":Liste des achats"]'),('c','[data-a=dt4][data-x*=":Historique des volumes"]'),('c','[data-a=dt4][data-x*=":Taux de livraisons"]'),('c','[data-a=dt4][data-x*=":Comparaison et historique des dernières dates"]'),('c','[data-a=dt4][data-x*=":Comparaison et historique des quantités"]')]),
             ('fournisseur stock déplié',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-x="fsr|Grossiste Rungis"]'),('c','[data-a=ftab][data-x=stock]'),('c','[data-a=dt4][data-x*=":Stock actif lié"]'),('c','[data-a=dt4][data-x*=":Nombre de jours"]'),('c','[data-a=dt4][data-x*=":Contraintes de zone"]')]),
             ('fournisseur litiges dépliés',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-x="fsr|Metro"]'),('c','[data-a=ftab][data-x=stat]'),('c','[data-a=dt4][data-x*=":Historique des litiges"]')]),
             ('modale créer une fiche',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ftNew]')]),
             ('modale créer au bureau',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','[data-a=ftNew]')]),
             ('modale copier une fiche',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ftNew]'),('c','[data-a=crS][data-x=copie]')]),
             ('modale archiver',[('c','[data-a=nav][data-x=fiches]'),('c','tr.cl[data-a=fiche]'),('c','[data-a=arQ]')]),
             ('menu condition de composition',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=menu]'),('c','tr.cl[data-x="menu|midi"]'),('c','[data-x="ed|cCo|1"]'),('c','[data-a=cpQ][data-x="Plats|1"]')]),
             ('menu TVA et marges dépliées',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=menu]'),('c','tr.cl[data-x="menu|midi"]'),('c','[data-a=ftab][data-x=prix]'),('c','[data-a=dt4][data-x*=":Détail TVA si vente sur place"]'),('c','[data-a=dt4][data-x*=":Tous les prix de ventes et marges à emporter"]')]),
             ('réglages réception',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=achats]'),('c','[data-a=mt][data-x=reglages]'),('c','[data-c=rcC][data-x="circ|on"]'),('c','[data-c=rcC][data-x="camion|on"]'),('c','[data-a=rcA]')]),
             ('menu type et calendrier',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=menu]'),('c','tr.cl[data-x="menu|ete"]')]),
             ('menu composition',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=menu]'),('c','tr.cl[data-x="menu|midi"]'),('c','[data-a=ftab][data-x=rec]'),('c','[data-a=dt4][data-x*=":Composition du menu 1"]')]),
             ('fiche bureau',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-x="fsr|b3"]')]),
             ('fiche bureau prix',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-x="fsr|b3"]'),('c','[data-a=ftab][data-x=prix]'),('c','#modal .k4b.z .k4i')]),
             ('modale nouveau type de fiche',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=typeNew]')]),
             ('modale paramétrage',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ftParam]')]),
             ('modale réclamation',[('c','[data-a=nav][data-x=home]'),('c','[data-a=reclMail]')]),
             ('modale encaisser',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=caisse]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="caisse.pos1"]'),('c','[data-a=posAdd]'),('c','[data-a=posPay]')]),
             ('modale clôture',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=caisse]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="caisse.ti1"]'),('c','[data-a=drClose]')]),
             ('modale il n’y en a plus',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=cuisine]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="cuisine.kds1i"]'),('c','[data-a=kdsMiss]')]),
             ('modale écran plein',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=carte]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="carte.board1"]'),('c','[data-a=boardBig]')]),
             ('modale mise à zéro réévaluer',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=ing]'),('c','tr.cl[data-x="ing|huile"]'),('c','[data-a=ftab][data-x=stock]'),('c','[data-a=zer4]'),('s','[data-c=zP][data-x=casse]','40'),('s','[data-c=zP][data-x=reev]','60')]),
             ('modale envoyer la commande',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=achats]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="achats.li1"]'),('c','[data-a=ldGen]'),('c','[data-a=oStart]')]),
             ('modale e-mails préparés',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=achats]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="achats.li1"]'),('c','[data-a=ldGen]'),('c','[data-a=oStart]'),('c','[data-a=oGo]')]),
             ('liste ouverte en magasin',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=achats]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="achats.de1"]'),('c','[data-a=lOpen]')]),
             *[(f'liste {n}',LI+x) for n,x in [('manuelle, première fois',[('c','[data-a=ldMan]')]),('manuelle',[('c','[data-a=ldMan]'),('c','[data-a=lPok]')]),('automatique',[('c','[data-a=ldGen]'),('c','[data-a=lPok]')]),('ajout de produit',[('c','[data-a=ldMan]'),('c','[data-a=lNa]')]),('fiche incomplète',[('c','[data-a=ldMan]'),('c','[data-a=lNa]'),('s','#lnom','Basilic frais'),('c','[data-a=lFic]')]),('produit sans fiche',[('c','[data-a=ldMan]'),('c','[data-a=lNa]'),('s','#lnom','Basilic frais'),('c','[data-a=lNow]')]),('anciennes',[('c','[data-a=lBack][data-x=anc]')]),('ancienne à supprimer',[('c','[data-a=lBack][data-x=anc]'),('c','[data-a=aAsk]')]),('reprise',[('c','[data-a=lBack][data-x=anc]'),('c','[data-a=aUse]')]),('reprise en magasin',[('c','[data-a=lBack][data-x=anc]'),('c','[data-a=aUse]'),('c','[data-a=ldShop]'),('c','[data-a=lPok]')]),('grosse soirée en magasin',[('c','[data-a=lBack][data-x=anc]'),('c','.lan:nth-child(2) [data-a=aUse]'),('c','[data-a=ldShop]')])]],
             ('fiche fournisseur',[('c','[data-a=nav][data-x=fiches]'),('c','[data-a=ft][data-x=fsr]'),('c','tr.cl[data-a=fiche]')]),
             ('site fidélité',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=carte]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="carte.site1"]'),('c','[data-a=siteTab][data-x=fid]')]),
             ('site roue',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=carte]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="carte.site1"]'),('c','[data-a=siteTab][data-x=roue]')]),
             ('site roue après avis',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=carte]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="carte.site1"]'),('c','[data-a=siteTab][data-x=roue]'),('c','a[data-rev]')]),
             ('supprimer une liste',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=achats]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="achats.de1"]'),('c','[data-a=lDel]')]),
             ('home onglet déléguées',[('c','[data-a=nav][data-x=home]'),('c','[data-a=ht][data-x=deleg]')]),
             ('affiche papier',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=carte]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="carte.board1"]'),('c','[data-a=afT][data-x=papier]')]),
             ('click & collect livraison',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=carte]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="carte.cc1"]'),('c','[data-a=coHow][data-x=Livraison]'),('c','[data-a=coAdd][data-x=burger]'),('s','[data-c=co][data-x=nom]','Yann'),('s','[data-c=co][data-x=tel]','0644444444'),('s','[data-c=co][data-x=adr]','3 rue du Port'),('c','[data-a=coGo]')]),
             ('pertes détail',[('c','[data-a=nav][data-x=modules]'),('c','[data-a=mod][data-x=cuisine]'),('c','[data-a=mt][data-x=interfaces]'),('c','.tool[data-x="cuisine.pe1"]'),('c','[data-a=pPer][data-x=mois]'),('c','[data-a=pDet]')]),
             ('home onglet en cours',[('c','[data-a=nav][data-x=home]'),('c','[data-a=ht][data-x=cours]')]),
            ]
        # postes
        for dv,u,pn,mod in [('caisse1','boubou','2222',None),('caisse1','karim','0000',None),('kds1','mehdi','3333',None),('tab1','hugo','5555','achats'),('tab1','sofia','1234','achats'),('salle1',None,None,None),('borne1d',None,None,None),('caisse2',None,None,None)]:
            acts=[('s','[data-c=sim]',dv)]
            if mod: acts.append(('c',f'[data-a=dmod][data-x={mod}]'))
            S.append((f'poste {dv} connexion',list(acts)))
            if u:
                acts+= [('c',f'[data-a=uPick][data-x={u}]'),('p',pn)]
                S.append((f'poste {dv} {u}',list(acts)))
        S.append(('poste tab1 choix module',[('s','[data-c=sim]','tab1')]))
        S.append(('poste tab1 hugo fiches',[('s','[data-c=sim]','tab1'),('c','[data-a=dmod][data-x=achats]'),('c','[data-a=uPick][data-x=hugo]'),('p','5555'),('c','[data-a=devFiches]'),('c','tr.cl[data-a=fiche]')]))
        for w in [360,768,1180,1280]:
            for label,acts in S:
                pg=await b.new_page(viewport={'width':w,'height':900})
                await pg.goto(FILE);await pg.wait_for_timeout(250)
                r=await run(pg,label,acts)
                if r: res[f'{w}px · {label}']=r
                await pg.close()
        await b.close()
    print(json.dumps(res,ensure_ascii=False,indent=1))
    print('ÉCRANS CONTRÔLÉS',len(S)*4,'· AVEC PROBLÈME',len(res),file=sys.stderr)
asyncio.run(main())
