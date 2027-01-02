# Mamie t'entend : tout ce qu'il faut savoir pour reprendre

Résumé mis à jour le 2 janvier 2027, après une nuit de travail sur une liste de 13 points (section 5). Le détail des outils est dans `README.md`. En cas de doute, le code a raison sur ce texte.

**Où on en est** : les 13 points et le contrôle de toutes les collisions (section 5) sont faits et en ligne, rien n'est en cours. Il a dit garder les idées pour plus tard : il a d'abord deux ou trois choses à demander, dont les collisions étaient la première. On attend les réponses de l'utilisateur :
1. Le son sort-il bien sur la télé ? (jamais essayé en vrai)
2. Le jeu reste-t-il fluide sur son téléphone ? (tout a été essayé sur ordinateur seulement)
3. La capture fait-elle vraiment peur ? La nouvelle voix lui plaît-elle ? Les cachettes sont-elles assez sûres ?
4. Quelle idée veut-il ensuite ? Il répond par un numéro (section 5, « Idées gardées »). Conseillées : 13, 14 ou 15.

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
- **Notre propre berceuse** (jamais « Au clair de la lune » ni un air connu). Mamie la fredonne de temps en temps, pas tout le temps.
- Voiture : batterie posée, vis serrées avec la clé à molette, bidon vidé en 7 secondes, clé, puis une scène de sortie.
- Objets posés là où quelqu'un les aurait rangés.
- Capture vraiment terrifiante, et une scène où Mamie garde le joueur quand la partie est perdue.
- Phrases de Mamie bien prononcées (la voix peut rester un peu étrange).

