# PSO v2 DC — Référence NPCs complète

_Dernière mise à jour : 2026-04-21_

Ce document complète [pso-v2-npc-reference.md](pso-v2-npc-reference.md) avec les classes, stats et références quêtes extraites de `npcplayerchar.dat` et du scan des quêtes PSO v2 DC (online + offline).

## Source des données

### `npcplayerchar.dat` (character data)
Extrait du CDI `IVES_PSOV2_US_R2.cdi` via `cdirip` → `/PSO/NPCPLAYERCHAR.DAT;1` (5120 bytes = 64 × 80 bytes) — fichier local : `../data/npcplayerchar.dat`.

Chaque template fait 80 bytes :

| Offset | Taille | Champ | Notes |
|---|---|---|---|
| 0x00 | 32 | Nom (ASCII nul-terminé) | ex: "NOL" |
| 0x20 | 16 | Inconnu / padding | Souvent zéros, parfois 0xFFFF marqueurs |
| 0x30 | 1 | `skin` | variante body, 0-9 |
| 0x31 | 1 | `char_class` | 0-8 |
| 0x32 | 2 | padding | |
| 0x34 | 4 | `flag_34` | corrélé à la classe : HUmar=0x25, HUnewearl=0x2A, HUcast=0x31, RAmar=0x45, RAcast=0x51, RAcaseal=0x52, FOmarl=0x86, FOnewm=0x89, FOnewearl=0x8A |
| 0x38 | 8 | 4 × u16 config | section id / costume |
| 0x40 | 8 | 4 × u16 stats | HP/TP/ATP/DFP au spawn (0 pour certaines classes androids) |
| 0x48 | 4 | float | ratio ≈0.333 |
| 0x4C | 4 | float | ratio 0-1 |

Mapping des classes (depuis `newserv/src/PlayerSubordinates.hh:228-236`) :
0=HUmar, 1=HUnewearl, 2=HUcast, 3=RAmar, 4=RAcast, 5=RAcaseal, 6=FOmarl, 7=FOnewm, 8=FOnewearl.

### Scan des quêtes
Deux sources combinées :

1. **Online quests** (newserv) : 66 fichiers `.bin` compilés dans `../newserv/system/quests/` pour DC v1 et DC v2, décompilés via `newserv disassemble-quest-script --dc-v1|--dc-v2`. Dumps dans `../quest-dumps/`.

2. **Offline quests** (CDI) : 21 fichiers `QUEST##_E.BIN` extraits du `PSO/QUEST/` sur le CDI (directement dans tdata02.iso via parsing ISO 9660 — les quêtes offline ne sont pas compressées PRS, il faut passer `--decompressed` au disassembler). Dumps dans `../offline-quest-dumps/`.

**Opcodes scannés** (spawn NPC ou modification AI params) :
`npc_crt` (0x60), `npc_crp` (0x66), `npc_crtpk` (0x7B), `npc_crppk` (0x7C), `npc_crptalk` (0x7D), `npc_crp_id` (0x7F), `npc_crptalk_id` (0xCE), `npc_param` (0xDF).

Pour tous ces opcodes, l'index du template (0-63) est dans le **dernier registre** du bloc `regsA` (ou dans l'I32 trailing pour `npc_param`).

## Tableau des 64 templates

