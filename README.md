# Mamie t'entend

Jeu d'horreur en 3D, jouable dans Chrome sur téléphone. Tu es enfermé chez Mamie : cinq jours pour sortir, à tour de rôle sur le même téléphone. Elle porte une lanterne, et elle t'entend vraiment, par le micro. Rien n'est enregistré. De loin, c'est une gentille mamie. De près, beaucoup moins.

## Jouer depuis ce dossier

```
cd game
python3 -m http.server 8123
```

Puis ouvrir `http://localhost:8123` dans Chrome. Le micro ne marche que sur `localhost` ou sur une adresse en `https`.

### Comme une vraie application, en plein écran

Le dépôt est prêt pour GitHub Pages : dans *Settings → Pages*, choisir la branche `main` et le dossier `/ (root)`, puis *Save*. Ouvrir ensuite l'adresse donnée dans Chrome, menu ⋮, *Ajouter à l'écran d'accueil*. Le jeu s'ouvre alors sans aucune barre.

À la première ouverture, `game/sw.js` range tout le jeu dans le téléphone (environ 75 Mo) : ensuite, il marche sans internet. **Après chaque changement dans `game/`, lancer `python tools/offline.py`** avant d'enregistrer, sinon les téléphones ne reçoivent pas la mise à jour.

## Ce qu'il y a ici

| Dossier | Contenu |
|---|---|
| `game/` | Le jeu complet, prêt à jouer |
| `game/js/` | `main.js` (règles, objets, écrans), `ai.js` (cerveau de Mamie), `granny.js` (corps et gestes), `render.js` et `shaders.js` (image, lumière, ombres), `fire.js` (feux, braises, éclats des objets), `world.js` (murs, portes, chemins), `audio.js` (sons et micro) |
| `game/snd/` | Les sons un par un, réunis ensuite dans `data/sound.mp3` |
| `tools/` | Les programmes qui fabriquent la maison, la lumière, Mamie et les sons |
| `tests/` | Les essais automatiques |
| `licences/` | Les licences des éléments utilisés |

## Modifier la maison

Les outils lisent et écrivent dans `work/`, un dossier de travail qui n'est **pas** dans le dépôt (trop lourd). Il faut donc le reconstruire avant de modifier la maison. Changer les règles, Mamie ou les écrans ne le demande pas : il suffit de modifier `game/js/`.

Il faut Python 3.13 avec `numpy scipy pillow bpy==5.3.1 piper-tts==1.9.3`, et `ffmpeg`.

1. **Décors et matières** : `bash tools/list.sh <catégorie>` pour chaque catégorie citée dans `tools/pick.py` (par exemple `models-furniture`), puis `python tools/pick.py`. Source : dépôts `zuujis-cc0/polyhaven-*`, à ranger dans `work/cc0/`.
2. **Mamie** : copier `ffunch/vrm-avatar-maker` dans `work/vrm/` et `makehumancommunity/makehuman` dans `work/mh/`. Elle a deux corps en un, la gentille et la morte, faits avec les mêmes points : le jeu passe de l'un à l'autre (`twoFaces` dans `main.js` règle les distances). Lancer dans l'ordre, en ajoutant `numba opencv-headless` à Python :
   - `mamie_build.py` sculpte et peint les deux visages (`mamie.py`, `mamie_face.py` et `mamie_paint.py` lui servent de base) ;
   - `mamie_mat.py` peint les yeux, les dents et les cheveux, `mamie_cloth.py` fabrique les pièces du corps et les habits (avec `mamie_parts.py`), `mamie_dress.py` les peint ;
   - `mamie_pack.py` range le tout dans `game/data/mamie/` ;
   - `mamie_view.py` fait un portrait pour contrôler, `paint.py` en tire les tableaux de la maison, `icon.py` l'icône.
