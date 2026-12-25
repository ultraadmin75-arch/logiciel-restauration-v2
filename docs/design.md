# Le design « Fusion »

Les règles visuelles de la V2. Elles sont faites pour resservir telles quelles sur les autres logiciels de la gamme : seuls les modules et leurs couleurs changent.

## Deux familles de boutons

- **Le châssis** (Accueil, Modules, Base, Compte) : gris foncé, toujours avec une icône. Identique dans tous les logiciels.
- **Les modules** : une couleur chacun, sans icône. La couleur suit le module partout (menu, onglet, graphique, tâche, poste).

| Module | Couleur |
|---|---|
| Salle | `#2B4ACB` |
| Cuisine | `#B5321E` |
| Menu | `#7A2E6E` |
| Achats | `#0E6B4F` |
| Équipe | `#8A5200` |
| Clients | `#B0245C` |
| Finance | `#34495C` |

## Trois signes

- **L'intercalaire** : le contenu est une feuille blanche, avec un onglet à la couleur du module.
- **La règle graduée** : une valeur se lit sur une règle.
- **Le repère jaune** (`#FFC42E`) : réservé à l'objectif, au seuil ou à l'heure actuelle. Jamais décoratif.

Polices : Red Hat Display (titres, chiffres) et Red Hat Text. Le thème est clair, même si l'appareil est en mode sombre.

## Un menu par format

| Format | Châssis | Modules |
|---|---|---|
| Tablette couchée | à gauche | à droite |
| Tablette debout | en bas | en haut |
| Ordinateur | à gauche | à gauche, dessous, avec leur chiffre du moment |
| Téléphone | en bas, sous le pouce | en pile dans « Modules » ; dans un module, ses 4 onglets remplacent la barre du bas |

Sur les postes du personnel, les deux menus disparaissent : il ne reste que l'outil.

## L'accueil

Une phrase de tendance, les cinq chiffres clés, les graphiques, toutes les tâches, puis les indicateurs choisis par le patron. Sur téléphone, les tâches passent juste après la phrase.

## Les noms qui ont changé

| Avant | Maintenant |
|---|---|
| Fiches, Base de données | Base |
| Tableau de bord | Suivi |
| Interfaces | Outils |

## Les listes de courses

Une ligne par produit : flèches, nom, croix, stock, colis, prix. Pas de titre de groupe : l'appli range seule. Les actions restent en bas de l'écran.

## Dans le code

Le design est dans le dernier bloc `<style>` de `index.html`. `carte.html` garde l'ancien style.

## Fiches en cartes (23 décembre 2026)

Toutes les fiches sont dessinées à partir d'une seule table, `F4` (type de fiche × carte), dans `index.html`. Une carte = une ligne de 4 cases au plus, 2 par rangée sur téléphone. Case blanche = à remplir, case grise = calculée. Les détails (tables, choix multiples) se déplient dans la carte. Les mêmes onglets partout (Info, Composition, Format, Prix, Stock actif, Stock réserve, Hygiène, Statistiques, Litige) rangent les cartes : table `OT`. Pour ajouter une carte ou une caractéristique, modifier `CT`, `CO` et `F4` : la fiche et le « Tableau des cartes » suivent.

Une caractéristique « Désactivé » reste à sa place, en pointillés, avec la raison dessous. Supprimer une fiche passe toujours par la carte Archive (onglet Info). « Créer une fiche » ouvre toujours les quatre mêmes choix.
