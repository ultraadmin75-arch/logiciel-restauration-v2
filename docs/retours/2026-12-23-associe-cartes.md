# Retour de l'associé — 23 décembre 2026 : la base de données en cartes

Demande de 11 h 12 à 11 h 22, avec CARTE.pdf, Fourniture.pdf et la photo de son tableau Excel. Une ligne n'est cochée qu'une fois faite dans la V2 et testée (`tests/fiches.py`).

## Les règles, pour toute la base

- [x] Une carte = une ligne, 4 caractéristiques au plus, nom en haut à gauche
- [x] Petit (i) à côté de ce qu'il faut expliquer
- [x] Une caractéristique n'apparaît qu'une fois, dans une seule carte
- [x] Case blanche : modifiable. Case grise : calculée par l'appli
- [x] Rien en dehors des cartes ; le numéro de carte ne se voit pas
- [x] Ajouter une caractéristique : on choisit la carte s'il reste de la place, sinon une nouvelle carte ; un nom déjà pris est refusé
- [x] Tableau des cartes dans la Base : colonne = type de fiche, ligne = carte

## Ingrédient et fourniture

- [x] Cartes 1 à 17 de ses PDF, avec les cartes qui se désactivent (portion, réserve, vente, usage interne)
- [x] Stock actif et réserve séparés : prendre de la réserve, deux remises à zéro, la réserve baisse seule si l'actif est négatif
- [x] Type de vente : bouton à la caisse si indépendante, stock décompté seulement à emporter, TVA 5,5 % en consommation différée
- [x] Prix sur place, sur le site, à emporter ; prix unique ; alerte si un prix paraît anormal
- [x] Contact alimentaire : OK ou PAS OK, avec alerte sur l'Accueil
- [x] Historiques, listes et ventes : période au choix, affichage possible sur l'Accueil

## Plat, menu et autres fiches

- [x] Plat : fait maison ou acheté tout prêt, saison, type (partie lisible sur la photo)
- [x] Menu, fournisseur, client et fiches créées par le patron au même format, avec les champs qui existaient
- [ ] Remplacer nos propositions par son texte pour le plat et le menu, quand il l'aura rempli

## Reprise de 12 h, pour coller à ce qu'il voulait

- [x] Une fiche s'ouvre sur toutes ses cartes
- [x] Les cartes désactivées disparaissent : plus rien en dehors des cartes
- [x] Noms des caractéristiques repris de ses PDF, dans notre design
- [x] Fiche technique d'une fourniture : importer un PDF ou une photo
- [x] Ventes par canal (sur place, site, à emporter) et comparées à l'an dernier (passé : données d'exemple)
- [x] Périodes « en cours » : semaine, mois, année
- [x] Personnel et appareils en cartes
- [x] Info libre dans le (i) d'une zone de stockage
- [x] Endroits où les allergènes doivent être affichés

## Choix faits, à valider avec lui

- Sa carte Prix de vente avait 5 caractéristiques : les marges passent dans une carte « TVA et marges »
- Seuil d'alerte absent de son tableau, nécessaire aux listes de courses : carte « Seuil et comptage »
- Une livraison entre dans la réserve quand le produit en a une
- « Prix de vente sur site » compris comme le site internet
- Températures : repères de l'arrêté du 21 décembre 2009, à relire avec le plan d'hygiène