3. **Maison** : `layout.py` contient tout le plan (14 pièces, portes, fenêtres, meubles, cachettes, rondes de Mamie) ; le jeu le lit dans `world.json`, rien n'est à changer dans `game/js/` quand une pièce bouge. Lancer `extras.py` (livres, émail, dessins d'enfant), `house.py`, puis `props.py 0 1`. Pour essayer les déplacements sans attendre la lumière : `plan.py`, puis `node tests/stuck.mjs work/plan.json`.
4. **Lumière** : `bake.py` avec `ao`, `lampD`, `lampI`, puis `other`. C'est l'étape longue, environ deux heures. Ajouter `fast` donne un brouillon en trois minutes. Ensuite, relancer la même commande ne calcule que les meubles qui ont changé (`light.py` dit ce qui manque) ; ajouter les lettres des pièces dont les murs sont à refaire, par exemple `bake.py other AK`.
5. **Casserole** : `python tools/pot.py` efface les flammes peintes (le jeu a de vraies flammes).
6. **Assemblage** : `python tools/export.py` (ou `export.py fast` avec la lumière brouillon). Il écrit dans `game/data/`.
7. **Retouches** : `python3 tools/patch.py`, toujours en dernier. Il pose la voiture (`tools/car.py`), ferme les fentes, décale les serviettes, épaissit le mur de la cave, agrandit la bibliothèque et accroche les tableaux directement dans `game/data/`. `tools/relight.py` recalcule la lumière d'une seule pièce (`pip install bpy scipy`), `tools/tableaux.py` peint les 16 tableaux (`pip install bpy scikit-image scipy`, environ 10 minutes).
8. **Contrôle** : `python tools/check_overlap.py` cherche les surfaces posées exactement l'une sur l'autre, qui clignotent quand on bouge. Il doit en trouver 0. `python tools/check_holes.py` cherche les fentes par où on verrait du vide, et `python tools/check_rest.py` les objets qui flottent ou s'enfoncent dans les meubles.

## Son et musique

Les sons et la voix sont déjà prêts dans `game/snd/`, les musiques dans `game/data/m_*.mp3`. Pour les refaire :

- `python3 tools/fond.py` fabrique la musique légère qui joue pendant toute la partie (`m_fond.mp3`). Il faut seulement `numpy` et `ffmpeg`.
- `python tools/music.py` écrit et joue les musiques (menu, trois ambiances, tension, recherche, poursuite, cri, fuite). Il faut `mido`, `fluidsynth` et la banque `fluid-soundfont-gm`.
- `python tools/voice.py` fabrique la voix de Mamie : la voix française « siwis » de Piper, vieillie avec `pyworld` **sur les voyelles seulement** (une consonne étirée rend le mot faux), jusqu'à 12 prises par phrase. Quatre outils qui comprennent la parole écoutent chaque prise et la mieux comprise est gardée. Il faut `onnxruntime`, `piper-tts`, `sherpa-onnx`, et les modèles cités en haut du fichier, à télécharger de `k2-fsa/sherpa-onnx`. Les phrases sont aussi écrites dans `LINES` de `main.js` : changer les deux. Le cri (`shriek`) vient encore de l'ancienne voix, Kokoro.
- `python tools/sounds.py house` puis `python tools/sounds.py voice` mettent les bruits de la maison et la voix dans `game/snd/`, et `python tools/pack.py` réunit le tout dans `data/sound.mp3`.

## Essais

Avec Playwright installé et le jeu servi sur le port 8123 :

