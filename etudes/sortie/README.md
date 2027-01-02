# Une autre sortie : la corde de draps

Étude demandée le 2 janvier 2027. **Le jeu n'a pas changé** : tout est dans ce dossier. Ce n'est pas un accord pour l'ajouter.

## Ce qu'une troisième sortie doit apporter

1. **Se comprendre toute seule.** On voit la sortie fermée avant de trouver les objets, et on devine ce qu'il faut.
2. **Aller là où les deux autres ne vont pas.** La porte d'entrée est au rez-de-chaussée, la voiture au sous-sol. Rien ne fait remonter à l'étage.
3. **Demander des objets qui ont leur place dans une maison.** Un objet bizarre fait sortir du jeu.
4. **Faire un autre suspense.** La porte, c'est du bruit. La voiture, c'est du temps sans bouger.
5. **Tenir dans la maison qui existe déjà**, sans reconstruire les murs ni la lumière.

## Les pistes comparées

| Piste | Ce qui est bien | Ce qui ne va pas |
|---|---|---|
| **La fenêtre de la chambre d'enfant et une corde de draps** | La fenêtre est juste au-dessus du toit de la bibliothèque : la maison s'y prête déjà. On connaît tous l'idée. Fait vivre l'étage. | Trois allers-retours à l'étage, près de la chambre de Mamie. |
| Le téléphone de l'entrée : le réparer, appeler, tenir 90 secondes | Belle tension à la fin. Le téléphone est déjà là. | On sort par la porte d'entrée, comme avant. Et « attendre » plaît moins que « faire ». |
| Le soupirail de la cave : pousser un tonneau, scier les barreaux | Ambiance forte, outils logiques. | Au sous-sol, comme la voiture : même chemin, même danger. Il faut percer un mur. |
| La cheminée du salon | Amusant. | Personne n'y croit, et elle est allumée. |
| Le vide-linge | Il existe déjà. | Il descend au garage, pas dehors. |

**Choix : la fenêtre de la chambre d'enfant.**

![Le trajet](trajet.jpg)

## Comment ça se joue

| Étape | Objet | Où on le trouve | Temps | Bruit |
|---|---|---|---|---|
| 1. Arracher les deux planches de la fenêtre | Pied-de-biche (déjà dans le jeu) | garage, atelier, cave | 2 coups | fort, 11 m |
| 2. Remettre la poignée que Mamie a enlevée | **Poignée de fenêtre** | tiroirs et petits meubles, comme une clé | 2 s | 5 m |
| 3. Attacher le premier drap au pied du petit lit | **Drap** | sur un lit, dans la salle de bain, l'armoire, le linge du garage | 4 s | léger, 3 m |
| 4. Nouer le deuxième drap | **Drap** | un autre de ces endroits | 4 s | léger, 3 m |
| 5. Passer par la fenêtre | rien | | film de fin | |

- **La fenêtre ouverte se retourne contre le joueur** : le vent et la pluie s'entendent dans tout l'étage. Mamie peut venir voir, et refermer. Il ne faut donc pas l'ouvrir trop tôt.
- **Ce qui est fait reste fait** d'un jour à l'autre, comme pour la porte et la voiture.
- **Un drap se voit** : on l'enlève d'un lit, et le lit reste défait. Mamie le remarque, comme elle remarque déjà une porte ouverte. Elle ne triche pas : il faut qu'elle passe devant.
- **Le film de fin** : sortir sous la pluie, trois pas sur le toit mouillé, descendre le long du mur. Un drap craque. Dans l'herbe, on lève la tête : Mamie est à la fenêtre avec sa lanterne, et elle remonte lentement les draps.

Hauteur à descendre : 6,1 m. Deux draps noués font environ 5 m, on saute le dernier mètre.

## Les essais

`essai.mjs` fait jouer un joueur ordinaire, prudent, qui ne sait pas où sont les objets. Il utilise la vraie maison, les vrais chemins et la vraie Mamie du jeu, sans les modifier. 60 parties de 5 jours par case.

**Parties gagnées sur 100**

| | Facile | Normal | Difficile | Extrême | Durée en normal | Temps passé à l'étage |
|---|---|---|---|---|---|---|
| Porte d'entrée (dans le jeu) | 92 | 83 | 60 | 32 | 7,0 min | 32 % |
| Voiture (dans le jeu) | 78 | 77 | 67 | 42 | 7,0 min | 31 % |
| Draps, avec trois draps | 78 | 68 | 48 | 27 | 9,1 min | 50 % |
| **Draps, avec deux draps** | **90** | **77** | **57** | **42** | **8,7 min** | **49 %** |
| Téléphone | 83 | 80 | 57 | 35 | 9,4 min | 26 % |
| Soupirail | 88 | 72 | 68 | 42 | 7,4 min | 32 % |

- Avec **trois draps**, c'était trop dur. Avec **deux**, c'est aussi dur que la voiture, et un peu plus long.
- C'est la seule qui fait vraiment vivre l'étage : la moitié du temps au lieu d'un tiers.
- Ce joueur simulé n'est pas un vrai joueur : les chiffres servent à **comparer** les sorties entre elles, pas à prédire vos parties. 60 parties par case, donc quelques points d'écart ne veulent rien dire.

Pour refaire : `node etudes/sortie/essai.mjs toutes 60` (une dizaine de minutes), ou `node etudes/sortie/essai.mjs draps2 60 normal`.

## Ce qu'il faudrait faire pour l'ajouter

- Deux objets à dessiner (drap plié, poignée) et la corde nouée, du pied du lit à la fenêtre.
- Une fenêtre qui s'ouvre et deux planches. Les murs et la lumière ne changent pas.
- Un film de fin : le dehors, la façade et le toit existent déjà dans `film.js`.
- Les essais : gagner par cette sortie, aucun objet perdu, rien à travers les murs, fluidité.
