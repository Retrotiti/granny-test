# Mamie t'entend : tout ce qu'il faut savoir pour reprendre

Résumé écrit le 1er janvier 2027, après la livraison des nouvelles cachettes (`0f92e87`). Le détail des outils est dans `README.md`. En cas de doute, le code a raison sur ce texte.

## 1. Le projet

Jeu d'horreur 3D pour téléphone, inspiré du premier *Granny*, avec **notre propre Mamie et notre propre maison** (rien n'est repris du jeu d'origine). Nom de session : « Granny test ». Jeu privé, pour deux joueurs qui jouent **à tour de rôle sur le même téléphone**, un Galaxy S24 Ultra. Il doit rester fluide dessus.

- En ligne : https://retrotiti.github.io/granny-test/ (installé comme une application, marche sans internet).
- Une copie privée existe dans Claude, artifact « Mamie t'entend ». Le micro ne marche pas dans l'application Claude, seulement dans Chrome ou le jeu installé.

## 2. Comment travailler avec l'utilisateur

- Répondre **en français, court, avec des mots simples**, sans jargon. Tutoyer.
- Montrer des images (avant / après) quand ça se voit à l'écran.
- Une grosse idée nouvelle : proposer d'abord, attendre l'accord. Une correction demandée : la faire et la livrer.
- Livrer = enregistrer et envoyer sur `main`, sans pull request. Le site se met à jour tout seul.
- Ce dépôt est **public** : aucun nom de personne, adresse e-mail ou clé. Les joueurs s'appellent « Joueur 1 » et « Joueur 2 ».
- L'artifact reste privé. Dire « créé » ou « mis à jour », jamais « publié ».

## 3. Ce que l'utilisateur a décidé

**Gardé**
- Deux sorties seulement : la porte d'entrée et la voiture.
- Lumière bien visible, avec une ambiance par pièce. Lampe torche seulement dans le mode « Nuit noire ».
- Orage, ombres qui bougent, ombre de Mamie qui arrive avant elle, lanterne de Mamie.
- Le vrai micro : Mamie entend parler. Il se coupe dans les réglages, rien n'est enregistré.
- Mamie a des humeurs, apprend les habitudes, remarque les changements et **ne triche jamais** : elle ne sait que ce qu'elle a vu ou entendu.
- Peur : son qui monte avec le danger, événements rares, maison qui se dégrade chaque jour.
- Mamie gentille de loin, morte-vivante de près.
- Les objets utiles brillent légèrement. Les tiroirs et les meubles s'ouvrent.
- Musique de menu, fonds sonores, musique de poursuite, cri quand elle nous voit.

**Refusé**
- La pièce de la grande araignée et la troisième sortie.
- Retenir sa respiration dans l'armoire.

## 4. Ce qui est fait

- 14 pièces (numéro dans le code) : 0 chambre, 1 palier, 2 chambre de Mamie, 3 entrée, 4 salon, 5 cuisine, 6 garage, 7 salle à manger, 8 bibliothèque, 9 couloir, 10 salle de bain, 11 chambre d'enfant, 12 cave, 13 atelier.
- 17 portes, 11 cachettes, 5 jours, 5 niveaux (entraînement, facile, normal, difficile, extrême).
- Porte : pied-de-biche, coupe-boulons, clé. Voiture : batterie, essence, clé. Aussi : fusil à fléchettes, vases à lancer, pièges.
- Plein écran, icône, mode sans internet, mises à jour automatiques.
- Mamie ne reste plus bloquée (`tests/stuck.mjs`).
- Dernière livraison, les cachettes : on voit la pièce, on tourne la tête, bouton « Sortir » dans le coin en bas à droite.

**Pas encore de retour de l'utilisateur** sur la fluidité de la grande maison et sur les nouvelles cachettes.

Petite limite connue : depuis la voiture, deux endroits près de l'escalier du garage restent cachés.

## 5. PROCHAINE TÂCHE, déjà acceptée

Demande : « fais qu'elle s'arrête devant l'armoire et fixe la fente ». L'idée proposée et acceptée : elle s'arrête **parfois** juste devant l'armoire, fixe la fente, puis repart.

### Où c'est dans le code
- Armoires : `h2` (chambre) et `h5` (entrée), dans `W.P.hides`. Une cachette = `[id, pièce, nom, endroit où on se tient, œil, vue, bouton]`. Une armoire se reconnaît à `h[5].k === 'porte'`. L'œil `h[4]` est à la fente.
- `game/js/ai.js`, classe `Mind` : les envies sont `this.task` et `this.queue`. Modèle à suivre : `check` (elle ouvre la cachette), dans `arrive()`, avec le compteur `bendT` dans `update()`.
- `startSearch()` choisit les cachettes qu'elle ouvre pendant une fouille. La ronde calme est à la fin de `arrive()`.
- `game/js/granny.js`, `update()` : gestes. La tête est réglée par `i.head`, le regard par `gm.gaze`, donné dans `picture()` de `main.js`.
- `game/js/main.js` : `emit` reçoit les événements (`k === 'check'`, etc.) et joue les sons. Sons déjà prêts : `breath`, `scratch`, `creak`, `whisper1`.

