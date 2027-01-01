# Mamie t'entend

Jeu d'horreur en 3D, jouable dans Chrome sur téléphone. Tu es enfermé chez Mamie : cinq jours pour sortir, à tour de rôle sur le même téléphone. Elle porte une lanterne, et elle t'entend vraiment, par le micro. Rien n'est enregistré.

## Jouer depuis ce dossier

```
cd game
python3 -m http.server 8123
```

Puis ouvrir `http://localhost:8123` dans Chrome. Le micro ne marche que sur `localhost` ou sur une adresse en `https`.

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
2. **Mamie** : copier `ffunch/vrm-avatar-maker` dans `work/vrm/` et `makehumancommunity/makehuman` dans `work/mh/`, puis lancer `granny.py`, `granny_tex.py`, `granny_view.py`, `paint.py` (les portraits).
3. **Maison** : `house.py`, puis `props.py 0 1`.
4. **Lumière** : `bake.py` avec `ao`, `lampD`, `lampI`, puis `other`. C'est l'étape longue, plus d'une heure. Ajouter `fast` donne un brouillon rapide. Ensuite, si on ne change que quelques pièces, `bake_new.py <passe> [pièces]` ne calcule que ce qui a changé (`light.py` dit ce qui manque).
5. **Casserole** : `python tools/pot.py` efface les flammes peintes (le jeu a de vraies flammes).
6. **Assemblage** : `python tools/export.py` (ou `export.py fast` avec la lumière brouillon). Il écrit dans `game/data/`.
7. **Contrôle** : `python tools/check_overlap.py` cherche les surfaces posées exactement l'une sur l'autre, qui clignotent quand on bouge. Il doit en trouver 0.

Les sons et la voix (`sounds.py`, `voice.py`) sont déjà prêts dans `game/snd/`.

## Essais

Avec Playwright installé et le jeu servi sur le port 8123 :

```
node tests/flow.mjs front      # sortie par la porte
node tests/flow.mjs car        # sortie par la voiture
node tests/flow.mjs things a   # portes, lampes, cachettes (c : tir et vase)
node tests/flow.mjs things d   # chaque objet peut être atteint
node tests/flow.mjs things e   # chaque tiroir et placard s'ouvre (suite avec f)
node tests/stable.mjs          # la lumière ne bouge pas quand on se déplace
node tests/flow.mjs catch 4    # captures, à partir du jour 4
node tests/flow.mjs mic        # micro
node tests/bot.mjs normal      # partie jouée au hasard
```

## Crédits

- Décors et matières : Poly Haven (CC0)
- Corps et vêtements de Mamie : communauté MakeHuman (CC0), préparés par vrm-avatar-maker (MIT)
- Sons : OpenGameArt (CC0), et sons fabriqués pour le jeu
- Voix française : SIWIS (CC BY 4.0), modifiée
- Moteur 3D : three.js (MIT)
- Polices : IM Fell DW Pica et Alegreya Sans (SIL OFL 1.1)
