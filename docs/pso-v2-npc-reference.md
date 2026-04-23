# PSO v2 DC — Référence NPCs (commande `$npc`)

_Dernière mise à jour : 2026-04-18_

Table des 64 NPCs spawnables via la commande chat newserv `$npc <type 0-63> [slot 1-3]`, avec leur base level et le level final par difficulté.

## Commande

```
$npc <type>            # auto-assign sur un slot libre (itère 3 → 0)
$npc <type> <slot>     # slot explicite (0-3)
```

Conditions d'usage (depuis `newserv/src/ChatCommands.cc:3213`) :
- Le joueur doit être seul dans le game (`count_clients() == 1`).
- Pas en mode Battle ni Challenge.
- Pas pendant un quest.
- Le joueur doit être sur Pioneer 2 (`floor == 0`).

Le type `$npc` spawne un NPC **offensif** (command 3 du 6x69, "attacker NPC"). Les NPCs suivent le joueur et attaquent les ennemis.

## Formule du level final

Source : `newserv/src/QuestScript.cc:1102-1106` (dans le commentaire de l'opcode `npc_param`).

| Difficulté | Level final |
|---|---|
| Normal | `min(base + 1, 199)` |
| Hard | `min(base + 26, 199)` |
| Very Hard | `min(base + 51, 199)` |
| Ultimate | `min(base + 151, 199)` |

Le level est ensuite clampé à `[1, 199]`.

## Table complète

Les **noms** viennent du commentaire au-dessus du struct `G_NPCControl_6x69` dans `newserv/src/CommandFormats.hh:4581-4591`. Les **base levels** ont été extraits du RAM dump PSO v2 US à l'adresse `0x8C31789A`, dans la table `TNpcPlayer_params` : 64 entrées × 40 bytes/entrée, base level en u8 à l'offset 0 de chaque entrée (la struct correspond aux 14 fields décrits dans `newserv/src/QuestScript.cc:1102-1128` pour l'opcode `npc_param`). Table validée in-game sur 4 data points (ELLY=15, DONOPH=26, ASH=28, ZOKE=43 en Normal).

| Idx | Nom            | Base | Normal | Hard | VH  | Ultimate |
|----:|:---------------|-----:|-------:|-----:|----:|---------:|
|   0 | NOL            |    4 |      5 |   30 |  55 |      155 |
|   1 | CICIL (var1)   |   12 |     13 |   38 |  63 |      163 |
|   2 | CICIL (var2)   |   20 |     21 |   46 |  71 |      171 |
|   3 | MARACA         |   18 |     19 |   44 |  69 |      169 |
|   4 | ELLY           |   14 |     15 |   40 |  65 |      165 |
|   5 | SHINO          |   24 |     25 |   50 |  75 |      175 |
|   6 | DONOPH         |   25 |     26 |   51 |  76 |      176 |
|   7 | MOME           |   11 |     12 |   37 |  62 |      162 |
|   8 | ALICIA         |   17 |     18 |   43 |  68 |      168 |
|   9 | ASH (var1)     |   27 |     28 |   53 |  78 |      178 |
|  10 | ASH (var2)     |   18 |     19 |   44 |  69 |      169 |
|  11 | SUE (var1)     |   17 |     18 |   43 |  68 |      168 |
|  12 | KIREEK (var1)  |   35 |     36 |   61 |  86 |      186 |
|  13 | BERNIE (var1)  |   15 |     16 |   41 |  66 |      166 |
|  14 | GILLIAM        |   34 |     35 |   60 |  85 |      185 |
|  15 | ELENOR (var1)  |   11 |     12 |   37 |  62 |      162 |
|  16 | ALICIA (var2)  |    9 |     10 |   35 |  60 |      160 |
|  17 | MONTAGUE       |   42 |     43 |   68 |  93 |      193 |
|  18 | RUPIKA         |   32 |     33 |   58 |  83 |      183 |
|  19 | MATHA          |    7 |      8 |   33 |  58 |      158 |
|  20 | ANNA           |   23 |     24 |   49 |  74 |      174 |
|  21 | TONZLAR        |   24 |     25 |   50 |  75 |      175 |
|  22 | TOBOKKE        |   20 |     21 |   46 |  71 |      171 |
|  23 | GEKIGASKY      |   11 |     12 |   37 |  62 |      162 |
|  24 | TYPE:O         |   12 |     13 |   38 |  63 |      163 |
|  25 | TYPE:W         |   19 |     20 |   45 |  70 |      170 |
|  26 | GIZEL          |   17 |     18 |   43 |  68 |      168 |
|  27 | DACCI          |   13 |     14 |   39 |  64 |      164 |
|  28 | HOPKINS        |   20 |     21 |   46 |  71 |      171 |
|  29 | DORONBO        |   13 |     14 |   39 |  64 |      164 |
|  30 | KROE           |   24 |     25 |   50 |  75 |      175 |
|  31 | MUJO           |   30 |     31 |   56 |  81 |      181 |
|  32 | RACTON         |   10 |     11 |   36 |  61 |      161 |
|  33 | LIONEL         |   15 |     16 |   41 |  66 |      166 |
|  34 | ZOKE           |   42 |     43 |   68 |  93 |      193 |
|  35 | SUE (var2)     |   33 |     34 |   59 |  84 |      184 |
|  36 | NADJA          |   11 |     12 |   37 |  62 |      162 |
|  37 | ELENOR (var2)  |   26 |     27 |   52 |  77 |      177 |
|  38 | KIREEK (var2)  |   35 |     36 |   61 |  86 |      186 |
|  39 | BERNIE (var2)  |   28 |     29 |   54 |  79 |      179 |
|  40 | CHRIS          |   20 |     21 |   46 |  71 |      171 |
|  41 | RENEE          |   27 |     28 |   53 |  78 |      178 |
|  42 | KAREN          |   29 |     30 |   55 |  80 |      180 |
|  43 | BEIRON         |   34 |     35 |   60 |  85 |      185 |
|  44 | NAKA           |    9 |     10 |   35 |  60 |      160 |
|  45 | LEO            |    9 |     10 |   35 |  60 |      160 |
|  46 | HOUND          |    9 |     10 |   35 |  60 |      160 |
|  47 | MADELEINE      |    9 |     10 |   35 |  60 |      160 |
|  48 | VALLETTA       |    9 |     10 |   35 |  60 |      160 |
|  49 | BOGARDE        |    9 |     10 |   35 |  60 |      160 |
|  50 | ULT            |    9 |     10 |   35 |  60 |      160 |
|  51 | TYPE:I         |    9 |     10 |   35 |  60 |      160 |
|  52 | TYPE:V         |    9 |     10 |   35 |  60 |      160 |
|  53 | TACHIBANA      |    9 |     10 |   35 |  60 |      160 |
|  54 | OSMAN          |    9 |     10 |   35 |  60 |      160 |
|  55 | VIVIENNE       |    9 |     10 |   35 |  60 |      160 |
|  56 | BP             |   35 |     36 |   61 |  86 |      186 |
|  57 | SHINTARO       |    9 |     10 |   35 |  60 |      160 |
|  58 | KEN            |    9 |     10 |   35 |  60 |      160 |
|  59 | TAKUYA         |    9 |     10 |   35 |  60 |      160 |
|  60 | SOKON          |    9 |     10 |   35 |  60 |      160 |
|  61 | UKON           |    9 |     10 |   35 |  60 |      160 |
|  62 | CANTONA        |    9 |     10 |   35 |  60 |      160 |
|  63 | HASE           |    9 |     10 |   35 |  60 |      160 |

Note : les indices 44-55 et 57-63 ont tous base=9 (sauf BP=35 à l'idx 56) — ce sont probablement des entrées "placeholder" dans la ROM (NPCs prévus mais pas finalisés dans PSO v2 DC). À confirmer en jeu si curiosité.

## Classes (partiel — source communautaire)

> ⚠️ **Ces classes proviennent de forums PSO community (Pioneer2, pscave), pas du RAM dump.** Un scan exhaustif du dump PSO v2 DC (stride 1-512, cross-ref sur ~20 NPCs connus) **n'a trouvé aucune table** de classes qui matche nos données. La table à `0x8C31789A` (vérifiée pour les levels) contient uniquement les AI params (base level, tech_flags, ranges, probabilités) — elle n'a **pas de champ `char_class`**.
>
> La class est probablement stockée dans `npcplayerchar.dat` (nom du fichier trouvé à `0x8C31B54F` dans le binaire) — un character data file chargé à la demande au moment du spawn NPC. Le dump actuel a été pris sans aucun NPC actif, donc ce fichier n'était pas en RAM.
>
> Les classes ci-dessous peuvent différer de ce qu'affiche v2 DC spécifiquement (les forums documentent plutôt v3 GC / v4 BB). À valider en jeu si besoin de certitude.

Source : [Pioneer2 — Quests with NPCs](https://www.pioneer2.net/community/threads/quests-with-npcs.642/) et [pscave.com](http://www.pscave.com/pspages/pso/psonpcs.html).

| NPC | Classe (forums) | Quest d'origine |
|---|---|---|
| NOL (Rinale) | HUnewearl | Journalistic Pursuit |
| KIREEK | HUcast | Battle Training |
| ELENOR (Camuel) | RAcaseal | Magnitude of Metal |
| ALICIA (Baz) | FOmarl | Forest of Sorrow |
| BERNIE | RAmar | Gran Squall |
| CICIL | FOmarl | The Lost Bride |
| MATHA (Grave) | FOmarl | The Grave's Butler |
| DONOPH | HUmar | The Retired Hunter |
| SUE | HUnewearl | Dr. Osto's Research |
| MONTAGUE (Dr.) | FOnewm | Soul of Steel |
| SHINO | RAcaseal | Seek my Master |
| ASH | HUmar | (Ep4 quests) |
| RUPIKA | FOnewearl | Pioneer's Spirits |
| DACCI | RAmar | — |
| DORONBO | RAmar | — |
| GEKIGASKY | RAmar | — |
| TONZLAR | RAmar | — |
| HOPKINS | FOnewm | — |
| MUJO | FOnewm | — |
| TOBOKKE | HUmar | — |
| GIZEL | HUmar | — |
| TYPE:O / TYPE:W / TYPE:I / TYPE:V | robots (RAcast?) | — |
| NADJA / VALLETTA | HUnewearl-like | — |

Les classes des autres NPCs (CHRIS, RENEE, KAREN, BEIRON, NAKA, LEO, HOUND, MADELEINE, BOGARDE, ULT, TACHIBANA, OSMAN, VIVIENNE, BP, SHINTARO, KEN, TAKUYA, SOKON, UKON, CANTONA, HASE) ne sont pas documentées publiquement — à confirmer en jeu.

Pour une liste exhaustive confirmée à l'avenir : redumper la RAM avec un NPC spawné (le `npcplayerchar.dat` se chargera en mémoire et le scan pourra le trouver), ou extraire `npcplayerchar.dat` directement du CDI (`IVES_PSOV2_US_R2.cdi`) avec un outil CDI-aware.

## Caveats

1. **Table validée par 4 data points in-game** (ELLY=15, DONOPH=26, ASH=28, ZOKE=43 en Normal). Le candidat initial à `0x8C2FD644` était faux — la vraie table est à `0x8C31789A`, stride 40 bytes/entrée (struct `TNpcPlayer_params` à 14 fields). Formule confirmée : `level = min(base + 1, 199)` en Normal, `+26`/`+51`/`+151` en Hard/VH/Ultimate.

2. **Les "var1" / "var2" pour un même nom** (CICIL, ASH, SUE, KIREEK, BERNIE, ELENOR, ALICIA) correspondent à différentes instances dans le jeu (ex : Kireek à Battle Training vs Kireek dans Black Paper / From the Depths) — base levels différents pour refléter la progression du personnage à travers les quests.

3. **Pas de filtre par difficulté côté serveur.** Tu peux spawner un NOL (level 155 en Ultimate) même en Normal où il serait level 5. Le game clamp à [1, 199] après ajout du bonus.

4. **Commande `$setnpcs <t1> <t2> <t3>`** (voir `ChatCommands.cc:3388`) permet de sauvegarder une liste préférée de 3 NPCs qui seront spawnés automatiquement par `$npcs` (sans argument). À utiliser pour la sauvegarde principale pour éviter de retaper chaque fois.

## Commande `$edit npc <name>` (distinct — cosmétique)

À NE PAS confondre avec `$npc <type>` : la commande `$edit npc` change l'**apparence** du personnage du joueur (choix limité : `ninja`, `rico`, `sonic`, `knuckles`, `tails`, `flowen`, `elly`, `momoka`, `irene`, `guild`, `nurse`). Depuis `newserv/src/StaticGameData.cc:156-161`. Sur DCv2 seuls les 5 premiers (`ninja`-`tails`) sont valides.

## Reproductibilité — extraction de la table des base levels

```python
with open('../dumps/pso-ram.bin', 'rb') as f:
    data = f.read()
START = 0x8C31789A        # table TNpcPlayer_params
STRIDE = 40               # bytes per entry (14 fields — cf QuestScript.cc:1102-1128)
off = START - 0x8C000000
for i in range(64):
    base = data[off + i * STRIDE]              # u8 base level à l'offset 0
    tech_flags = data[off + i * STRIDE + 2]   # u8 technique_flags
    # bytes 4-39 : 9 × u32/f32 (ranges, probabilités)
    print(f'{i:2d}: base={base}  tech_flags=0x{tech_flags:02x}')
```

Si le dump est regénéré (re-export Ghidra), localiser la nouvelle adresse en cherchant un match simultané sur ≥3 data points connus (ELLY=14, DONOPH=25, ASH=27, ZOKE=42 comme u8) au stride 40 :

```python
# fast search
import struct
with open('../dumps/pso-ram.bin', 'rb') as f:
    data = f.read()
targets = {4: 14, 6: 25, 9: 27, 34: 42}  # base values
STRIDE = 40
for p in range(len(data) - 64 * STRIDE):
    if all(data[p + idx * STRIDE] == v for idx, v in targets.items()):
        print(f'0x{p + 0x8C000000:08X}')
```