```
node tests/flow.mjs front      # sortie par la porte
node tests/flow.mjs car        # sortie par la voiture
node tests/touch.mjs           # portes, tiroirs et voiture répondent sur toute leur surface
python3 tools/check_gaps.py    # aucune fente entre les murs (numpy, embreex)
python3 tools/check_twins.py   # aucune surface au même niveau qu'une autre (elles clignotent)
python3 tools/check_open.py    # aucun meuble ouvert n'en traverse un autre, ni un rideau
node tests/spots.mjs           # note où est posé chaque objet à chaque endroit, puis :
python3 tools/lay.py           # calcule leurs places exactes (plan.lay), et
python3 tools/check_spots.py   # vérifie que rien ne flotte, ne traverse un meuble ou ne gêne une porte
node tests/flicker.mjs 0 4     # rien ne clignote (0 à 3 : quatre parts)
node tests/rules.mjs play      # capture dans la voiture, pause, retour dans le jeu (end : images de fin)
node tests/throw.mjs           # objets bien posés, lancer, vases qui cassent (film : photos)
node tests/lost.mjs 8000 7     # lance et pose des milliers d'objets partout : aucun perdu, dans un mur ou impossible à reprendre
node tests/solid.mjs 3         # le joueur court partout : jamais à travers un mur, dehors ou coincé (3 : le hasard change)
python3 tools/check_solid.py   # après solid.mjs : ce qu'on voit et qu'on traverse, et les murs invisibles (numpy, embreex)
python3 tools/check_lain.py 7  # après lost.mjs … 7 : les objets tombés touchent vraiment ce qui les porte
python3 tools/relief.py        # hauteur vraie des meubles (plan.relief) : à relancer si un meuble change, ou un bloc solide
python3 tests/ears.py          # le micro : Mamie entend la voix, pas le son du jeu (numpy, scipy, ffmpeg)
node tests/menu.mjs            # le menu ne tremble pas
node tests/flow.mjs things a   # portes, lampes, cachettes (c : tir et vase)
node tests/flow.mjs things d   # chaque objet peut être atteint
node tests/flow.mjs things e0  # chaque tiroir et placard s'ouvre (suite avec e1, e2, e3…)
node tests/stable.mjs          # la lumière ne bouge pas quand on se déplace
node tests/flow.mjs catch 4    # captures, à partir du jour 4
node tests/flow.mjs mic        # micro
node tests/music.mjs           # musiques : entrée, menu, maison, poursuite, capture
node tests/offline.mjs         # sans internet : installation, mise à jour (cut : coupure puis reprise)
node tests/hides.mjs           # depuis chaque cachette, voit-on Mamie partout dans la pièce
node tests/peek.mjs h2,h5 0 0.8 # photos depuis des cachettes, tête tournée
node tests/view.mjs            # rien ne manque à l'image (seules les pièces vues par les portes sont dessinées)
node tests/layout.mjs          # aucun bouton n'en touche un autre, sur huit tailles d'écran
node tests/pace.mjs            # rythme des images sur des téléphones simulés
node tests/speed.mjs 8123      # travail demandé au téléphone par image
node tests/bot.mjs normal      # partie jouée au hasard
node tests/stuck.mjs           # Mamie ne reste jamais bloquée, et visite toute la maison
node tests/stare.mjs           # elle fixe la fente d'une armoire, exactement pareil avec ou sans joueur dedans
node tests/starepic.mjs h2 h5  # photos de ce regard et des boutons
node tests/car.mjs             # réparation de la voiture, étape par étape
node tests/film.mjs car_ 3 8   # films de sortie et de fin (car_, porte_, garde), avec photos aux secondes données
node tests/scare.mjs - sourire # mises en scène de la capture (sourire, noir, brutal), debout ou dans une cachette (h2)
node tests/tune.mjs            # la berceuse : juste, rare, coupée au moindre bruit
node tests/hidden.mjs          # combien de fois Mamie trouve un joueur caché, à chaque niveau
node tests/walls.mjs           # rien ne répond à travers un mur
node tests/deal.mjs 60         # distribue les objets de 300 parties : tous là, chacun à une de ses places
node tests/phone.mjs           # geste retour, téléphone tenu droit, micro coupé, image perdue par le téléphone
python3 tools/check_doors.py   # aucune porte ouverte n'entre dans un mur
python3 tools/check_dark.py    # aucune face noire visible (embreex)
python3 tools/check_back.py    # aucune surface vue à l'envers (embreex)
node tests/power.mjs           # coupure de courant par l'orage, pièges à désarmer, avec photos
node tests/tall.mjs 1 1.28     # taille de Mamie à côté du joueur, avec photos
node tests/arm.mjs             # photos de sa main libre dans chaque situation
```

## Crédits

- Décors et matières : Poly Haven (CC0)
- Corps et vêtements de Mamie : communauté MakeHuman (CC0), préparés par vrm-avatar-maker (MIT)
- Sons : OpenGameArt (CC0), et sons fabriqués pour le jeu
- Voix de Mamie : voix Piper « siwis », corpus SIWIS (CC BY 4.0), modifiée ; cri : Kokoro-82M (Apache 2.0), modifié
- Musique : écrite pour le jeu, air original, « La berceuse de Mamie » (`tools/theme.py`), instruments FluidR3 GM (MIT)
- Moteur 3D : three.js (MIT)
- Polices : IM Fell DW Pica et Alegreya Sans (SIL OFL 1.1)