### Proposition (à ajuster, ce ne sont pas des choix de l'utilisateur)
- Nouvelle envie `{ k: 'stare', h }` avec un compteur `stareT` de 3 à 5 secondes : elle vient à `h[3]`, se tourne vers `h[4]`, ne bouge plus, penche lentement la tête, respire, gratte parfois la porte, puis repart.
- Quand : pendant une fouille, pour une armoire proche qu'elle n'ouvre pas, et rarement pendant ses rondes. Mettre un délai entre deux fois pour que ça reste surprenant.
- Regard : `gm.gaze` vers la fente `h[4]`, pas vers le joueur.

### Pièges à éviter
- **Ne jamais tester si le joueur est caché dedans** pour décider de s'arrêter : elle doit le faire aussi devant une armoire vide, sinon elle triche.
- Elle n'attrape pas le joueur silencieux. S'il parle, `noise()` la fait déjà ouvrir la cachette : garder ça.
- `move()` et `unstick()` doivent traiter `stareT` comme `bendT`, sinon le filet de sécurité la croit bloquée au bout de 4 secondes.
- Remettre `stareT` à zéro partout où `bendT` l'est, et aussi quand une fouille ou une poursuite commence.
- Le joueur doit pouvoir la voir repartir.

### Vérifier
Écrire `tests/stare.mjs` : elle s'arrête aussi souvent avec ou sans joueur dans l'armoire, reste le temps prévu, n'attrape pas un joueur silencieux, ouvre si on parle, puis repart. Relancer ensuite `stuck`, `hides`, `bot`, `scare`, `flow`. Faire des photos avec `tests/peek.mjs`.

## 6. Livrer un changement

1. Modifier `game/`.
2. `python3 tools/offline.py`, **obligatoire** : sinon les téléphones ne reçoivent rien. `--check` contrôle.
3. Lancer les essais.
4. Enregistrer (message en français) et envoyer sur `main`.
5. Attendre la fin de la mise en ligne : `gh api "repos/Retrotiti/granny-test/actions/runs?per_page=1" --jq '.workflow_runs[]|[.head_sha[0:7],.status,.conclusion]|join(" ")'`. L'adresse du site elle-même n'est pas joignable depuis la session Claude.
6. Mettre à jour l'artifact privé : le retrouver par son titre, lire sa liste de fichiers et sa version, puis envoyer seulement les fichiers changés. Mêmes chemins que dans `game/`, mais sans `sw.js` ni `snd/`.
7. Dire à l'utilisateur : ouvrir le jeu avec internet, attendre un peu sur le menu, le fermer, le rouvrir.

## 7. Essais

Servir le jeu : `python3 -m http.server 8123 --bind 127.0.0.1 -d game`. Playwright est déjà installé dans la session. Les images vont dans `work/`, que git ignore. Quatre essais à la fois au maximum. La liste complète est dans `README.md`. Les plus utiles ici :

| Commande | Ce qu'elle vérifie |
|---|---|
| `node tests/hides.mjs h2 h5` | on voit Mamie depuis les cachettes |
| `node tests/peek.mjs h2,h5 0 -0.8 0.8` | photos depuis les cachettes, tête tournée |
| `node tests/stuck.mjs` | Mamie n'est jamais bloquée, visite toute la maison |
| `node tests/scare.mjs h2` | images de la capture dans une cachette |
| `node tests/flow.mjs front` puis `car` | on peut gagner par les deux sorties |
| `node tests/bot.mjs normal` | parties jouées au hasard |
| `node tests/layout.mjs` | les boutons ne se touchent pas |
| `python3 tests/sheet.py sortie 2 pk-h2-0 pk-h5-0` | réunit des photos en une planche |

Dans la page, `window.__g` donne accès à tout : `S` (partie), `mind` (Mamie), `W` (maison), `E` (image), `hide`, `picture`, `step`. Options d'adresse : `?nofs&nosw&q=leger`.

## 8. À savoir

- **Le dossier `work/` n'est pas dans le dépôt** (plusieurs Go). Changer les règles, Mamie, les écrans, les sons ou les cachettes ne le demande pas. Changer les murs, les meubles ou la lumière demande de tout reconstruire : environ deux heures de calcul, étapes dans `README.md`.
- Les cachettes sont écrites à deux endroits : `HIDES` dans `tools/layout.py` et `plan.hides` dans `game/data/world.json`. Garder les deux pareils.
- Angle de vue : 0 = nord (−z), direction = (−sin, −cos). Pour Mamie, direction = (+sin, +cos).
- La lumière et les ombres sont calculées d'avance. Ne pas ajouter de lumière qui bouge sans vérifier avec `tests/stable.mjs` et `tests/speed.mjs`.
- La branche `grande-maison` sur GitHub est déjà fusionnée. Elle ne sert plus et n'a pas pu être supprimée depuis la session.