**Refusé**
- La pièce de la grande araignée et la troisième sortie (il a ensuite demandé d'y **réfléchir**, sans toucher au jeu : voir `etudes/sortie/`).
- Retenir sa respiration dans l'armoire.
- La canne de Mamie (enlevée à sa demande).
- La voiture sous un drap, et l'effet de caméra trop fort (grain, bords sombres, voile) : il veut bien voir.

## 4. Ce qui est fait

- 14 pièces (numéro dans le code) : 0 chambre, 1 palier, 2 chambre de Mamie, 3 entrée, 4 salon, 5 cuisine, 6 garage, 7 salle à manger, 8 bibliothèque, 9 couloir, 10 salle de bain, 11 chambre d'enfant, 12 cave, 13 atelier.
- 17 portes, 11 cachettes, 5 jours, 5 niveaux (entraînement, facile, normal, difficile, extrême).
- Porte : pied-de-biche, coupe-boulons, clé. Voiture : batterie, clé à molette, essence, clé. Aussi : fusil à fléchettes, vases à lancer, pièges.
- Plein écran, icône, mode sans internet, mises à jour automatiques.
- Mamie ne reste plus bloquée (`tests/stuck.mjs`).
- Cachettes : on voit la pièce, on tourne la tête, bouton « Sortir » dans le coin en bas à droite.

**Pas encore de retour de l'utilisateur** sur la fluidité de la grande maison, les cachettes, la capture et la voix.

## 5. Dernières livraisons

Le rapport de la nuit est sur son Google Drive, dossier « Mamie t'entend - nuit du 2 janvier » : un PDF de 18 pages avec images et 4 extraits sonores (fredonnement, menu, poursuite, voix avant puis maintenant).

**La nuit du 2 janvier : ses 13 points**
1. **Berceuse** : `tools/theme.py` contient la mélodie (à nous), `tools/music.py` refait les musiques avec elle, `tools/fredon.py` la fait fredonner (`hum1` à `hum3`, et `humg` + `humz` pour la fin perdue). Dans `main.js` : `alone()` choisit quand elle fredonne ou parle seule (environ toutes les 90 s, 12 % du temps calme), `stopTune()` coupe net au moindre bruit. `tests/tune.mjs`.
2. **Voiture** : étapes `WORK` et `work()` (serrer 4 s, verser 7 s, on lâche = on reprend où on en était). La batterie est dans le bon sens. `tests/car.mjs`. **Films** dans `film.js`, lancés par `roll(nom, suite)` : `car_` (15 s), `porte_` (10 s), `garde` (26 s). On passe un film en touchant l'écran. Dehors est fait par calcul, sans image. `tests/film.mjs car_ 3 8 12` fait les photos.
3. **Cachettes** : quand elle fouillait une pièce, elle ouvrait presque toutes les cachettes. Maintenant chaque cachette est un pari décidé une fois par minute (`open` dans `LEVELS`) : trouvé 28 fois sur 100 en normal au lieu de 68 (facile 20, difficile 39, extrême 61). `tests/hidden.mjs`.
4. **Autre sortie** : étude seule, dans `etudes/sortie/`. Choix : la fenêtre de la chambre d'enfant avec une corde de draps (gagné 57 fois sur 100 en difficile dans la simulation, contre 60 par la porte et 67 par la voiture ; on passe la moitié du temps à l'étage au lieu d'un tiers). **Pas un accord pour l'ajouter.**
5. **Objets** : les outils au garage, à l'atelier ou à la cave, sur une caisse ou un établi ; les clés dans des endroits de tous les jours. `SPOTS` dans `layout.py`, `PLACE` dans `main.js`. `tests/deal.mjs` distribue 300 parties et vérifie. `tests/spotpics.mjs` fait les photos.
6. **À travers les murs** : `inside()` et la pièce de chaque chose ; plus rien ne répond depuis une autre pièce. `tests/walls.mjs`.
7. **Porte du garage** : elle s'arrête avant le mur. `tools/check_doors.py`.
8. **Voix** : les 37 phrases refaites avec une autre voix française, et 6 nouvelles qu'elle dit toute seule (`a1` à `a6`, liste `ALONE`). La cause : l'ancienne voix avalait le début des mots et ajoutait un petit « et » devant, puis le vieillissement étirait les consonnes. Maintenant seules les voyelles sont vieillies (`old()` dans `tools/voice.py`), et quatre outils qui comprennent la parole choisissent la meilleure prise : comprises à 99,9 %, contre 97 % avant. Cinq phrases changent de mots (`c4`, `h1`, `m3`, `d1`, `w1`). Le cri n'a pas changé. Personne ne l'a encore écoutée avec de vraies oreilles.
   - **Changer ou ajouter une phrase** : l'écrire dans `LINES` de `tools/voice.py` **et** de `main.js` (`SAY` si elle doit être dite autrement qu'écrite), puis `python3 tools/voice.py <nom>`, `python3 tools/sounds.py voice`, `python3 tools/pack.py`, `python3 tools/offline.py`, `node tests/tune.mjs`.
   - Les modèles de voix (liste en haut de `tools/voice.py`) se téléchargent depuis les « releases » de `k2-fsa/sherpa-onnx` et vont dans `work/dl/`. Si l'accès est refusé, demander d'abord ce dépôt en lecture (`add_repo`).
   - Deux sons [ɑ̃] à la suite (« Mamie t'entend ») et les mots très courts passent mal : changer la phrase plutôt que forcer.
9. **Capture** : `scare.js`, trois mises en scène (`FORMS` : sourire, noir, brutal), nouveaux cris (`tools/cri.py`). `tests/scare.mjs - sourire -1.1 .06 .3 .7 1.05` fait les photos. Dans la voiture, toujours « noir ».
10. **Fin perdue** : film `garde`, au jour 5.
11. **Bugs** : geste « retour » du téléphone (ouvre la pause au lieu de fermer le jeu : `guard()`), téléphone tenu droit (pause), sortie de la voiture moteur allumé, oreille bloquée quand on coupe le micro, image perdue par le téléphone (un toucher relance), fredonnement qui continuait au menu. `tests/phone.mjs`. **Maison** : faces noires des chaises, caisses, armoires et du lit de Mamie (étape `noirs`, `tools/check_dark.py`), nappe et assiettes à l'envers (`envers`, `bord_nappe`, `tools/check_back.py`), tonneaux noirs (`couvercles`), gros bloc de bois de la cuisine (`vide_linge`).

**La recherche de bugs du 2 janvier** (demandée : « cherche les bugs ou problèmes d'affichage, annonce-les-moi et corrige »)
- **Points blancs qui scintillent** sur les bibliothèques : la lumière calculée d'avance sortait de ses limites sur les triangles très fins (`clamp(vL1, 0., 1.)` dans `shaders.js`).
- **Planches au même niveau** (les 17 portes, plinthes, cheminée) qui se battaient pour s'afficher : écartées d'un millimètre (étape `planches`). `tools/check_twins.py` les cherche, `tests/flicker.mjs` mesure ce qui clignote.
- **Objets posés** : presque tous flottaient de 2 à 5 cm, certains traversaient un carton ou un mur, ou gênaient une porte. `tools/lay.py` calcule la place exacte de chaque objet à chaque endroit (`plan.lay`, lu par `lie()`), `tools/check_spots.py` contrôle. **À relancer si on change un meuble, un endroit ou `PLACE`** : `node tests/spots.mjs`, `python3 tools/lay.py`, `node tests/spots.mjs`, `python3 tools/check_spots.py`. Le fusil est couché, le coupe-boulons ne va plus dans les tiroirs (trop long).
- **Décor** (étapes `retouches`, `ombre_rideau`, `tonneaux`) : deux petits placards s'ouvraient vers l'intérieur, rideaux à travers le lit d'enfant, boîte qui dépassait de la table de nuit, trous aux coins des sacs gris, tonneaux sans fond.
- **Poêle de l'atelier** (étape `poele`) : traits noirs entre les anneaux (lumière à zéro, et de vraies fentes : une doublure est posée derrière), deux tringles et une ficelle trop fines enlevées. **Cuisine** (étape `portes_cuisine`) : le placard blanc et celui de l'évier se croisaient ouverts ensemble. `tools/check_open.py` vérifie qu'aucun meuble ouvert n'en traverse un autre ni un rideau (la vitrine du salon passe à 30 cm du rideau : rien à corriger).
- **Règles** : prise dans la voiture, la clé retombe devant la portière (avant, elle était perdue) et le moteur s'arrête ; image de fin en voiture, sans tremblement ; Mamie au menu en « Visite » ; micro allumé pendant la pause ; volume pendant la pause ; plus de son quand on quitte l'application ; l'écran ne s'éteint plus après un retour dans le jeu. `tests/rules.mjs play` et `end`.

**La deuxième série de corrections du 2 janvier**
- **Bibliothèque agrandie** : 6,6 m sur 7,5 m (`XQ`, `ZQ` dans `layout.py`), elle dépasse du reste de la maison à l'est et au sud. Deux bibliothèques et une statue en plus, de la place devant les tiroirs. Étape `bibliotheque` de `patch.py`.
- **Mur de l'escalier de la cave** : 22 cm au lieu de 7 (`SW` = face côté garage). Étape `mur_cave`, et les murs solides de `world.js`.
- **Ombre des serviettes** effacée (étape `ombre_serviettes`).
- **Recalculer la lumière d'une pièce** sans `work/` : `tools/relight.py` (Blender en Python, `pip install bpy scipy`), 3 à 9 minutes par pièce, mêmes valeurs que l'ancien calcul (vérifié). Le résultat est gardé dans `work/light_*.pkl`.
- **16 tableaux** faits par nous (`tools/tableaux.py`, étape `tableaux`, image `tex/tableaux.webp`) : une seule Mamie gentille (salon, sur la cheminée), une seule méchante (couloir en haut), 14 autres scènes. Le même couloir est peint trois fois et la silhouette se rapproche (deux sur le palier, le dernier dans le couloir). Les cadres sont 1,35 fois plus grands, sauf celui de la cheminée.
- **Objets posés à des endroits logiques** (`PLACE`, `BULKY`, `FIT` dans `main.js`) : jerrican par terre ou sur une étagère solide, jamais sur une table ; vases sur des meubles, jamais dans un placard.
- **Lancer** : la main recule (`WIND`), l'objet part (`release`), vole en tournant (`flying`), et ne casse qu'en touchant quelque chose (`shatter`, `crumble` : les morceaux sont ceux du vase lui-même). `tests/throw.mjs`.
- **Menu** : plus de tremblement de Mamie ni de sa lumière (`still` dans `picture()` et `granny.js`). `tests/menu.mjs` le mesure.
- **Son sur la télé** : les trois traitements du micro (écho, bruit, volume) mettaient le téléphone en mode appel, et le son n'allait plus à la télé. Ils sont coupés. Pour que Mamie n'entende pas le jeu lui-même, la classe `Ears` (`audio.js`) apprend combien le son du jeu revient dans le micro, et avec quel retard, et l'enlève. `tests/ears.py` l'essaie avec de vrais sons du jeu. Limites : une voix douce passe moins bien quand le jeu est fort. **Pas encore essayé sur un vrai téléphone.**

**Les collisions (2 janvier)** (demandé : la clé lancée au-dessus d'une commode avait disparu, le fusil posé près de l'escalier était coincé dans le mur du garage, « fais un check-up pour tous les objets, murs, etc. »)
- **Causes** : un objet tombé dans un meuble était poussé vers le côté le plus proche, parfois derrière le mur ; un objet posé allait 45 cm devant le joueur sans regarder s'il y avait un mur ; une fente de 5 cm entre les étages laissait sortir des objets. Environ 2 lancers sur 100 finissaient mal, 0 sur plus de 24 000 maintenant.
- **Un objet en l'air** avance par petits pas et n'entre jamais dans un mur ou un meuble (`move()` dans `world.js`), rebondit, puis se pose à plat (`settle()` dans `main.js`) à la vraie hauteur du meuble (`gap()`, qui lit `plan.relief`). S'il est trop long pour un endroit, il glisse du côté de celui qui l'a lancé ; dans l'escalier, il descend les marches. `reach()` exige qu'on puisse le reprendre facilement. En dernier recours, `lastPlace()`.
- **Le joueur** (étape `solides` de `patch.py`) : 13 choses qu'on traversait sont solides (capot, pneus, linge, ciment, boîtier électrique, télé, balai...), 13 recoins trop étroits où l'on restait coincé sont fermés, et les murs invisibles autour des statues, du grand poêle, de l'échelle et du paravent suivent leur vraie forme.
- Fente d'un millimètre en haut de l'escalier de la cave (étape `seuil_cave`).
- **À relancer si on change un meuble ou un bloc solide** : `python3 tools/relief.py`, puis `node tests/solid.mjs`, `python3 tools/check_solid.py`, `node tests/lost.mjs 8000 7`, `python3 tools/check_lain.py 7`.

**Les 7 premières corrections du 2 janvier**
- **La voiture** n'a plus de drap. Elle est dessinée par `tools/car.py` et faite d'objets mobiles : `voiture`, `portiere`, `trappe`, `bouchon`, `capot` (posé contre le mur, pour voir la place vide de la batterie). Dans `main.js` : `CAR`, `buildCar()`, `carLook()`. L'objet en main fait briller l'endroit où il va, et le message dit « au garage ». Portière avant = clé, portière arrière = se cacher. Son ombre ne sort pas du garage (`only`), sinon elle coûte cher partout.
- **Caché dans la voiture**, l'œil est à la place du conducteur, on tourne la tête tout autour.
- **Fentes** : les deux bouts du mur le long de l'escalier de la cave. `tools/check_gaps.py` cherche toutes les fentes dans la maison finie en 10 secondes (il en reste 0). À relancer si l'utilisateur en voit encore une.
- **Effet de caméra** : grain, bords sombres, voile et franges de couleur presque enlevés (`FINAL_F`, `uGrain`, `uMist`). Ils ne reviennent un peu qu'avec la peur.
- **Serviettes** de la salle de bain écartées de la porte.
- **Toute la surface** d'une porte, d'un tiroir ou de la voiture répond (`onDoor`, `onFur`, `onBox`, `target()`), plus seulement la poignée. `tests/touch.mjs` le vérifie partout.
- **Interrupteur** : seul le petit bouton bouge (`swing()`).

**Le regard** (`game/js/ai.js`) : envie `{ k: 'stare', h }`, compteur `stareT` (3,2 à 4,6 s), tête penchée `peer`, délai `stareGap` (70 à 150 s) entre deux arrêts.
- `wardrobe()` choisit une armoire proche, par la distance et le hasard seulement. **Ne jamais y tester si le joueur est dedans.** `before()` donne l'endroit où elle se place.
- Pendant une fouille (`startSearch()`) et parfois pendant la ronde (fin de `arrive()`). Sons dans `emit` de `main.js` : `stare` et `scratch`.
- Toute nouvelle façon de l'interrompre doit remettre `stareT` à zéro, comme `bendT`.
- `tests/stare.mjs` joue les mêmes parties avec et sans joueur caché : elle doit faire exactement la même chose. `tests/starepic.mjs h2 h5` fait les photos.

**Le bouton d'action** (`#bUse`, la main) est à gauche du bouton « s'accroupir », toujours à la même place, pâle quand il n'y a rien à faire. Il remplace l'ancien bouton du milieu : `#useT` n'est plus qu'un texte (« Ouvrir », « Prendre : ... »). Lancer est à gauche de la main, tirer au-dessus.

**La coupure de courant** (`main.js` : `powerCut()`, `power()`) : quand le délai est passé, 4 éclairs sur 10 coupent le courant : au plus tôt 80 s après le début puis 170 à 250 s après la précédente, pendant 15 à 20 s. Pas en « Nuit noire ».
- `S.cut` est le temps restant. `S.lamps` ne change pas : il garde la place des interrupteurs. Une pièce est éclairée si `S.lamps[z] && !(S.cut > 0)`.
- Mamie voit moins bien aussi, et n'accuse pas le joueur (`S.blackout`). Il y a plus d'éclairs et un peu de lumière bleue (`S.dark`) pour se repérer.

**Désarmer un piège** (`disarm()`, `DISARM` = 2,8 s) : accroupi, sans bouger, l'anneau se remplit autour de la main. Un pas ou se relever annule. Petit bruit à la fin (4 m). Les pièges n'existent qu'à partir du niveau normal.

`tests/power.mjs` vérifie les deux et fait les photos (`work/pw-*.png`).

**La taille de Mamie** : elle faisait 1,39 m, plus petite que le joueur (yeux à 1,52 m). `TALL` = 1,28 dans `ai.js` l'agrandit : environ 1,78 m calme, 1,90 m en poursuite (elle reste voûtée, les portes font 2,06 m). Ses pas, sa lanterne et l'image de la capture suivent. **Ce qu'elle voit et entend n'a pas changé.** Devant l'armoire, elle se baisse pour regarder par la fente. `tests/tall.mjs 1 1.28` compare deux tailles.

**Plus de canne** : la main droite pend et balance quand elle marche, se tend vers le joueur en poursuite, s'approche de la porte quand elle fixe l'armoire (`H` dans `granny.js`). Le « toc » qui la faisait entendre est devenu un pas lourd, à peu près aussi fort (événement `heavy`). `tests/arm.mjs` fait les photos. Le dessin et les sons de la canne sont encore dans les données, inutilisés.

**La musique de fond légère** (`m_fond.mp3`, 56 s en boucle sans coupure, faite par `tools/fond.py` avec numpy seul) : elle joue pendant toute la partie, sauf en poursuite et à la capture. Volume dans `score()` de `main.js` : 0,32 seule, moitié moins sous `amb1` à `amb3`, encore moins quand Mamie est proche. Les silences entre ces trois musiques sont passés de 6-18 s à 20-40 s pour lui laisser la place. Aucun son ne doit y ressembler à un pas ou à une respiration. Elle suit le réglage de la musique.

### Jouer sur la télé

L'utilisateur envoie l'écran sur sa télé (barre de son branchée dessus) : l'image arrivait, mais le son disparaissait. Il a confirmé que c'était bien le micro. Corrigé le 2 janvier (voir ci-dessus), à confirmer par lui. Si le son manque encore : couper « Mamie écoute le micro » le temps de trouver.

### Idées gardées pour plus tard

L'utilisateur a demandé de les garder. **Ce n'est pas encore un accord pour les faire** : attendre qu'il en choisisse une. Chacune tient en 10 minutes environ. Garder les numéros : il les utilise pour choisir (9 et 10 sont faites).
- 1\. Elle fait semblant de partir : après une fouille, elle quitte la pièce, puis revient parfois quelques secondes plus tard (hasard seul, jamais parce que le joueur est là).
- 2\. Elle toque à l'armoire : trois coups lents pendant qu'elle fixe la fente, même si l'armoire est vide.
- 3\. Le cœur dans la main : le téléphone vibre comme un cœur quand elle approche, de plus en plus vite.
- 4\. Elle éteint en partant : parfois, elle coupe la lumière de la pièce qu'elle vient de fouiller.
- 5\. Boutons à ta main : réglages de la taille et du côté (droitier ou gaucher).
- 6\. Vos records : meilleur temps par joueur et par niveau sur l'écran de fin.
- 7\. Mamie aveugle : un mode au menu, elle ne voit rien mais entend beaucoup mieux. À jouer avec le vrai micro. La plus grosse de la liste.
- 8\. Entrouvrir une porte : accroupi, la main ouvre la porte d'un petit peu, sans bruit, pour regarder.
- 11\. Le téléphone de l'entrée sonne : une ou deux fois par partie, et Mamie va voir.
- 12\. Le carnet : l'écran de pause montre où en sont les deux sorties (planches, chaîne, clé, batterie, essence).

Idées 13 à 25, **proposées** dans le rapport de la nuit du 2 janvier (même numérotation, pas encore de réponse) :
- 13\. La partie se garde toute seule si le téléphone ferme le jeu. 14\. La poupée qui change de place quand on ne la regarde pas. 15\. La fenêtre et les draps (`etudes/sortie/`). Ce sont les trois que je conseille.
- 16\. Le défi : même maison pour les deux, le plus rapide gagne. 17\. Mamie range ce qu'on laisse ouvert, si elle le voit. 18\. Le journal : six pages cachées. 19\. De l'huile sur une porte qui grince. 20\. On voit les mains du joueur. 21\. Mamie change chaque jour.
- 22\. Un vrai miroir dans la salle de bain. 23\. Ses traces de pas mouillées les jours d'orage. 24\. Une petite aide la première minute. 25\. Des récompenses.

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
| `node tests/phone.mjs` | geste retour, téléphone droit, micro coupé, image perdue |
| `node tests/hidden.mjs` | combien de fois elle trouve le joueur caché |
| `node tests/walls.mjs` | rien ne répond à travers un mur |
| `node tests/deal.mjs` | tous les objets sont là, bien rangés, sur 300 parties |
| `node tests/tune.mjs` | la berceuse est juste et rare |
| `node tests/film.mjs car_` (puis `porte_`, `garde`) | les trois films se finissent bien |
| `python3 tools/check_dark.py`, `check_back.py` | pas de face noire, pas de surface à l'envers |
| `node tests/touch.mjs` | portes, tiroirs et voiture répondent sur toute leur surface |
| `python3 tools/check_gaps.py` | aucune fente entre les murs |
| `node tests/lost.mjs 8000 7` | aucun objet lancé ou posé n'est perdu |
| `node tests/solid.mjs` puis `python3 tools/check_solid.py` | le joueur ne traverse rien et ne se coince nulle part |
| `node tests/throw.mjs` | objets bien posés, lancer et casse des vases (`film` : photos) |
| `python3 tests/ears.py` | Mamie entend la voix, pas le son du jeu |
| `node tests/rules.mjs play` puis `end` | capture dans la voiture, pause, retour dans le jeu, images de fin |
| `node tests/flicker.mjs 0 4` (puis 1, 2, 3) | rien ne clignote (un bloc au-dessus de 120 est suspect) |
| `node tests/menu.mjs` | le menu ne tremble pas |
| `node tests/stare.mjs` | elle fixe l'armoire sans tricher |
| `node tests/power.mjs` | coupure de courant, pièges à désarmer |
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

- **Le dossier `work/` n'est pas dans le dépôt** (plusieurs Go). Changer les règles, Mamie, les écrans, les sons ou les cachettes ne le demande pas. Changer beaucoup les murs, les meubles ou la lumière demande de tout reconstruire : environ deux heures de calcul, étapes dans `README.md`.
- **Petites retouches de la maison sans `work/`** : `tools/patch.py` modifie directement la maison finie (`tools/wd.py` lit et écrit `world.json` et `world.bin`). Ajouter une étape `@step`, elle n'est faite qu'une fois (`again <nom>` pour recommencer). Il faut `numpy`, `embreex` pour `check_gaps.py`, `bpy` et `scipy` pour les étapes qui recalculent la lumière (`pip install`). Après une reconstruction complète, le relancer en dernier.
- Les cachettes sont écrites à deux endroits : `HIDES` dans `tools/layout.py` et `plan.hides` dans `game/data/world.json`. Garder les deux pareils.
- Angle de vue : 0 = nord (−z), direction = (−sin, −cos). Pour Mamie, direction = (+sin, +cos).
- La lumière et les ombres sont calculées d'avance. Ne pas ajouter de lumière qui bouge sans vérifier avec `tests/stable.mjs` et `tests/speed.mjs`.
- La branche `grande-maison` sur GitHub est déjà fusionnée. Elle ne sert plus et n'a pas pu être supprimée depuis la session.