| Idx | Nom | Classe | skin | Base | Normal | Notes |
|----:|:----|:-------|-----:|-----:|-------:|:------|
|   0 | NOL            | HUnewearl  | 3 |   4 |   5 | |
|   1 | CICIL (var1)   | FOmarl     | 6 |  12 |  13 | |
|   2 | CICIL (var2)   | FOmarl     | 6 |  20 |  21 | stats ≠ var1 |
|   3 | MARACA         | HUmar      | 1 |  18 |  19 | |
|   4 | ELLY           | FOnewearl  | 0 |  14 |  15 | |
|   5 | SHINO          | RAcaseal   | 5 |  24 |  25 | |
|   6 | DONOPH         | HUmar      | 6 |  25 |  26 | |
|   7 | MOME           | RAmar      | 2 |  11 |  12 | |
|   8 | ALICIA (var1)  | FOmarl     | 9 |  17 |  18 | **= slot 16 octet pour octet** |
|   9 | ASH (var1)     | HUmar      | 0 |  27 |  28 | = slot 10 |
|  10 | ASH (var2)     | HUmar      | 0 |  18 |  19 | = slot 9 |
|  11 | SUE (var1)     | HUnewearl  | 7 |  17 |  18 | = slot 35 |
|  12 | KIREEK (var1)  | HUcast     | 3 |  35 |  36 | = slot 38 |
|  13 | BERNIE (var1)  | RAmar      | 7 |  15 |  16 | = slot 39 |
|  14 | GILLIAM        | RAcast     | 1 |  34 |  35 | |
|  15 | ELENOR (var1)  | RAcaseal   | 3 |  11 |  12 | = slot 37 |
|  16 | ALICIA (var2)  | FOmarl     | 9 |   9 |  10 | = slot 8 |
|  17 | MONTAGUE       | FOnewm     | 8 |  42 |  43 | |
|  18 | RUPIKA         | FOnewearl  | 0 |  32 |  33 | |
|  19 | MATHA (Grave)  | FOmarl     | 3 |   7 |   8 | |
|  20 | ANNA           | HUnewearl  | 6 |  23 |  24 | |
|  21 | TONZLAR        | RAmar      | 4 |  24 |  25 | |
|  22 | TOBOKKE        | HUmar      | 7 |  20 |  21 | |
|  23 | GEKIGASKY      | RAmar      | 1 |  11 |  12 | |
|  24 | TYPE:O         | RAcast     | 9 |  12 |  13 | |
|  25 | TYPE:W         | RAcast     | 7 |  19 |  20 | |
|  26 | GIZEL          | HUmar      | 9 |  17 |  18 | |
|  27 | DACCI          | RAmar      | 0 |  13 |  14 | |
|  28 | HOPKINS        | FOnewm     | 0 |  20 |  21 | |
|  29 | DORONBO        | RAmar      | 1 |  13 |  14 | |
|  30 | KROE           | HUnewearl  | 5 |  24 |  25 | |
|  31 | MUJO           | FOnewm     | 5 |  30 |  31 | |
|  32 | RACTON         | HUmar      | 5 |  10 |  11 | |
|  33 | LIONEL         | HUcast     | 1 |  15 |  16 | |
|  34 | ZOKE           | RAmar      | 3 |  42 |  43 | |
|  35 | SUE (var2)     | HUnewearl  | 7 |  33 |  34 | = slot 11 |
|  36 | NADJA          | FOmarl     | 0 |  11 |  12 | |
|  37 | ELENOR (var2)  | RAcaseal   | 3 |  26 |  27 | = slot 15 |
|  38 | KIREEK (var2)  | HUcast     | 3 |  35 |  36 | = slot 12 |
|  39 | BERNIE (var2)  | RAmar      | 7 |  28 |  29 | = slot 13 |
|  40 | CHRIS          | HUmar      | 7 |  20 |  21 | |
|  41 | RENEE          | HUnewearl  | 7 |  27 |  28 | |
|  42 | KAREN          | FOnewearl  | 9 |  29 |  30 | |
|  43 | BEIRON         | RAmar      | 7 |  34 |  35 | |
|  44 | NAKA           | HUmar      | 3 |   9 |  10 | |
|  45 | LEO            | HUmar      | 4 |   9 |  10 | |
|  46 | HOUND          | HUcast     | 2 |   9 |  10 | |
|  47 | MADELEINE      | HUnewearl  | 4 |   9 |  10 | |
|  48 | VALLETTA       | HUnewearl  | 5 |   9 |  10 | |
|  49 | BOGARDE        | RAmar      | 0 |   9 |  10 | |
|  50 | ULT            | RAcaseal   | 5 |   9 |  10 | |
|  51 | TYPE:I         | RAcaseal   | 3 |   9 |  10 | |
|  52 | TYPE:V         | RAcaseal   | 6 |   9 |  10 | |
|  53 | TACHIBANA      | HUmar      | 5 |   9 |  10 | |
|  54 | OSMAN          | RAmar      | 2 |   9 |  10 | |
|  55 | VIVIENNE       | FOnewearl  | 2 |   9 |  10 | |
|  56 | BP             | FOmarl     | 6 |  35 |  36 | |
|  57 | SHINTARO       | FOnewm     | 6 |   9 |  10 | |
|  58 | KEN            | RAcast     | 2 |   9 |  10 | |
|  59 | TAKUYA         | HUmar      | 3 |   9 |  10 | |
|  60 | SOKON          | HUmar      | 4 |   9 |  10 | |
|  61 | UKON           | RAmar      | 7 |   9 |  10 | |
|  62 | CANTONA        | FOnewm     | 6 |   9 |  10 | |
|  63 | HASE           | HUmar      | 9 |   9 |  10 | |

## NPCs référencés dans les quêtes (à NE PAS toucher)

