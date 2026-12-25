# Retour de l'associé — 25 décembre 2026, 26 modifications

- [x] 1, 2. Préparation : quantité en pièces, kg ou L ; portions (type et nombre) dans Format, reprises dans Composition ; carte Unité désactivée ; une préparation se choisit dans un plat ou une autre préparation
- [x] 3. Carte Archive dans tous les types : archiver, bibliothèque avec recherche, suppression définitive
- [x] 4. Créer une fiche : nouvelle, copie, import, archives
- [x] 5. Stock actif et Stock réserve ; Seuil et comptage en tête de Stock actif
- [x] 6. Onglet Litige, quatre cartes (caractéristiques à venir)
- [x] 7, 8. Menu, Prix : TVA plat par plat, tableaux min et max, type de vente, promotion (prix fixe, réduction, pourcentage, offre)
- [x] 9, 10. Menu, Info : trois conditions renommées, tableau des familles, « Promotion appliquée aujourd'hui »
- [ ] 11. Menu, carte Base, caractéristique 4 : la case « à préciser » est en place ; l'associé doit dire ce qu'elle contient
- [x] 12 à 19. Fournisseur : Info, Approvisionnement, Prix, Stock actif, zone et contraintes de livraison (réglées dans Achats, Réglages)
- [x] 20. Fournisseur : Stock réserve, approvisionnement direct
- [x] 21 à 25. Fournisseur : hygiène, listes, historiques, performance, comparaison
- [x] 26. Personnel : nom, prénom, fonction remplis dans le Bureau, famille Personnel

## Choix faits, à valider

- Point 8 : le texte dit deux fois « sur place exclusivement ». Compris : sur place exclusivement coupe les cases à emporter, à emporter exclusivement coupe les cases sur place
- Carte Statistiques du fournisseur : la carte Ventes n'y est pas, pour garder 4 cartes par onglet
- Une famille « Personnel » est ajoutée au Bureau pour le point 26
- Période d'un menu : son prix passe avant la promotion
- Plat min et plat max d'un menu : d'après leur coût
- Archiver efface l'historique de la fiche, mais les totaux de caisse et d'achats ne changent pas
- Import : fichier CSV pour ingrédients et fournitures, « Bientôt disponible » ailleurs
- Un an de commandes passées par fournisseur : données d'exemple

## Deuxième passage, ligne par ligne

- Noms remis comme dans son texte (Stock Réserve, Zone du stock réserve, Performance & Fiabilité, Objectif SLA / Note cible, Comparaison…)
- Préparations visibles aussi dans Base, Ingrédients (famille Préparations)
- Archives : Oui / Non dans la bibliothèque
- Pas de livraison : les cartes suivantes de l'onglet Format se désactivent aussi ; rappel du minimum et du maximum dans les plannings
- Liste de tous les produits à PVC dans Statistiques
- Quantités reçues mois par mois ; notes dans l'historique des litiges, non modifiables une fois ajoutées
