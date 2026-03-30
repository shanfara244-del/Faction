# CLAUDE.md — Urban Terror 4.3 Mapping Master Reference
> Référence technique complète pour mapper sur Urban Terror 4.3 avec NetRadiant et q3map2.
> Ce fichier est la mémoire de Claude Code. Il doit être consulté avant toute action de mapping.
> Des screenshots du jeu ou de l'éditeur peuvent être fournis en retour visuel — utilise-les pour diagnostiquer.
> Sources : urt-lounge.com/mapping, urbanterror.info (toutes les pages tutoriels), ws.q3df.org (tous les tutoriels), Q3Map2 Wikibook complet (BSP/VIS/Light/Entity keys), OpenArena wiki, Trello idTech3.

---

## 0. OUTILS DE BASE

| Outil | Rôle | Lien |
|-------|------|------|
| **NetRadiant-custom** | Éditeur de level (recommandé, activement maintenu) | https://garux.github.io/NRC/ |
| **q3map2_fs_20g** | Compilateur BSP version FrozenSand pour UrT | inclus avec UrT |
| **bspc** | Génère les .aas (navigation bots) | avec q3map2toolz |
| **q3map2toolz** | Interface graphique compiler + devmap | communauté |
| **bsp.exe** | Import/export des surface sounds | communauté |
| **7-Zip** | Créer/lire les .pk3 (= ZIP renommés) | 7-zip.org |
| **q3ase** | Éditeur de shaders avec live preview | q3ase_1.5.3.zip |
| **CNQ3** | Client pour édition live de shaders sans recompile | Trello idTech3 |

**Fichiers de configuration éditeur indispensables (par quak) :**
- Entity files + common shader/textures : https://github.com/quakish/quakommon
- Contient `urbanterror.def`, `common.shader`, `shaderlist.txt` prêts à l'emploi

**Config NetRadiant recommandée (deux réglages critiques) :**
- Preferences > Settings > Brush > "Always use caulk for new brushes" : COCHER
- Preferences > Clipper > "Clipper tool uses caulk" : COCHER
Ces deux options évitent d'oublier le caulk sur les faces cachées.

---

## 1. ARCHITECTURE DES FICHIERS

### Dossier de travail (copie locale d'UrT dédiée au mapping)
```
UrbanTerror43_mapping/
└── q3ut4/
    ├── maps/
    │   ├── ut4_MAPNAME.map        <- source éditeur
    │   ├── ut4_MAPNAME.bsp        <- compilé (généré par q3map2)
    │   ├── ut4_MAPNAME.aas        <- navigation bots (généré par bspc)
    │   ├── ut4_MAPNAME.surface    <- surface sounds (généré par bsp.exe -se)
    │   └── ut4_MAPNAME.tga        <- minimap auto-générée par UrT au 1er lancement
    ├── scripts/
    │   ├── shaderlist.txt         <- liste tous les .shader à charger
    │   ├── ut4_MAPNAME.shader     <- shaders custom de la map
    │   ├── ut4_MAPNAME.arena      <- apparition dans les menus
    │   └── urbanterror.def        <- définitions entités UrT pour Radiant
    ├── textures/
    │   └── ut4_MAPNAME/           <- textures custom (TGA ou JPG)
    ├── levelshots/
    │   └── ut4_MAPNAME.tga        <- 1024x1024 TGA pour le menu serveur
    ├── env/                       <- skyboxes (cubemaps 6 faces)
    ├── zpak000.pk3                <- assets UrT base (NE PAS MODIFIER)
    └── zpak000_assets.pk3         <- assets UrT base (NE PAS MODIFIER)
```

**Setup initial obligatoire :**
1. Extraire `zpak000.pk3` ET `zpak000_assets.pk3` dans le dossier de mapping
2. Supprimer les .pk3 de maps tierces du dossier (clutter)
3. Placer `shaderlist.txt` dans `scripts/`
4. Placer `urbanterror.def` dans `scripts/`

### Structure du .pk3 de distribution
```
ut4_MAPNAME.pk3  (= ZIP renommé)
├── maps/
│   ├── ut4_MAPNAME.bsp
│   ├── ut4_MAPNAME.aas
│   └── ut4_MAPNAME.tga        <- minimap (lancer devmap d'abord pour la générer)
├── scripts/
│   ├── ut4_MAPNAME.arena
│   └── ut4_MAPNAME.shader     <- si shaders custom
├── textures/
│   └── ut4_MAPNAME/           <- UNIQUEMENT les textures absentes des zpak
└── levelshots/
    └── ut4_MAPNAME.tga        <- 1024x1024 TGA
```

> **Règles absolues :**
> - .bsp = même nom que le .pk3, sans exception
> - Un seul .bsp par .pk3
> - Jamais de mini-pk3 pour patcher une texture d'un pk3 existant
> - Nommage bêta : ut4_MAPNAME_b1, ut4_MAPNAME_b2...
> - Ne jamais sortir deux versions avec le même nom

---

## 2. FICHIER .ARENA (OFFICIEL URT)

Permet à la map d'apparaître dans "Start Server" et les votes. Obligatoire.

**Chemin :** `q3ut4/scripts/ut4_MAPNAME.arena`

```
{
map        "ut4_MAPNAME"
longname   "Map Display Name"
type       "ut_ffa ut_team ut_survivor ut_follow ut_cah ut_ctf ut_bomb"
}
```