32 templates sur 64 sont spawnés ou référencés par au moins une quête (online newserv ou offline CDI).

| Idx | Nom | Classe | Normal lvl | Source | Quêtes |
|--:|:--|:--|--:|:--|:--|
| 0 | NOL | HUnewearl | 5 | offline | QUEST05 |
| 1 | CICIL | FOmarl | 13 | on+off | QUEST11-14/24/25, q072, q078 |
| 2 | CICIL | FOmarl | 21 | on+off | QUEST11-13/20/21/25, q072, q078 |
| 3 | MARACA | HUmar | 19 | on+off | QUEST04/12/13/18/24/25, q072, q078 |
| 4 | ELLY | FOnewearl | 15 | offline | QUEST18 |
| 5 | SHINO | RAcaseal | 25 | on+off | QUEST24, q081 |
| 6 | DONOPH | HUmar | 26 | online | q052 |
| 7 | MOME | RAmar | 12 | offline | QUEST21 |
| 9 | ASH | HUmar | 28 | on+off | QUEST25, q078 |
| 10 | ASH | HUmar | 19 | offline | QUEST02/09/20/21 |
| 11 | SUE | HUnewearl | 18 | online | q078, q137 |
| 12 | KIREEK | HUcast | 36 | offline | QUEST04 |
| 13 | BERNIE | RAmar | 16 | offline | QUEST14 |
| 15 | ELENOR | RAcaseal | 12 | on+off | QUEST01/14, q078 |
| 16 | ALICIA | FOmarl | 10 | on+off | QUEST08, q072 |
| 17 | MONTAGUE | FOnewm | 43 | online | q078 |
| 19 | MATHA | FOmarl | 8 | offline | QUEST17 |
| 20 | ANNA | HUnewearl | 24 | offline | QUEST12 |
| 21 | TONZLAR | RAmar | 25 | offline | QUEST20 |
| 24 | TYPE:O | RAcast | 13 | online | q078 |
| 25 | TYPE:W | RAcast | 20 | offline | QUEST14 |
| 26 | GIZEL | HUmar | 18 | offline | QUEST09 |
| 27 | DACCI | RAmar | 14 | offline | QUEST01 |
| 28 | HOPKINS | FOnewm | 21 | offline | QUEST17 |
| 29 | DORONBO | RAmar | 14 | online | q051 |
| 33 | LIONEL | HUcast | 16 | online | q051 |
| 36 | NADJA | FOmarl | 12 | online | q081 |
| 37 | ELENOR | RAcaseal | 27 | offline | QUEST23 |
| 43 | BEIRON | RAmar | 35 | online | q078 |
| 48 | VALLETTA | HUnewearl | 10 | offline | QUEST17 |
| 50 | ULT | RAcaseal | 10 | online | q078 |
| 53 | TACHIBANA | HUmar | 10 | online | q078 |

## NPCs jamais référencés (repurposables) — 32 slots

| Idx | Nom | Classe | Normal lvl |
|--:|:--|:--|--:|
| 8 | ALICIA | FOmarl | 18 |
| 14 | GILLIAM | RAcast | 35 |
| 18 | RUPIKA | FOnewearl | 33 |
| 22 | TOBOKKE | HUmar | 21 |
| 23 | GEKIGASKY | RAmar | 12 |
| 30 | KROE | HUnewearl | 25 |
| 31 | MUJO | FOnewm | 31 |
| 32 | RACTON | HUmar | 11 |
| 34 | ZOKE | RAmar | 43 |
| 35 | SUE | HUnewearl | 34 |
| 38 | KIREEK | HUcast | 36 |
| 39 | BERNIE | RAmar | 29 |
| 40 | CHRIS | HUmar | 21 |
| 41 | RENEE | HUnewearl | 28 |
| 42 | KAREN | FOnewearl | 30 |
| 44 | NAKA | HUmar | 10 |
| 45 | LEO | HUmar | 10 |
| 46 | HOUND | HUcast | 10 |
| 47 | MADELEINE | HUnewearl | 10 |
| 49 | BOGARDE | RAmar | 10 |
| 51 | TYPE:I | RAcaseal | 10 |
| 52 | TYPE:V | RAcaseal | 10 |
| 54 | OSMAN | RAmar | 10 |
| 55 | VIVIENNE | FOnewearl | 10 |
| 56 | BP | FOmarl | 36 |
| 57 | SHINTARO | FOnewm | 10 |
| 58 | KEN | RAcast | 10 |
| 59 | TAKUYA | HUmar | 10 |
| 60 | SOKON | HUmar | 10 |
| 61 | UKON | RAmar | 10 |
| 62 | CANTONA | FOnewm | 10 |
| 63 | HASE | HUmar | 10 |

