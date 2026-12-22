# Logiciel restauration V2

La version de travail du **design**. Les fonctions continuent d'avancer dans la [V1](https://github.com/ultraadmin75-arch/logiciel-restauration).

Le premier logiciel de la gamme : la gestion complète d'un restaurant, de la caisse à la marge. Il est construit sur un **châssis** commun à toutes les niches et sur des **modules** réutilisables.

## Voir le prototype

- **En ligne :** https://ultraadmin75-arch.github.io/logiciel-restauration-v2/ 
- **En local :** télécharger `index.html` et l'ouvrir dans un navigateur.

Le restaurant « Le Comptoir du Port » et toutes ses données sont des exemples. En haut de l'écran, **« Voir comme »** fait passer de l'espace du patron à chaque appareil : caisses, écran cuisine, tablette réserve, écran de salle.

Codes de démo :

| Personne | Rôle | Code |
|---|---|---|
| Karim | Patron | 0000 |
| Sofia | Manager | 1234 |
| Léa | Caissière | 1111 |
| Boubou | Serveur | 2222 |
| Serveur (code commun) | Serveur | 7777 |
| Mehdi | Cuisinier | 3333 |
| Julie | Cuisinière | 4444 |
| Hugo | Commis | 5555 |

L’ordre des listes de courses, les anciennes listes et les produits ajoutés restent dans le navigateur de chacun. Le reste repart de zéro au rechargement. Le bouton « Réinitialiser » efface tout.

## La carte des modules

https://ultraadmin75-arch.github.io/logiciel-restauration-v2/carte.html : les 7 mondes, l'écran commun, le parcours de connexion, la bibliothèque des fiches et les écrans qui les utilisent.

## Les documents

| Document | Contenu |
|---|---|
| [docs/design.md](docs/design.md) | Les règles visuelles : couleurs, menus par format, vocabulaire |
| [docs/chassis.md](docs/chassis.md) | Les règles communes à tous les logiciels : châssis, gabarit des modules, accès, caisse, chaîne de données |
| [docs/architecture-restaurant.md](docs/architecture-restaurant.md) | L'inventaire complet du logiciel restaurant : 15 familles, 76 blocs, inspirés de plus de 40 éditeurs |
| [docs/offre.md](docs/offre.md) | La structure de l’offre : abonnement mensuel et frais de mise en place |
| [docs/decisions.md](docs/decisions.md) | Les décisions prises et les questions encore ouvertes |
| [docs/retours/](docs/retours/) | Chaque retour reçu, découpé en liste de contrôle : une ligne par demande, cochée une fois faite et testée |

## Faire un retour

Ouvrez une **issue** (onglet *Issues*, puis *New issue*, modèle « Retour sur le prototype ») : **une remarque par issue**, avec l'écran concerné et une capture si possible. Chaque retour est d'abord découpé en liste de contrôle dans `docs/retours/` (une ligne par demande), puis chaque ligne est faite, testée et cochée. Un retour n'est terminé que quand toutes ses lignes sont cochées.

## Organisation du dépôt

```
index.html            le prototype (un seul fichier, sans installation)
docs/                 les documents de référence
.github/ISSUE_TEMPLATE  le modèle de retour
```