**Types disponibles** (n'inclure que les modes réellement supportés) :
| Type | Mode |
|------|------|
| ut_ffa | Free For All |
| ut_team | Team Deathmatch |
| ut_survivor | Team Survivor |
| ut_follow | Follow the Leader |
| ut_cah | Capture and Hold |
| ut_ctf | Capture the Flag |
| ut_bomb | Bomb Mode |

---

## 3. COMPILATEUR Q3MAP2 — RÉFÉRENCE COMPLÈTE

### Pipeline complet (ordre obligatoire : BSP -> VIS -> LIGHT -> Surface Sounds -> BSPC)

#### Étape 1 — BSP
```batch
q3map2_fs_20g.exe -v -meta -game quake3 -fs_basepath "C:\UrbanTerror43_mapping" -fs_game q3ut4 "C:\...\maps\ut4_MAPNAME.map"
```
**Flags BSP importants :**
| Flag | Effet |
|------|-------|
| `-meta` | **TOUJOURS.** Magie obligatoire pour toutes les fonctions avancées |
| `-v` | Verbose. Toujours activer |
| `-patchmeta` | Bake un LOD fixe dans les patchs courbes |
| `-skyfix` | Fix bug ATI/nVidia sur les skybox. Toujours utiliser |
| `-leaktest` | Arrête la compile si un leak est détecté |
| `-debugportals` | Dessine les portails en translucide dans le jeu (debug VIS) |
| `-onlyents` | Ne modifie que les entités du .bsp (très rapide, pour repositionner lights/spawns) |
| `-fulldetail` | Traite tous les detail brushes comme structural (debug) |
| `-nodetail` | Ne compile pas les detail brushes |
| `-np <1-179>` | Force phong shading globalement à l'angle spécifié |

#### Étape 2 — VIS
```batch
q3map2_fs_20g.exe -v -vis -game quake3 -fs_basepath "..." -fs_game q3ut4 "...ut4_MAPNAME.map"
```
**Flags VIS importants :**
| Flag | Effet |
|------|-------|
| `-saveprt` | Sauvegarde le fichier .prt (utile pour debug) |
| `-hint` | Remplace les hint brushes par des portails optimisés |
| `-merge` | Fusionne les surfaces similaires, améliore les FPS |
| `-fast` | Ne jamais utiliser en compile finale |

#### Étape 3 — LIGHT
```batch
q3map2_fs_20g.exe -v -light -fast -patchshadows -bounce 4 -samplesize 4 -samples 2 -game quake3 -fs_basepath "..." -fs_game q3ut4 "...ut4_MAPNAME.map"
```
**Tous les flags LIGHT :**
| Flag | Effet |
|------|-------|
| `-fast` | Enveloppes de lumière pour les area lights. Compile rapide, acceptable en final |
| `-fastbounce` | -fast uniquement pour les rebonds de radiosity |
| `-faster` | Mode debug uniquement, qualité catastrophique. Ne pas utiliser |
| `-patchshadows` | Ombres portées par les patchs courbes |
| `-bounce N` | N rebonds de radiosity. 4 = bon équilibre, 9 = qualité max |
| `-bouncescale N.N` | Multiplie l'intensité des lumières générées par la radiosity |
| `-bouncegrid` | Permet aux lumières rebondies d'affecter la lightgrid |
| `-samplesize N` | Résolution lightmap. 4 = très précis, 8 = bon, 16 = défaut. **Doit être dans BSP ET LIGHT** |
| `-samples N` | Anti-aliasing des ombres. 2 = bon, 3 = meilleur mais lent |
| `-super N` | Supersampling. Beaucoup plus lent que -samples. Utiliser -samples à la place |
| `-filter` | Blur gaussien sur lightmaps. **Incompatible avec -samples** |
| `-gamma N.N` | Rampe de couleur réaliste. Bon : 1.4-2.2. Désactiver r_overbrightbits ou utiliser -compensate |
| `-compensate N.N` | Compense l'overbright quand -gamma est utilisé. 4 pour Q3A |
| `-exposure N` | Luminosité globale. 255 = neutre. >255 = plus sombre, <255 = plus clair |
| `-radbump` | 4 passes de calcul (version fs_20g). Recommandé pour finales |
| `-shade` | Active le phong shading global |
| `-dirty` | Active l'ambient occlusion / dirtmapping. Zones fermées plus sombres |
| `-dirtdepth N` | Profondeur max de l'occlusion en unités (défaut 128) |
| `-dirtmode N` | 0 = Uniform (lisse), 1 = Noise (granuleux) |
| `-dirtscale N.N` | Intensité de l'effet dirtmap |
| `-dark` | Assombrit les coutures lightmap/brush. Léger effet occlusion |
| `-deluxe` | Génère des deluxemaps pour éclairage directionnel (engines avancés uniquement) |
| `-pointscale N.N` | Multiplie toutes les lumières ponctuelles (entités) |
| `-areascale N.N` | Multiplie toutes les lumières surfaciques (shader) |
| `-scale N.N` | Multiplie toutes les sources lumineuses |
| `-sky N.N` | Multiplie soleil/ciel uniquement |
| `-sunonly` | Calcule uniquement soleil/ciel |
| `-nogrid` | Désactive la lightgrid |
| `-lomem` | Réduit l'usage RAM (augmente le temps de compile) |
| `-nocollapse` | Désactive le collapse des lightmaps identiques (nécessaire pour lightstyles) |
| `-onlyents` | Ne met à jour que les entités dans le .bsp (très rapide) |

#### Étape 4 — Surface Sounds
```batch
cd q3ut4\maps
bsp.exe -se ut4_MAPNAME.bsp ut4_MAPNAME.surface
```
Éditer le fichier .surface (remplacer "none" par le type de surface), puis importer :
```batch
bsp.exe -si ut4_MAPNAME.bsp ut4_MAPNAME.surface
```
**Types de surface disponibles :**
`none` `linoleum` `aluminum` `mud` `brass` `pavement` `brick` `plank` `cardboard`
`plaster` `cement` `plastic` `ceramic` `tile` `rock` `clay` `rug` `copper` `sand`
`dirt` `softwood` `glass` `snow` `grass` `steel` `gravel` `stucco` `hardwood` `tin`
`ice` `titanium` `iron` `water`

> **Important :** Importer les surfaces AVANT de compiler le .aas avec bspc.

#### Étape 5 — BSPC (bots)
```batch
bspc.exe -forcesidesvisible -optimize -bsp2aas "C:\...\maps\ut4_MAPNAME.bsp"
```
- `-forcesidesvisible` : **obligatoire** quand `-meta` a été utilisé au BSP
- `-optimize` : optimise le fichier .aas
- Le .aas doit aller dans `maps/`

### Script batch officiel complet (NulL / FrozenSand)
```batch
@echo off
set map=ut4_MAPNAME
set GAME=C:\UrbanTerror43_mapping
set Q3MAP=%GAME%\utils\q3map2_fs_20g.exe
set BSPC=%GAME%\utils\bspc.exe

echo Compiling: %map%

start "BSP: %map%" /low /B /wait "%Q3MAP%" -meta -v -fs_basepath "%GAME%" -fs_game q3ut4 "%GAME%\q3ut4\maps\%map%.map"

start "VIS: %map%" /low /B /wait "%Q3MAP%" -vis -saveprt -v -fs_basepath "%GAME%" -fs_game q3ut4 "%GAME%\q3ut4\maps\%map%.bsp"

start "RAD: %map%" /low /B /wait "%Q3MAP%" -light -bounce 9 -fast -patchshadows -samples 2 -radbump -shade -v -fs_basepath "%GAME%" -fs_game q3ut4 "%GAME%\q3ut4\maps\%map%.bsp"

cd %GAME%\q3ut4\maps
bsp.exe -si %map%.bsp %map%.surface

start "BSPC: %map%" /low /B /wait "%BSPC%" -forcesidesvisible -optimize -bsp2aas "%GAME%\q3ut4\maps\%map%.bsp"

echo Done!
pause
```

### Compile test rapide
```batch
q3map2_fs_20g.exe -v -meta [BSP]
q3map2_fs_20g.exe -v -vis -fast [VIS]
q3map2_fs_20g.exe -v -light -fast -bounce 2 [LIGHT]
```

### Compiler avec région (zone partielle de la map)
File > Save Region dans Radiant -> génère un fichier region.map
Compiler le .region comme un .map normal, préfixer le nom map2 dans le batch.

---

## 4. TESTER LA MAP

```
/sv_pure 0
/devmap ut4_MAPNAME
```
La minimap .tga est auto-générée par UrT au 1er lancement en devmap.

**CVars utiles pour levelshots :**
```
cg_draw2D 0          Retire le HUD
cg_drawHands 0       Retire l'arme
fov 90               FOV propre pour screenshot
r_gamma 1            Gamma neutre
r_picmip 0           Textures haute qualité
r_simpleshaders 0    Active tous les effets du renderer
r_bloom 4            Bloom dosé
r_fancywater 1       Eau fancy si applicable
```
Screenshot : `/screenshot ut4_MAPNAME` (TGA, meilleure qualité que screenshotJPEG)

---

## 5. ENTITÉS URBAN TERROR — RÉFÉRENCE COMPLÈTE

### worldspawn (obligatoire, unique)
Racine de toute la géométrie statique. Clés q3map2 et UrT :

```
message          "Nom de la map"        Texte affiché à la connexion
ambient          5                      Lumière ambiante constante (DÉCONSEILLÉ)
_floodlight      R G B dist intens      Lumière douce globale. Ex: "1 1 1 512 64"
                                        dist=1024 outdoor, 512 indoor
globalfog        R G B density          Brume globale. Ex: ".25 .25 .25 0.0001"
lightdensity     1.3                    Multiplicateur luminosité textures (1.3 = légèrement +brillant)
_keepLights      1                      Garder entités light dans le BSP
lightgrid        64 64 64               Résolution grille lumière (si MAX_MAP_LIGHTGRID)
_cs              1                      Cast shadows (défaut 1 sur world)
```

> Note FrozenSand : `_floodlight` > `ambient`. Floodlight génère de vraies ombres douces.
> Tester in-game avec `/r_lightdensity 1.3` avant de recompiler.
> Tester globalfog avec `/r_fogdensity 0.0001 /r_fog_r .25 /r_fog_g .25 /r_fog_b .25`

---

### info_player_deathmatch / info_player_start (FFA)
```
classname    info_player_deathmatch
angle        180
```
- **Au moins un** info_player_start ou info_player_deathmatch est requis dans TOUT map, même en CTF, pour que la map se charge en jeu
- `angle` : 0=+Y(nord), 90=+X(est), 180=-Y(sud), 270=-X(ouest)
- Placer à l'écart des murs et des zones de combat

---

### info_ut_spawn (TDM / CTF / TS / FTL / CAH / BOMB)
```
classname    info_ut_spawn
team         "red"          ou "blue"
g_gametype   "3,7"          liste séparée par virgules
angle        180
group        "main"         optionnel — groupes Bomb mode / TS
```

**Codes g_gametype :**
| Code | Mode |
|------|------|
| 0 | Free For All |
| 3 | Team Deathmatch |
| 4 | Team Survivor |
| 5 | Follow The Leader |
| 6 | Capture & Hold |
| 7 | Capture The Flag |
| 8 | Bomb & Defuse |

**Règles officielles (NulL) :**
- Minimum **16 spawn points par équipe** en CTF
- Espacer d'au moins **16 unités** entre chaque spawn
- Construire un spawn, configurer toutes les clés, puis cloner pour les 15 suivants
- **TS** : chaque groupe doit avoir un `group` unique (pas partagé entre équipes). Le jeu sélectionne les deux groupes les plus éloignés
- **Bomb** : utiliser `group` pour définir les différents ensembles de spawns par site
- Pointer le joueur vers la sortie ou l'ennemi avec `angle`
- Ne pas serrer les spawns en grille 4x4 de 16u : les joueurs se bloquent
- Spawns CTF/TDM : répartir sur une grande zone, plusieurs sorties

---

### team_CTF_redflag / team_CTF_blueflag
```
classname    team_CTF_redflag
angle        180
```
```
classname    team_CTF_blueflag
angle        0
```
- Sur le sol, dans la base de chaque équipe
- Remplir toute la spawn room de brushes `nodrop` (floor to ceiling) pour empêcher le flag drop

---

### light
```
classname    light
origin       x y z
light        300            intensité (défaut 300)
_color       R G B          couleur normalisée (ex: "1 0.5 0" = orange)
radius       200            rayon en unités
_sun         1              transforme en lumière directionnelle solaire
fade         0.1            taux d'atténuation (avec linear)
linear       1              atténuation linéaire au lieu de quadratique
_extradist   N              distance extra depuis l'origine (évite les hotspots/overburn)
```
> Technique "Painting with Lights" (FrozenSand) : pas de sun/ambient/minlight. Uniquement des entités light de faible valeur avec `fade .1` et `linear`, en couleurs subtiles différentes par zone. Ajouter des modèles lumineux (torches, néons) pour expliquer la source de lumière.

---

### func_door (porte coulissante)
```
classname        func_door
angle            90             direction d'ouverture
speed            500            vitesse (élevée pour spawn doors)
wait             -1             -1 = reste ouverte, N = secondes avant refermeture
lip              4              unités restant visibles après ouverture
targetname       "door1"        pour liaison avec trigger
dmg              0              dégâts si joueur coincé (défaut 4)
health           0              0 = non destructible, sinon tirer dessus pour ouvrir
spawnflags       1              start_open = spawne ouverte
CloseWhenIdle    1              [Spawn door CTF] ferme dès que personne dans le trigger
trigger_only     1              [Spawn door CTF] ne s'ouvre QUE par trigger, pas +use
```

**Spawn doors CTF (clés obligatoires) :**
- `CloseWhenIdle 1` : ferme dès que le joueur quitte le trigger
- `trigger_only 1` : empêche ouverture manuelle par +use
- `wait 0.25` : temps avant refermeture très court
- Mouvement latéral préférable (moins de distance = moins de risque de blocage)
- Jamais vers le bas (joueurs trébuchent)
- `speed 500+`
- 2+ sorties par spawn room
- Si porte épaisse : étendre le trigger_multiple dans la porte

---

### trigger_multiple (déclencheur spawn door)
```
classname    trigger_multiple
target       "door1"
wait         0.25             même valeur que le wait de la porte
only         "red"            ou "blue" — seule cette équipe peut déclencher
```
- Placer **uniquement côté intérieur** de la spawn room (sortie uniquement)

---

### func_rotating_door (porte pivotante)
```
classname        func_rotating_door
direction        1              1=sens horaire, -1=sens antihoraire
wait             0              0=reste ouverte, N=secondes avant refermeture
trigger_only     1              ouvrable uniquement par trigger/button
pos1             "sound.wav"    son au début du mouvement
pos2             "sound.wav"    son à l'arrêt
noise            "sound.wav"    son en boucle pendant le mouvement
gamemode_open    "0,7"          gametypes où la porte est verrouillée ouverte
gamemode_shut    "3,4"          gametypes où la porte est verrouillée fermée
only             "red"          équipe autorisée (CTF)
```
**Création :**
1. Créer le brush de porte (56u large, 92u haut, 4-8u d'épaisseur)
2. Créer un brush hinge : 16x16u, aussi haut que la porte, texture `common/origin`
3. Placer le brush origin là où seraient les gonds (le pivot)
4. Sélectionner les deux brushes -> func_rotating_door
> Ne jamais utiliser la clé `speed` sur func_rotating_door (comportement imprévisible).
> La porte s'ouvre toujours en s'éloignant du joueur sauf si `direction` est forcé.

---

### trigger_hurt
```
classname    trigger_hurt
dmg          50
```

---

### func_breakable (objets destructibles)
```
classname    func_breakable
health       1-11         résistance (1=fragile, 11=solide)
type         0            matériau (voir table)
shards       1-32         nombre de fragments
bombable     N            taille explosion si cassé par bombe (1=none, 255=grosse)
```
**Types de matériau :**
| Type | Matériau | Condition de casse |
|------|----------|--------------------|
| 0 (défaut) | Verre | Normal |
| 1 | Bois | Normal |
| 2 | Céramique | Normal |
| 3 | Plastique | Normal |
| 4 | Métal | Normal |
| 5 | Métal | Explosifs seulement |
| 6 | Métal | HK69 uniquement |
| 7 | Pierre | Explosifs seulement |
| 8 | Pierre | HK69 uniquement |
| 9 | Bois | Explosifs seulement |
| 10 | Bois | HK69 uniquement |

**Notes :**
- Texture face visible : utiliser `ut_turnpike/glass_clear` ou équivalent + `common/weapclip` sur les autres faces
- Health < 10 : s'affaiblit au contact prolongé (toit effondrable en ~health secondes)
- Verre face au void = leak. Toujours sceller
- Modèles peuvent être breakables (voir Binding Models to Entities)
- `break_axis 4` : casse quand on marche dessus (pour vitres inclinées/skylights)

---

### func_wall (mur conditionnel par gametype)
Mur qui apparaît/disparaît selon le gametype.
```
classname    func_wall
spawnflags   1        (activer)
```
Contrôler avec `gamemode_open` / `gamemode_shut`.

---

### misc_model (modèle 3D statique)
```
classname        misc_model
model            "models/mapobjects/pipe/pipe01.md3"
angle            0
modelscale       1.0
_castShadows     1
_receiveShadows  1
spawnflags       1    cast shadows
                 2    autoclipping (déconseillé sur petits modèles denses)
                 4    forcemeta / lightmapping
                 5    1+4
                 6    2+4
                 7    1+2+4
```
- Modèles "bakés" dans le BSP -> pas d'inclusion dans le pk3
- **Textures et shaders DOIVENT être dans le pk3**
- Pour collision : ajouter brushes `clip` manuellement (plus précis que autoclipping)
- Placer à l'origine du monde si exporté depuis 3dsMax/ASE (toute la géo est relative à l'origine)
- Pour attacher un misc_model à un func_* : donner une clé `target` au misc_model = valeur de `targetname` du func_*

**Workflow 3dsMax -> ASE -> Radiant :**
1. Compiler le .map en BSP (-meta, pas de VIS ni LIGHT)
2. Convertir en ASE : `q3map2 -convert ut4_MAPNAME.bsp`
3. Importer dans 3dsMax (ASE importer requis)
4. Modeler au-dessus de la géo importée. Nommer les nouveaux objets avec préfixe `ase_`
5. Export Selected en ASE dans `q3ut4/models/`
6. Placer `misc_model` à l'**origine du monde** dans Radiant
7. Clipper avec playerclip (simple/axial) et weapclip (précis, jamais en dehors du modèle)

---

### func_rotating (objet rotatif continu)
```
classname    func_rotating
speed        30           degrés/seconde
spawnflags   1            1 = démarre immédiatement
```

---

### ut_mrsentry (tourelle anti-intrusion spawn room CTF)
```
classname    ut_mrsentry
gametype     "7"          gametypes actifs (format "0123")
team         "red"        équipe propriétaire
angle        180          direction de surveillance (vers les spawn doors)
```
- Garder les ennemis hors de la spawn room
- Tuer les porteurs de flag qui se cachent dans leur spawn
- Ne pas placer où il peut virer vers le champ de bataille

---

### target_speaker (son ambiant)
```
classname    target_speaker
noise        "sound/ambience/hum1.wav"
spawnflags   1              1=loop, 8=activé par trigger
volume       0.5
```

---

### cubemap_probe (spécular/normal maps — UrT 4.3)
```
classname    cubemap_probe
```
Point entity sans clés. Placer à hauteur de tête au centre des zones.
Requis pour la Fancy Water et les effets specular/bump.
Définition dans urbanterror.def :
```
//====================
// Cube Map Probe
//====================
/*QUAKED cubemap_probe (1.0 0.5 0.8)(-8 -8 -8) (8 8 8)
Location of camera for cube map for specular mapping.
Place at head height in the centre of an area. No keys.*/
```

---

### Entités Q3Map2 spécifiques (clés d'entités)
| Clé | Valeur | Entité | Effet |
|-----|--------|--------|-------|
| `_lightmapscale` | 0.25 | func_group | 4x plus de détail lightmap que 1.0 |
| `_cs` ou `_castshadows` | 0/1/N | toute entité | 0=pas d'ombre, 1=ombre sur world, N>1=ombre sur entités avec _rs=N |
| `_rs` ou `_receiveshadows` | 0/1/N | toute entité | 0=pas d'ombre reçue, 1=ombres world |
| `_celshader` | "textures/cel" | toute entité | Cel shader (sans "textures/" prefix) |
| `_keepLights` | 1 | worldspawn | Garde les entités light dans le BSP |
| `_indexmap` | "indexmap.pcx" | func_group | Guide le mapping des shaders sur terrain |
| `_layers` | N | func_group | Nombre de shaders uniques dans un terrain metashader |
| `_shader` | "chemin/shader" | func_group | Metashader pour terrain |
| `_targetname` | "nom" | misc_model | Attache le modèle à un func_* de même targetname |

---

## 6. TEXTURES COMMUNES

Chemin : `textures/common/` (dans zpak000.pk3)
Chemin UrT spécifique : `textures/urban_terror/`

| Texture | Effet | Usage |
|---------|-------|-------|
| `caulk` | Invisible, non-rendu, solide | Toutes faces cachées — règle n°1 |
| `clip` | Invisible, solide joueurs | Bloquer sans surface visible |
| `nodraw` | Invisible, non-solide | Volumes décoratifs |
| `hint` | Guide VIS | Diviser zones de visibilité |
| `skip` | Ignoré par VIS | Faces d'un hint brush non utiles |
| `nodrop` | Invisible, non-solide | Empêcher drop d'objets/flags |
| `trigger` | Visible éditeur | Zone de déclenchement |
| `slick` | Sol glissant | Surfaces lisses |
| `botclip` | Bloque bots | Zones interdites aux bots |
| `weapclip` | Bloque projectiles | Fenêtres à sens unique, clips modèles |
| `urban_terror/ladderclip` | Échelle UrT | Entourer tout objet grimpable |
| `mirror` | Miroir | Face unique + misc_portal_surface devant |

**Règle n°1 :** Toute face non visible par le joueur = `caulk`.
Sans caulk sur un brush devenu detail, les faces cachées sont quand même rendues.

---

## 7. STRUCTURAL VS DETAIL — GUIDE COMPLET

### Structural (défaut)
- Divise l'espace BSP en feuilles/noeuds
- Participe au calcul VIS (occlusion)
- Toute géo qui TOUCHE le void doit rester structural (sinon leak)
- Utiliser pour : murs porteurs, sols, plafonds, tout ce qui ferme des zones

### Detail (Ctrl+M)
- Ne divise pas le BSP
- Ignoré par VIS -> ne crée pas de portails
- Réduit drastiquement le temps de compile et améliore les FPS
- Les faces cachées d'un detail brush SONT rendues si pas caulkées -> caulker impérativement
- Utiliser pour : tout ce qui est décoratif, escaliers, petits objets, arches, colonnes

### Workflow optimal (ws.q3df.org + NulL)
1. Construire la structure de base en structural (scelle la map)
2. Ajouter les détails -> les marquer detail immédiatement (Ctrl+M)
3. Sur chaque brush detail : caulk sur toutes les faces non visibles
4. Grouper les details liés avec func_group pour sélection facile (Ctrl+Alt+Clic)

### Technique 45 degrés (room optimisée — uZu/ws.q3df.org)
Au lieu d'assembler des brushes perpendiculaires (faces qui se touchent = faces cachées non caulkées automatiquement), clipper chaque brush à 45° sur les angles :
- Sélectionner l'outil Clipper (X)
- Dans la vue YZ : clic sur le coin bas éloigné, puis 45° (offset 4u pour un brush de 32u)
- Faire les 4 côtés, puis dupliquer et retourner (Space + Y-axis Flip) pour le plafond
- Résultat : toutes les faces visibles sont exposées, zero face cachée non caulkée

### Area portals (optimisation doors)
Brush textured `areaportal` placé dans une porte fermée.
Le moteur ne rend plus rien derrière la porte fermée.
Conditions : les brushes autour de l'areaportal doivent être **structural**.
La porte ne doit pas être transparente (pas de verre).

---

## 8. HINT BRUSHES — GUIDE COMPLET

### Principe
Les hint brushes guident manuellement le calcul VIS en forçant des portails à des endroits précis. Sans hints, le compilateur peut créer des portails sous-optimaux.

### Construction
1. Créer un brush qui traverse toute l'ouverture (porte, couloir, coin)
2. Appliquer `textures/common/hint` sur la face utile (celle qui coupe la zone)
3. Appliquer `textures/common/skip` sur TOUTES les autres faces
4. Marquer le brush comme **structural** (les detail hints sont ignorés)

### Où les placer
- Entrées et sorties de couloirs
- Devant les portes importantes
- Aux coins de grandes zones ouvertes
- Entre des zones visuellement séparées mais sans mur

### Effet
- Réduit drastiquement MAX_VISIBILITY_EXCEEDED
- Améliore les FPS en limitant ce qui est rendu
- Réduit le temps de compile VIS

> Reference complète : http://tremmapping.pbworks.com/w/page/22453205/Understanding%20Vis%20and%20Hint%20Brushes
> Video quak : https://www.youtube.com/watch?v=ASMw1w_A0SM

---

## 9. PATCHS ET COURBES

### Types de patchs (menu Curve)
| Type | Usage |
|------|-------|
| Cylinder | Cylindre. Sélectionner vertices (V) pour déformer |
| End cap | Bout de cylindre. Souvent utilisé avec jump pads |
| Bevel | Coin biseauté |
| Cone | Cône |
| Simple Patch Mesh | Forme libre. Plus la valeur est haute, plus c'est complexe |

### Raccourcis patchs
| Action | Raccourci |
|--------|-----------|
| Simple patch mesh | Shift+P |
| Patch properties | Shift+S |
| Cap selection | Shift+C |
| Invert patch | Shift+I |
| Surface inspector | S |
| Aligner texture sur patch | Touche milieu souris sur face de brush |

### Texturing des caps
- Caps : appuyer sur le bouton "CAP" dans le Surface Inspector (parfois 2x)
- Autres patchs : bouton "Natural"
- Les patchs se comportent comme des detail brushes (ne scellent pas la map)
- Toujours mettre des brushes structural derrière les patchs de murs

### Corners arrondis
Utiliser des bevels avec texture `common/caulk` pour arrondir les coins et éviter que les joueurs se coincent.

---

## 10. LIQUIDES (EAU, LAVE, SLIME)

### Créer un plan d'eau
1. Créer un brush, légèrement en dessous du niveau souhaité
2. Texturer avec `liquids/clear_ripple1` (eau) ou texture de lave
3. Si deux brushes d'eau adjacents : appliquer `nodraw` sur la face partagée pour éviter la ligne noire

### Procédure pour deux brushes d'eau adjacents
1. Masquer le premier brush (H)
2. Sur le second, sélectionner la face visible (Shift+Ctrl+Clic)
3. Appliquer `nodraw`
4. Démasquer (Shift+H) et répéter pour le premier

La lave blesse automatiquement le joueur au contact.
Le slime aussi.

---

## 11. MIROIRS

1. Créer un brush
2. Sélectionner une seule face (Shift+Ctrl+Clic dans vue 3D)
3. Appliquer `textures/common/mirror`
4. Placer une entité `misc_portal_surface` juste devant la face miroir

**Important :** Ne jamais mettre deux miroirs face à face (HOM effect = Hall of Mirrors).

---

## 12. TÉLÉPORTEURS

1. Créer une plateforme de destination
2. Placer le modèle de téléporteur : misc_model -> mapobjects/teleporter/
3. Créer un brush trigger de même taille que l'intérieur du téléporteur
4. Convertir en `trigger_teleport`
5. Placer `misc_teleporter_dest` ou `target_position` sur la destination
6. Sélectionner d'abord le trigger, puis la destination, puis Ctrl+K pour lier
7. Ajouter des brushes `weapclip` autour du modèle (bloque joueurs ET projectiles)

**Notes :**
- Quake ajoute 1 unité de hauteur au spawn du téléporteur
- Plusieurs destinations avec le même nom = destination aléatoire

---

## 13. SYSTÈME DE SHADERS — RÉFÉRENCE COMPLÈTE

### Emplacement
- Fichier : `q3ut4/scripts/ut4_MAPNAME.shader`
- Déclaré dans : `q3ut4/scripts/shaderlist.txt` (nom sans .shader)

> Le moteur charge automatiquement tout fichier `.shader` dans `scripts/`.
> Le shader par défaut du moteur pour une texture sans shader est :
> ```
> textures/exemple/texture { { map $lightmap rgbGen identity } { map textures/exemple/texture.tga blendFunc GL_DST_COLOR GL_ZERO } }
> ```

### Structure de base
```glsl
textures/ut4_MAPNAME/NOM_TEXTURE
{
    nopicmip                           // Force résolution max (bon pour néons, signes)
    surfaceparm nolightmap             // Pas de lightmap
    {
        map textures/ut4_MAPNAME/NOM_TEXTURE.tga
        blendfunc add
        rgbGen const ( R G B )
        tcMod scroll U V
    }
    {
        map $lightmap
        blendfunc filter
    }
}
```

### Surfaceparms (propriétés physiques)
```
noimpact        Pas d'impact de balles
nolightmap      Pas de lightmap
nonsolid        Non-solide
nomarks         Pas de traces de balles
nodamage        Pas de dégâts de chute
water           Comportement eau
slick           Glissant
ladder          Comportement échelle
fog             Zone de brouillard
sky             Ciel/skybox
```

### Directives de rendu globales
```
cull disable        Double face (visible des deux côtés)
nopicmip            Force résolution max
sort additive       Ordre de rendu pour les transparences
polygonOffset       Décalage (évite z-fighting sur surfaces coplanaires)
deformVertexes wave ...   Déformation géométrique animée
```

### Stages (couches de texture)
```glsl
{
    map textures/chemin/texture.tga    // Texture principale
    map $lightmap                      // Référence lightmap
    map $whiteimage                    // Blanc pur
    blendfunc add                      // Addition (lueurs, néons)
    blendfunc blend                    // Alpha blending (transparence)
    blendfunc filter                   // Multiplication (lightmap)
    blendFunc GL_DST_COLOR GL_ZERO     // Default engine (lightmapping standard)
    rgbGen const ( R G B )             // Couleur constante normalisée
    rgbGen identity                    // Blanc (1 1 1)
    rgbGen vertex                      // Couleur par vertex
    alphaGen vertex
    tcMod scroll U V                   // Défilement U V unités/seconde
    tcMod scale S T                    // Échelle de la texture
    tcMod rotate DEG                   // Rotation (degrés/seconde)
    tcMod transform A B C D S T        // Transformation matricielle
    depthWrite
    animMap FPS frame1 frame2 ...      // Animation de texture
}
```

### Shader émissif (lumière surfacique q3map2)
```glsl
textures/ut4_MAPNAME/light_surface
{
    q3map_surfacelight 800
    q3map_lightimage textures/ut4_MAPNAME/light_surface.tga
    nopicmip
    {
        map textures/ut4_MAPNAME/light_surface.tga
        blendfunc add
        rgbGen const ( R G B )
    }
}
```

### Phong shading (adoucit les angles sur brushes)
```glsl
textures/ut4_MAPNAME/mur
{
    q3map_nonplanar
    q3map_shadeangle 90
    {
        map textures/ut4_MAPNAME/mur.tga
        blendFunc GL_DST_COLOR GL_ZERO
    }
    {
        map $lightmap
        blendfunc filter
    }
}
```

### Shader skybox complet
```glsl
textures/ut4_MAPNAME/sky
{
    surfaceparm sky
    surfaceparm noimpact
    surfaceparm nomarks
    q3map_sunExt R G B intensity azimuth elevation devAngle devSamples
    // ex: q3map_sunExt 1.0 0.9 0.8 200 45 270 3 16
    q3map_skylight 100 4
    // intensité samples
    skyparms env/ut4_MAPNAME/sky - -
}
```

### _skybox entity (portal sky)
Permet une skybox avec ombres et effets. Créer une petite boîte séparée de la map principale, y placer l'entité `_skybox`.
- Clé `_scale` : 64-256 (facteur de mise à l'échelle de la skybox)
- Pas de patchs dans la skybox sans `-patchmeta`
- La skybox et la map principale doivent être hermétiquement séparées (pas de leak)

---

## 14. ÉCLAIRAGE — TECHNIQUES AVANCÉES

### _floodlight vs ambient vs radiosity
- `ambient` : horrible. Éclaire tout uniformément, ignore profondeur et ombres. À éviter.
- `_floodlight` : fake ambient occlusion. Zones fermées plus sombres, zones ouvertes plus claires. Préférer.
- `-bounce N` : simule rebonds de lumière depuis les surfaces éclairées. Recommandé.
- Certaines maps conviennent mieux à `-bounce` (Casa), d'autres à `_floodlight` (Thingley).

### Overburned pixels (_extradist)
Clé d'entité `light` qui ajoute une distance fictive entre l'origine du rayon et la surface.
```
classname    light
light        500
_extradist   50            ~10% de la valeur light est un bon point de départ
```
Permet d'avoir une lumière intense près d'un mur sans "brûler" la surface.
Ne fonctionne pas sur les shader lights.

### -bouncescale (indirection lumière forte)
```batch
q3map2 -light -bounce 4 -bouncescale 2.5 ...
```
Multiplie l'intensité des lumières générées par la radiosity. Crée une lumière indirecte forte et du color bleeding prononcé. Risque d'overbright -> utiliser `-compensate` et `-gamma` pour corriger.

### Compile test vs finale (communauté UrT)
Pour tester : `-light -fast -bounce 2`
Pour finale : `-light -fast -patchshadows -bounce 4 -samplesize 4 -samples 2 -radbump`
Si utilisé `-fast` depuis le début, le garder en finale (les valeurs surfacelight sont calibrées dessus).

---

## 15. LEVELSHOT

1. CVars : `cg_draw2D 0` `cg_drawHands 0` `fov 90` `r_gamma 1` `r_picmip 0`
2. Prendre en TGA : `/screenshot ut4_MAPNAME`
3. Dans Photoshop : utiliser le template UrT (téléchargeable sur urbanterror.info)
4. Remplacer le fond, changer le texte en nom de la map
5. Redimensionner à **1024x1024** (standard actuel, 512 est dépassé)
6. Sauvegarder en `ut4_MAPNAME.tga` dans `q3ut4/levelshots/`
7. Le fichier fait ~3 Mo mais compresse très bien dans le pk3 (2/3 sont du noir)

---

## 16. LIMITES DU MOTEUR IDTECH3

| Erreur | Cause | Solution |
|--------|-------|----------|
| `MAX_MAP_DRAW_SURFS` | Trop de surfaces | Plus de caulk, fusionner brushes, plus de detail |
| `MAX_MAP_LIGHTGRID` | Trop de lights ou trop de volume | `lightgrid "64 64 64"` dans worldspawn |
| `MAX_MAP_LIGHTING exceeded` | Trop de surface lightmappée | Réduire les surfaces, plus de caulk |
| `MAX_VISIBILITY_EXCEEDED` | VIS trop complexe | Plus de hint brushes, plus de detail brushes |
| `MAX_SURFACE_VERTS` | Trop de patchs/courbes | Réduire les patchs |
| `MatchToken("(") failed` | Erreur shader | Vérifier les accolades du shader |
| `tesssize 1` dans shader | Tile des milliers de fois | Changer tesssize à 128 ou plus |

---

## 17. DIAGNOSTIC ERREURS COMMUNES

### Leak
**Symptôme** : pas de .prt, message "leaked", compile BSP s'arrête
**Fix** : File > Load Point File dans Radiant -> fil rouge vers la fuite
**Causes typiques** : brush mal fermé, entité dans le void, skybox non scellée, patch mesh sans brushes derrière
**Astuce** : Ctrl+D (masquer detail) + Ctrl+P (masquer patchs) pour isoler la fuite

### Textures roses/noires à damier
**Cause** : shader/texture non trouvé
**Fix** : vérifier chemin, inclusion dans pk3, dans shaderlist.txt

### Shader actif mais effet absent en jeu
**Fix** : nom du fichier shader absent de shaderlist.txt

### Lumières trop sombres/claires
**Fix** : ajuster `light`, `-exposure` au compilateur, `lightdensity` worldspawn

### Overburned pixels (taches blanches brûlées)
**Fix** : clé `_extradist` sur l'entité light (ex: `_extradist 50`)
Ref : https://openarena.fandom.com/wiki/Fixing_overburned_pixels

### Bots immobiles
**Fix** : recompiler bspc avec `-forcesidesvisible`

### Map invisible dans le menu serveur
**Fix** : vérifier `scripts/ut4_MAPNAME.arena`

### Minimap verte en jeu
**Fix** : lancer en devmap -> UrT génère `maps/ut4_MAPNAME.tga` -> inclure dans pk3

### Modèle entièrement noir (unlit)
**Fix** : ajouter le switch `-rename` au BSP : `q3map2 -rename ...`

### T-junction errors sur modèle ASE
**Cause** : vertex supplémentaire sur une arête existante lors de la construction dans Max
**Fix** : s'assurer que les nouveaux polygones ne créent pas de T-junctions avec la géo adjacente

### Bots en .aas corrompus
**Cause** : surfaces importées après la compile .aas
**Fix** : toujours importer les surface sounds AVANT de compiler le .aas

---

## 18. RACCOURCIS NETRADIANT COMPLETS

| Action | Raccourci |
|--------|-----------|
| Copier/coller sélection | Espace |
| Ouvrir Entity List | N |
| Surface Inspector | S |
| Patch Properties | Shift+S |
| Lier entités | Ctrl+K |
| Mode vertex | V |
| Clipper | X |
| Simple Patch Mesh | Shift+P |
| Cap patch | Shift+C |
| Invert patch | Shift+I |
| Grille plus fine | [ |
| Grille plus grossière | ] |
| Toggle structural/detail | Ctrl+M |
| Sélectionner face | Ctrl+Shift+Clic |
| CSG Subtract | Ctrl+Alt+U |
| Vue caméra | F |
| Rotate | R |
| Scale | E |
| Masquer sélection | H |
| Démasquer tout | Shift+H |
| Masquer detail brushes | Ctrl+D |
| Masquer patchs | Ctrl+P |
| Sélectionner groupe func | Ctrl+Alt+Clic |
| Aligner texture (patch) | Clic milieu souris sur face brush |

---

## 19. DESIGN CTF — BEST PRACTICES UrT

### Symétrie
- Maps CTF = strictement symétriques (rouge = miroir bleu)
- Décor cosmétique peut varier (couleurs, panneaux)

### Spawn rooms (NulL/FrozenSand)
- Spawn doors : func_rotating_door ou func_door latérale (speed 500+)
- Minimum **2 sorties** (anti spawn-camp)
- `nodrop` brushes floor-to-ceiling (toute la spawn room)
- `ut_mrsentry` pointé vers les sorties
- `trigger_only 1` + `CloseWhenIdle 1` sur les spawn doors
- `only "red"` / `only "blue"` sur les triggers
- Références : ut4_docks, ut4_mandolin, ut4_elgin, ut4_harbortown, ut4_prague, ut4_sanc

### Flow
- 3 routes principales : haute / centrale / basse
- Largeur couloir minimale : **128 unités**
- Hauteur minimale : **128 unités**
- Cover tous les ~256 unités

### Dimensions joueur UrT
| | Unités |
|-|--------|
| Hauteur debout | ~56 |
| Hauteur accroupi | ~32 |
| Largeur | ~32 |
| Saut normal | ~64 |
| Saut boost max | ~100 |
| Sprint | ~480 ups |

### Mouvements UrT (impacte le level design)
- **Walljump** : rebondir sur les murs -> anticiper les raccourcis non voulus
- **Power slide** : sprint + accroupi -> couloirs avec espace pour accélérer
- **Ledge grab** : s'accrocher aux rebords -> tout rebord accessible peut être grimpé

---

## 20. PACKS DE TEXTURES & RESSOURCES (urt-lounge.com/mapping)

### Packs Simonoc (qualité pro, idTech3)
| Pack | Thème | Taille |
|------|-------|--------|
| tp-egypt0.zip | Égypte | 13-29 Mo |
| tp-indust_base1.zip | Industriel base | 207 Mo |
| tp-indust_blue/green/orange1.zip | Industriel coloré | 33-36 Mo chacun |
| tp-indust_source1.zip | Sources industrielles | 325 Mo |
| tp-medieval1.zip | Médiéval | 11 Mo |
| tp-palace1.zip | Palais | 30 Mo |
| tp-tech10.zip | Tech/Sci-fi | 11-22 Mo |
| tp-terrain1.zip | Terrain | 9 Mo |

### Autres packs texture
- **Hourences** : http://www.hourences.com/texturespage/
- **trak6-7** : trak6-7.zip (29 Mo)
- **track packs** : https://arrrgh.fr/mapping/textures/trak/
- **lunaran** : https://arrrgh.fr/mapping/textures/lunaran/
- **makkon** : https://drive.google.com/drive/folders/1XiL3Sxi1GCUuLueVl16xZpH96GJFW8m3
- **285 sci-fi** : https://www.deviantart.com/llexandro/gallery/54632558/sci-fi-textures
- **sci-fi pk02** : pk02_tga.zip (102 Mo)
- **evillair** : evillair.zip (101 Mo)
- **hipshot** : hipshot.zip (40 Mo)
- **arctic** : arctic.pk3 (10 Mo)

### Sites de textures
- https://architextures.org/ — génération à la volée avec preview
- https://polyhaven.com/textures
- https://texture.ninja/
- https://www.textures.com/library

### Skyboxes
- **Ultimate skybox pack (3700+ skies avec shaders)** : https://trello.com/c/5xdj4FkI/487-ultimate-skybox-pack-3700-skies-with-shaders
- **Q3 skybox collection (250+)** : q3sky.zip (466 Mo)
- **makkon skyboxes** : makkon_skyboxes.zip (101 Mo)
- **49 skyboxes by Kell** : skies-kothic.zip (79 Mo)
- **30 space skyboxes** : env-osirion-r02.zip (29 Mo)
- **Générateur skybox spatiale** : https://tools.wwwtyro.net/space-3d/index.html
- **AI skybox (prompts)** : https://skybox.blockadelabs.com/
- **Convertisseur panorama -> 6 faces** : https://pragmar.com/qbit/

### Modèles 3D
- **Blackrayne models** : 00_700_blackrayne_models.pk3 (113 Mo)
- **Models from various games** : https://www.models-resource.com/
- **Models from ET** : https://web.archive.org/web/20201008131413/https://sites.google.com/site/devilsrighthandetmapping/prefabs
- **Sunny env pack** : Environment_Pack.zip (35 Mo)

---

## 21. TUTORIELS ET RÉFÉRENCES

### Vidéos quak (UrT mapping)
| Sujet | Lien |
|-------|------|
| Helper brushes / hint | https://www.youtube.com/watch?v=ASMw1w_A0SM |
| Overbounces | https://www.youtube.com/watch?v=pQ4ZwXq1_us |
| Nouveaux setups OB | https://www.youtube.com/watch?v=YRQyTE6qRsk |
| Doors et pushers | https://www.youtube.com/watch?v=TmrdJTQbjHg |
| Terrain (part 1) | https://www.youtube.com/watch?v=plJ9xmy24C8 |
| Terrain (part 2) | https://www.youtube.com/watch?v=nEvf74nq3j4 |

### Sites de référence
- **Trello idTech3 mapping** (ressource centrale) : https://trello.com/b/zJp4pE3m/id-tech-3-mapping
- **ws.q3df.org** (tous les tutoriels Radiant) : https://ws.q3df.org/level_design/editors/
- **Simonoc articles** (archivé) : https://web.archive.org/web/20120727082139/http://www.simonoc.com/pages/articles.htm
- **Vis et Hint Brushes** : http://tremmapping.pbworks.com/w/page/22453205/Understanding%20Vis%20and%20Hint%20Brushes
- **Floodlight et radiosity** : https://openarena.fandom.com/wiki/Fake_indirect_lighting
- **Fixing overburned pixels** : https://openarena.fandom.com/wiki/Fixing_overburned_pixels
- **Q3Map2 Wikibook** : https://en.wikibooks.org/wiki/Q3Map2
- **Q3Map2 BSP flags** : https://en.wikibooks.org/wiki/Q3Map2/BSP
- **Q3Map2 Light flags** : https://en.wikibooks.org/wiki/Q3Map2/Light
- **Q3Map2 Entity keys** : https://en.wikibooks.org/wiki/Q3Map2/Entity_keys
- **UrT official tutorials** : https://www.urbanterror.info/support/tutorials/leveldesign/
- **NetRadiant-custom** : https://garux.github.io/NRC/
- **Entity files quak** : https://github.com/quakish/quakommon
- **OpenArena mapping wiki** : https://openarena.fandom.com/wiki/Mapping_resources_%26_tutorials

### Sources de maps (apprendre par décompilation)
- **Mystic Gemini** (Simonoc) : mg_soc_map.rar (28 Mo)
- **Pyramid of the Magician** (Simonoc) : pom_soc_map.rar (25 Mo)
- **Focal point** (Simonoc) : focal_soc_map.rar (9 Mo)
- **Maps ie7** : https://github.com/ephemerant/urt-maps/
- Décompiler : `q3map2 -convert -format map mapname.bsp` -> mapname_c.map

### Archives de maps
- https://sebsauvage.net/q3ut4/ (2225 maps + screenshots)
- https://c0ffee.moe/q3ut4/ (5247 maps)
- https://maps.pro-gameservers.net/q3ut4/ (1760 maps)

---

## 22. CHECKLIST AVANT RELEASE

- [ ] Map totalement fermée (pas de leak, .prt généré)
- [ ] Au moins un info_player_start ou info_player_deathmatch
- [ ] Spawns : 16+ par équipe (CTF), espacés 16u+, angle correct
- [ ] TS spawns : groupes uniques par équipe
- [ ] Drapeaux rouge ET bleu placés et orientés
- [ ] Spawn doors fonctionnelles (2+ sorties, CloseWhenIdle, trigger_only, only team)
- [ ] nodrop brushes floor-to-ceiling dans spawn rooms
- [ ] ut_mrsentry configuré (gametype, team, angle)
- [ ] Surface sounds : bsp.exe -se -> éditer .surface -> bsp.exe -si
- [ ] .aas compilé avec -forcesidesvisible (APRÈS surface sounds)
- [ ] cubemap_probe placés (pour specular/fancy water)
- [ ] Fichier .arena présent, types corrects
- [ ] Minimap .tga générée (devmap) et incluse
- [ ] Levelshot 1024x1024 TGA dans levelshots/
- [ ] Toutes textures custom dans le pk3
- [ ] Shaders custom dans pk3 + dans shaderlist.txt
- [ ] .bsp = même nom que le .pk3
- [ ] Testé en /devmap sur les deux équipes
- [ ] FPS acceptable (60fps cible minimum)
- [ ] Nommage beta correct (_b1, _b2...)