### Distribution par classe (unused)

| Classe | Nb | Slots |
|:--|--:|:--|
| HUmar | 8 | 22, 32, 40, 44, 45, 59, 60, 63 |
| HUnewearl | 4 | 30, 35, 41, 47 |
| HUcast | 2 | 38, 46 |
| RAmar | 6 | 23, 34, 39, 49, 54, 61 |
| RAcast | 2 | 14, 58 |
| RAcaseal | 2 | 51, 52 |
| FOmarl | 2 | 8, 56 |
| FOnewm | 3 | 31, 57, 62 |
| FOnewearl | 3 | 18, 42, 55 |

**Toutes les classes sont couvertes** — équipe équilibrée possible parmi ces 32 slots sans écraser de NPC utilisé par une quête.

## Caveats

1. **Scan des quêtes couvre** : 66 quêtes online newserv (DC v1/v2) + 21 quêtes offline english du CDI PSO v2 US. Les quêtes offline japonaises/autres régions, les quêtes download SEGA d'époque non-shipées avec newserv, et les NPCs spawnés directement par le moteur (PNJs de dialogue Pioneer 2 hors quête) **ne sont pas scannés**. Si un NPC "unused" apparaît dans un dialogue hardcodé town, on risque un conflit visuel.

2. **NOL, ELLY, KIREEK dans la ville** — leur apparition sur Pioneer 2 hors quête semble être du moteur hardcodé (pas via quest script), donc les voir dans la liste "used" est cohérent : ils servent pour QUEST05/18/04 où ils sont respawnés via script.

3. **Hypothèse 6 bits confirmée** — la moitié exacte des 64 slots (32) est inutilisée par toute quête (online+offline) shipée. Cela supporte l'intuition "64 = 2^6 pour l'encodage, certaines entrées restent placeholder".

4. **Les "stats-duplicates" (slots 8, 35, 37, 38, 39)** ont 5/6 slots duplicata inutilisés par quête. Les 6 duplicates physiques étaient : ALICIA(8,16), ASH(9,10), SUE(11,35), KIREEK(12,38), BERNIE(13,39), ELENOR(15,37). Après croisement avec les références quêtes, les slots restants *non référencés* sont : **8 (ALICIA), 35 (SUE), 37 (ELENOR), 38 (KIREEK), 39 (BERNIE)**. Slot 10 (ASH dup) est utilisé par 4 quêtes offline — donc NON repurposable même si stats identiques à slot 9.

## Approche pour customiser

Deux options principales pour patcher un slot unused :

### Option A — Patch `npcplayerchar.dat` en mémoire
Écraser les 80 bytes d'un slot unused en heap après chargement du fichier. Nécessite :
1. Localiser l'adresse de chargement en heap (à faire via dump RAM après premier `$npc`).
2. Patch client qui écrit les 80 bytes custom au bon offset à chaque chargement.

### Option B — Override côté serveur au spawn
Quand `$npc N` où N ∈ unused, injecter après le spawn une commande 6xXX qui modifie le visual/stats/inventory du NPC. Plus flexible (modifiable côté serveur sans rebuild SH-4) mais consomme de la bande commande et peut mal synchroniser.

## Reproductibilité

```bash
# Extraction du CDI
./cdirip/cdirip ~/Downloads/IVES_PSOV2_US_R2/IVES_PSOV2_US_R2.cdi /tmp/cdi/
# tdata02.iso contient PSO/NPCPLAYERCHAR.DAT (LBA absolu 204615, track 2 start 105000)
dd if=/tmp/cdi/tdata02.iso bs=1 skip=$((99615*2048)) count=5120 > npcplayerchar.dat

# Parse
python3 parse-npcplayerchar.py

# Extraction quêtes offline
python3 extract-offline-quests.py  # scan tdata02.iso pour QUEST*_E.BIN

# Décompilation
for f in offline-quests/*.BIN; do
  newserv disassemble-quest-script --dc-v2 --decompressed "$f" "offline-quest-dumps/$(basename $f .BIN).txt"
done
for f in newserv/system/quests/**/*-dc-e.bin; do
  newserv disassemble-quest-script --dc-v2 "$f" "quest-dumps/$(basename $f .bin).txt"
done

# Scan NPCs
python3 scan-npc-usage.py  # itère sur quest-dumps/ et offline-quest-dumps/
```

Scripts dans `../scripts/`.
