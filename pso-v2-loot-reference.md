# PSO v2 DC — Référence loot (common + rare)

_Document généré le 2026-04-17 à partir de `newserv/system/item-tables/common-table-v1-v2.json` et `rare-table-v2.json`, croisé avec pso-world.com, wiki.pioneer2.net, psopalace.sylverant.net/drops.html, ragol.org/v2drops._

Ce document sert de référence pour redessiner les tables de loot en mode solo : spécialiser chaque Section ID dans une classe (3 Hunter / 3 Ranger / 3 Force / 1 mixte).

---

## 0. Rappels structurels

- `BaseWeaponTypeProbTable` de `common-table-v1-v2.json` : 12 poids relatifs indexés
  `[0]Saber [1]Sword [2]Dagger [3]Partisan [4]Slicer [5]Handgun [6]Rifle [7]Mechgun [8]Shot [9]Cane [10]Rod [11]Wand`.
  Classe : Hunter = 0..4, Ranger = 5..8, Force = 9..11.
- `rare-table-v2.json` : arbre `Mode > Episode > Difficulty > Section > Enemy > [[proba, code, nom]]`.
  **Important** : en v2 toutes les modes (Battle/Challenge/Normal/Solo) ont la même table (vérifié programmatiquement).
  **Important aussi** : Episode1 uniquement est peuplé pour v2 (Episode2/4 vides).
- `ItemCreator.cc:11-23` — table hardcodée client (valeurs octales → noms) :
  Viridia→Shot, Greennill→Rifle, Skyly→Sword, Bluefull→Partisan, Purplenum→Mechgun, Pinkal→Cane, Oran→Dagger, Whitill→Slicer, Redria/Yellowboze→(aucune).

### Ultimate en v2

Ultimate **existe bien en PSO v2** — c'est même l'ajout phare de la v2 par rapport à v1 (avec Battle Mode et Challenge Mode). La table `rare-table-v2.json` est donc à considérer **dans son intégralité** : Normal / Hard / VeryHard / Ultimate sont toutes jouables sur un client v2 vanilla.

(La page psopalace.sylverant.net/drops.html ne montrait que "Ludicrous Mode" et "Very Hard Mode" parce qu'elle documente un pack d'enhancement qui ajoute son propre tier — et non l'état vanilla de v2.)

Pour le redesign solo, les 4 difficultés comptent, avec Ultimate comme end-game.

---


## 1. Affinité d'armes communes par Section ID

Source : `BaseWeaponTypeProbTable` moyenné sur toutes les difficultés Ep1 présentes (Normal, Hard, VeryHard, Ultimate), tous modes confondus (identiques en v2).

| Section | Saber | Sword | Dagger | Partisan | Slicer | Handgun | Rifle | Mechgun | Shot | Cane | Rod | Wand | H% | R% | F% | Majority | Favored (hardcoded) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Viridia | 13.0 | 6.3 | 7.0 | 9.0 | 2.7 | 13.0 | 6.3 | 6.3 | 9.3 | 13.0 | 7.0 | 7.0 | 38.0 | 35.0 | 27.0 | Hunter | Shot |
| Greennill | 13.0 | 1.0 | 10.0 | 6.0 | 6.0 | 13.0 | 13.0 | 7.0 | 4.0 | 13.0 | 7.0 | 7.0 | 36.0 | 37.0 | 27.0 | Ranger | Rifle |
| Skyly | 13.0 | 13.0 | 7.0 | 6.0 | 6.0 | 13.0 | 10.0 | 1.0 | 4.0 | 13.0 | 7.0 | 7.0 | 45.0 | 28.0 | 27.0 | Hunter | Sword |
| Bluefull | 13.0 | 7.0 | 6.0 | 13.0 | 6.0 | 13.0 | 7.0 | 7.0 | 4.0 | 13.0 | 10.0 | 1.0 | 45.0 | 31.0 | 24.0 | Hunter | Partisan |
| Purplenum | 13.0 | 3.0 | 10.0 | 3.0 | 6.0 | 13.0 | 7.0 | 13.0 | 5.0 | 13.0 | 7.0 | 7.0 | 35.0 | 38.0 | 27.0 | Ranger | Mechgun |
| Pinkal | 13.0 | 6.0 | 7.0 | 10.0 | 6.0 | 13.0 | 1.0 | 7.0 | 4.0 | 13.0 | 7.0 | 13.0 | 42.0 | 25.0 | 33.0 | Hunter | Cane |
| Redria | 13.0 | 7.0 | 1.0 | 7.0 | 10.0 | 13.0 | 7.0 | 7.0 | 8.0 | 13.0 | 7.0 | 7.0 | 38.0 | 35.0 | 27.0 | Hunter | (none) |
| Oran | 13.0 | 8.0 | 13.0 | 7.0 | 6.0 | 13.0 | 7.0 | 7.0 | 4.0 | 13.0 | 1.0 | 8.0 | 47.0 | 31.0 | 22.0 | Hunter | Dagger |
| Yellowboze | 13.0 | 7.0 | 7.0 | 7.0 | 7.0 | 13.0 | 7.0 | 7.0 | 5.0 | 13.0 | 7.0 | 7.0 | 41.0 | 32.0 | 27.0 | Hunter | (none) |
| Whitill | 13.0 | 6.0 | 6.0 | 6.0 | 13.0 | 13.0 | 6.0 | 10.0 | 1.0 | 13.0 | 7.0 | 6.0 | 44.0 | 30.0 | 26.0 | Hunter | Slicer |


### Observations clés

- **Saber (Hunter de base) et Handgun (Ranger de base) et Cane (Force de base) sont à 13% dans toutes les sections** — poids de base garantis par la table. Le reste de la part d'une classe vient des types spécialisés.
- **Viridia est étiqueté "Shot" (Ranger)** dans `ItemCreator.cc`, mais statistiquement Hunter l'emporte (38%) grâce à Saber(13)+Dagger(7)+Partisan(9). Ranger arrive juste derrière (35%). Viridia est une section **Ranger de cœur** malgré la moyenne brute.
- **Pinkal** est la seule section vraiment Force-flavored : Cane(13)+Wand(13), donc Force=33% vs Force=22-27% partout ailleurs.
- **Greennill / Purplenum** : Hunter et Ranger essentiellement à égalité (~36-38), mais le type favorisé (Rifle / Mechgun) bascule la perception côté Ranger.
- **Redria / Yellowboze** : aucun type fortement favorisé (table plate autour de 13/7/4). Dans `ItemCreator.cc` ce sont les deux sections "none". Elles sont flottantes pour le redesign.
- **Skyly / Bluefull / Oran / Whitill** : Hunter net (Sword / Partisan / Dagger / Slicer respectivement).

### Proposition d'attribution de classe (pour la phase redesign)

Sur la base des affinités naturelles + favored hardcodé :

| Classe | Sections suggérées |
|---|---|
| **Hunter (×3)** | Skyly (Sword), Bluefull (Partisan), Oran (Dagger) — ou Whitill selon l'importance accordée aux Slicers |
| **Ranger (×3)** | Greennill (Rifle), Purplenum (Mechgun), Viridia (Shot) |
| **Force (×3)** | Pinkal (Cane) + réassignation de 2 sections sans favored (Redria, Yellowboze) |
| **Mixte (×1)** | Whitill OU la section "leftover" si Whitill est Hunter |

À décider pendant le redesign : faut-il faire de Whitill une vraie Hunter-slicer ou la garder comme section mixte/prestige ? Slicer est une sous-classe Hunter peu représentée en rare et mérite peut-être sa dédiée.

---


### Répartition par difficulté (Hunter% / Ranger% / Force%)


| Section | Difficulty | Hunter% | Ranger% | Force% |
|---|---|---|---|---|
| Viridia | Normal | 38.5 | 34.5 | 27.0 |
| Viridia | Hard | 37.0 | 36.0 | 27.0 |
| Greennill | Normal | 36.0 | 37.0 | 27.0 |
| Greennill | Hard | 36.0 | 37.0 | 27.0 |
| Greennill | VeryHard | 36.0 | 37.0 | 27.0 |
| Greennill | Ultimate | 36.0 | 37.0 | 27.0 |
| Skyly | Normal | 45.0 | 28.0 | 27.0 |
| Skyly | Hard | 45.0 | 28.0 | 27.0 |
| Skyly | VeryHard | 45.0 | 28.0 | 27.0 |
| Skyly | Ultimate | 45.0 | 28.0 | 27.0 |
| Bluefull | Normal | 45.0 | 31.0 | 24.0 |
| Bluefull | Hard | 45.0 | 31.0 | 24.0 |
| Bluefull | VeryHard | 45.0 | 31.0 | 24.0 |
| Bluefull | Ultimate | 45.0 | 31.0 | 24.0 |
| Purplenum | Normal | 35.0 | 38.0 | 27.0 |
| Purplenum | Hard | 35.0 | 38.0 | 27.0 |
| Purplenum | VeryHard | 35.0 | 38.0 | 27.0 |
| Purplenum | Ultimate | 35.0 | 38.0 | 27.0 |
| Pinkal | Normal | 42.0 | 25.0 | 33.0 |
| Pinkal | Hard | 42.0 | 25.0 | 33.0 |
| Pinkal | VeryHard | 42.0 | 25.0 | 33.0 |
| Pinkal | Ultimate | 42.0 | 25.0 | 33.0 |
| Redria | Normal | 38.0 | 35.0 | 27.0 |
| Redria | Hard | 38.0 | 35.0 | 27.0 |
| Redria | VeryHard | 38.0 | 35.0 | 27.0 |
| Redria | Ultimate | 38.0 | 35.0 | 27.0 |
| Oran | Normal | 47.0 | 31.0 | 22.0 |
| Oran | Hard | 47.0 | 31.0 | 22.0 |
| Oran | VeryHard | 47.0 | 31.0 | 22.0 |
| Oran | Ultimate | 47.0 | 31.0 | 22.0 |
| Yellowboze | Normal | 41.0 | 32.0 | 27.0 |
| Yellowboze | Hard | 41.0 | 32.0 | 27.0 |
| Yellowboze | VeryHard | 41.0 | 32.0 | 27.0 |
| Yellowboze | Ultimate | 41.0 | 32.0 | 27.0 |
| Whitill | Normal | 44.0 | 30.0 | 26.0 |
| Whitill | Hard | 44.0 | 30.0 | 26.0 |
| Whitill | VeryHard | 44.0 | 30.0 | 26.0 |
| Whitill | Ultimate | 44.0 | 30.0 | 26.0 |

(Écarts très faibles entre difficultés — les affinités restent stables.)

---


## 2. Inventaire des rares v2

`rare-table-v2.json` référence **257 codes d'items rares** distincts, répartis comme suit :

- Weapon-Hunter: 70
- Weapon-Ranger: 38
- Tool: 38
- Barrier (Shield): 34
- Frame (Armor): 31
- Weapon-Force: 28
- Unit: 17
- Mag: 1
- **TOTAL**: 257

Notes sur la classification :
- Types d'arme **0x01..0x0C** = types de base (Saber..Wand), classification exacte d'après le préfixe `00XX`.
- Types d'arme **≥ 0x0D** = armes spéciales (Photon Claw, Double Saber, Agito, Holy Ray, Psycho Wand, etc.) classifiées **par nom canonique** — les variantes régionales peuvent ajouter de l'incertitude. 3 items restent non classifiés de façon fiable et sont marqués `Weapon-?`.
- **Frames (Armor)**, **Barriers (Shield)**, **Units** : préfixes `0x0101..`, `0x0102..`, `0x0103..`.
- **Mag** : préfixe `0x02..` — un seul entry dans la table rare (`Mag LV0 (red)`), les autres mags sont craftés par le joueur.
- **Tool** : préfixe `0x03..` (rares = scapes, grinders spéciaux, matériaux boss, Photon Drop, etc.).

### 2.1 Table complète

| Code | Nom | Catégorie | Sous-type |
|---|---|---|---|
| 0x000101 | Brand | Weapon-Hunter | Saber |
| 0x000102 | Buster | Weapon-Hunter | Saber |
| 0x000103 | Pallasch | Weapon-Hunter | Saber |
| 0x000105 | DB'S SABER | Weapon-Hunter | Saber |
| 0x000106 | KALADBOLG | Weapon-Hunter | Saber |
| 0x000107 | DURANDAL | Weapon-Hunter | Saber |
| 0x000202 | Breaker | Weapon-Hunter | Sword |
| 0x000203 | Claymore | Weapon-Hunter | Sword |
| 0x000205 | FLOWEN'S SWORD | Weapon-Hunter | Sword |
| 0x000206 | LAST SURVIVOR | Weapon-Hunter | Sword |
| 0x000207 | DRAGON SLAYER | Weapon-Hunter | Sword |
| 0x000304 | Ripper | Weapon-Hunter | Dagger |
| 0x000305 | BLADE DANCE | Weapon-Hunter | Dagger |
| 0x000306 | BLOODY ART | Weapon-Hunter | Dagger |
| 0x000307 | CROSS SCAR | Weapon-Hunter | Dagger |
| 0x000400 | Partisan | Weapon-Hunter | Partisan |
| 0x000402 | Glaive | Weapon-Hunter | Partisan |
| 0x000403 | Berdys | Weapon-Hunter | Partisan |
| 0x000405 | BRIONAC | Weapon-Hunter | Partisan |
| 0x000406 | VJAYA | Weapon-Hunter | Partisan |
| 0x000407 | GAE BOLG | Weapon-Hunter | Partisan |
| 0x000500 | Slicer | Weapon-Hunter | Slicer |
| 0x000502 | Cutter | Weapon-Hunter | Slicer |
| 0x000505 | SLICER OF ASSASSIN | Weapon-Hunter | Slicer |
| 0x000506 | DISKA OF LIBERATOR | Weapon-Hunter | Slicer |
| 0x000507 | DISKA OF BRAVEMAN | Weapon-Hunter | Slicer |
| 0x000602 | Lockgun | Weapon-Ranger | Handgun |
| 0x000603 | Railgun | Weapon-Ranger | Handgun |
| 0x000605 | VARISTA | Weapon-Ranger | Handgun |
| 0x000606 | CUSTOM RAY ver.OO | Weapon-Ranger | Handgun |
| 0x000607 | BRAVACE | Weapon-Ranger | Handgun |
| 0x000700 | Rifle | Weapon-Ranger | Rifle |
| 0x000702 | Blaster | Weapon-Ranger | Rifle |
| 0x000703 | Beam | Weapon-Ranger | Rifle |
| 0x000705 | VISKï½°235W | Weapon-Ranger | Rifle |
| 0x000706 | WALSï½°MK2 | Weapon-Ranger | Rifle |
| 0x000707 | JUSTYï½°23ST | Weapon-Ranger | Rifle |
| 0x000802 | Repeater | Weapon-Ranger | Mechgun |
| 0x000805 | M&A60 VISE | Weapon-Ranger | Mechgun |
| 0x000806 | H&S25 JUSTICE | Weapon-Ranger | Mechgun |
| 0x000807 | L&K14 COMBAT | Weapon-Ranger | Mechgun |
| 0x000900 | Shot | Weapon-Ranger | Shot |
| 0x000902 | Cannon | Weapon-Ranger | Shot |
| 0x000905 | CRUSH BULLET | Weapon-Ranger | Shot |
| 0x000906 | METEOR SMASH | Weapon-Ranger | Shot |
| 0x000907 | FINAL IMPACT | Weapon-Ranger | Shot |
| 0x000A02 | Mace | Weapon-Force | Cane |
| 0x000A03 | Club | Weapon-Force | Cane |
| 0x000A04 | CLUB OF LACONIUM | Weapon-Force | Cane |
| 0x000A05 | MACE OF ADAMAN | Weapon-Force | Cane |
| 0x000A06 | CLUB OF ZUMIURAN | Weapon-Force | Cane |
| 0x000B00 | Rod | Weapon-Force | Rod |
| 0x000B04 | BATTLE VERGE | Weapon-Force | Rod |
| 0x000B05 | BRAVE HAMMER | Weapon-Force | Rod |
| 0x000B06 | ALIVE AQHU | Weapon-Force | Rod |
| 0x000C00 | Wand | Weapon-Force | Wand |
| 0x000C02 | Baton | Weapon-Force | Wand |
| 0x000C04 | FIRE SCEPTER:AGNI | Weapon-Force | Wand |
| 0x000C05 | ICE STAFF:DAGON | Weapon-Force | Wand |
| 0x000C06 | STORM WAND:INDRA | Weapon-Force | Wand |
| 0x000D00 | PHOTON CLAW | Weapon-Hunter | Photon Claw |
| 0x000D01 | SILENCE CLAW | Weapon-Hunter | Photon Claw |
| 0x000E00 | DOUBLE SABER | Weapon-Hunter | Double Saber |
| 0x000E01 | STAG CUTLERY | Weapon-Hunter | Double Saber |
| 0x000E02 | TWIN BRAND | Weapon-Hunter | Double Saber |
| 0x000F00 | BRAVE KNUCKLE | Weapon-Hunter | Knuckle |
| 0x000F01 | ANGRY FIST | Weapon-Hunter | Knuckle |
| 0x000F02 | GOD HAND | Weapon-Hunter | Knuckle |
| 0x001001 | AGITO | Weapon-Hunter | Axe |
| 0x001002 | AGITO | Weapon-Hunter | Axe |
| 0x001003 | AGITO | Weapon-Hunter | Axe |
| 0x001004 | AGITO | Weapon-Hunter | Axe |
| 0x001005 | AGITO | Weapon-Hunter | Axe |
| 0x001006 | AGITO | Weapon-Hunter | Axe |
| 0x001101 | SOUL BANISH | Weapon-Hunter | Twin Saber |
| 0x001200 | SPREAD NEEDLE | Weapon-Hunter | J-Cutter/Spread Needle |
| 0x001300 | HOLY RAY | Weapon-Ranger | Launcher |
| 0x001400 | INFERNO BAZOOKA | Weapon-Ranger | Launcher |
| 0x001500 | FLAME VISIT | Weapon-Ranger | Launcher |
| 0x001D00 | PSYCHO WAND | Weapon-Force | Cannon |
| 0x001E00 | HEAVEN PUNISHER | Weapon-Ranger | Psycho-type |
| 0x001F00 | LAVIS CANNON | Weapon-Hunter | J-Blade |
| 0x002000 | VICTOR AXE | Weapon-Hunter | Axe special |
| 0x002100 | CHAIN SAWD | Weapon-Hunter | Dual saw |
| 0x002200 | CADUCEUS | Weapon-Force | Caduceus |
| 0x002300 | STING TIP | Weapon-Hunter | Sting Tip |
| 0x002400 | MAGICAL PIECE | Weapon-Hunter | Piece |
| 0x002500 | TECHNICAL CROZIER | Weapon-Force | Crozier |
| 0x002600 | SUPPRESSED GUN | Weapon-Ranger | Suppressed |
| 0x002700 | ANCIENT SABER | Weapon-Hunter | special 0x27 |
| 0x002800 | HARISEN BATTLE FAN | Weapon-Hunter | special 0x28 |
| 0x002A00 | AKIKO'S WOK | Weapon-Hunter | special 0x2A |
| 0x002C00 | ELYSION | Weapon-Force | special 0x2C |
| 0x002D00 | RED SABER | Weapon-Hunter | special 0x2D |
| 0x002E00 | METEOR CUDGEL | Weapon-Hunter | special 0x2E |
| 0x002F00 | MONKEY KING BAR | Weapon-Hunter | special 0x2F |
| 0x003100 | HUGE BATTLE FAN | Weapon-Hunter | special 0x31 |
| 0x003300 | SEALED J-SWORD | Weapon-Hunter | special 0x33 |
| 0x003400 | RED SWORD | Weapon-Hunter | special 0x34 |
| 0x003500 | CRAZY TUNE | Weapon-Force | special 0x35 |
| 0x003600 | TWIN CHAKRAM | Weapon-Hunter | special 0x36 |
| 0x003800 | LAVIS BLADE | Weapon-Hunter | special 0x38 |
| 0x003900 | RED DAGGER | Weapon-Hunter | special 0x39 |
| 0x003A00 | MADAM'S PARASOL | Weapon-Hunter | special 0x3A |
| 0x003B00 | MADAM'S UMBRELLA | Weapon-Hunter | special 0x3B |
| 0x003C00 | IMPERIAL PICK | Weapon-Hunter | special 0x3C |
| 0x003D00 | BERDYSH | Weapon-Hunter | special 0x3D |
| 0x003E00 | RED PARTISAN | Weapon-Hunter | special 0x3E |
| 0x003F00 | FLIGHT CUTTER | Weapon-Hunter | special 0x3F |
| 0x004100 | RED SLICER | Weapon-Hunter | special 0x41 |
| 0x004200 | HANDGUN:GULD | Weapon-Ranger | special 0x42 |
| 0x004300 | HANDGUN:MILLA | Weapon-Ranger | special 0x43 |
| 0x004400 | RED HANDGUN | Weapon-Ranger | special 0x44 |
| 0x004500 | FROZEN SHOOTER | Weapon-Ranger | special 0x45 |
| 0x004600 | ANTI ANDROID RIFLE | Weapon-Ranger | special 0x46 |
| 0x004700 | ROCKET PUNCH | Weapon-Ranger | special 0x47 |
| 0x004900 | TWIN PSYCHOGUN | Weapon-Ranger | special 0x49 |
| 0x004C00 | RED MECHGUN | Weapon-Ranger | special 0x4C |
| 0x004E00 | PANZER FAUST | Weapon-Ranger | special 0x4E |
| 0x004F00 | SUMMIT MOON | Weapon-Force | special 0x4F |
| 0x005000 | WINDMILL | Weapon-Hunter | special 0x50 |
| 0x005100 | EVIL CURST | Weapon-Force | special 0x51 |
| 0x005200 | FLOWER CANE | Weapon-Force | special 0x52 |
| 0x005500 | RABBIT WAND | Weapon-Force | special 0x55 |
| 0x005600 | PLANTAIN LEAF | Weapon-Force | special 0x56 |
| 0x005700 | DEMONIC FORK | Weapon-Hunter | special 0x57 |
| 0x005A00 | PROPHETS OF MOTAV | Weapon-Force | special 0x5A |
| 0x005B00 | THE SIGH OF A GOD | Weapon-Force | special 0x5B |
| 0x005C00 | TWINKLE STAR | Weapon-Force | special 0x5C |
| 0x005E00 | TWIN BLAZE | Weapon-Hunter | special 0x5E |
| 0x006100 | PANTHER'S CLAW | Weapon-Hunter | special 0x61 |
| 0x006500 | YASMINKOV 3000R | Weapon-Ranger | special 0x65 |
| 0x006800 | BRANCH OF PAKUPAKU | Weapon-Force | special 0x68 |
| 0x006A00 | YASMINKOV 2000H | Weapon-Ranger | special 0x6A |
| 0x006B00 | YASMINKOV 7000V | Weapon-Ranger | special 0x6B |
| 0x006C00 | YASMINKOV 9200M | Weapon-Ranger | special 0x6C |
| 0x01010C | Dragon Frame | Frame (Armor) | - |
| 0x010115 | Divinity Armor | Frame (Armor) | - |
| 0x010117 | Celestial Armor | Frame (Armor) | - |
| 0x010118 | HUNTER FIELD | Frame (Armor) | - |
| 0x010119 | RANGER FIELD | Frame (Armor) | - |
| 0x01011A | FORCE FIELD | Frame (Armor) | - |
| 0x01011B | REVIVAL GARMENT | Frame (Armor) | - |
| 0x01011C | SPIRIT GARMENT | Frame (Armor) | - |
| 0x01011D | STINK FRAME | Frame (Armor) | - |
| 0x01011E | D-PARTS ver1.01 | Frame (Armor) | - |
| 0x01011F | D-PARTS ver2.10 | Frame (Armor) | - |
| 0x010120 | PARASITE WEAR:De Rol | Frame (Armor) | - |
| 0x010121 | PARASITE WEAR:Nelgal | Frame (Armor) | - |
| 0x010122 | PARASITE WEAR:Vajulla | Frame (Armor) | - |
| 0x010123 | SENSE PLATE | Frame (Armor) | - |
| 0x010124 | GRAVITON PLATE | Frame (Armor) | - |
| 0x010125 | ATTRIBUTE PLATE | Frame (Armor) | - |
| 0x010126 | FLOWEN'S FRAME | Frame (Armor) | - |
| 0x010127 | CUSTOM FRAME ver.OO | Frame (Armor) | - |
| 0x010128 | DB'S ARMOR | Frame (Armor) | - |
| 0x010129 | GUARD WAVE | Frame (Armor) | - |
| 0x01012A | DF FIELD | Frame (Armor) | - |
| 0x01012B | LUMINOUS FIELD | Frame (Armor) | - |
| 0x01012D | LOVE HEART | Frame (Armor) | - |
| 0x01012E | FLAME GARMENT | Frame (Armor) | - |
| 0x01012F | VIRUS ARMOR:Lafuteria | Frame (Armor) | - |
| 0x010130 | BRIGHTNESS CIRCLE | Frame (Armor) | - |
| 0x010131 | AURA FIELD | Frame (Armor) | - |
| 0x010132 | ELECTRO FRAME | Frame (Armor) | - |
| 0x010133 | SACRED CLOTH | Frame (Armor) | - |
| 0x010134 | SMOKING PLATE | Frame (Armor) | - |
| 0x01020B | Psychic Barrier | Barrier (Shield) | - |
| 0x010212 | Ultimate Shield | Barrier (Shield) | - |
| 0x010214 | Celestial Shield | Barrier (Shield) | - |
| 0x010215 | INVISIBLE GUARD | Barrier (Shield) | - |
| 0x010216 | SACRED GUARD | Barrier (Shield) | - |
| 0x010217 | S-PARTS ver1.16 | Barrier (Shield) | - |
| 0x010218 | S-PARTS ver2.01 | Barrier (Shield) | - |
| 0x010219 | LIGHT RELIEF | Barrier (Shield) | - |
| 0x01021B | FORCE WALL | Barrier (Shield) | - |
| 0x01021C | RANGER WALL | Barrier (Shield) | - |
| 0x01021D | HUNTER WALL | Barrier (Shield) | - |
| 0x01021E | ATTRIBUTE WALL | Barrier (Shield) | - |
| 0x01021F | SECRET GEAR | Barrier (Shield) | - |
| 0x010220 | COMBAT GEAR | Barrier (Shield) | - |
| 0x010221 | PROTO REGENE GEAR | Barrier (Shield) | - |
| 0x010222 | REGENERATE GEAR | Barrier (Shield) | - |
| 0x010223 | REGENE GEAR ADV. | Barrier (Shield) | - |
| 0x010224 | FLOWEN'S SHIELD | Barrier (Shield) | - |
| 0x010225 | CUSTOM BARRIER ver.OO | Barrier (Shield) | - |
| 0x010226 | DB'S SHIELD | Barrier (Shield) | - |
| 0x010227 | RED RING | Barrier (Shield) | - |
| 0x010228 | TRIPOLIC SHIELD | Barrier (Shield) | - |
| 0x010229 | STANDSTILL SHIELD | Barrier (Shield) | - |
| 0x01022B | KASAMI BRACER | Barrier (Shield) | - |
| 0x01022C | GODS SHIELD SUZAKU | Barrier (Shield) | - |
| 0x01022D | GODS SHIELD GENBU | Barrier (Shield) | - |
| 0x01022E | GODS SHIELD BYAKKO | Barrier (Shield) | - |
| 0x01022F | GODS SHIELD SEIRYU | Barrier (Shield) | - |
| 0x010230 | HANTER'S SHELL | Barrier (Shield) | - |
| 0x010231 | RIKO'S GLASSES | Barrier (Shield) | - |
| 0x010232 | RIKO'S EARRING | Barrier (Shield) | - |
| 0x010235 | SECURE FEET | Barrier (Shield) | - |
| 0x010236 | PURPLE RING | Barrier (Shield) | - |
| 0x010237 | GREEN RING | Barrier (Shield) | - |
| 0x010312 | Dragon/HP | Unit | - |
| 0x010316 | Angel/TP | Unit | - |
| 0x01031D | God/Luck | Unit | - |
| 0x01031E | Master/Ability | Unit | - |
| 0x01031F | Hero/Ability | Unit | - |
| 0x010320 | God/Ability | Unit | - |
| 0x010333 | HP/Restorate | Unit | - |
| 0x010334 | HP/Generate | Unit | - |
| 0x010335 | HP/Revival | Unit | - |
| 0x010336 | TP/Restorate | Unit | - |
| 0x010337 | TP/Generate | Unit | - |
| 0x010338 | TP/Revival | Unit | - |
| 0x01033D | Devil/Technique | Unit | - |
| 0x01033E | God/Technique | Unit | - |
| 0x010340 | Devil/Battle | Unit | - |
| 0x010341 | God/Battle | Unit | - |
| 0x010342 | State/Maintenance | Unit | - |
| 0x020000 | Mag LV0 0/0/0/0 0% 0IQ (red) | Mag | - |
| 0x030500 | Star Atomizer x0 | Tool | - |
| 0x030900 | Scape Doll | Tool | - |
| 0x030A00 | Monogrinder | Tool | - |
| 0x030A01 | Digrinder | Tool | - |
| 0x030B00 | Power Material | Tool | - |
| 0x030B01 | Mind Material | Tool | - |
| 0x030B02 | Evade Material | Tool | - |
| 0x030C00 | Cell of MAG 502 | Tool | - |
| 0x030C01 | Cell of MAG 213 | Tool | - |
| 0x030C02 | Parts of RoboChao | Tool | - |
| 0x030C03 | Heart of Opa Opa | Tool | - |
| 0x030C04 | Heart of Pian | Tool | - |
| 0x030C05 | Heart of Chao | Tool | - |
| 0x030D00 | Sorcerer's Right Arm | Tool | - |
| 0x030D01 | S-beat's Arms | Tool | - |
| 0x030D02 | P-arm's Arms | Tool | - |
| 0x030D03 | Delsaber's Right Arm | Tool | - |
| 0x030D04 | C-bringer's Right Arm | Tool | - |
| 0x030D05 | Delsabre's Left Arm | Tool | - |
| 0x030D06 | Book of KATANA1 | Tool | - |
| 0x030D07 | Book of KATANA2 | Tool | - |
| 0x030D08 | Book of KATANA3 | Tool | - |
| 0x030E00 | S-red's Arms | Tool | - |
| 0x030E01 | Dragon's Claw | Tool | - |
| 0x030E02 | Hildebear's Head | Tool | - |
| 0x030E03 | Hildeblue's Head | Tool | - |
| 0x030E04 | Parts of Baranz | Tool | - |
| 0x030E05 | Belra's Right Arm | Tool | - |
| 0x030E06 | Joint Parts | Tool | - |
| 0x030E11 | High-level Mag Cell, Eno | Tool | - |
| 0x030E12 | High-level Mag Armor, Uru | Tool | - |
| 0x030E13 | Special Gene Flou | Tool | - |
| 0x030E14 | Sound Source FM | Tool | - |
| 0x030E15 | Parts of "68000" | Tool | - |
| 0x030E16 | SH2 | Tool | - |
| 0x030E17 | SH4 | Tool | - |
| 0x030E18 | Modem | Tool | - |
| 0x030E19 | Power VR | Tool | - |


## 3. Drops par item (détail ennemi / difficulté / section)

### 0x000101 — Brand  _Weapon-Hunter / Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Cave3 | 7/2048 |
| Normal | Greennill | Box-Cave3 | 7/2048 |
| Normal | Skyly | Box-Cave3 | 7/2048 |
| Normal | Bluefull | Box-Cave3 | 7/2048 |
| Normal | Purplenum | Box-Cave3 | 7/2048 |
| Normal | Pinkal | Box-Cave3 | 7/2048 |
| Normal | Redria | Box-Cave3 | 7/2048 |
| Normal | Oran | Box-Cave3 | 7/2048 |
| Normal | Yellowboze | Box-Cave3 | 7/2048 |
| Normal | Whitill | Box-Cave3 | 7/2048 |

### 0x000102 — Buster  _Weapon-Hunter / Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Ruins3 | 7/2048 |
| Normal | Greennill | Box-Ruins3 | 7/2048 |
| Normal | Skyly | Box-Ruins3 | 7/2048 |
| Normal | Bluefull | Box-Ruins3 | 7/2048 |
| Normal | Purplenum | Box-Ruins3 | 7/2048 |
| Normal | Pinkal | Box-Ruins3 | 7/2048 |
| Normal | Redria | Box-Ruins3 | 7/2048 |
| Normal | Oran | Box-Ruins3 | 7/2048 |
| Normal | Yellowboze | Box-Ruins3 | 7/2048 |
| Normal | Whitill | Box-Ruins3 | 7/2048 |

### 0x000103 — Pallasch  _Weapon-Hunter / Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | DUBCHIC | 5/4096 |
| Normal | Pinkal | DUBCHIC | 5/4096 |
| Normal | Whitill | DUBCHIC | 5/4096 |

### 0x000105 — DB'S SABER  _Weapon-Hunter / Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | HILDEBEAR | 5/4096 |
| Hard | Viridia | HILDEBLUE | 7/8 |
| Hard | Skyly | GRASS_ASSASSIN | 7/4096 |
| Hard | Pinkal | HILDEBEAR | 5/4096 |
| Hard | Pinkal | HILDEBLUE | 7/8 |
| Hard | Redria | GRASS_ASSASSIN | 7/8192 |
| Hard | Oran | HILDEBEAR | 5/4096 |
| Hard | Oran | HILDEBLUE | 7/8 |
| Hard | Yellowboze | CLAW | 5/16384 |
| VeryHard | Bluefull | GUIL_SHARK | 11/1024 |
| VeryHard | Redria | GUIL_SHARK | 11/1024 |

### 0x000106 — KALADBOLG  _Weapon-Hunter / Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Yellowboze | LA_DIMENIAN | 5/4096 |
| Hard | Greennill | HILDEBEAR | 5/4096 |
| Hard | Greennill | HILDEBLUE | 7/8 |
| Hard | Skyly | HILDEBEAR | 5/4096 |
| Hard | Skyly | HILDEBLUE | 7/8 |
| Hard | Bluefull | GRASS_ASSASSIN | 7/4096 |
| Hard | Purplenum | GRASS_ASSASSIN | 7/4096 |
| Hard | Pinkal | GRASS_ASSASSIN | 7/4096 |
| Hard | Yellowboze | GRASS_ASSASSIN | 7/4096 |
| Hard | Whitill | HILDEBEAR | 5/4096 |
| Hard | Whitill | HILDEBLUE | 7/8 |
| VeryHard | Yellowboze | Box-Forest2 | 5/1024 |

### 0x000107 — DURANDAL  _Weapon-Hunter / Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | CLAW | 7/8192 |
| Normal | Bluefull | CLAW | 7/8192 |
| Normal | Purplenum | CLAW | 7/8192 |
| Normal | Redria | CLAW | 7/8192 |
| Hard | Viridia | GRASS_ASSASSIN | 7/4096 |
| Hard | Greennill | GRASS_ASSASSIN | 7/4096 |
| Hard | Bluefull | HILDEBEAR | 5/4096 |
| Hard | Bluefull | HILDEBLUE | 7/8 |
| Hard | Purplenum | HILDEBEAR | 5/4096 |
| Hard | Purplenum | HILDEBLUE | 7/8 |
| Hard | Redria | HILDEBEAR | 5/4096 |
| Hard | Redria | HILDEBLUE | 7/8 |
| Hard | Oran | GRASS_ASSASSIN | 7/4096 |
| Hard | Yellowboze | HILDEBEAR | 5/4096 |
| Hard | Yellowboze | HILDEBLUE | 7/8 |
| Hard | Whitill | GRASS_ASSASSIN | 7/4096 |
| VeryHard | Bluefull | PAN_ARMS | 5/512 |
| VeryHard | Yellowboze | DUBCHIC | 7/16384 |

### 0x000202 — Breaker  _Weapon-Hunter / Sword_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Skyly | LA_DIMENIAN | 5/4096 |

### 0x000203 — Claymore  _Weapon-Hunter / Sword_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | Box-Mine1 | 7/2048 |
| Hard | Greennill | Box-Mine1 | 3/8192 |
| Hard | Skyly | Box-Mine1 | 13/2048 |
| Hard | Bluefull | Box-Mine1 | 7/2048 |
| Hard | Purplenum | Box-Mine1 | 7/8192 |
| Hard | Pinkal | Box-Mine1 | 7/2048 |
| Hard | Redria | Box-Mine1 | 7/2048 |
| Hard | Oran | Box-Mine1 | 7/2048 |
| Hard | Yellowboze | Box-Mine1 | 7/2048 |
| Hard | Whitill | Box-Mine1 | 7/2048 |

### 0x000205 — FLOWEN'S SWORD  _Weapon-Hunter / Sword_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Skyly | LA_DIMENIAN | 5/16384 |
| VeryHard | Skyly | Box-Forest2 | 1/256 |
| VeryHard | Skyly | GRASS_ASSASSIN | 7/4096 |
| VeryHard | Purplenum | GUIL_SHARK | 7/8192 |
| VeryHard | Redria | DUBCHIC | 7/16384 |
| VeryHard | Yellowboze | GUIL_SHARK | 7/8192 |

### 0x000206 — LAST SURVIVOR  _Weapon-Hunter / Sword_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Skyly | DUBCHIC | 13/32768 |
| VeryHard | Skyly | Box-Cave3 | 5/1024 |
| VeryHard | Skyly | DUBCHIC | 7/16384 |

### 0x000207 — DRAGON SLAYER  _Weapon-Hunter / Sword_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | DRAGON | 7/32 |
| Hard | Greennill | DRAGON | 7/32 |
| Hard | Skyly | CLAW | 5/16384 |
| Hard | Skyly | DRAGON | 7/32 |
| Hard | Bluefull | DRAGON | 7/32 |
| Hard | Purplenum | DRAGON | 7/32 |
| Hard | Pinkal | DRAGON | 7/32 |
| Hard | Redria | DRAGON | 7/32 |
| Hard | Oran | DRAGON | 7/32 |
| Hard | Yellowboze | DRAGON | 7/32 |
| Hard | Whitill | DRAGON | 7/32 |
| VeryHard | Viridia | DRAGON | 3/16 |
| VeryHard | Greennill | DRAGON | 3/16 |
| VeryHard | Skyly | Box-Mine2 | 7/1024 |
| VeryHard | Skyly | DRAGON | 3/16 |
| VeryHard | Bluefull | DRAGON | 3/16 |
| VeryHard | Purplenum | DRAGON | 3/16 |
| VeryHard | Pinkal | DRAGON | 3/16 |
| VeryHard | Redria | DRAGON | 3/16 |
| VeryHard | Oran | DRAGON | 3/16 |
| VeryHard | Yellowboze | DRAGON | 3/16 |
| VeryHard | Whitill | DRAGON | 3/16 |

### 0x000304 — Ripper  _Weapon-Hunter / Dagger_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | Box-Ruins2 | 7/2048 |
| Hard | Greennill | Box-Ruins2 | 7/2048 |
| Hard | Skyly | Box-Ruins2 | 7/2048 |
| Hard | Bluefull | Box-Ruins2 | 7/2048 |
| Hard | Purplenum | Box-Ruins2 | 7/2048 |
| Hard | Pinkal | Box-Ruins2 | 7/2048 |
| Hard | Redria | Box-Ruins2 | 3/8192 |
| Hard | Oran | Box-Ruins2 | 13/2048 |
| Hard | Yellowboze | Box-Ruins2 | 7/2048 |
| Hard | Whitill | Box-Ruins2 | 7/2048 |

### 0x000305 — BLADE DANCE  _Weapon-Hunter / Dagger_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Oran | DUBCHIC | 13/32768 |
| VeryHard | Oran | Box-Forest2 | 1/256 |

### 0x000306 — BLOODY ART  _Weapon-Hunter / Dagger_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Oran | LA_DIMENIAN | 5/16384 |
| VeryHard | Oran | Box-Cave3 | 5/1024 |
| VeryHard | Oran | GRASS_ASSASSIN | 7/4096 |

### 0x000307 — CROSS SCAR  _Weapon-Hunter / Dagger_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Oran | CLAW | 5/16384 |
| VeryHard | Oran | Box-Mine2 | 7/1024 |
| VeryHard | Oran | DUBCHIC | 7/16384 |

### 0x000400 — Partisan  _Weapon-Hunter / Partisan_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Cave1 | 7/2048 |
| Normal | Greennill | Box-Cave1 | 7/2048 |
| Normal | Skyly | Box-Cave1 | 7/2048 |
| Normal | Bluefull | Box-Cave1 | 13/2048 |
| Normal | Purplenum | Box-Cave1 | 7/8192 |
| Normal | Pinkal | Box-Cave1 | 7/2048 |
| Normal | Redria | Box-Cave1 | 7/2048 |
| Normal | Oran | Box-Cave1 | 7/2048 |
| Normal | Yellowboze | Box-Cave1 | 7/2048 |
| Normal | Whitill | Box-Cave1 | 7/2048 |

### 0x000402 — Glaive  _Weapon-Hunter / Partisan_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Bluefull | LA_DIMENIAN | 5/4096 |

### 0x000403 — Berdys  _Weapon-Hunter / Partisan_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | Box-Ruins1 | 7/2048 |
| Hard | Greennill | Box-Ruins1 | 7/2048 |
| Hard | Skyly | Box-Ruins1 | 7/2048 |
| Hard | Bluefull | Box-Ruins1 | 13/2048 |
| Hard | Purplenum | Box-Ruins1 | 7/8192 |
| Hard | Pinkal | Box-Ruins1 | 7/2048 |
| Hard | Redria | Box-Ruins1 | 7/2048 |
| Hard | Oran | Box-Ruins1 | 7/2048 |
| Hard | Yellowboze | Box-Ruins1 | 7/2048 |
| Hard | Whitill | Box-Ruins1 | 7/2048 |

### 0x000405 — BRIONAC  _Weapon-Hunter / Partisan_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Bluefull | DUBCHIC | 13/32768 |
| VeryHard | Bluefull | Box-Forest2 | 1/256 |

### 0x000406 — VJAYA  _Weapon-Hunter / Partisan_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Bluefull | LA_DIMENIAN | 5/16384 |
| VeryHard | Bluefull | Box-Cave3 | 5/1024 |
| VeryHard | Bluefull | GRASS_ASSASSIN | 7/4096 |

### 0x000407 — GAE BOLG  _Weapon-Hunter / Partisan_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Bluefull | CLAW | 5/16384 |
| VeryHard | Bluefull | Box-Mine2 | 7/1024 |
| VeryHard | Bluefull | DUBCHIC | 7/16384 |

### 0x000500 — Slicer  _Weapon-Hunter / Slicer_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Ruins1 | 3/8192 |
| Normal | Greennill | Box-Ruins1 | 7/2048 |
| Normal | Skyly | Box-Ruins1 | 7/2048 |
| Normal | Bluefull | Box-Ruins1 | 7/2048 |
| Normal | Purplenum | Box-Ruins1 | 7/2048 |
| Normal | Pinkal | Box-Ruins1 | 7/2048 |
| Normal | Redria | Box-Ruins1 | 7/2048 |
| Normal | Oran | Box-Ruins1 | 7/2048 |
| Normal | Yellowboze | Box-Ruins1 | 7/2048 |
| Normal | Whitill | Box-Ruins1 | 13/2048 |

### 0x000502 — Cutter  _Weapon-Hunter / Slicer_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Whitill | LA_DIMENIAN | 5/4096 |
| Hard | Viridia | Box-Cave3 | 3/8192 |
| Hard | Greennill | Box-Cave3 | 7/2048 |
| Hard | Skyly | Box-Cave3 | 7/2048 |
| Hard | Bluefull | Box-Cave3 | 7/2048 |
| Hard | Purplenum | Box-Cave3 | 7/2048 |
| Hard | Pinkal | Box-Cave3 | 7/2048 |
| Hard | Redria | Box-Cave3 | 7/2048 |
| Hard | Oran | Box-Cave3 | 7/2048 |
| Hard | Yellowboze | Box-Cave3 | 7/2048 |
| Hard | Whitill | Box-Cave3 | 13/2048 |

### 0x000505 — SLICER OF ASSASSIN  _Weapon-Hunter / Slicer_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Whitill | DUBCHIC | 13/32768 |
| VeryHard | Whitill | Box-Forest2 | 3/1024 |
| VeryHard | Whitill | SINOW_BEAT | 7/16384 |

### 0x000506 — DISKA OF LIBERATOR  _Weapon-Hunter / Slicer_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Whitill | LA_DIMENIAN | 5/16384 |
| VeryHard | Whitill | Box-Cave3 | 7/2048 |
| VeryHard | Whitill | GRASS_ASSASSIN | 7/4096 |

### 0x000507 — DISKA OF BRAVEMAN  _Weapon-Hunter / Slicer_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Whitill | CLAW | 5/16384 |
| VeryHard | Whitill | Box-Mine2 | 5/1024 |
| VeryHard | Whitill | DUBCHIC | 9/32768 |

### 0x000602 — Lockgun  _Weapon-Ranger / Handgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Oran | LA_DIMENIAN | 5/4096 |

### 0x000603 — Railgun  _Weapon-Ranger / Handgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Skyly | DUBCHIC | 5/4096 |
| Normal | Bluefull | DUBCHIC | 5/4096 |
| Normal | Redria | DUBCHIC | 5/4096 |
| Normal | Yellowboze | DUBCHIC | 5/4096 |
| Hard | Viridia | Box-Cave1 | 7/2048 |
| Hard | Greennill | Box-Cave1 | 7/2048 |
| Hard | Skyly | Box-Cave1 | 7/2048 |
| Hard | Bluefull | Box-Cave1 | 7/2048 |
| Hard | Purplenum | Box-Cave1 | 7/2048 |
| Hard | Pinkal | Box-Cave1 | 7/2048 |
| Hard | Redria | Box-Cave1 | 7/2048 |
| Hard | Oran | Box-Cave1 | 7/2048 |
| Hard | Yellowboze | Box-Cave1 | 7/2048 |
| Hard | Whitill | Box-Cave1 | 7/2048 |

### 0x000605 — VARISTA  _Weapon-Ranger / Handgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | CLAW | 7/8192 |
| Normal | Skyly | CLAW | 7/8192 |
| Normal | Yellowboze | CLAW | 7/8192 |
| Hard | Purplenum | PAL_SHARK | 1/1024 |
| Hard | Pinkal | PAL_SHARK | 1/1024 |
| Hard | Redria | PAL_SHARK | 1/1024 |
| Hard | Oran | PAL_SHARK | 1/1024 |
| VeryHard | Yellowboze | Box-Cave3 | 3/512 |

### 0x000606 — CUSTOM RAY ver.OO  _Weapon-Ranger / Handgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | PAL_SHARK | 1/1024 |
| Hard | Yellowboze | PAL_SHARK | 1/1024 |
| VeryHard | Viridia | GUIL_SHARK | 11/1024 |
| VeryHard | Pinkal | GUIL_SHARK | 11/1024 |

### 0x000607 — BRAVACE  _Weapon-Ranger / Handgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | PAL_SHARK | 1/1024 |
| Hard | Skyly | PAL_SHARK | 1/1024 |
| Hard | Whitill | PAL_SHARK | 1/1024 |
| VeryHard | Redria | PAN_ARMS | 5/512 |
| VeryHard | Whitill | PAN_ARMS | 5/512 |

### 0x000700 — Rifle  _Weapon-Ranger / Rifle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Cave2 | 7/2048 |
| Normal | Greennill | Box-Cave2 | 13/2048 |
| Normal | Skyly | Box-Cave2 | 7/2048 |
| Normal | Bluefull | Box-Cave2 | 7/2048 |
| Normal | Purplenum | Box-Cave2 | 7/2048 |
| Normal | Pinkal | Box-Cave2 | 3/8192 |
| Normal | Redria | Box-Cave2 | 7/2048 |
| Normal | Oran | Box-Cave2 | 7/2048 |
| Normal | Yellowboze | Box-Cave2 | 7/2048 |
| Normal | Whitill | Box-Cave2 | 7/2048 |

### 0x000702 — Blaster  _Weapon-Ranger / Rifle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | LA_DIMENIAN | 5/4096 |

### 0x000703 — Beam  _Weapon-Ranger / Rifle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | Box-Mine2 | 7/2048 |
| Hard | Greennill | Box-Mine2 | 13/2048 |
| Hard | Skyly | Box-Mine2 | 7/2048 |
| Hard | Bluefull | Box-Mine2 | 7/2048 |
| Hard | Purplenum | Box-Mine2 | 7/2048 |
| Hard | Pinkal | Box-Mine2 | 3/8192 |
| Hard | Redria | Box-Mine2 | 7/2048 |
| Hard | Oran | Box-Mine2 | 7/2048 |
| Hard | Yellowboze | Box-Mine2 | 7/2048 |
| Hard | Whitill | Box-Mine2 | 7/2048 |

### 0x000705 — VISKï½°235W  _Weapon-Ranger / Rifle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | DUBCHIC | 13/32768 |
| VeryHard | Greennill | Box-Forest2 | 1/256 |

### 0x000706 — WALSï½°MK2  _Weapon-Ranger / Rifle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | CLAW | 5/16384 |
| VeryHard | Greennill | Box-Cave3 | 5/1024 |
| VeryHard | Greennill | GRASS_ASSASSIN | 7/4096 |

### 0x000707 — JUSTYï½°23ST  _Weapon-Ranger / Rifle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | LA_DIMENIAN | 5/16384 |
| VeryHard | Greennill | Box-Mine2 | 7/1024 |
| VeryHard | Greennill | DUBCHIC | 7/16384 |

### 0x000802 — Repeater  _Weapon-Ranger / Mechgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Purplenum | LA_DIMENIAN | 5/4096 |

### 0x000805 — M&A60 VISE  _Weapon-Ranger / Mechgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Purplenum | DUBCHIC | 13/32768 |
| VeryHard | Purplenum | Box-Forest2 | 1/256 |

### 0x000806 — H&S25 JUSTICE  _Weapon-Ranger / Mechgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Purplenum | CLAW | 5/16384 |
| VeryHard | Purplenum | Box-Cave3 | 5/1024 |
| VeryHard | Purplenum | GRASS_ASSASSIN | 7/4096 |

### 0x000807 — L&K14 COMBAT  _Weapon-Ranger / Mechgun_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Purplenum | LA_DIMENIAN | 5/16384 |
| VeryHard | Purplenum | Box-Mine2 | 7/1024 |
| VeryHard | Purplenum | DUBCHIC | 7/16384 |

### 0x000900 — Shot  _Weapon-Ranger / Shot_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Ruins2 | 13/2048 |
| Normal | Greennill | Box-Ruins2 | 7/2048 |
| Normal | Skyly | Box-Ruins2 | 7/2048 |
| Normal | Bluefull | Box-Ruins2 | 7/2048 |
| Normal | Purplenum | Box-Ruins2 | 7/2048 |
| Normal | Pinkal | Box-Ruins2 | 7/2048 |
| Normal | Redria | Box-Ruins2 | 7/2048 |
| Normal | Oran | Box-Ruins2 | 7/2048 |
| Normal | Yellowboze | Box-Ruins2 | 7/2048 |
| Normal | Whitill | Box-Ruins2 | 3/8192 |

### 0x000902 — Cannon  _Weapon-Ranger / Shot_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | LA_DIMENIAN | 5/4096 |

### 0x000905 — CRUSH BULLET  _Weapon-Ranger / Shot_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | DUBCHIC | 13/32768 |
| VeryHard | Viridia | BULK | 5/2048 |
| VeryHard | Viridia | Box-Forest2 | 3/1024 |

### 0x000906 — METEOR SMASH  _Weapon-Ranger / Shot_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | LA_DIMENIAN | 5/16384 |
| VeryHard | Viridia | Box-Cave3 | 7/2048 |
| VeryHard | Viridia | GRASS_ASSASSIN | 7/4096 |

### 0x000907 — FINAL IMPACT  _Weapon-Ranger / Shot_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | CLAW | 5/16384 |
| VeryHard | Viridia | Box-Mine2 | 5/1024 |

### 0x000A02 — Mace  _Weapon-Force / Cane_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | Box-Cave2 | 7/2048 |
| Hard | Greennill | Box-Cave2 | 7/2048 |
| Hard | Skyly | Box-Cave2 | 7/2048 |
| Hard | Bluefull | Box-Cave2 | 7/2048 |
| Hard | Purplenum | Box-Cave2 | 7/2048 |
| Hard | Pinkal | Box-Cave2 | 7/2048 |
| Hard | Redria | Box-Cave2 | 7/2048 |
| Hard | Oran | Box-Cave2 | 7/2048 |
| Hard | Yellowboze | Box-Cave2 | 7/2048 |
| Hard | Whitill | Box-Cave2 | 7/2048 |

### 0x000A03 — Club  _Weapon-Force / Cane_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | DUBCHIC | 5/4096 |
| Normal | Purplenum | DUBCHIC | 5/4096 |
| Normal | Oran | DUBCHIC | 5/4096 |

### 0x000A04 — CLUB OF LACONIUM  _Weapon-Force / Cane_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Pinkal | CLAW | 7/8192 |
| Normal | Oran | CLAW | 7/8192 |
| Normal | Whitill | CLAW | 7/8192 |
| Hard | Viridia | BOOMA | 1/8192 |
| Hard | Greennill | GOBOOMA | 1/8192 |
| Hard | Whitill | GOBOOMA | 1/8192 |
| VeryHard | Yellowboze | Box-Mine2 | 1/128 |

### 0x000A05 — MACE OF ADAMAN  _Weapon-Force / Cane_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Skyly | BOOMA | 1/8192 |
| Hard | Purplenum | BOOMA | 1/8192 |
| Hard | Pinkal | BOOMA | 1/8192 |
| Hard | Redria | BOOMA | 1/8192 |
| Hard | Oran | GOBOOMA | 1/8192 |
| VeryHard | Redria | SINOW_BEAT | 1/1024 |

### 0x000A06 — CLUB OF ZUMIURAN  _Weapon-Force / Cane_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Bluefull | GOBOOMA | 1/8192 |
| Hard | Pinkal | GOBOOMA | 1/8192 |
| Hard | Yellowboze | BOOMA | 1/8192 |
| VeryHard | Viridia | PAN_ARMS | 5/512 |
| VeryHard | Greennill | PAN_ARMS | 5/512 |

### 0x000B00 — Rod  _Weapon-Force / Rod_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Mine1 | 7/2048 |
| Normal | Greennill | Box-Mine1 | 7/2048 |
| Normal | Skyly | Box-Mine1 | 7/2048 |
| Normal | Bluefull | Box-Mine1 | 7/2048 |
| Normal | Purplenum | Box-Mine1 | 7/2048 |
| Normal | Pinkal | Box-Mine1 | 7/2048 |
| Normal | Redria | Box-Mine1 | 7/2048 |
| Normal | Oran | Box-Mine1 | 3/8192 |
| Normal | Yellowboze | Box-Mine1 | 13/2048 |
| Normal | Whitill | Box-Mine1 | 7/2048 |

### 0x000B04 — BATTLE VERGE  _Weapon-Force / Rod_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | EVIL_SHARK | 9/16384 |
| Hard | Skyly | EVIL_SHARK | 9/16384 |
| Hard | Purplenum | EVIL_SHARK | 9/16384 |
| VeryHard | Pinkal | SINOW_BEAT | 7/16384 |

### 0x000B05 — BRAVE HAMMER  _Weapon-Force / Rod_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Bluefull | PAL_SHARK | 1/1024 |
| Hard | Pinkal | EVIL_SHARK | 9/16384 |
| Hard | Redria | EVIL_SHARK | 9/16384 |
| Hard | Oran | EVIL_SHARK | 9/16384 |
| VeryHard | Redria | GRASS_ASSASSIN | 7/4096 |

### 0x000B06 — ALIVE AQHU  _Weapon-Force / Rod_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | EVIL_SHARK | 9/16384 |
| Hard | Bluefull | EVIL_SHARK | 9/16384 |
| Hard | Yellowboze | EVIL_SHARK | 9/16384 |
| Hard | Yellowboze | LA_DIMENIAN | 5/16384 |
| Hard | Whitill | EVIL_SHARK | 9/16384 |
| VeryHard | Yellowboze | GRASS_ASSASSIN | 7/4096 |

### 0x000C00 — Wand  _Weapon-Force / Wand_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Mine2 | 7/2048 |
| Normal | Greennill | Box-Mine2 | 7/2048 |
| Normal | Skyly | Box-Mine2 | 7/2048 |
| Normal | Bluefull | Box-Mine2 | 3/8192 |
| Normal | Purplenum | Box-Mine2 | 7/2048 |
| Normal | Pinkal | Box-Mine2 | 13/2048 |
| Normal | Redria | Box-Mine2 | 7/2048 |
| Normal | Oran | Box-Mine2 | 7/2048 |
| Normal | Yellowboze | Box-Mine2 | 7/2048 |
| Normal | Whitill | Box-Mine2 | 7/2048 |

### 0x000C02 — Baton  _Weapon-Force / Wand_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Pinkal | LA_DIMENIAN | 5/4096 |

### 0x000C04 — FIRE SCEPTER:AGNI  _Weapon-Force / Wand_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | CHAOS_SORCERER | 11/32768 |
| Normal | Greennill | CHAOS_SORCERER | 11/32768 |
| Normal | Skyly | CHAOS_SORCERER | 11/32768 |
| Hard | Pinkal | DUBCHIC | 13/32768 |
| VeryHard | Pinkal | Box-Forest2 | 1/256 |

### 0x000C05 — ICE STAFF:DAGON  _Weapon-Force / Wand_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Bluefull | CHAOS_SORCERER | 11/32768 |
| Normal | Purplenum | CHAOS_SORCERER | 11/32768 |
| Hard | Pinkal | LA_DIMENIAN | 5/16384 |
| VeryHard | Pinkal | Box-Cave3 | 5/1024 |
| VeryHard | Pinkal | GRASS_ASSASSIN | 7/4096 |

### 0x000C06 — STORM WAND:INDRA  _Weapon-Force / Wand_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Redria | CHAOS_SORCERER | 11/32768 |
| Normal | Oran | CHAOS_SORCERER | 11/32768 |
| Normal | Yellowboze | CHAOS_SORCERER | 13/32768 |
| Normal | Whitill | CHAOS_SORCERER | 13/32768 |
| Hard | Pinkal | CLAW | 5/16384 |
| VeryHard | Pinkal | Box-Mine2 | 7/1024 |
| VeryHard | Pinkal | DUBCHIC | 7/16384 |

### 0x000D00 — PHOTON CLAW  _Weapon-Hunter / Photon Claw_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | CHAOS_BRINGER | 13/1024 |
| Normal | Greennill | CHAOS_BRINGER | 13/1024 |
| Normal | Skyly | CHAOS_BRINGER | 13/1024 |
| Normal | Bluefull | CHAOS_BRINGER | 13/1024 |
| Normal | Purplenum | CHAOS_BRINGER | 13/1024 |
| Hard | Skyly | GARANZ | 5/256 |
| Hard | Bluefull | GARANZ | 5/256 |
| Hard | Purplenum | GARANZ | 5/256 |
| Hard | Pinkal | GARANZ | 5/256 |
| Hard | Redria | GARANZ | 5/256 |
| Hard | Yellowboze | DUBCHIC | 13/32768 |
| VeryHard | Viridia | GILLCHIC | 13/1024 |
| VeryHard | Greennill | GILLCHIC | 13/1024 |
| VeryHard | Skyly | GILLCHIC | 13/1024 |
| VeryHard | Bluefull | GILLCHIC | 13/1024 |
| VeryHard | Purplenum | GILLCHIC | 13/1024 |
| VeryHard | Pinkal | PAL_SHARK | 11/1024 |
| VeryHard | Redria | PAL_SHARK | 11/1024 |
| VeryHard | Oran | PAL_SHARK | 11/1024 |
| VeryHard | Yellowboze | PAL_SHARK | 11/1024 |
| VeryHard | Whitill | PAL_SHARK | 11/1024 |

### 0x000D01 — SILENCE CLAW  _Weapon-Hunter / Photon Claw_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | SO_DIMENIAN | 11/131072 |
| Hard | Skyly | SO_DIMENIAN | 11/131072 |
| Hard | Bluefull | SO_DIMENIAN | 11/131072 |
| Hard | Pinkal | SO_DIMENIAN | 11/131072 |
| Hard | Yellowboze | SO_DIMENIAN | 11/131072 |
| VeryHard | Whitill | DIMENIAN | 13/16384 |
| Ultimate | Greennill | Box-Forest1 | 5/1024 |
| Ultimate | Bluefull | Box-Forest1 | 5/1024 |
| Ultimate | Pinkal | Box-Forest1 | 5/1024 |
| Ultimate | Oran | Box-Forest1 | 5/1024 |
| Ultimate | Whitill | Box-Forest1 | 5/1024 |

### 0x000E00 — DOUBLE SABER  _Weapon-Hunter / Double Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Pinkal | CHAOS_BRINGER | 7/512 |
| Normal | Redria | CHAOS_BRINGER | 13/1024 |
| Normal | Oran | CHAOS_BRINGER | 13/1024 |
| Normal | Yellowboze | CHAOS_BRINGER | 13/1024 |
| Normal | Whitill | CHAOS_BRINGER | 13/1024 |
| Hard | Viridia | GARANZ | 5/256 |
| Hard | Greennill | GARANZ | 5/256 |
| Hard | Oran | GARANZ | 5/256 |
| Hard | Yellowboze | GARANZ | 5/256 |
| Hard | Whitill | GARANZ | 5/256 |
| VeryHard | Viridia | PAL_SHARK | 11/1024 |
| VeryHard | Greennill | PAL_SHARK | 11/1024 |
| VeryHard | Skyly | PAL_SHARK | 11/1024 |
| VeryHard | Bluefull | PAL_SHARK | 11/1024 |
| VeryHard | Purplenum | PAL_SHARK | 11/1024 |
| VeryHard | Pinkal | GILLCHIC | 13/1024 |
| VeryHard | Redria | GILLCHIC | 13/1024 |
| VeryHard | Oran | GILLCHIC | 13/1024 |
| VeryHard | Yellowboze | GILLCHIC | 13/1024 |
| VeryHard | Whitill | GILLCHIC | 13/1024 |

### 0x000E01 — STAG CUTLERY  _Weapon-Hunter / Double Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | SO_DIMENIAN | 11/131072 |
| Hard | Purplenum | SO_DIMENIAN | 11/131072 |
| Hard | Redria | SO_DIMENIAN | 11/131072 |
| Hard | Oran | SO_DIMENIAN | 11/131072 |
| Hard | Whitill | SO_DIMENIAN | 11/131072 |
| Ultimate | Viridia | Box-Forest1 | 5/1024 |
| Ultimate | Skyly | Box-Forest1 | 5/1024 |
| Ultimate | Purplenum | Box-Forest1 | 5/1024 |
| Ultimate | Redria | Box-Forest1 | 5/1024 |
| Ultimate | Yellowboze | Box-Forest1 | 5/1024 |

### 0x000E02 — TWIN BRAND  _Weapon-Hunter / Double Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | SO_DIMENIAN | 9/65536 |
| VeryHard | Greennill | BULK | 9/65536 |
| VeryHard | Skyly | SO_DIMENIAN | 9/65536 |
| VeryHard | Bluefull | SO_DIMENIAN | 9/65536 |
| VeryHard | Oran | DIMENIAN | 13/16384 |

### 0x000F00 — BRAVE KNUCKLE  _Weapon-Hunter / Knuckle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | SO_DIMENIAN | 3/262144 |
| Normal | Greennill | SO_DIMENIAN | 3/262144 |
| Normal | Skyly | SO_DIMENIAN | 3/262144 |
| Normal | Bluefull | SO_DIMENIAN | 3/262144 |
| Normal | Purplenum | SO_DIMENIAN | 3/262144 |
| Normal | Pinkal | SO_DIMENIAN | 3/262144 |
| Normal | Redria | SO_DIMENIAN | 3/262144 |
| Normal | Oran | SO_DIMENIAN | 3/262144 |
| Normal | Yellowboze | SO_DIMENIAN | 3/262144 |
| Normal | Whitill | SO_DIMENIAN | 3/262144 |
| Hard | Viridia | DIMENIAN | 3/262144 |
| Hard | Greennill | DIMENIAN | 3/262144 |
| Hard | Skyly | DIMENIAN | 3/262144 |
| Hard | Bluefull | DIMENIAN | 3/262144 |
| Hard | Purplenum | DIMENIAN | 3/262144 |
| Hard | Pinkal | DIMENIAN | 3/262144 |
| Hard | Redria | DIMENIAN | 3/262144 |
| Hard | Yellowboze | DIMENIAN | 3/262144 |
| Hard | Whitill | DIMENIAN | 3/262144 |
| VeryHard | Viridia | BOOMA | 11/1024 |
| VeryHard | Bluefull | BOOMA | 11/1024 |
| VeryHard | Purplenum | BOOMA | 11/1024 |
| VeryHard | Pinkal | BOOMA | 11/1024 |
| VeryHard | Oran | BOOMA | 11/1024 |
| VeryHard | Yellowboze | BOOMA | 11/1024 |

### 0x000F01 — ANGRY FIST  _Weapon-Hunter / Knuckle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | Box-Cave3 | 13/2048 |
| Ultimate | Greennill | Box-Cave3 | 13/2048 |
| Ultimate | Skyly | Box-Cave3 | 13/2048 |
| Ultimate | Bluefull | Box-Cave3 | 13/2048 |
| Ultimate | Purplenum | Box-Cave3 | 13/2048 |
| Ultimate | Pinkal | Box-Cave3 | 13/2048 |
| Ultimate | Redria | Box-Cave3 | 5/1024 |
| Ultimate | Oran | Box-Cave3 | 13/2048 |
| Ultimate | Yellowboze | Box-Cave3 | 13/2048 |
| Ultimate | Whitill | Box-Cave3 | 13/2048 |

### 0x000F02 — GOD HAND  _Weapon-Hunter / Knuckle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | BULCLAW | 3/262144 |
| VeryHard | Greennill | BULCLAW | 3/262144 |
| VeryHard | Skyly | BULCLAW | 3/262144 |
| VeryHard | Bluefull | BULCLAW | 3/262144 |
| VeryHard | Purplenum | BULCLAW | 3/262144 |
| VeryHard | Pinkal | BULCLAW | 3/262144 |
| VeryHard | Redria | BULCLAW | 3/262144 |
| VeryHard | Oran | BULCLAW | 3/262144 |
| VeryHard | Yellowboze | BULCLAW | 3/262144 |
| VeryHard | Whitill | BULCLAW | 3/262144 |

### 0x001001 — AGITO  _Weapon-Hunter / Axe_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Skyly | BOOMA | 13/536870912 |
| VeryHard | Skyly | CHAOS_BRINGER | 11/8388608 |
| VeryHard | Skyly | DARK_BELRA | 11/8388608 |
| VeryHard | Oran | CHAOS_BRINGER | 11/8388608 |
| VeryHard | Oran | DARK_BELRA | 11/8388608 |

### 0x001002 — AGITO  _Weapon-Hunter / Axe_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Bluefull | DARK_BELRA | 1/128 |
| Normal | Yellowboze | DARK_BELRA | 1/128 |
| Hard | Purplenum | DARK_BELRA | 3/1024 |
| Hard | Whitill | DARK_BELRA | 5/512 |
| Hard | Whitill | GUIL_SHARK | 7/262144 |
| Hard | Whitill | POISON_LILY | 7/262144 |
| VeryHard | Viridia | Box-Cave2 | 9/16384 |
| VeryHard | Viridia | SAVAGE_WOLF | 9/1024 |
| VeryHard | Skyly | HIDOOM | 5/512 |
| VeryHard | Skyly | MIGIUM | 5/512 |
| VeryHard | Pinkal | Box-Cave2 | 9/16384 |
| VeryHard | Redria | SAVAGE_WOLF | 9/1024 |
| VeryHard | Oran | HIDOOM | 5/512 |
| VeryHard | Oran | MIGIUM | 5/512 |

### 0x001003 — AGITO  _Weapon-Hunter / Axe_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Purplenum | DARK_BELRA | 1/128 |
| Normal | Whitill | DARK_BELRA | 1/128 |
| Hard | Viridia | DARK_BELRA | 3/1024 |
| Hard | Skyly | GUIL_SHARK | 7/262144 |
| Hard | Skyly | POISON_LILY | 7/262144 |
| Hard | Pinkal | DARK_BELRA | 5/512 |
| VeryHard | Greennill | Box-Cave2 | 9/16384 |
| VeryHard | Greennill | SAVAGE_WOLF | 1/1024 |
| VeryHard | Skyly | SINOW_BEAT | 5/512 |
| VeryHard | Redria | Box-Cave2 | 9/16384 |
| VeryHard | Oran | SINOW_BEAT | 11/1024 |
| VeryHard | Yellowboze | SAVAGE_WOLF | 9/1024 |

### 0x001004 — AGITO  _Weapon-Hunter / Axe_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | DARK_BELRA | 1/128 |
| Normal | Pinkal | DARK_BELRA | 1/128 |
| Hard | Greennill | DARK_BELRA | 5/512 |
| Hard | Purplenum | GUIL_SHARK | 7/262144 |
| Hard | Purplenum | POISON_LILY | 7/262144 |
| Hard | Redria | DARK_BELRA | 3/1024 |
| VeryHard | Skyly | Box-Cave2 | 9/16384 |
| VeryHard | Skyly | SAVAGE_WOLF | 9/1024 |
| VeryHard | Bluefull | SAVAGE_WOLF | 1/1024 |
| VeryHard | Oran | Box-Cave2 | 9/16384 |
| VeryHard | Oran | SAVAGE_WOLF | 1/1024 |
| VeryHard | Whitill | SAVAGE_WOLF | 1/1024 |

### 0x001005 — AGITO  _Weapon-Hunter / Axe_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | DARK_BELRA | 1/128 |
| Normal | Redria | DARK_BELRA | 1/128 |
| Hard | Skyly | DARK_BELRA | 3/1024 |
| Hard | Oran | DARK_BELRA | 5/512 |
| Hard | Oran | GUIL_SHARK | 7/262144 |
| Hard | Oran | POISON_LILY | 7/262144 |
| VeryHard | Skyly | BULK | 5/512 |
| VeryHard | Bluefull | Box-Cave2 | 9/16384 |
| VeryHard | Purplenum | SAVAGE_WOLF | 9/1024 |
| VeryHard | Oran | BULK | 5/512 |
| VeryHard | Oran | GUIL_SHARK | 11/1024 |
| VeryHard | Yellowboze | Box-Cave2 | 9/16384 |

### 0x001006 — AGITO  _Weapon-Hunter / Axe_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Skyly | DARK_BELRA | 1/128 |
| Normal | Oran | DARK_BELRA | 1/128 |
| Hard | Bluefull | DARK_BELRA | 5/512 |
| Hard | Yellowboze | DARK_BELRA | 3/1024 |
| Hard | Yellowboze | GUIL_SHARK | 7/262144 |
| Hard | Yellowboze | POISON_LILY | 7/262144 |
| VeryHard | Skyly | GUIL_SHARK | 11/1024 |
| VeryHard | Purplenum | Box-Cave2 | 9/16384 |
| VeryHard | Pinkal | SAVAGE_WOLF | 1/1024 |
| VeryHard | Whitill | Box-Cave2 | 9/16384 |

### 0x001101 — SOUL BANISH  _Weapon-Hunter / Twin Saber_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Bluefull | DIMENIAN | 13/16384 |
| Ultimate | Greennill | GARANZ | 7/1024 |

### 0x001200 — SPREAD NEEDLE  _Weapon-Hunter / J-Cutter/Spread Needle_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | CLAW | 1/32768 |
| VeryHard | Viridia | DIMENIAN | 13/16384 |
| VeryHard | Greennill | CLAW | 1/32768 |
| VeryHard | Skyly | CLAW | 1/32768 |
| VeryHard | Bluefull | CLAW | 1/32768 |
| VeryHard | Pinkal | CLAW | 1/32768 |
| VeryHard | Redria | CLAW | 1/32768 |
| VeryHard | Oran | CLAW | 1/32768 |
| VeryHard | Yellowboze | CLAW | 1/32768 |
| VeryHard | Whitill | CLAW | 1/32768 |
| Ultimate | Viridia | DARK_BELRA | 7/1024 |

### 0x001300 — HOLY RAY  _Weapon-Ranger / Launcher_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | CHAOS_BRINGER | 13/1048576 |
| Hard | Bluefull | CHAOS_BRINGER | 13/1048576 |
| Hard | Pinkal | CHAOS_BRINGER | 13/1048576 |
| Hard | Oran | CHAOS_BRINGER | 13/1048576 |
| Hard | Whitill | CHAOS_BRINGER | 13/1048576 |
| VeryHard | Viridia | CHAOS_BRINGER | 7/131072 |
| Ultimate | Viridia | Box-Ruins1 | 11/262144 |
| Ultimate | Bluefull | Box-Ruins1 | 11/262144 |
| Ultimate | Pinkal | DELSABER | 7/1024 |
| Ultimate | Oran | Box-Ruins1 | 11/262144 |

### 0x001400 — INFERNO BAZOOKA  _Weapon-Ranger / Launcher_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | GARANZ | 5/4096 |
| VeryHard | Purplenum | DIMENIAN | 13/16384 |
| VeryHard | Purplenum | GARANZ | 5/4096 |
| VeryHard | Pinkal | GARANZ | 5/4096 |
| VeryHard | Yellowboze | GARANZ | 11/8192 |
| VeryHard | Whitill | GARANZ | 5/4096 |
| Ultimate | Viridia | Box-Ruins2 | 1/16384 |
| Ultimate | Greennill | Box-Ruins2 | 1/16384 |
| Ultimate | Skyly | Box-Ruins2 | 1/16384 |
| Ultimate | Bluefull | Box-Ruins2 | 1/16384 |
| Ultimate | Purplenum | Box-Ruins2 | 1/16384 |
| Ultimate | Pinkal | Box-Ruins2 | 1/16384 |
| Ultimate | Redria | Box-Ruins2 | 1/16384 |
| Ultimate | Oran | Box-Ruins2 | 1/16384 |
| Ultimate | Yellowboze | Box-Ruins2 | 1/16384 |
| Ultimate | Whitill | Box-Ruins2 | 1/16384 |

### 0x001500 — FLAME VISIT  _Weapon-Ranger / Launcher_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | CHAOS_BRINGER | 13/1048576 |
| Hard | Skyly | CHAOS_BRINGER | 13/1048576 |
| Hard | Purplenum | CHAOS_BRINGER | 13/1048576 |
| Hard | Redria | CHAOS_BRINGER | 13/1048576 |
| Hard | Yellowboze | CHAOS_BRINGER | 13/1048576 |
| VeryHard | Viridia | POUILLY_SLIME | 13/16 |
| VeryHard | Greennill | DIMENIAN | 13/16384 |
| VeryHard | Greennill | GARANZ | 5/4096 |
| VeryHard | Greennill | POUILLY_SLIME | 13/16 |
| VeryHard | Skyly | GARANZ | 5/4096 |
| VeryHard | Skyly | POUILLY_SLIME | 13/16 |
| VeryHard | Bluefull | GARANZ | 5/4096 |
| VeryHard | Bluefull | POUILLY_SLIME | 7/8 |
| VeryHard | Purplenum | POUILLY_SLIME | 13/16 |
| VeryHard | Pinkal | POUILLY_SLIME | 13/16 |
| VeryHard | Redria | GARANZ | 5/4096 |
| VeryHard | Redria | POUILLY_SLIME | 13/16 |
| VeryHard | Oran | GARANZ | 5/4096 |
| VeryHard | Oran | POUILLY_SLIME | 13/16 |
| VeryHard | Yellowboze | POUILLY_SLIME | 7/8 |
| VeryHard | Whitill | POUILLY_SLIME | 7/8 |
| Ultimate | Greennill | Box-Cave2 | 1/512 |
| Ultimate | Bluefull | Box-Cave2 | 1/512 |
| Ultimate | Pinkal | Box-Cave2 | 1/512 |
| Ultimate | Redria | DELSABER | 7/1024 |
| Ultimate | Oran | Box-Cave2 | 1/512 |
| Ultimate | Whitill | Box-Cave2 | 1/512 |

### 0x001D00 — PSYCHO WAND  _Weapon-Force / Cannon_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | CHAOS_SORCERER | 1/524288 |
| VeryHard | Pinkal | CHAOS_SORCERER | 1/524288 |

### 0x001E00 — HEAVEN PUNISHER  _Weapon-Ranger / Psycho-type_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | CHAOS_BRINGER | 1/524288 |
| VeryHard | Redria | CHAOS_BRINGER | 1/524288 |
| Ultimate | Viridia | DARK_GUNNER | 13/4194304 |
| Ultimate | Greennill | DARK_GUNNER | 13/4194304 |
| Ultimate | Skyly | DARK_GUNNER | 13/4194304 |
| Ultimate | Bluefull | DARK_GUNNER | 13/4194304 |
| Ultimate | Purplenum | DARK_GUNNER | 13/4194304 |
| Ultimate | Pinkal | DARK_GUNNER | 13/4194304 |
| Ultimate | Redria | DARK_GUNNER | 13/4194304 |
| Ultimate | Oran | DARK_GUNNER | 13/4194304 |
| Ultimate | Yellowboze | DARK_GUNNER | 13/4194304 |
| Ultimate | Whitill | DARK_GUNNER | 13/4194304 |

### 0x001F00 — LAVIS CANNON  _Weapon-Hunter / J-Blade_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Bluefull | CHAOS_BRINGER | 1/524288 |
| VeryHard | Whitill | CHAOS_BRINGER | 1/524288 |
| Ultimate | Viridia | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Greennill | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Skyly | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Bluefull | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Purplenum | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Pinkal | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Redria | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Oran | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Yellowboze | POFUILLY_SLIME | 13/4194304 |
| Ultimate | Whitill | POFUILLY_SLIME | 13/4194304 |

### 0x002000 — VICTOR AXE  _Weapon-Hunter / Axe special_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | Box-Forest2 | 5/1024 |
| Ultimate | Greennill | Box-Forest2 | 5/1024 |
| Ultimate | Skyly | Box-Forest2 | 5/1024 |
| Ultimate | Bluefull | Box-Forest2 | 5/1024 |
| Ultimate | Purplenum | Box-Forest2 | 5/1024 |
| Ultimate | Pinkal | Box-Forest2 | 5/1024 |
| Ultimate | Redria | Box-Forest2 | 5/1024 |
| Ultimate | Oran | Box-Forest2 | 5/1024 |
| Ultimate | Yellowboze | Box-Forest2 | 5/1024 |
| Ultimate | Whitill | Box-Forest2 | 5/1024 |

### 0x002100 — CHAIN SAWD  _Weapon-Hunter / Dual saw_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Skyly | DIMENIAN | 13/16384 |
| VeryHard | Purplenum | SO_DIMENIAN | 9/65536 |
| VeryHard | Pinkal | SO_DIMENIAN | 9/65536 |
| VeryHard | Redria | SO_DIMENIAN | 9/65536 |
| VeryHard | Yellowboze | SO_DIMENIAN | 9/65536 |
| VeryHard | Whitill | BULK | 9/65536 |
| Ultimate | Greennill | Box-Ruins1 | 11/262144 |
| Ultimate | Skyly | EVIL_SHARK | 7/32 |
| Ultimate | Purplenum | Box-Ruins1 | 11/262144 |
| Ultimate | Oran | DELSABER | 7/1024 |
| Ultimate | Yellowboze | Box-Ruins1 | 11/262144 |

### 0x002200 — CADUCEUS  _Weapon-Force / Caduceus_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | LA_DIMENIAN | 1/4096 |
| VeryHard | Bluefull | LA_DIMENIAN | 1/4096 |
| VeryHard | Pinkal | LA_DIMENIAN | 1/4096 |
| VeryHard | Oran | LA_DIMENIAN | 1/4096 |
| VeryHard | Whitill | LA_DIMENIAN | 1/4096 |

### 0x002300 — STING TIP  _Weapon-Hunter / Sting Tip_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Pinkal | CHAOS_SORCERER | 11/65536 |
| Hard | Redria | CHAOS_SORCERER | 11/65536 |
| Hard | Oran | CHAOS_SORCERER | 11/65536 |
| Hard | Yellowboze | CHAOS_SORCERER | 11/65536 |
| Hard | Whitill | CHAOS_SORCERER | 11/65536 |
| VeryHard | Yellowboze | DIMENIAN | 13/16384 |
| Ultimate | Viridia | Box-Cave1 | 3/8192 |
| Ultimate | Skyly | Box-Cave1 | 3/8192 |
| Ultimate | Purplenum | Box-Cave1 | 3/8192 |
| Ultimate | Yellowboze | Box-Cave1 | 3/8192 |

### 0x002400 — MAGICAL PIECE  _Weapon-Hunter / Piece_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | LA_DIMENIAN | 1/4096 |
| VeryHard | Skyly | LA_DIMENIAN | 1/4096 |
| VeryHard | Purplenum | LA_DIMENIAN | 1/4096 |
| VeryHard | Pinkal | DIMENIAN | 13/16384 |
| VeryHard | Redria | LA_DIMENIAN | 1/4096 |
| VeryHard | Yellowboze | LA_DIMENIAN | 1/4096 |
| Ultimate | Viridia | Box-Mine2 | 1/16384 |
| Ultimate | Greennill | Box-Mine2 | 1/16384 |
| Ultimate | Skyly | Box-Mine2 | 1/16384 |
| Ultimate | Skyly | Box-Ruins1 | 11/262144 |
| Ultimate | Bluefull | Box-Mine2 | 1/16384 |
| Ultimate | Purplenum | Box-Mine2 | 1/16384 |
| Ultimate | Purplenum | DELSABER | 7/1024 |
| Ultimate | Pinkal | Box-Mine2 | 1/16384 |
| Ultimate | Pinkal | Box-Ruins1 | 11/262144 |
| Ultimate | Redria | Box-Mine2 | 1/16384 |
| Ultimate | Oran | Box-Mine2 | 1/16384 |
| Ultimate | Yellowboze | Box-Mine2 | 1/16384 |
| Ultimate | Whitill | Box-Mine2 | 1/16384 |
| Ultimate | Whitill | Box-Ruins1 | 11/262144 |

### 0x002500 — TECHNICAL CROZIER  _Weapon-Force / Crozier_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Pinkal | CHAOS_SORCERER | 3/2097152 |
| Hard | Viridia | CHAOS_SORCERER | 11/65536 |
| Hard | Greennill | CHAOS_SORCERER | 11/65536 |
| Hard | Skyly | CHAOS_SORCERER | 11/65536 |
| Hard | Bluefull | CHAOS_SORCERER | 11/65536 |
| Hard | Purplenum | CHAOS_SORCERER | 11/65536 |
| VeryHard | Greennill | CHAOS_SORCERER | 1/8192 |
| VeryHard | Skyly | CHAOS_SORCERER | 1/8192 |
| VeryHard | Oran | CHAOS_SORCERER | 1/8192 |
| Ultimate | Greennill | Box-Cave1 | 3/8192 |
| Ultimate | Bluefull | Box-Cave1 | 3/8192 |
| Ultimate | Pinkal | Box-Cave1 | 3/8192 |
| Ultimate | Oran | Box-Cave1 | 3/8192 |
| Ultimate | Whitill | Box-Cave1 | 3/8192 |

### 0x002600 — SUPPRESSED GUN  _Weapon-Ranger / Suppressed_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | GILLCHIC | 7/8192 |
| Hard | Greennill | GILLCHIC | 7/8192 |
| Hard | Skyly | GILLCHIC | 7/8192 |
| Hard | Bluefull | GILLCHIC | 7/8192 |
| Hard | Purplenum | GILLCHIC | 7/8192 |
| Hard | Pinkal | GILLCHIC | 7/8192 |
| Hard | Redria | GILLCHIC | 7/8192 |
| Hard | Oran | GILLCHIC | 7/8192 |
| Hard | Yellowboze | GILLCHIC | 7/8192 |
| Hard | Whitill | GILLCHIC | 7/8192 |
| VeryHard | Bluefull | BULK | 5/2048 |
| VeryHard | Purplenum | BULK | 5/2048 |
| VeryHard | Pinkal | BULK | 5/2048 |
| VeryHard | Redria | BULK | 5/2048 |
| VeryHard | Yellowboze | BULK | 5/2048 |
| Ultimate | Viridia | Box-Cave2 | 1/512 |
| Ultimate | Skyly | Box-Cave2 | 1/512 |
| Ultimate | Purplenum | Box-Cave2 | 1/512 |
| Ultimate | Yellowboze | Box-Cave2 | 1/512 |

### 0x002700 — ANCIENT SABER  _Weapon-Hunter / special 0x27_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | SAVAGE_WOLF | 11/256 |
| Ultimate | Skyly | SAVAGE_WOLF | 11/256 |
| Ultimate | Purplenum | SAVAGE_WOLF | 11/256 |
| Ultimate | Redria | SAVAGE_WOLF | 11/256 |
| Ultimate | Yellowboze | SAVAGE_WOLF | 11/256 |

### 0x002800 — HARISEN BATTLE FAN  _Weapon-Hunter / special 0x28_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | MIGIUM | 13/8192 |
| Ultimate | Bluefull | MIGIUM | 13/8192 |
| Ultimate | Pinkal | MIGIUM | 13/8192 |
| Ultimate | Oran | MIGIUM | 13/8192 |

### 0x002A00 — AKIKO'S WOK  _Weapon-Hunter / special 0x2A_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | HIDOOM | 5/32768 |
| Ultimate | Skyly | HIDOOM | 5/32768 |
| Ultimate | Purplenum | HIDOOM | 5/32768 |
| Ultimate | Redria | HIDOOM | 5/32768 |
| Ultimate | Yellowboze | HIDOOM | 5/32768 |

### 0x002C00 — ELYSION  _Weapon-Force / special 0x2C_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | Box-Mine2 | 13/131072 |
| Ultimate | Greennill | Box-Mine2 | 13/131072 |
| Ultimate | Purplenum | Box-Mine2 | 13/131072 |
| Ultimate | Redria | Box-Mine2 | 13/131072 |
| Ultimate | Whitill | Box-Mine2 | 13/131072 |

### 0x002D00 — RED SABER  _Weapon-Hunter / special 0x2D_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | SAVAGE_WOLF | 11/256 |
| Ultimate | Bluefull | SAVAGE_WOLF | 11/256 |
| Ultimate | Pinkal | SAVAGE_WOLF | 11/256 |
| Ultimate | Oran | SAVAGE_WOLF | 11/256 |
| Ultimate | Whitill | SAVAGE_WOLF | 11/256 |

### 0x002E00 — METEOR CUDGEL  _Weapon-Hunter / special 0x2E_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | CHAOS_BRINGER | 3/8192 |
| Ultimate | Whitill | CHAOS_BRINGER | 11/4194304 |

### 0x002F00 — MONKEY KING BAR  _Weapon-Hunter / special 0x2F_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Oran | SO_DIMENIAN | 1/524288 |
| Ultimate | Greennill | GIGOBOOMA | 7/262144 |
| Ultimate | Bluefull | GIGOBOOMA | 7/262144 |
| Ultimate | Oran | GIGOBOOMA | 7/262144 |

### 0x003100 — HUGE BATTLE FAN  _Weapon-Hunter / special 0x31_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | DELSABER | 1/131072 |

### 0x003300 — SEALED J-SWORD  _Weapon-Hunter / special 0x33_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | DELSABER | 1/524288 |
| Ultimate | Viridia | DELSABER | 13/524288 |
| Ultimate | Greennill | DELSABER | 13/524288 |
| Ultimate | Bluefull | DELSABER | 13/524288 |
| Ultimate | Whitill | DELSABER | 13/524288 |

### 0x003400 — RED SWORD  _Weapon-Hunter / special 0x34_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | GRASS_ASSASSIN | 1/512 |
| Ultimate | Greennill | GRASS_ASSASSIN | 1/512 |
| Ultimate | Skyly | GRASS_ASSASSIN | 1/512 |
| Ultimate | Bluefull | GRASS_ASSASSIN | 1/512 |
| Ultimate | Purplenum | GRASS_ASSASSIN | 1/512 |
| Ultimate | Pinkal | GRASS_ASSASSIN | 1/512 |
| Ultimate | Redria | GRASS_ASSASSIN | 1/512 |
| Ultimate | Oran | GRASS_ASSASSIN | 1/512 |
| Ultimate | Yellowboze | GRASS_ASSASSIN | 1/512 |

### 0x003500 — CRAZY TUNE  _Weapon-Force / special 0x35_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | SINOW_BEAT | 5/4194304 |
| Ultimate | Bluefull | SINOW_BEAT | 5/4194304 |
| Ultimate | Pinkal | SINOW_BEAT | 5/4194304 |
| Ultimate | Redria | SINOW_BEAT | 5/4194304 |
| Ultimate | Whitill | SINOW_BEAT | 5/4194304 |

### 0x003600 — TWIN CHAKRAM  _Weapon-Hunter / special 0x36_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Pinkal | GARANZ | 9/16384 |
| Ultimate | Oran | GARANZ | 9/16384 |

### 0x003800 — LAVIS BLADE  _Weapon-Hunter / special 0x38_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Bluefull | CHAOS_BRINGER | 7/4194304 |
| Ultimate | Oran | CHAOS_BRINGER | 7/4194304 |

### 0x003900 — RED DAGGER  _Weapon-Hunter / special 0x39_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | EVIL_SHARK | 1/512 |
| Ultimate | Greennill | EVIL_SHARK | 1/512 |
| Ultimate | Bluefull | EVIL_SHARK | 1/512 |
| Ultimate | Purplenum | EVIL_SHARK | 1/512 |
| Ultimate | Pinkal | EVIL_SHARK | 1/512 |
| Ultimate | Redria | EVIL_SHARK | 1/512 |
| Ultimate | Oran | EVIL_SHARK | 1/512 |
| Ultimate | Yellowboze | EVIL_SHARK | 1/512 |
| Ultimate | Whitill | EVIL_SHARK | 1/512 |

### 0x003A00 — MADAM'S PARASOL  _Weapon-Hunter / special 0x3A_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Bluefull | BULCLAW | 7/2097152 |

### 0x003B00 — MADAM'S UMBRELLA  _Weapon-Hunter / special 0x3B_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Pinkal | HILDEBEAR | 7/65536 |
| Ultimate | Redria | HILDEBEAR | 7/65536 |
| Ultimate | Oran | HILDEBEAR | 7/65536 |
| Ultimate | Yellowboze | HILDEBEAR | 7/65536 |
| Ultimate | Whitill | HILDEBEAR | 7/65536 |

### 0x003C00 — IMPERIAL PICK  _Weapon-Hunter / special 0x3C_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | LA_DIMENIAN | 1/16 |
| Ultimate | Greennill | LA_DIMENIAN | 1/16 |
| Ultimate | Skyly | LA_DIMENIAN | 1/16 |
| Ultimate | Bluefull | LA_DIMENIAN | 1/16 |
| Ultimate | Purplenum | LA_DIMENIAN | 1/16 |
| Ultimate | Pinkal | LA_DIMENIAN | 1/16 |
| Ultimate | Oran | LA_DIMENIAN | 1/16 |
| Ultimate | Yellowboze | LA_DIMENIAN | 1/16 |
| Ultimate | Whitill | LA_DIMENIAN | 1/16 |

### 0x003D00 — BERDYSH  _Weapon-Hunter / special 0x3D_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Purplenum | CLAW | 1/524288 |
| Ultimate | Greennill | RAG_RAPPY | 11/524288 |
| Ultimate | Purplenum | RAG_RAPPY | 11/524288 |
| Ultimate | Redria | RAG_RAPPY | 11/524288 |
| Ultimate | Oran | RAG_RAPPY | 11/524288 |

### 0x003E00 — RED PARTISAN  _Weapon-Hunter / special 0x3E_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | CANANE | 11/131072 |
| Ultimate | Greennill | CANANE | 11/131072 |
| Ultimate | Skyly | CANANE | 11/131072 |
| Ultimate | Bluefull | CANANE | 11/131072 |
| Ultimate | Purplenum | CANANE | 11/131072 |
| Ultimate | Pinkal | CANANE | 11/131072 |
| Ultimate | Redria | CANANE | 11/131072 |
| Ultimate | Oran | CANANE | 11/131072 |
| Ultimate | Yellowboze | CANANE | 11/131072 |
| Ultimate | Whitill | CANANE | 11/4096 |

### 0x003F00 — FLIGHT CUTTER  _Weapon-Hunter / special 0x3F_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Whitill | GRASS_ASSASSIN | 11/4194304 |

### 0x004100 — RED SLICER  _Weapon-Hunter / special 0x41_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | DIMENIAN | 9/524288 |
| Ultimate | Greennill | DIMENIAN | 9/524288 |
| Ultimate | Skyly | DIMENIAN | 9/524288 |
| Ultimate | Bluefull | DIMENIAN | 9/524288 |
| Ultimate | Purplenum | DIMENIAN | 9/524288 |
| Ultimate | Redria | DIMENIAN | 9/524288 |
| Ultimate | Oran | DIMENIAN | 9/524288 |
| Ultimate | Yellowboze | DIMENIAN | 9/524288 |
| Ultimate | Whitill | DIMENIAN | 9/524288 |

### 0x004200 — HANDGUN:GULD  _Weapon-Ranger / special 0x42_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Purplenum | CHAOS_BRINGER | 7/4194304 |
| Ultimate | Redria | CHAOS_BRINGER | 7/4194304 |

### 0x004300 — HANDGUN:MILLA  _Weapon-Ranger / special 0x43_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | CHAOS_BRINGER | 7/4194304 |
| Ultimate | Yellowboze | CHAOS_BRINGER | 7/4194304 |

### 0x004400 — RED HANDGUN  _Weapon-Ranger / special 0x44_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | GOBOOMA | 11/256 |
| Ultimate | Greennill | GOBOOMA | 11/256 |
| Ultimate | Skyly | GOBOOMA | 11/256 |
| Ultimate | Bluefull | GOBOOMA | 11/256 |
| Ultimate | Purplenum | GOBOOMA | 11/256 |
| Ultimate | Pinkal | GOBOOMA | 11/256 |
| Ultimate | Redria | GOBOOMA | 11/256 |
| Ultimate | Oran | GOBOOMA | 11/256 |
| Ultimate | Yellowboze | GOBOOMA | 11/256 |
| Ultimate | Whitill | GOBOOMA | 11/256 |

### 0x004500 — FROZEN SHOOTER  _Weapon-Ranger / special 0x45_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Skyly | POFUILLY_SLIME | 1/524288 |
| VeryHard | Yellowboze | DEATH_GUNNER | 1/524288 |
| Ultimate | Viridia | HILDEBLUE | 3/256 |
| Ultimate | Greennill | HILDEBLUE | 3/256 |
| Ultimate | Skyly | HILDEBLUE | 3/256 |
| Ultimate | Bluefull | HILDEBLUE | 3/256 |
| Ultimate | Purplenum | HILDEBLUE | 3/256 |
| Ultimate | Pinkal | HILDEBLUE | 3/256 |
| Ultimate | Redria | HILDEBLUE | 3/256 |
| Ultimate | Oran | HILDEBLUE | 3/256 |
| Ultimate | Yellowboze | HILDEBLUE | 3/256 |
| Ultimate | Whitill | HILDEBLUE | 3/256 |

### 0x004600 — ANTI ANDROID RIFLE  _Weapon-Ranger / special 0x46_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | DUBCHIC | 7/256 |
| Ultimate | Purplenum | DUBCHIC | 7/256 |
| Ultimate | Yellowboze | DUBCHIC | 7/256 |

### 0x004700 — ROCKET PUNCH  _Weapon-Ranger / special 0x47_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Purplenum | DARK_BELRA | 5/524288 |

### 0x004900 — TWIN PSYCHOGUN  _Weapon-Ranger / special 0x49_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Redria | DARK_GUNNER | 1/524288 |
| Ultimate | Pinkal | SO_DIMENIAN | 13/1048576 |
| Ultimate | Redria | SO_DIMENIAN | 13/1048576 |
| Ultimate | Oran | SO_DIMENIAN | 13/1048576 |
| Ultimate | Yellowboze | SO_DIMENIAN | 13/1048576 |
| Ultimate | Whitill | SO_DIMENIAN | 13/1048576 |

### 0x004C00 — RED MECHGUN  _Weapon-Ranger / special 0x4C_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | PAL_SHARK | 9/262144 |
| Ultimate | Skyly | PAL_SHARK | 9/262144 |
| Ultimate | Bluefull | PAL_SHARK | 9/262144 |
| Ultimate | Purplenum | PAL_SHARK | 9/262144 |
| Ultimate | Oran | PAL_SHARK | 9/262144 |
| Ultimate | Yellowboze | PAL_SHARK | 9/262144 |

### 0x004E00 — PANZER FAUST  _Weapon-Ranger / special 0x4E_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Pinkal | CHAOS_BRINGER | 1/524288 |
| Ultimate | Viridia | MIGIUM | 5/1048576 |
| Ultimate | Greennill | HIDOOM | 5/1048576 |
| Ultimate | Skyly | MIGIUM | 5/1048576 |
| Ultimate | Bluefull | HIDOOM | 5/1048576 |
| Ultimate | Purplenum | MIGIUM | 5/1048576 |
| Ultimate | Pinkal | HIDOOM | 5/1048576 |
| Ultimate | Redria | MIGIUM | 5/1048576 |
| Ultimate | Oran | HIDOOM | 5/1048576 |
| Ultimate | Yellowboze | MIGIUM | 5/1048576 |
| Ultimate | Whitill | HIDOOM | 5/1048576 |

### 0x004F00 — SUMMIT MOON  _Weapon-Force / special 0x4F_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Pinkal | CANADINE | 9/256 |
| Ultimate | Pinkal | CANADINE_GROUP | 9/256 |
| Ultimate | Redria | CANADINE | 9/256 |
| Ultimate | Redria | CANADINE_GROUP | 9/256 |
| Ultimate | Oran | CANADINE | 9/256 |
| Ultimate | Oran | CANADINE_GROUP | 9/256 |
| Ultimate | Yellowboze | CANADINE | 9/256 |
| Ultimate | Yellowboze | CANADINE_GROUP | 9/256 |
| Ultimate | Whitill | CANADINE | 9/256 |
| Ultimate | Whitill | CANADINE_GROUP | 9/256 |

### 0x005000 — WINDMILL  _Weapon-Hunter / special 0x50_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | CHAOS_SORCERER | 9/2097152 |
| Ultimate | Skyly | CHAOS_SORCERER | 9/2097152 |
| Ultimate | Purplenum | CHAOS_SORCERER | 9/2097152 |
| Ultimate | Oran | CHAOS_SORCERER | 9/2097152 |
| Ultimate | Whitill | CHAOS_SORCERER | 9/2097152 |

### 0x005100 — EVIL CURST  _Weapon-Force / special 0x51_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Bluefull | CHAOS_SORCERER | 1/524288 |
| Ultimate | Skyly | GUIL_SHARK | 9/2097152 |
| Ultimate | Purplenum | GUIL_SHARK | 9/2097152 |
| Ultimate | Yellowboze | GUIL_SHARK | 9/2097152 |

### 0x005200 — FLOWER CANE  _Weapon-Force / special 0x52_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | RAG_RAPPY | 11/1048576 |
| Ultimate | Bluefull | RAG_RAPPY | 11/1048576 |
| Ultimate | Pinkal | RAG_RAPPY | 11/1048576 |
| Ultimate | Yellowboze | RAG_RAPPY | 11/1048576 |
| Ultimate | Whitill | RAG_RAPPY | 11/1048576 |

### 0x005500 — RABBIT WAND  _Weapon-Force / special 0x55_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Whitill | CHAOS_SORCERER | 1/524288 |
| Ultimate | Greennill | GUIL_SHARK | 1/65536 |
| Ultimate | Bluefull | GUIL_SHARK | 1/65536 |
| Ultimate | Pinkal | GUIL_SHARK | 1/65536 |
| Ultimate | Oran | GUIL_SHARK | 1/65536 |
| Ultimate | Whitill | GUIL_SHARK | 1/65536 |

### 0x005600 — PLANTAIN LEAF  _Weapon-Force / special 0x56_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | GIGOBOOMA | 11/8192 |
| Ultimate | Skyly | GIGOBOOMA | 11/8192 |
| Ultimate | Purplenum | GIGOBOOMA | 11/8192 |
| Ultimate | Pinkal | GIGOBOOMA | 11/8192 |
| Ultimate | Whitill | GIGOBOOMA | 11/8192 |

### 0x005700 — DEMONIC FORK  _Weapon-Hunter / special 0x57_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | CHAOS_SORCERER | 5/32768 |
| Ultimate | Bluefull | CHAOS_SORCERER | 5/32768 |
| Ultimate | Pinkal | CLAW | 13/131072 |
| Ultimate | Redria | CHAOS_SORCERER | 5/32768 |
| Ultimate | Yellowboze | CHAOS_SORCERER | 5/32768 |

### 0x005A00 — PROPHETS OF MOTAV  _Weapon-Force / special 0x5A_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Pinkal | CHAOS_SORCERER | 9/4194304 |

### 0x005B00 — THE SIGH OF A GOD  _Weapon-Force / special 0x5B_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | HILDEBEAR | 3/131072 |
| Ultimate | Greennill | HILDEBEAR | 3/131072 |
| Ultimate | Bluefull | HILDEBEAR | 3/131072 |
| Ultimate | Purplenum | HILDEBEAR | 3/131072 |

### 0x005C00 — TWINKLE STAR  _Weapon-Force / special 0x5C_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | CANADINE | 9/256 |
| Ultimate | Viridia | CANADINE_GROUP | 9/256 |
| Ultimate | Greennill | CANADINE | 9/256 |
| Ultimate | Greennill | CANADINE_GROUP | 9/256 |
| Ultimate | Bluefull | CANADINE | 9/256 |
| Ultimate | Bluefull | CANADINE_GROUP | 9/256 |
| Ultimate | Purplenum | CANADINE | 9/256 |
| Ultimate | Purplenum | CANADINE_GROUP | 9/256 |

### 0x005E00 — TWIN BLAZE  _Weapon-Hunter / special 0x5E_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | POUILLY_SLIME | 9/1024 |
| Ultimate | Greennill | POUILLY_SLIME | 9/1024 |
| Ultimate | Skyly | POUILLY_SLIME | 9/1024 |
| Ultimate | Bluefull | POUILLY_SLIME | 9/1024 |
| Ultimate | Purplenum | POUILLY_SLIME | 9/1024 |
| Ultimate | Pinkal | POUILLY_SLIME | 9/1024 |
| Ultimate | Redria | POUILLY_SLIME | 9/1024 |
| Ultimate | Oran | POUILLY_SLIME | 11/1024 |
| Ultimate | Yellowboze | POUILLY_SLIME | 9/1024 |
| Ultimate | Whitill | POUILLY_SLIME | 9/1024 |

### 0x006100 — PANTHER'S CLAW  _Weapon-Hunter / special 0x61_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Yellowboze | SINOW_BEAT | 9/4194304 |

### 0x006500 — YASMINKOV 3000R  _Weapon-Ranger / special 0x65_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | NAR_LILY | 11/256 |
| Ultimate | Greennill | NAR_LILY | 11/256 |
| Ultimate | Skyly | NAR_LILY | 11/256 |
| Ultimate | Bluefull | NAR_LILY | 11/256 |
| Ultimate | Purplenum | NAR_LILY | 11/256 |
| Ultimate | Pinkal | NAR_LILY | 11/256 |
| Ultimate | Redria | NAR_LILY | 11/256 |
| Ultimate | Oran | NAR_LILY | 11/256 |
| Ultimate | Yellowboze | NAR_LILY | 11/256 |
| Ultimate | Whitill | NAR_LILY | 13/128 |

### 0x006800 — BRANCH OF PAKUPAKU  _Weapon-Force / special 0x68_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | CHAOS_BRINGER | 11/4194304 |
| Ultimate | Pinkal | CHAOS_BRINGER | 11/4194304 |

### 0x006A00 — YASMINKOV 2000H  _Weapon-Ranger / special 0x6A_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | CLAW | 7/8192 |
| Ultimate | Skyly | CLAW | 7/8192 |
| Ultimate | Purplenum | CLAW | 7/8192 |
| Ultimate | Redria | CLAW | 7/8192 |
| Ultimate | Yellowboze | CLAW | 7/8192 |

### 0x006B00 — YASMINKOV 7000V  _Weapon-Ranger / special 0x6B_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | SO_DIMENIAN | 13/262144 |
| Ultimate | Greennill | SO_DIMENIAN | 13/262144 |
| Ultimate | Skyly | SO_DIMENIAN | 13/262144 |
| Ultimate | Bluefull | SO_DIMENIAN | 13/262144 |
| Ultimate | Purplenum | SO_DIMENIAN | 13/262144 |

### 0x006C00 — YASMINKOV 9200M  _Weapon-Ranger / special 0x6C_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | DUBCHIC | 1/524288 |
| Ultimate | Viridia | DUBCHIC | 1/512 |
| Ultimate | Greennill | DUBCHIC | 1/512 |
| Ultimate | Pinkal | DUBCHIC | 1/512 |
| Ultimate | Redria | DUBCHIC | 1/512 |
| Ultimate | Oran | DUBCHIC | 1/512 |
| Ultimate | Whitill | DUBCHIC | 1/512 |

### 0x01010C — Dragon Frame  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Redria | LA_DIMENIAN | 5/4096 |

### 0x010115 — Divinity Armor  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | SAVAGE_WOLF | 5/4096 |
| Hard | Bluefull | SAVAGE_WOLF | 5/4096 |
| Hard | Pinkal | SAVAGE_WOLF | 5/4096 |
| Hard | Redria | SAVAGE_WOLF | 5/4096 |
| Hard | Oran | SAVAGE_WOLF | 5/4096 |
| Hard | Whitill | SAVAGE_WOLF | 5/4096 |

### 0x010117 — Celestial Armor  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | DARK_BELRA | 9/2097152 |
| VeryHard | Greennill | DARK_BELRA | 9/2097152 |
| VeryHard | Bluefull | DARK_BELRA | 9/2097152 |
| VeryHard | Purplenum | DARK_BELRA | 9/2097152 |
| VeryHard | Pinkal | DARK_BELRA | 9/2097152 |
| VeryHard | Redria | DARK_BELRA | 1/32768 |
| VeryHard | Yellowboze | DARK_BELRA | 9/2097152 |
| VeryHard | Whitill | DARK_BELRA | 9/2097152 |
| Ultimate | Redria | GIGOBOOMA | 7/1024 |

### 0x010118 — HUNTER FIELD  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | CANANE | 1/8192 |
| Normal | Bluefull | CANANE | 1/8192 |
| Normal | Redria | CANANE | 1/8192 |
| Normal | Whitill | CANANE | 1/8192 |
| VeryHard | Skyly | RAG_RAPPY | 1/256 |
| VeryHard | Bluefull | RAG_RAPPY | 1/256 |
| VeryHard | Redria | Box-Forest2 | 1/256 |
| VeryHard | Yellowboze | RAG_RAPPY | 1/256 |

### 0x010119 — RANGER FIELD  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | CANANE | 1/8192 |
| Normal | Purplenum | CANANE | 1/8192 |
| Normal | Oran | CANANE | 1/8192 |
| VeryHard | Viridia | RAG_RAPPY | 1/256 |
| VeryHard | Greennill | RAG_RAPPY | 1/256 |
| VeryHard | Redria | Box-Cave3 | 5/1024 |
| VeryHard | Redria | RAG_RAPPY | 3/512 |
| VeryHard | Whitill | RAG_RAPPY | 1/256 |
| Ultimate | Viridia | Box-Cave1 | 7/1024 |
| Ultimate | Greennill | Box-Cave1 | 7/1024 |
| Ultimate | Skyly | Box-Cave1 | 7/1024 |
| Ultimate | Bluefull | Box-Cave1 | 7/1024 |
| Ultimate | Purplenum | Box-Cave1 | 7/1024 |
| Ultimate | Pinkal | Box-Cave1 | 7/1024 |
| Ultimate | Redria | Box-Cave1 | 7/1024 |
| Ultimate | Oran | Box-Cave1 | 7/1024 |
| Ultimate | Yellowboze | Box-Cave1 | 7/1024 |
| Ultimate | Whitill | Box-Cave1 | 7/1024 |

### 0x01011A — FORCE FIELD  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Skyly | CANANE | 1/8192 |
| Normal | Pinkal | CANANE | 1/8192 |
| Normal | Yellowboze | CANANE | 1/8192 |
| VeryHard | Purplenum | RAG_RAPPY | 1/256 |
| VeryHard | Pinkal | RAG_RAPPY | 1/256 |
| VeryHard | Redria | Box-Mine2 | 7/1024 |
| VeryHard | Oran | RAG_RAPPY | 1/256 |
| Ultimate | Skyly | HILDEBEAR | 7/1024 |

### 0x01011B — REVIVAL GARMENT  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | GUIL_SHARK | 7/262144 |
| Hard | Viridia | POISON_LILY | 7/262144 |
| Hard | Greennill | GUIL_SHARK | 7/262144 |
| Hard | Greennill | POISON_LILY | 7/262144 |
| Hard | Bluefull | GUIL_SHARK | 7/262144 |
| Hard | Bluefull | POISON_LILY | 7/262144 |
| Hard | Pinkal | GUIL_SHARK | 7/262144 |
| Hard | Pinkal | POISON_LILY | 7/262144 |
| Hard | Redria | DUBCHIC | 13/32768 |
| Hard | Redria | GUIL_SHARK | 7/262144 |
| Hard | Redria | POISON_LILY | 7/262144 |
| VeryHard | Purplenum | POISON_LILY | 9/8192 |
| VeryHard | Pinkal | POISON_LILY | 5/4096 |
| Ultimate | Viridia | Box-Mine1 | 13/2048 |
| Ultimate | Greennill | Box-Mine1 | 13/2048 |
| Ultimate | Skyly | Box-Mine1 | 13/2048 |
| Ultimate | Skyly | CANADINE | 7/1024 |
| Ultimate | Skyly | CANADINE_GROUP | 7/1024 |
| Ultimate | Bluefull | Box-Mine1 | 13/2048 |
| Ultimate | Purplenum | Box-Mine1 | 13/2048 |
| Ultimate | Pinkal | Box-Mine1 | 13/2048 |
| Ultimate | Redria | Box-Mine1 | 5/1024 |
| Ultimate | Oran | Box-Mine1 | 13/2048 |
| Ultimate | Yellowboze | Box-Mine1 | 13/2048 |
| Ultimate | Whitill | Box-Mine1 | 13/2048 |

### 0x01011C — SPIRIT GARMENT  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Redria | LA_DIMENIAN | 5/16384 |
| VeryHard | Skyly | POISON_LILY | 5/4096 |
| VeryHard | Bluefull | POISON_LILY | 5/4096 |

### 0x01011D — STINK FRAME  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | POISON_LILY | 5/4096 |
| VeryHard | Greennill | POISON_LILY | 5/4096 |

### 0x01011E — D-PARTS ver1.01  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Pinkal | NANO_DRAGON | 7/8192 |
| Hard | Redria | NANO_DRAGON | 7/8192 |
| Hard | Oran | NANO_DRAGON | 7/8192 |
| Hard | Yellowboze | NANO_DRAGON | 7/8192 |
| Hard | Whitill | NANO_DRAGON | 7/8192 |
| VeryHard | Viridia | POFUILLY_SLIME | 7/1024 |
| VeryHard | Greennill | POFUILLY_SLIME | 7/1024 |
| VeryHard | Bluefull | POFUILLY_SLIME | 7/1024 |
| VeryHard | Purplenum | POFUILLY_SLIME | 7/1024 |
| VeryHard | Pinkal | POFUILLY_SLIME | 7/1024 |
| VeryHard | Oran | POFUILLY_SLIME | 7/1024 |
| VeryHard | Yellowboze | POFUILLY_SLIME | 7/1024 |
| VeryHard | Whitill | POFUILLY_SLIME | 7/1024 |
| Ultimate | Viridia | SINOW_BEAT | 7/1024 |

### 0x01011F — D-PARTS ver2.10  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Redria | POFUILLY_SLIME | 7/8192 |

### 0x010120 — PARASITE WEAR:De Rol  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | DE_ROL_LE | 7/16 |
| Hard | Greennill | DE_ROL_LE | 7/16 |
| Hard | Skyly | DE_ROL_LE | 7/16 |
| Hard | Bluefull | DE_ROL_LE | 7/16 |
| Hard | Purplenum | DE_ROL_LE | 7/16 |
| Hard | Pinkal | DE_ROL_LE | 7/16 |
| Hard | Redria | DE_ROL_LE | 7/16 |
| Hard | Oran | DE_ROL_LE | 7/16 |
| Hard | Yellowboze | DE_ROL_LE | 7/16 |
| Hard | Whitill | DE_ROL_LE | 7/16 |
| VeryHard | Viridia | DE_ROL_LE | 3/8 |
| VeryHard | Greennill | DE_ROL_LE | 3/8 |
| VeryHard | Skyly | DE_ROL_LE | 3/8 |
| VeryHard | Bluefull | DE_ROL_LE | 3/8 |
| VeryHard | Purplenum | DE_ROL_LE | 3/8 |
| VeryHard | Pinkal | DE_ROL_LE | 3/8 |
| VeryHard | Redria | DE_ROL_LE | 3/8 |
| VeryHard | Oran | DE_ROL_LE | 3/8 |
| VeryHard | Yellowboze | DE_ROL_LE | 3/8 |
| VeryHard | Whitill | DE_ROL_LE | 3/8 |

### 0x010121 — PARASITE WEAR:Nelgal  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Redria | CLAW | 5/16384 |
| VeryHard | Redria | BOOMA | 7/4096 |
| VeryHard | Yellowboze | POISON_LILY | 5/4096 |
| VeryHard | Whitill | POISON_LILY | 5/4096 |
| Ultimate | Viridia | Box-Forest1 | 7/1024 |
| Ultimate | Greennill | Box-Forest1 | 7/1024 |
| Ultimate | Skyly | Box-Forest1 | 7/1024 |
| Ultimate | Bluefull | Box-Forest1 | 7/1024 |
| Ultimate | Purplenum | Box-Forest1 | 7/1024 |
| Ultimate | Pinkal | Box-Forest1 | 7/1024 |
| Ultimate | Redria | Box-Cave2 | 7/1024 |
| Ultimate | Oran | Box-Forest1 | 7/1024 |
| Ultimate | Yellowboze | Box-Forest1 | 7/1024 |
| Ultimate | Whitill | Box-Forest1 | 7/1024 |

### 0x010122 — PARASITE WEAR:Vajulla  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Redria | DIMENIAN | 13/16384 |

### 0x010123 — SENSE PLATE  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | CANANE | 5/16384 |
| Hard | Greennill | CANANE | 5/16384 |
| Hard | Skyly | CANANE | 5/16384 |
| VeryHard | Viridia | CANANE | 7/16384 |
| VeryHard | Bluefull | CANANE | 7/16384 |
| VeryHard | Purplenum | CANANE | 7/16384 |
| VeryHard | Oran | CANANE | 7/16384 |
| Ultimate | Viridia | Box-Mine1 | 7/1024 |
| Ultimate | Viridia | GUIL_SHARK | 7/1024 |
| Ultimate | Greennill | Box-Mine1 | 7/1024 |
| Ultimate | Skyly | Box-Mine1 | 7/1024 |
| Ultimate | Bluefull | Box-Mine1 | 7/1024 |
| Ultimate | Bluefull | DUBCHIC | 7/1024 |
| Ultimate | Purplenum | Box-Mine1 | 7/1024 |
| Ultimate | Pinkal | Box-Mine1 | 7/1024 |
| Ultimate | Redria | Box-Ruins1 | 7/1024 |
| Ultimate | Oran | Box-Mine1 | 7/1024 |
| Ultimate | Yellowboze | Box-Mine1 | 7/1024 |
| Ultimate | Whitill | Box-Mine1 | 7/1024 |

### 0x010124 — GRAVITON PLATE  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Bluefull | CANANE | 5/16384 |
| Hard | Purplenum | CANANE | 5/16384 |
| Hard | Pinkal | CANANE | 5/16384 |
| VeryHard | Greennill | CANANE | 7/16384 |
| VeryHard | Pinkal | CANANE | 7/16384 |
| VeryHard | Yellowboze | CANANE | 7/16384 |

### 0x010125 — ATTRIBUTE PLATE  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Redria | CANANE | 5/16384 |
| Hard | Oran | CANANE | 5/16384 |
| Hard | Yellowboze | CANANE | 5/16384 |
| Hard | Whitill | CANANE | 5/16384 |
| VeryHard | Skyly | CANANE | 7/16384 |
| VeryHard | Redria | CANANE | 7/16384 |
| VeryHard | Whitill | CANANE | 7/16384 |

### 0x010126 — FLOWEN'S FRAME  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | MOTHMANT | 7/8192 |
| VeryHard | Skyly | MOTHMANT | 7/8192 |
| VeryHard | Purplenum | MOTHMANT | 7/8192 |
| VeryHard | Pinkal | MOTHMANT | 7/8192 |
| VeryHard | Yellowboze | MOTHMANT | 7/8192 |
| Ultimate | Purplenum | GILLCHIC | 7/1024 |

### 0x010127 — CUSTOM FRAME ver.OO  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Redria | POISON_LILY | 5/4096 |
| VeryHard | Oran | POISON_LILY | 5/4096 |

### 0x010128 — DB'S ARMOR  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Skyly | DARK_GUNNER | 13/32768 |
| Hard | Pinkal | DARK_GUNNER | 13/32768 |
| Hard | Yellowboze | DARK_GUNNER | 13/32768 |
| VeryHard | Viridia | MOTHMANT | 7/8192 |
| VeryHard | Skyly | GIGOBOOMA | 5/4096 |
| VeryHard | Bluefull | MOTHMANT | 7/8192 |
| VeryHard | Redria | MOTHMANT | 3/2048 |
| VeryHard | Oran | MOTHMANT | 7/8192 |
| VeryHard | Whitill | MOTHMANT | 7/8192 |

### 0x010129 — GUARD WAVE  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | MOTHMANT | 7/262144 |
| Ultimate | Greennill | MOTHMANT | 7/262144 |
| Ultimate | Skyly | MOTHMANT | 7/262144 |
| Ultimate | Bluefull | MOTHMANT | 7/262144 |
| Ultimate | Purplenum | MOTHMANT | 7/262144 |
| Ultimate | Pinkal | MOTHMANT | 7/262144 |
| Ultimate | Redria | MOTHMANT | 7/262144 |
| Ultimate | Oran | MOTHMANT | 7/262144 |
| Ultimate | Yellowboze | MOTHMANT | 7/262144 |
| Ultimate | Whitill | MOTHMANT | 7/262144 |

### 0x01012A — DF FIELD  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | Box-Cave3 | 13/1048576 |
| Ultimate | Greennill | Box-Cave3 | 13/1048576 |
| Ultimate | Skyly | Box-Cave3 | 13/1048576 |
| Ultimate | Bluefull | Box-Cave3 | 13/1048576 |
| Ultimate | Purplenum | Box-Cave3 | 13/1048576 |
| Ultimate | Redria | Box-Cave3 | 13/1048576 |

### 0x01012B — LUMINOUS FIELD  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | DRAGON | 9/8192 |
| Ultimate | Purplenum | DRAGON | 9/8192 |
| Ultimate | Oran | DRAGON | 9/8192 |

### 0x01012D — LOVE HEART  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | Box-Mine2 | 7/1048576 |
| Ultimate | Greennill | Box-Mine2 | 7/1048576 |
| Ultimate | Skyly | Box-Mine2 | 7/1048576 |
| Ultimate | Bluefull | Box-Mine2 | 7/1048576 |
| Ultimate | Purplenum | Box-Mine2 | 7/1048576 |
| Ultimate | Redria | Box-Mine2 | 7/1048576 |

### 0x01012E — FLAME GARMENT  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | DRAGON | 9/8192 |
| Ultimate | Skyly | DRAGON | 9/8192 |
| Ultimate | Yellowboze | DRAGON | 9/8192 |

### 0x01012F — VIRUS ARMOR:Lafuteria  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Redria | LA_DIMENIAN | 13/2097152 |

### 0x010130 — BRIGHTNESS CIRCLE  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | POISON_LILY | 7/65536 |
| Ultimate | Bluefull | POISON_LILY | 7/65536 |
| Ultimate | Pinkal | POISON_LILY | 7/65536 |
| Ultimate | Oran | POISON_LILY | 7/65536 |
| Ultimate | Whitill | POISON_LILY | 7/65536 |

### 0x010131 — AURA FIELD  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Redria | DARK_BELRA | 11/4194304 |

### 0x010132 — ELECTRO FRAME  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Pinkal | Box-Cave3 | 13/1048576 |
| Ultimate | Redria | Box-Ruins2 | 13/1048576 |
| Ultimate | Oran | Box-Cave3 | 13/1048576 |
| Ultimate | Yellowboze | Box-Cave3 | 13/1048576 |
| Ultimate | Whitill | Box-Cave3 | 13/1048576 |

### 0x010133 — SACRED CLOTH  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | Box-Forest2 | 11/262144 |
| Ultimate | Greennill | CLAW | 13/131072 |
| Ultimate | Bluefull | Box-Forest2 | 11/262144 |
| Ultimate | Bluefull | CLAW | 13/131072 |
| Ultimate | Redria | Box-Cave1 | 11/262144 |
| Ultimate | Redria | DRAGON | 9/8192 |
| Ultimate | Oran | Box-Forest2 | 11/262144 |
| Ultimate | Oran | CLAW | 13/131072 |
| Ultimate | Whitill | CLAW | 13/131072 |

### 0x010134 — SMOKING PLATE  _Frame (Armor) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Pinkal | Box-Mine2 | 7/1048576 |
| Ultimate | Redria | Box-Ruins1 | 7/1048576 |
| Ultimate | Oran | Box-Mine2 | 7/1048576 |
| Ultimate | Yellowboze | Box-Mine2 | 7/1048576 |
| Ultimate | Whitill | Box-Mine2 | 7/1048576 |

### 0x01020B — Psychic Barrier  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | CANADINE | 3/262144 |
| Normal | Viridia | CANADINE_GROUP | 3/262144 |
| Normal | Greennill | CANADINE | 3/262144 |
| Normal | Greennill | CANADINE_GROUP | 3/262144 |
| Normal | Skyly | CANADINE | 3/262144 |
| Normal | Skyly | CANADINE_GROUP | 3/262144 |
| Normal | Bluefull | CANADINE | 3/262144 |
| Normal | Bluefull | CANADINE_GROUP | 3/262144 |
| Normal | Purplenum | CANADINE | 3/262144 |
| Normal | Purplenum | CANADINE_GROUP | 3/262144 |
| Normal | Pinkal | CANADINE | 3/262144 |
| Normal | Pinkal | CANADINE_GROUP | 3/262144 |
| Normal | Oran | CANADINE | 3/262144 |
| Normal | Oran | CANADINE_GROUP | 3/262144 |
| Normal | Yellowboze | CANADINE | 3/262144 |
| Normal | Yellowboze | CANADINE_GROUP | 3/262144 |
| Normal | Whitill | CANADINE | 3/262144 |
| Normal | Whitill | CANADINE_GROUP | 3/262144 |

### 0x010212 — Ultimate Shield  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | GIGOBOOMA | 7/131072 |
| Hard | Greennill | GIGOBOOMA | 7/131072 |
| Hard | Skyly | GIGOBOOMA | 7/131072 |
| Hard | Bluefull | GIGOBOOMA | 7/131072 |
| Hard | Purplenum | GIGOBOOMA | 7/131072 |
| Hard | Pinkal | GIGOBOOMA | 7/131072 |
| Hard | Redria | GIGOBOOMA | 7/65536 |
| Hard | Oran | GIGOBOOMA | 7/131072 |
| Hard | Yellowboze | GIGOBOOMA | 7/131072 |
| Hard | Whitill | GIGOBOOMA | 7/131072 |

### 0x010214 — Celestial Shield  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Greennill | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Skyly | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Bluefull | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Purplenum | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Pinkal | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Redria | BARBAROUS_WOLF | 1/32768 |
| VeryHard | Oran | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Yellowboze | BARBAROUS_WOLF | 9/2097152 |
| VeryHard | Whitill | BARBAROUS_WOLF | 9/2097152 |
| Ultimate | Skyly | RAG_RAPPY | 7/1024 |
| Ultimate | Whitill | GILLCHIC | 7/1024 |

### 0x010215 — INVISIBLE GUARD  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | GARANZ | 13/1048576 |
| Normal | Greennill | GARANZ | 13/1048576 |
| Normal | Skyly | GARANZ | 13/1048576 |
| Normal | Bluefull | GARANZ | 13/1048576 |
| Normal | Purplenum | GARANZ | 13/1048576 |
| Normal | Pinkal | GARANZ | 13/1048576 |
| Normal | Redria | GARANZ | 13/1048576 |
| Normal | Oran | GARANZ | 13/1048576 |
| Normal | Yellowboze | GARANZ | 13/1048576 |
| Normal | Whitill | GARANZ | 13/1048576 |
| Hard | Viridia | PAN_ARMS | 11/65536 |
| Hard | Skyly | PAN_ARMS | 11/65536 |
| Hard | Purplenum | PAN_ARMS | 11/65536 |
| Hard | Redria | PAN_ARMS | 13/32768 |
| Hard | Yellowboze | PAN_ARMS | 11/65536 |
| VeryHard | Bluefull | NANO_DRAGON | 7/2048 |
| VeryHard | Purplenum | NANO_DRAGON | 7/2048 |
| Ultimate | Redria | GUIL_SHARK | 7/1024 |

### 0x010216 — SACRED GUARD  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | PAN_ARMS | 13/1048576 |
| Normal | Greennill | PAN_ARMS | 13/1048576 |
| Normal | Skyly | PAN_ARMS | 13/1048576 |
| Normal | Bluefull | PAN_ARMS | 13/1048576 |
| Normal | Purplenum | PAN_ARMS | 13/1048576 |
| Normal | Pinkal | PAN_ARMS | 13/1048576 |
| Normal | Redria | PAN_ARMS | 13/1048576 |
| Normal | Oran | PAN_ARMS | 13/1048576 |
| Normal | Yellowboze | PAN_ARMS | 13/1048576 |
| Normal | Whitill | PAN_ARMS | 13/1048576 |
| Hard | Greennill | PAN_ARMS | 11/65536 |
| Hard | Bluefull | PAN_ARMS | 11/65536 |
| Hard | Pinkal | PAN_ARMS | 11/65536 |
| Hard | Oran | PAN_ARMS | 11/65536 |
| Hard | Whitill | PAN_ARMS | 11/65536 |
| VeryHard | Pinkal | NANO_DRAGON | 9/4096 |
| VeryHard | Redria | NANO_DRAGON | 9/4096 |

### 0x010217 — S-PARTS ver1.16  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | NANO_DRAGON | 7/8192 |
| Hard | Greennill | NANO_DRAGON | 7/8192 |
| Hard | Skyly | NANO_DRAGON | 7/8192 |
| Hard | Bluefull | NANO_DRAGON | 7/8192 |
| Hard | Purplenum | NANO_DRAGON | 7/8192 |
| VeryHard | Viridia | DEATH_GUNNER | 7/16384 |
| VeryHard | Greennill | DEATH_GUNNER | 7/16384 |
| VeryHard | Skyly | DEATH_GUNNER | 7/16384 |
| VeryHard | Bluefull | DEATH_GUNNER | 7/16384 |
| VeryHard | Purplenum | DEATH_GUNNER | 7/16384 |
| VeryHard | Pinkal | DEATH_GUNNER | 7/16384 |
| VeryHard | Oran | DEATH_GUNNER | 7/16384 |
| VeryHard | Whitill | DEATH_GUNNER | 7/16384 |
| Ultimate | Pinkal | DIMENIAN | 7/1024 |

### 0x010218 — S-PARTS ver2.01  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Redria | DEATH_GUNNER | 7/16384 |

### 0x010219 — LIGHT RELIEF  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | DARK_GUNNER | 9/4096 |
| Normal | Greennill | DARK_GUNNER | 9/4096 |
| Normal | Skyly | DARK_GUNNER | 9/4096 |
| Normal | Bluefull | DARK_GUNNER | 9/4096 |
| Normal | Purplenum | DARK_GUNNER | 9/4096 |
| Normal | Pinkal | DARK_GUNNER | 9/4096 |
| Normal | Redria | DARK_GUNNER | 9/4096 |
| Normal | Oran | DARK_GUNNER | 9/4096 |
| Normal | Yellowboze | DARK_GUNNER | 9/4096 |
| Normal | Whitill | DARK_GUNNER | 9/4096 |
| Hard | Viridia | BARBAROUS_WOLF | 13/8192 |
| Hard | Skyly | BARBAROUS_WOLF | 13/8192 |
| Hard | Purplenum | BARBAROUS_WOLF | 13/8192 |
| Hard | Redria | BARBAROUS_WOLF | 13/8192 |
| Hard | Yellowboze | BARBAROUS_WOLF | 13/8192 |

### 0x01021B — FORCE WALL  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | DARK_GUNNER | 9/65536 |
| VeryHard | Purplenum | DARK_GUNNER | 9/65536 |
| Ultimate | Whitill | MIGIUM | 7/1024 |

### 0x01021C — RANGER WALL  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | DARK_GUNNER | 9/65536 |
| VeryHard | Pinkal | DARK_GUNNER | 9/65536 |

### 0x01021D — HUNTER WALL  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Skyly | DARK_GUNNER | 9/65536 |
| VeryHard | Yellowboze | DARK_GUNNER | 9/65536 |
| VeryHard | Whitill | DARK_GUNNER | 9/65536 |

### 0x01021E — ATTRIBUTE WALL  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Bluefull | DARK_GUNNER | 9/65536 |
| VeryHard | Oran | DARK_GUNNER | 9/65536 |

### 0x01021F — SECRET GEAR  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | NANO_DRAGON | 5/4096 |
| VeryHard | Skyly | NANO_DRAGON | 5/4096 |

### 0x010220 — COMBAT GEAR  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | NANO_DRAGON | 5/4096 |
| VeryHard | Whitill | NANO_DRAGON | 5/4096 |

### 0x010221 — PROTO REGENE GEAR  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Redria | CANADINE | 3/262144 |
| Normal | Redria | CANADINE_GROUP | 3/262144 |
| Hard | Viridia | CANADINE | 9/4096 |
| Hard | Viridia | CANADINE_GROUP | 9/4096 |
| Hard | Greennill | CANADINE | 9/4096 |
| Hard | Greennill | CANADINE_GROUP | 9/4096 |
| Hard | Skyly | CANADINE | 9/4096 |
| Hard | Skyly | CANADINE_GROUP | 9/4096 |
| Hard | Bluefull | CANADINE | 9/4096 |
| Hard | Bluefull | CANADINE_GROUP | 9/4096 |
| Hard | Purplenum | CANADINE | 9/4096 |
| Hard | Purplenum | CANADINE_GROUP | 9/4096 |
| Hard | Pinkal | CANADINE | 9/4096 |
| Hard | Pinkal | CANADINE_GROUP | 9/4096 |
| Hard | Oran | CANADINE | 9/4096 |
| Hard | Oran | CANADINE_GROUP | 9/4096 |
| Hard | Yellowboze | CANADINE | 9/4096 |
| Hard | Yellowboze | CANADINE_GROUP | 9/4096 |
| Hard | Whitill | CANADINE | 9/4096 |
| Hard | Whitill | CANADINE_GROUP | 9/4096 |

### 0x010222 — REGENERATE GEAR  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | AL_RAPPY | 9/16 |
| Hard | Greennill | AL_RAPPY | 5/8 |
| Hard | Skyly | AL_RAPPY | 5/8 |
| Hard | Bluefull | AL_RAPPY | 5/8 |
| Hard | Purplenum | AL_RAPPY | 9/16 |
| Hard | Pinkal | AL_RAPPY | 5/8 |
| Hard | Redria | AL_RAPPY | 3/4 |
| Hard | Redria | CANADINE | 9/4096 |
| Hard | Redria | CANADINE_GROUP | 9/4096 |
| Hard | Oran | AL_RAPPY | 5/8 |
| Hard | Yellowboze | AL_RAPPY | 5/8 |
| Hard | Whitill | AL_RAPPY | 5/8 |
| VeryHard | Viridia | CANADINE | 13/524288 |
| VeryHard | Viridia | CANADINE_GROUP | 13/524288 |
| VeryHard | Greennill | CANADINE | 13/524288 |
| VeryHard | Greennill | CANADINE_GROUP | 13/524288 |
| VeryHard | Skyly | CANADINE | 13/524288 |
| VeryHard | Skyly | CANADINE_GROUP | 13/524288 |
| VeryHard | Bluefull | CANADINE | 13/524288 |
| VeryHard | Bluefull | CANADINE_GROUP | 13/524288 |
| VeryHard | Purplenum | CANADINE | 13/524288 |
| VeryHard | Purplenum | CANADINE_GROUP | 13/524288 |
| VeryHard | Pinkal | CANADINE | 13/524288 |
| VeryHard | Pinkal | CANADINE_GROUP | 13/524288 |
| VeryHard | Oran | CANADINE | 13/524288 |
| VeryHard | Oran | CANADINE_GROUP | 13/524288 |
| VeryHard | Yellowboze | CANADINE | 13/524288 |
| VeryHard | Yellowboze | CANADINE_GROUP | 13/524288 |
| VeryHard | Whitill | CANADINE | 13/524288 |
| VeryHard | Whitill | CANADINE_GROUP | 13/524288 |
| Ultimate | Yellowboze | GIGOBOOMA | 7/1024 |

### 0x010223 — REGENE GEAR ADV.  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Redria | CANADINE | 13/524288 |
| VeryHard | Redria | CANADINE_GROUP | 13/524288 |

### 0x010224 — FLOWEN'S SHIELD  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | DARK_GUNNER | 13/32768 |
| Hard | Bluefull | DARK_GUNNER | 13/32768 |
| Hard | Redria | DARK_GUNNER | 13/32768 |
| Hard | Whitill | DARK_GUNNER | 13/32768 |
| VeryHard | Viridia | AL_RAPPY | 7/16 |
| VeryHard | Viridia | GIGOBOOMA | 5/4096 |
| VeryHard | Greennill | AL_RAPPY | 7/16 |
| VeryHard | Skyly | AL_RAPPY | 7/16 |
| VeryHard | Bluefull | AL_RAPPY | 7/16 |
| VeryHard | Bluefull | GIGOBOOMA | 5/4096 |
| VeryHard | Purplenum | AL_RAPPY | 7/16 |
| VeryHard | Pinkal | AL_RAPPY | 7/16 |
| VeryHard | Redria | AL_RAPPY | 7/16 |
| VeryHard | Redria | GIGOBOOMA | 5/4096 |
| VeryHard | Oran | AL_RAPPY | 7/16 |
| VeryHard | Oran | GIGOBOOMA | 5/4096 |
| VeryHard | Yellowboze | AL_RAPPY | 7/16 |
| VeryHard | Whitill | AL_RAPPY | 7/16 |
| VeryHard | Whitill | GIGOBOOMA | 5/4096 |
| Ultimate | Redria | GILLCHIC | 7/1024 |

### 0x010225 — CUSTOM BARRIER ver.OO  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | DARK_GUNNER | 13/32768 |
| Hard | Purplenum | DARK_GUNNER | 13/32768 |
| Hard | Oran | DARK_GUNNER | 13/32768 |
| VeryHard | Oran | NANO_DRAGON | 9/4096 |
| VeryHard | Yellowboze | NANO_DRAGON | 9/4096 |

### 0x010226 — DB'S SHIELD  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | GIGOBOOMA | 5/4096 |
| VeryHard | Purplenum | GIGOBOOMA | 5/4096 |
| VeryHard | Pinkal | GIGOBOOMA | 5/4096 |
| VeryHard | Yellowboze | GIGOBOOMA | 5/4096 |

### 0x010227 — RED RING  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | DARK_FALZ_2 | 9/8192 |
| Ultimate | Viridia | DARK_FALZ_3 | 9/8192 |
| Ultimate | Bluefull | DARK_FALZ_2 | 9/8192 |
| Ultimate | Bluefull | DARK_FALZ_3 | 9/8192 |
| Ultimate | Redria | DARK_FALZ_2 | 9/8192 |
| Ultimate | Redria | DARK_FALZ_3 | 9/8192 |
| Ultimate | Oran | DARK_FALZ_2 | 9/8192 |
| Ultimate | Oran | DARK_FALZ_3 | 9/8192 |
| Ultimate | Yellowboze | DARK_FALZ_2 | 9/8192 |
| Ultimate | Yellowboze | DARK_FALZ_3 | 9/8192 |
| Ultimate | Whitill | DARK_FALZ_2 | 9/8192 |
| Ultimate | Whitill | DARK_FALZ_3 | 9/8192 |

### 0x010228 — TRIPOLIC SHIELD  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | POISON_LILY | 7/65536 |
| Ultimate | Skyly | POISON_LILY | 7/65536 |
| Ultimate | Purplenum | POISON_LILY | 7/65536 |
| Ultimate | Redria | POISON_LILY | 7/65536 |
| Ultimate | Yellowboze | POISON_LILY | 7/65536 |

### 0x010229 — STANDSTILL SHIELD  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | SINOW_GOLD | 7/131072 |
| Ultimate | Greennill | SINOW_GOLD | 7/131072 |
| Ultimate | Bluefull | SINOW_GOLD | 7/131072 |
| Ultimate | Purplenum | SINOW_GOLD | 7/131072 |
| Ultimate | Pinkal | SINOW_GOLD | 7/131072 |
| Ultimate | Redria | SINOW_GOLD | 7/131072 |
| Ultimate | Whitill | SINOW_GOLD | 7/131072 |

### 0x01022B — KASAMI BRACER  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | PAL_SHARK | 7/262144 |
| Ultimate | Pinkal | PAL_SHARK | 7/262144 |
| Ultimate | Redria | PAL_SHARK | 7/262144 |
| Ultimate | Whitill | PAL_SHARK | 7/262144 |

### 0x01022C — GODS SHIELD SUZAKU  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | BULCLAW | 11/4194304 |
| Ultimate | Purplenum | BULCLAW | 11/4194304 |
| Ultimate | Redria | BULCLAW | 11/4194304 |

### 0x01022D — GODS SHIELD GENBU  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | BULCLAW | 11/4194304 |
| Ultimate | Whitill | BULCLAW | 11/4194304 |

### 0x01022E — GODS SHIELD BYAKKO  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Greennill | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Skyly | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Skyly | BULCLAW | 11/4194304 |
| Ultimate | Bluefull | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Purplenum | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Pinkal | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Pinkal | BULCLAW | 11/4194304 |
| Ultimate | Redria | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Oran | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Yellowboze | BARBAROUS_WOLF | 7/524288 |
| Ultimate | Whitill | BARBAROUS_WOLF | 7/524288 |

### 0x01022F — GODS SHIELD SEIRYU  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Oran | BULCLAW | 11/4194304 |
| Ultimate | Yellowboze | BULCLAW | 11/4194304 |

### 0x010230 — HANTER'S SHELL  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | Box-Forest2 | 11/262144 |
| Ultimate | Purplenum | Box-Forest2 | 11/262144 |
| Ultimate | Redria | Box-Cave2 | 11/262144 |
| Ultimate | Yellowboze | Box-Forest2 | 11/262144 |

### 0x010231 — RIKO'S GLASSES  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | DARK_FALZ_2 | 9/8192 |
| Ultimate | Greennill | DARK_FALZ_3 | 9/8192 |
| Ultimate | Purplenum | DARK_FALZ_2 | 9/8192 |
| Ultimate | Purplenum | DARK_FALZ_3 | 9/8192 |

### 0x010232 — RIKO'S EARRING  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | DARK_FALZ_2 | 9/8192 |
| Ultimate | Skyly | DARK_FALZ_3 | 9/8192 |
| Ultimate | Pinkal | DARK_FALZ_2 | 9/8192 |
| Ultimate | Pinkal | DARK_FALZ_3 | 9/8192 |

### 0x010235 — SECURE FEET  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | Box-Forest2 | 11/262144 |
| Ultimate | Pinkal | Box-Forest2 | 11/262144 |
| Ultimate | Redria | Box-Forest2 | 11/262144 |
| Ultimate | Whitill | Box-Forest2 | 11/262144 |

### 0x010236 — PURPLE RING  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | Box-Ruins2 | 7/65536 |
| Ultimate | Viridia | Box-Ruins3 | 7/65536 |
| Ultimate | Skyly | Box-Ruins2 | 7/65536 |
| Ultimate | Skyly | Box-Ruins3 | 7/65536 |
| Ultimate | Purplenum | Box-Ruins2 | 7/65536 |
| Ultimate | Purplenum | Box-Ruins3 | 7/65536 |
| Ultimate | Redria | Box-Ruins2 | 7/65536 |
| Ultimate | Redria | Box-Ruins3 | 7/65536 |
| Ultimate | Yellowboze | Box-Ruins2 | 7/65536 |
| Ultimate | Yellowboze | Box-Ruins3 | 7/65536 |

### 0x010237 — GREEN RING  _Barrier (Shield) / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | Box-Ruins2 | 7/65536 |
| Ultimate | Greennill | Box-Ruins3 | 7/65536 |
| Ultimate | Bluefull | Box-Ruins2 | 7/65536 |
| Ultimate | Bluefull | Box-Ruins3 | 7/65536 |
| Ultimate | Pinkal | Box-Ruins2 | 7/65536 |
| Ultimate | Pinkal | Box-Ruins3 | 7/65536 |
| Ultimate | Oran | Box-Ruins2 | 7/65536 |
| Ultimate | Oran | Box-Ruins3 | 7/65536 |
| Ultimate | Whitill | Box-Ruins2 | 7/65536 |
| Ultimate | Whitill | Box-Ruins3 | 7/65536 |

### 0x010312 — Dragon/HP  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | SINOW_GOLD | 3/2048 |
| Normal | Bluefull | SINOW_GOLD | 3/2048 |
| Normal | Redria | SINOW_GOLD | 3/2048 |
| Normal | Oran | SINOW_GOLD | 3/2048 |
| Normal | Whitill | SINOW_GOLD | 3/2048 |

### 0x010316 — Angel/TP  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | SINOW_GOLD | 3/2048 |
| Normal | Skyly | SINOW_GOLD | 3/2048 |
| Normal | Purplenum | SINOW_GOLD | 3/2048 |
| Normal | Pinkal | SINOW_GOLD | 3/2048 |
| Normal | Yellowboze | SINOW_GOLD | 3/2048 |

### 0x01031D — God/Luck  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | BULCLAW | 5/4096 |
| Normal | Bluefull | BULCLAW | 5/4096 |
| Normal | Bluefull | NAR_LILY | 1/4 |
| Normal | Pinkal | BULCLAW | 5/4096 |
| Normal | Oran | BULCLAW | 5/4096 |
| Normal | Whitill | BULCLAW | 5/4096 |

### 0x01031E — Master/Ability  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | NAR_LILY | 1/4 |
| Normal | Greennill | NAR_LILY | 1/4 |
| Normal | Skyly | NAR_LILY | 1/4 |
| Normal | Purplenum | NAR_LILY | 1/4 |
| Normal | Pinkal | NAR_LILY | 1/4 |
| Normal | Redria | NAR_LILY | 1/4 |
| Normal | Oran | NAR_LILY | 1/4 |
| Normal | Yellowboze | NAR_LILY | 1/4 |
| Normal | Whitill | NAR_LILY | 1/4 |

### 0x01031F — Hero/Ability  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | BULCLAW | 1/8192 |
| Hard | Viridia | NAR_LILY | 5/8 |
| Hard | Greennill | BULCLAW | 1/8192 |
| Hard | Greennill | NAR_LILY | 9/16 |
| Hard | Skyly | BULCLAW | 1/8192 |
| Hard | Skyly | NAR_LILY | 5/8 |
| Hard | Bluefull | BULCLAW | 1/8192 |
| Hard | Bluefull | NAR_LILY | 5/8 |
| Hard | Purplenum | BULCLAW | 1/8192 |
| Hard | Purplenum | NAR_LILY | 5/8 |
| Hard | Pinkal | BULCLAW | 1/8192 |
| Hard | Pinkal | NAR_LILY | 5/8 |
| Hard | Redria | BULCLAW | 1/8192 |
| Hard | Redria | NAR_LILY | 5/8 |
| Hard | Oran | BULCLAW | 1/8192 |
| Hard | Oran | NAR_LILY | 5/8 |
| Hard | Yellowboze | BULCLAW | 1/8192 |
| Hard | Yellowboze | NAR_LILY | 5/8 |
| Hard | Whitill | BULCLAW | 1/8192 |
| Hard | Whitill | NAR_LILY | 5/8 |

### 0x010320 — God/Ability  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | NAR_LILY | 1/32 |
| VeryHard | Purplenum | MIGIUM | 11/8192 |
| VeryHard | Pinkal | HIDOOM | 11/8192 |
| VeryHard | Whitill | NAR_LILY | 1/32 |

### 0x010333 — HP/Restorate  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Pinkal | POUILLY_SLIME | 13/32 |
| Normal | Redria | POUILLY_SLIME | 13/32 |
| Normal | Oran | POUILLY_SLIME | 13/32 |
| Normal | Yellowboze | POUILLY_SLIME | 13/32 |
| Normal | Whitill | POUILLY_SLIME | 13/32 |

### 0x010334 — HP/Generate  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | SINOW_GOLD | 9/4096 |
| Hard | Greennill | SINOW_GOLD | 9/4096 |
| Hard | Skyly | SINOW_GOLD | 9/4096 |
| Hard | Bluefull | SINOW_GOLD | 9/4096 |
| Hard | Purplenum | SINOW_GOLD | 9/4096 |
| Hard | Oran | DIMENIAN | 3/262144 |

### 0x010335 — HP/Revival  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Bluefull | NAR_LILY | 1/32 |
| VeryHard | Pinkal | MIGIUM | 11/8192 |
| VeryHard | Redria | HIDOOM | 11/8192 |
| VeryHard | Redria | NAR_LILY | 7/128 |

### 0x010336 — TP/Restorate  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | POUILLY_SLIME | 13/32 |
| Normal | Greennill | POUILLY_SLIME | 13/32 |
| Normal | Skyly | POUILLY_SLIME | 13/32 |
| Normal | Bluefull | POUILLY_SLIME | 13/32 |
| Normal | Purplenum | POUILLY_SLIME | 13/32 |

### 0x010337 — TP/Generate  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Pinkal | SINOW_GOLD | 9/4096 |
| Hard | Redria | SINOW_GOLD | 9/4096 |
| Hard | Oran | SINOW_GOLD | 9/4096 |
| Hard | Yellowboze | SINOW_GOLD | 9/4096 |
| Hard | Whitill | SINOW_GOLD | 9/4096 |

### 0x010338 — TP/Revival  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | HIDOOM | 11/8192 |
| VeryHard | Bluefull | MIGIUM | 11/8192 |
| VeryHard | Purplenum | HIDOOM | 11/8192 |
| VeryHard | Purplenum | NAR_LILY | 1/32 |
| VeryHard | Pinkal | NAR_LILY | 1/32 |
| VeryHard | Whitill | MIGIUM | 11/8192 |

### 0x01033D — Devil/Technique  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | POFUILLY_SLIME | 9/131072 |
| Hard | Viridia | POUILLY_SLIME | 13/32 |
| Hard | Skyly | POFUILLY_SLIME | 9/131072 |
| Hard | Skyly | POUILLY_SLIME | 13/32 |
| Hard | Purplenum | POFUILLY_SLIME | 9/131072 |
| Hard | Purplenum | POUILLY_SLIME | 13/32 |
| Hard | Oran | POFUILLY_SLIME | 9/131072 |
| Hard | Oran | POUILLY_SLIME | 13/32 |
| Hard | Whitill | POFUILLY_SLIME | 9/131072 |
| Hard | Whitill | POUILLY_SLIME | 13/32 |

### 0x01033E — God/Technique  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | MIGIUM | 11/8192 |
| VeryHard | Skyly | NAR_LILY | 1/32 |
| VeryHard | Bluefull | HIDOOM | 11/8192 |
| VeryHard | Redria | MIGIUM | 11/8192 |
| VeryHard | Oran | NAR_LILY | 1/32 |
| VeryHard | Yellowboze | HIDOOM | 11/8192 |

### 0x010340 — Devil/Battle  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Greennill | POFUILLY_SLIME | 9/131072 |
| Hard | Greennill | POUILLY_SLIME | 13/32 |
| Hard | Bluefull | POFUILLY_SLIME | 9/131072 |
| Hard | Bluefull | POUILLY_SLIME | 13/32 |
| Hard | Pinkal | POFUILLY_SLIME | 9/131072 |
| Hard | Pinkal | POUILLY_SLIME | 13/32 |
| Hard | Redria | POFUILLY_SLIME | 9/131072 |
| Hard | Redria | POUILLY_SLIME | 13/32 |
| Hard | Yellowboze | POFUILLY_SLIME | 9/131072 |
| Hard | Yellowboze | POUILLY_SLIME | 13/32 |

### 0x010341 — God/Battle  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | MIGIUM | 11/8192 |
| VeryHard | Greennill | HIDOOM | 11/8192 |
| VeryHard | Greennill | NAR_LILY | 1/32 |
| VeryHard | Yellowboze | MIGIUM | 11/8192 |
| VeryHard | Yellowboze | NAR_LILY | 1/32 |
| VeryHard | Whitill | HIDOOM | 11/8192 |

### 0x010342 — State/Maintenance  _Unit / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | BULCLAW | 5/4096 |
| Normal | Skyly | BULCLAW | 5/4096 |
| Normal | Purplenum | BULCLAW | 5/4096 |
| Normal | Redria | BULCLAW | 5/4096 |
| Normal | Yellowboze | BULCLAW | 5/4096 |

### 0x020000 — Mag LV0 0/0/0/0 0% 0IQ (red)  _Mag / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | Box-Mine1 | 9/1024 |
| Normal | Viridia | Box-Mine2 | 1/256 |
| Normal | Viridia | VOL_OPT_2 | 5/8 |
| Normal | Greennill | Box-Mine1 | 9/1024 |
| Normal | Greennill | Box-Mine2 | 1/256 |
| Normal | Greennill | VOL_OPT_2 | 5/8 |
| Normal | Skyly | Box-Mine1 | 9/1024 |
| Normal | Skyly | Box-Mine2 | 1/256 |
| Normal | Skyly | VOL_OPT_2 | 5/8 |
| Normal | Bluefull | Box-Mine1 | 9/1024 |
| Normal | Bluefull | Box-Mine2 | 1/256 |
| Normal | Bluefull | VOL_OPT_2 | 5/8 |
| Normal | Purplenum | Box-Mine1 | 9/1024 |
| Normal | Purplenum | Box-Mine2 | 1/256 |
| Normal | Purplenum | VOL_OPT_2 | 5/8 |
| Normal | Pinkal | Box-Mine1 | 9/1024 |
| Normal | Pinkal | Box-Mine2 | 1/256 |
| Normal | Pinkal | VOL_OPT_2 | 5/8 |
| Normal | Redria | Box-Mine1 | 9/1024 |
| Normal | Redria | Box-Mine2 | 1/256 |
| Normal | Redria | VOL_OPT_2 | 5/8 |
| Normal | Oran | Box-Mine1 | 9/1024 |
| Normal | Oran | Box-Mine2 | 1/256 |
| Normal | Oran | VOL_OPT_2 | 5/8 |
| Normal | Yellowboze | Box-Mine1 | 9/1024 |
| Normal | Yellowboze | Box-Mine2 | 1/256 |
| Normal | Yellowboze | VOL_OPT_2 | 5/8 |
| Normal | Whitill | Box-Mine1 | 9/1024 |
| Normal | Whitill | Box-Mine2 | 1/256 |
| Normal | Whitill | VOL_OPT_2 | 5/8 |
| Hard | Viridia | Box-Mine1 | 7/2048 |
| Hard | Viridia | Box-Mine2 | 5/1024 |
| Hard | Greennill | Box-Mine1 | 7/2048 |
| Hard | Greennill | Box-Mine2 | 5/1024 |
| Hard | Skyly | Box-Mine1 | 7/2048 |
| Hard | Skyly | Box-Mine2 | 5/1024 |
| Hard | Bluefull | Box-Mine1 | 7/2048 |
| Hard | Bluefull | Box-Mine2 | 5/1024 |
| Hard | Purplenum | Box-Mine1 | 7/2048 |
| Hard | Purplenum | Box-Mine2 | 5/1024 |
| Hard | Pinkal | Box-Mine1 | 7/2048 |
| Hard | Pinkal | Box-Mine2 | 5/1024 |
| Hard | Redria | Box-Mine1 | 7/2048 |
| Hard | Redria | Box-Mine2 | 5/1024 |
| Hard | Oran | Box-Mine1 | 7/2048 |
| Hard | Oran | Box-Mine2 | 5/1024 |
| Hard | Yellowboze | Box-Mine1 | 7/2048 |
| Hard | Yellowboze | Box-Mine2 | 5/1024 |
| Hard | Whitill | Box-Mine1 | 7/2048 |
| Hard | Whitill | Box-Mine2 | 5/1024 |
| VeryHard | Viridia | Box-Mine1 | 7/1024 |
| VeryHard | Greennill | Box-Mine1 | 7/1024 |
| VeryHard | Skyly | Box-Mine1 | 7/1024 |
| VeryHard | Bluefull | Box-Mine1 | 7/1024 |
| VeryHard | Purplenum | Box-Mine1 | 7/1024 |
| VeryHard | Pinkal | Box-Mine1 | 7/1024 |
| VeryHard | Redria | Box-Mine1 | 7/1024 |
| VeryHard | Oran | Box-Mine1 | 7/1024 |
| VeryHard | Yellowboze | Box-Mine1 | 7/1024 |
| VeryHard | Whitill | Box-Mine1 | 7/1024 |
| Ultimate | Viridia | Box-Mine1 | 7/1024 |
| Ultimate | Greennill | Box-Mine1 | 7/1024 |
| Ultimate | Skyly | Box-Mine1 | 7/1024 |
| Ultimate | Bluefull | Box-Mine1 | 7/1024 |
| Ultimate | Purplenum | Box-Mine1 | 7/1024 |
| Ultimate | Pinkal | Box-Mine1 | 7/1024 |
| Ultimate | Redria | Box-Mine1 | 7/1024 |
| Ultimate | Oran | Box-Mine1 | 7/1024 |
| Ultimate | Yellowboze | Box-Mine1 | 7/1024 |
| Ultimate | Whitill | Box-Mine1 | 7/1024 |

### 0x030500 — Star Atomizer x0  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | AL_RAPPY | 7/8 |
| Normal | Viridia | DRAGON | 1/2 |
| Normal | Greennill | DRAGON | 1/2 |
| Normal | Skyly | AL_RAPPY | 7/8 |
| Normal | Skyly | DRAGON | 1/2 |
| Normal | Bluefull | DRAGON | 1/2 |
| Normal | Purplenum | AL_RAPPY | 7/8 |
| Normal | Purplenum | DRAGON | 1/2 |
| Normal | Pinkal | DRAGON | 1/2 |
| Normal | Redria | AL_RAPPY | 7/8 |
| Normal | Redria | DRAGON | 1/2 |
| Normal | Oran | DRAGON | 1/2 |
| Normal | Yellowboze | AL_RAPPY | 7/8 |
| Normal | Yellowboze | DRAGON | 1/2 |
| Normal | Whitill | DRAGON | 1/2 |

### 0x030900 — Scape Doll  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | DE_ROL_LE | 1/2 |
| Normal | Greennill | AL_RAPPY | 7/8 |
| Normal | Greennill | DE_ROL_LE | 1/2 |
| Normal | Skyly | DE_ROL_LE | 1/2 |
| Normal | Bluefull | AL_RAPPY | 7/8 |
| Normal | Bluefull | DE_ROL_LE | 1/2 |
| Normal | Purplenum | DE_ROL_LE | 1/2 |
| Normal | Pinkal | AL_RAPPY | 7/8 |
| Normal | Pinkal | DE_ROL_LE | 1/2 |
| Normal | Redria | DE_ROL_LE | 1/2 |
| Normal | Oran | AL_RAPPY | 7/8 |
| Normal | Oran | DE_ROL_LE | 1/2 |
| Normal | Yellowboze | DE_ROL_LE | 1/2 |
| Normal | Whitill | AL_RAPPY | 7/8 |
| Normal | Whitill | DE_ROL_LE | 1/2 |

### 0x030A00 — Monogrinder  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | GRASS_ASSASSIN | 5/256 |
| Normal | Greennill | GRASS_ASSASSIN | 5/256 |
| Normal | Skyly | GRASS_ASSASSIN | 5/256 |
| Normal | Bluefull | GRASS_ASSASSIN | 5/256 |
| Normal | Purplenum | GRASS_ASSASSIN | 5/256 |
| Normal | Pinkal | GRASS_ASSASSIN | 5/256 |
| Normal | Redria | GRASS_ASSASSIN | 5/256 |
| Normal | Oran | GRASS_ASSASSIN | 5/256 |
| Normal | Yellowboze | GRASS_ASSASSIN | 5/256 |
| Normal | Whitill | GRASS_ASSASSIN | 5/256 |

### 0x030A01 — Digrinder  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | GILLCHIC | 11/2048 |
| Normal | Greennill | GILLCHIC | 11/2048 |
| Normal | Skyly | GILLCHIC | 11/2048 |
| Normal | Bluefull | GILLCHIC | 11/2048 |
| Normal | Purplenum | GILLCHIC | 11/2048 |
| Normal | Pinkal | GILLCHIC | 11/2048 |
| Normal | Redria | GILLCHIC | 11/2048 |
| Normal | Oran | GILLCHIC | 11/2048 |
| Normal | Yellowboze | GILLCHIC | 11/2048 |
| Normal | Whitill | GILLCHIC | 11/2048 |

### 0x030B00 — Power Material  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | HILDEBEAR | 9/4096 |
| Normal | Viridia | HILDEBLUE | 13/16 |
| Normal | Greennill | NANO_DRAGON | 3/2048 |
| Normal | Bluefull | HILDEBEAR | 9/4096 |
| Normal | Bluefull | HILDEBLUE | 13/16 |
| Normal | Purplenum | NANO_DRAGON | 3/2048 |
| Normal | Redria | HILDEBEAR | 9/4096 |
| Normal | Redria | HILDEBLUE | 13/16 |
| Normal | Oran | NANO_DRAGON | 3/2048 |
| Normal | Whitill | HILDEBEAR | 9/4096 |
| Normal | Whitill | HILDEBLUE | 13/16 |

### 0x030B01 — Mind Material  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | HILDEBEAR | 9/4096 |
| Normal | Greennill | HILDEBLUE | 13/16 |
| Normal | Skyly | NANO_DRAGON | 3/2048 |
| Normal | Purplenum | HILDEBEAR | 9/4096 |
| Normal | Purplenum | HILDEBLUE | 13/16 |
| Normal | Pinkal | NANO_DRAGON | 3/2048 |
| Normal | Oran | HILDEBEAR | 9/4096 |
| Normal | Oran | HILDEBLUE | 13/16 |
| Normal | Yellowboze | NANO_DRAGON | 3/2048 |

### 0x030B02 — Evade Material  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | NANO_DRAGON | 3/2048 |
| Normal | Skyly | HILDEBEAR | 9/4096 |
| Normal | Skyly | HILDEBLUE | 13/16 |
| Normal | Bluefull | NANO_DRAGON | 3/2048 |
| Normal | Pinkal | HILDEBEAR | 9/4096 |
| Normal | Pinkal | HILDEBLUE | 13/16 |
| Normal | Redria | NANO_DRAGON | 3/2048 |
| Normal | Yellowboze | HILDEBEAR | 9/4096 |
| Normal | Yellowboze | HILDEBLUE | 13/16 |
| Normal | Whitill | NANO_DRAGON | 3/2048 |

### 0x030C00 — Cell of MAG 502  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | GOBOOMA | 9/65536 |
| VeryHard | Skyly | GOBOOMA | 9/65536 |
| VeryHard | Purplenum | GOBOOMA | 9/65536 |
| VeryHard | Redria | GOBOOMA | 9/65536 |
| VeryHard | Yellowboze | GOBOOMA | 9/65536 |

### 0x030C01 — Cell of MAG 213  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | GOBOOMA | 9/65536 |
| VeryHard | Bluefull | GOBOOMA | 9/65536 |
| VeryHard | Pinkal | GOBOOMA | 9/65536 |
| VeryHard | Oran | GOBOOMA | 9/65536 |
| VeryHard | Whitill | GOBOOMA | 9/65536 |

### 0x030C02 — Parts of RoboChao  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | SINOW_GOLD | 11/8388608 |
| VeryHard | Viridia | VOL_OPT_2 | 3/1048576 |
| VeryHard | Greennill | SINOW_GOLD | 11/8388608 |
| VeryHard | Greennill | VOL_OPT_2 | 3/1048576 |
| VeryHard | Skyly | VOL_OPT_2 | 3/1048576 |
| VeryHard | Bluefull | VOL_OPT_2 | 3/1048576 |
| VeryHard | Purplenum | VOL_OPT_2 | 3/1048576 |
| VeryHard | Pinkal | SINOW_GOLD | 11/8388608 |
| VeryHard | Pinkal | VOL_OPT_2 | 3/1048576 |
| VeryHard | Redria | VOL_OPT_2 | 3/1048576 |
| VeryHard | Oran | VOL_OPT_2 | 3/1048576 |
| VeryHard | Yellowboze | VOL_OPT_2 | 3/1048576 |
| VeryHard | Whitill | SINOW_GOLD | 11/8388608 |
| VeryHard | Whitill | VOL_OPT_2 | 3/1048576 |
| Ultimate | Viridia | GILLCHIC | 13/131072 |
| Ultimate | Greennill | GILLCHIC | 13/131072 |
| Ultimate | Skyly | GILLCHIC | 13/131072 |
| Ultimate | Bluefull | GILLCHIC | 13/131072 |
| Ultimate | Pinkal | GILLCHIC | 13/131072 |
| Ultimate | Oran | GILLCHIC | 13/131072 |
| Ultimate | Yellowboze | GILLCHIC | 13/131072 |

### 0x030C03 — Heart of Opa Opa  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | BOOMA | 7/2097152 |
| VeryHard | Redria | SINOW_GOLD | 11/8388608 |
| VeryHard | Oran | SINOW_GOLD | 11/8388608 |
| VeryHard | Whitill | BOOMA | 7/2097152 |
| Ultimate | Viridia | BOOMA | 3/262144 |
| Ultimate | Greennill | BOOMA | 3/262144 |
| Ultimate | Skyly | BOOMA | 3/262144 |
| Ultimate | Bluefull | BOOMA | 3/262144 |
| Ultimate | Purplenum | BOOMA | 3/262144 |
| Ultimate | Pinkal | BOOMA | 3/262144 |
| Ultimate | Redria | BOOMA | 3/262144 |
| Ultimate | Oran | BOOMA | 3/262144 |
| Ultimate | Yellowboze | BOOMA | 3/262144 |
| Ultimate | Whitill | BOOMA | 3/262144 |

### 0x030C04 — Heart of Pian  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | GUIL_SHARK | 7/65536 |
| VeryHard | Skyly | SINOW_GOLD | 11/8388608 |
| VeryHard | Purplenum | SINOW_GOLD | 11/8388608 |
| VeryHard | Whitill | GUIL_SHARK | 7/65536 |
| Ultimate | Viridia | DE_ROL_LE | 9/8192 |
| Ultimate | Skyly | DE_ROL_LE | 9/8192 |
| Ultimate | Purplenum | DE_ROL_LE | 9/8192 |
| Ultimate | Redria | DE_ROL_LE | 9/8192 |
| Ultimate | Yellowboze | DE_ROL_LE | 9/8192 |

### 0x030C05 — Heart of Chao  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Greennill | SO_DIMENIAN | 11/8388608 |
| VeryHard | Bluefull | SINOW_GOLD | 11/8388608 |
| VeryHard | Yellowboze | SINOW_GOLD | 11/8388608 |
| VeryHard | Whitill | SO_DIMENIAN | 11/8388608 |
| Ultimate | Greennill | DE_ROL_LE | 9/8192 |
| Ultimate | Bluefull | DE_ROL_LE | 9/8192 |
| Ultimate | Pinkal | DE_ROL_LE | 9/8192 |
| Ultimate | Oran | DE_ROL_LE | 9/8192 |
| Ultimate | Whitill | DE_ROL_LE | 9/8192 |

### 0x030D00 — Sorcerer's Right Arm  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Purplenum | CHAOS_SORCERER | 9/2097152 |
| VeryHard | Redria | CHAOS_SORCERER | 9/4194304 |
| VeryHard | Yellowboze | CHAOS_SORCERER | 9/2097152 |

### 0x030D01 — S-beat's Arms  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Hard | Viridia | SINOW_BEAT | 11/1024 |
| Hard | Greennill | SINOW_BEAT | 11/1024 |
| Hard | Skyly | SINOW_BEAT | 11/1024 |
| Hard | Bluefull | SINOW_BEAT | 11/1024 |
| Hard | Purplenum | SINOW_BEAT | 11/1024 |
| Hard | Pinkal | SINOW_BEAT | 11/1024 |
| Hard | Redria | SINOW_BEAT | 11/1024 |
| Hard | Oran | SINOW_BEAT | 11/1024 |
| Hard | Yellowboze | DELSABER | 11/1024 |
| Hard | Whitill | SINOW_BEAT | 11/1024 |
| VeryHard | Viridia | SINOW_BEAT | 9/4194304 |
| VeryHard | Greennill | SINOW_BEAT | 9/4194304 |
| VeryHard | Bluefull | SINOW_BEAT | 9/4194304 |
| VeryHard | Purplenum | SINOW_BEAT | 9/2097152 |
| VeryHard | Yellowboze | SINOW_BEAT | 9/2097152 |

### 0x030D02 — P-arm's Arms  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Skyly | PAN_ARMS | 9/4194304 |
| VeryHard | Purplenum | PAN_ARMS | 9/2097152 |
| VeryHard | Pinkal | PAN_ARMS | 9/4194304 |
| VeryHard | Oran | PAN_ARMS | 9/4194304 |
| VeryHard | Yellowboze | PAN_ARMS | 9/2097152 |
| Ultimate | Viridia | PAN_ARMS | 3/262144 |
| Ultimate | Greennill | PAN_ARMS | 3/262144 |
| Ultimate | Skyly | PAN_ARMS | 3/262144 |
| Ultimate | Bluefull | PAN_ARMS | 3/262144 |
| Ultimate | Purplenum | PAN_ARMS | 3/262144 |
| Ultimate | Pinkal | PAN_ARMS | 3/262144 |
| Ultimate | Redria | PAN_ARMS | 3/262144 |
| Ultimate | Oran | PAN_ARMS | 3/262144 |
| Ultimate | Yellowboze | PAN_ARMS | 3/262144 |
| Ultimate | Whitill | PAN_ARMS | 3/262144 |

### 0x030D03 — Delsaber's Right Arm  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | DELSABER | 7/512 |
| Normal | Greennill | DELSABER | 7/512 |
| Normal | Skyly | DELSABER | 7/512 |
| Normal | Bluefull | DELSABER | 7/512 |
| Normal | Purplenum | DELSABER | 7/512 |
| Normal | Pinkal | DELSABER | 13/1024 |
| Normal | Redria | DELSABER | 7/512 |
| Normal | Oran | DELSABER | 7/512 |
| Normal | Yellowboze | DELSABER | 7/512 |
| Normal | Whitill | DELSABER | 7/512 |
| Hard | Viridia | DELSABER | 1/64 |
| Hard | Greennill | DELSABER | 1/64 |
| Hard | Skyly | DELSABER | 1/64 |
| Hard | Bluefull | DELSABER | 1/64 |
| Hard | Purplenum | DELSABER | 1/64 |
| Hard | Pinkal | DELSABER | 1/64 |
| Hard | Redria | DELSABER | 1/64 |
| Hard | Oran | DELSABER | 1/64 |
| Hard | Whitill | DELSABER | 1/64 |
| VeryHard | Viridia | DELSABER | 5/512 |
| VeryHard | Skyly | DELSABER | 5/512 |
| VeryHard | Bluefull | DELSABER | 5/512 |
| VeryHard | Pinkal | DELSABER | 5/512 |
| Ultimate | Yellowboze | DELSABER | 5/512 |

### 0x030D04 — C-bringer's Right Arm  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Purplenum | DELSABER | 3/4096 |
| VeryHard | Redria | DELSABER | 3/4096 |
| VeryHard | Oran | DELSABER | 3/4096 |
| VeryHard | Yellowboze | DELSABER | 3/4096 |
| VeryHard | Whitill | DELSABER | 3/4096 |

### 0x030D05 — Delsabre's Left Arm  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Purplenum | CHAOS_BRINGER | 1/524288 |
| VeryHard | Yellowboze | CHAOS_BRINGER | 1/524288 |

### 0x030D06 — Book of KATANA1  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Skyly | SINOW_BEAT | 5/2048 |
| Normal | Pinkal | SINOW_BEAT | 5/2048 |
| Normal | Yellowboze | SINOW_BEAT | 5/2048 |
| Normal | Whitill | SINOW_BEAT | 5/2048 |
| VeryHard | Greennill | EVIL_SHARK | 13/8192 |
| VeryHard | Purplenum | EVIL_SHARK | 13/8192 |
| VeryHard | Yellowboze | EVIL_SHARK | 13/8192 |
| VeryHard | Whitill | EVIL_SHARK | 13/8192 |

### 0x030D07 — Book of KATANA2  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Viridia | SINOW_BEAT | 5/2048 |
| Normal | Bluefull | SINOW_BEAT | 5/2048 |
| Normal | Redria | SINOW_BEAT | 5/2048 |
| VeryHard | Skyly | EVIL_SHARK | 13/8192 |
| VeryHard | Pinkal | EVIL_SHARK | 13/8192 |
| VeryHard | Redria | EVIL_SHARK | 13/8192 |

### 0x030D08 — Book of KATANA3  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Normal | Greennill | SINOW_BEAT | 5/2048 |
| Normal | Purplenum | SINOW_BEAT | 5/2048 |
| Normal | Oran | SINOW_BEAT | 5/2048 |
| Hard | Yellowboze | SINOW_BEAT | 3/256 |
| VeryHard | Viridia | EVIL_SHARK | 13/8192 |
| VeryHard | Bluefull | EVIL_SHARK | 13/8192 |
| VeryHard | Oran | EVIL_SHARK | 13/8192 |

### 0x030E00 — S-red's Arms  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | SINOW_GOLD | 7/4194304 |
| Ultimate | Oran | SINOW_GOLD | 7/4194304 |
| Ultimate | Yellowboze | SINOW_GOLD | 7/4194304 |

### 0x030E01 — Dragon's Claw  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Bluefull | DRAGON | 9/16384 |
| Ultimate | Pinkal | DRAGON | 9/16384 |
| Ultimate | Whitill | DRAGON | 9/16384 |

### 0x030E02 — Hildebear's Head  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | HILDEBEAR | 9/32768 |
| VeryHard | Greennill | HILDEBEAR | 9/32768 |
| VeryHard | Skyly | HILDEBEAR | 9/32768 |
| VeryHard | Bluefull | HILDEBEAR | 9/32768 |
| VeryHard | Purplenum | HILDEBEAR | 9/32768 |
| VeryHard | Pinkal | HILDEBEAR | 9/32768 |
| VeryHard | Redria | HILDEBEAR | 9/32768 |
| VeryHard | Oran | HILDEBEAR | 9/32768 |
| VeryHard | Yellowboze | HILDEBEAR | 9/32768 |
| VeryHard | Whitill | HILDEBEAR | 9/32768 |

### 0x030E03 — Hildeblue's Head  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| VeryHard | Viridia | HILDEBLUE | 1/512 |
| VeryHard | Greennill | HILDEBLUE | 1/512 |
| VeryHard | Skyly | HILDEBLUE | 1/512 |
| VeryHard | Bluefull | HILDEBLUE | 1/512 |
| VeryHard | Purplenum | HILDEBLUE | 1/512 |
| VeryHard | Pinkal | HILDEBLUE | 1/512 |
| VeryHard | Redria | HILDEBLUE | 1/512 |
| VeryHard | Oran | HILDEBLUE | 1/512 |
| VeryHard | Yellowboze | HILDEBLUE | 1/512 |
| VeryHard | Whitill | HILDEBLUE | 1/512 |

### 0x030E04 — Parts of Baranz  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | GARANZ | 13/4194304 |
| Ultimate | Purplenum | GARANZ | 13/4194304 |

### 0x030E05 — Belra's Right Arm  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Greennill | DARK_BELRA | 5/2097152 |
| Ultimate | Pinkal | DARK_BELRA | 5/2097152 |

### 0x030E06 — Joint Parts  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | VOL_OPT_2 | 11/262144 |
| Ultimate | Greennill | VOL_OPT_2 | 11/262144 |
| Ultimate | Skyly | VOL_OPT_2 | 11/262144 |
| Ultimate | Bluefull | VOL_OPT_2 | 11/262144 |
| Ultimate | Purplenum | VOL_OPT_2 | 11/262144 |
| Ultimate | Pinkal | VOL_OPT_2 | 11/262144 |
| Ultimate | Redria | VOL_OPT_2 | 11/262144 |
| Ultimate | Oran | VOL_OPT_2 | 11/262144 |
| Ultimate | Yellowboze | VOL_OPT_2 | 11/262144 |
| Ultimate | Whitill | VOL_OPT_2 | 11/262144 |

### 0x030E11 — High-level Mag Cell, Eno  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | SINOW_BEAT | 3/262144 |

### 0x030E12 — High-level Mag Armor, Uru  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Purplenum | SINOW_BEAT | 3/262144 |

### 0x030E13 — Special Gene Flou  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Oran | SINOW_BEAT | 3/262144 |

### 0x030E14 — Sound Source FM  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | AL_RAPPY | 7/32 |
| Ultimate | Greennill | AL_RAPPY | 7/32 |
| Ultimate | Skyly | AL_RAPPY | 7/32 |
| Ultimate | Bluefull | AL_RAPPY | 7/32 |
| Ultimate | Purplenum | AL_RAPPY | 7/32 |
| Ultimate | Pinkal | AL_RAPPY | 7/32 |
| Ultimate | Redria | AL_RAPPY | 7/32 |
| Ultimate | Oran | AL_RAPPY | 7/32 |
| Ultimate | Yellowboze | AL_RAPPY | 7/32 |
| Ultimate | Whitill | AL_RAPPY | 7/32 |

### 0x030E15 — Parts of "68000"  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Pinkal | NANO_DRAGON | 3/8192 |
| Ultimate | Redria | NANO_DRAGON | 3/8192 |
| Ultimate | Oran | NANO_DRAGON | 3/8192 |
| Ultimate | Yellowboze | NANO_DRAGON | 3/8192 |
| Ultimate | Whitill | NANO_DRAGON | 3/8192 |

### 0x030E16 — SH2  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Viridia | NANO_DRAGON | 11/131072 |
| Ultimate | Greennill | NANO_DRAGON | 11/131072 |
| Ultimate | Skyly | NANO_DRAGON | 11/131072 |
| Ultimate | Bluefull | NANO_DRAGON | 11/131072 |
| Ultimate | Purplenum | NANO_DRAGON | 11/131072 |

### 0x030E17 — SH4  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | GARANZ | 7/1048576 |
| Ultimate | Bluefull | GARANZ | 7/1048576 |
| Ultimate | Redria | GARANZ | 7/1048576 |
| Ultimate | Yellowboze | GARANZ | 7/1048576 |
| Ultimate | Whitill | GARANZ | 7/1048576 |

### 0x030E18 — Modem  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Skyly | DARK_BELRA | 11/4194304 |
| Ultimate | Oran | DARK_BELRA | 11/4194304 |
| Ultimate | Whitill | DARK_BELRA | 11/4194304 |

### 0x030E19 — Power VR  _Tool / -_

| Diff | Section | Enemy | Proba |
|---|---|---|---|
| Ultimate | Bluefull | DARK_BELRA | 11/4194304 |
| Ultimate | Yellowboze | DARK_BELRA | 11/4194304 |



---

## 4. Croisement avec les sources externes

### Vérifications ponctuelles (2026-04-17)

| Item | newserv dit | Source externe | Verdict |
|---|---|---|---|
| **DRAGON SLAYER** (0x000207) | DRAGON, Hard+ toutes sections (proba 7/32 → 3/16 selon dif) | PSO-World: "sometimes drops after killing Dragon" + wiki Ephinea confirme Dragon comme drop source | ✅ cohérent |
| **HOLY RAY** (0x001300) | CHAOS_BRINGER, Hard/VeryHard (≤13/1048576), + Box-Ruins1 Ultimate | pso-world/Ephinea : CHAOS_BRINGER est bien le drop source v1/v2 ; Ultimate ouvre Ruins aux boxes | ✅ cohérent |
| **Hero/Ability** (0x01031F) | BULCLAW, Hard 1/8192 (et NAR_LILY sur Bluefull) | pso-world items/46 + Ephinea wiki confirment dispo v1/v2 DC/PC Ep1, BULCLAW = drop source connu | ✅ cohérent |

### Ultimate est bien présent en v2

Ultimate est l'ajout phare de PSO v2 (vs v1). `rare-table-v2.json` le reflète fidèlement : ~636 drops par section en Ultimate, contre 380/452/500 en Normal/Hard/VeryHard. C'est la difficulté où apparaissent les rares "end-game" de v2 (CHAIN SAWD, MAGICAL PIECE, TECHNICAL CROZIER, SEALED J-SWORD, SUPPRESSED GUN, RED SWORD/SABER/DAGGER, PSYCHO WAND…).

**Conséquence pour le redesign** : Ultimate doit être traité comme une difficulté à part entière, avec sa propre progression de rares par section.

### Invariance entre modes

Battle / Challenge / Normal / Solo partagent la **même table de rares** en v2. Le redesign se fait donc une seule fois et s'applique à tous les modes.

---

## 5. Annexes

### 5.1 Ennemis exclusifs à certaines sections

Certaines variantes d'ennemis n'apparaissent que pour une section spécifique et conditionnent donc la disponibilité de leurs drops. À vérifier en jeu mais probables d'après la convention PSO v1/v2 :

- **AL_RAPPY** (jaune) : drops différents selon section (ex: REGENERATE GEAR sur plusieurs sections).
- **HILDEBLUE** : variante de HILDEBEAR, drop rate très favorable sur Bluefull/Oran/etc.
- **NAR_LILY** : variante de POISON_LILY, peut porter des drops exclusifs.
- **POUILLY_SLIME** : variante de POFUILLY_SLIME (dark vs light).

L'ennemi "Box-XXX" correspond aux boxes/containers dans la zone indiquée (Cave1/2/3, Mine1/2, Ruins1/2).

### 5.2 Types d'armes spéciaux apparaissant en v2

D'après les codes trouvés dans `rare-table-v2.json`, les types d'armes spéciaux lootables en v2 sont :

- 0x0D Photon Claw (H) — PHOTON CLAW, SILENCE CLAW
- 0x0E Double Saber (H) — DOUBLE SABER, STAG CUTLERY, TWIN BRAND
- 0x0F Knuckle (H) — BRAVE KNUCKLE, ANGRY FIST, GOD HAND
- 0x10 Axe (H) — AGITO (6 variantes 0x001001..0x001006)
- 0x11 Twin Saber (H) — SOUL BANISH
- 0x12 J-Cutter spec (H) — SPREAD NEEDLE
- 0x13–0x15 Launchers (R) — HOLY RAY, INFERNO BAZOOKA, FLAME VISIT
- 0x1D PSYCHO WAND (F malgré préfixe 0x1D)
- 0x1E HEAVEN PUNISHER (R)
- 0x1F LAVIS CANNON (H)
- 0x20..0x26 VICTOR AXE, CHAIN SAWD, CADUCEUS, STING TIP, MAGICAL PIECE, TECHNICAL CROZIER, SUPPRESSED GUN

### 5.3 Répartition des rares par difficulté

Les 257 rares ne sont pas tous accessibles dans toutes les difficultés :

- **178 codes** apparaissent au moins une fois en Normal/Hard/VeryHard.
- **79 codes sont exclusifs à Ultimate** — typiquement les rares haut niveau : CHAIN SAWD, MAGICAL PIECE, TECHNICAL CROZIER, SUPPRESSED GUN, SEALED J-SWORD, RED SABER, RED SWORD, HARISEN BATTLE FAN, etc.

Cette ségrégation naturelle Normal/Hard/VeryHard vs Ultimate est à préserver dans le redesign : les rares "end-game" ne doivent pas devenir farmables en VeryHard et inversement, sous peine de casser la courbe de progression.

### 5.4 Taux de drop Enhancement Pack (référence pour rebalancing)

Source : `psopalace.sylverant.net/drops.html`. L'Enhancement Pack est un mod v2 de la communauté Sylverant qui rebalance les taux de drop. Leur "Ludicrous Mode" correspond fonctionnellement à notre Ultimate vanilla (rares end-game). Ces taux servent de **référence pour ajuster les probas du redesign solo** — les rates vanilla sont souvent beaucoup trop rares (ex. HOLY RAY à 13/1048576 soit ~0.001%).

**Mapping noms EP → noms internes (utilisés par newserv)** :

| Nom EP | Nom interne newserv |
|---|---|
| Bartle / Barble / Tollaw | BOOMA / GOBOOMA / GIGOBOOMA |
| El Rappy / Pal Rappy | RAG_RAPPY / AL_RAPPY |
| Mothvert | MOTHMANT |
| Gulgus / Gulgus-gue | SAVAGE_WOLF / BARBAROUS_WOLF |
| Hildelt / Hildetorr | HILDEBEAR / HILDEBLUE |
| Sil Dragon | DRAGON |
| Vulmer / Govulmer | EVIL_SHARK / GUIL_SHARK |
| Melqueek | PAL_SHARK |
| Ob Lily / Mil Lily | POISON_LILY / NAR_LILY |
| Nano Dragon | NANO_DRAGON |
| Crimson Assassin | GRASS_ASSASSIN |
| Pan Arms / Hidoom / Migium | PAN_ARMS / HIDOOM / MIGIUM |
| Pofuilly / Pouilly Slime | POFUILLY_SLIME / POUILLY_SLIME |
| Dal Ra Lie | DE_ROL_LE |
| Gillchich / Dubchich | GILLCHIC / DUBCHIC |
| Canabin / Canune | CANADINE / CANANE |
| Sinow Blue / Sinow Red | SINOW_BEAT / SINOW_GOLD |
| Baranz | GARANZ |
| Vol Opt Ver.2 | VOL_OPT_2 |
| Arlan / Merlan / Del-D | DIMENIAN / LA_DIMENIAN / SO_DIMENIAN |
| Claw / Bulk / Bulclaw | CLAW / BULK / BULCLAW |
| Delsaber | DELSABER |
| Gran Sorcerer | CHAOS_SORCERER |
| Dark Bringer | CHAOS_BRINGER |
| Dark Belra | DARK_BELRA |
| Dark Gunner / Death Gunner | DARK_GUNNER / DEATH_GUNNER |

#### Taux Ludicrous Mode (≈ Ultimate v2)

Format : item — ennemi — taux de base (les variantes de section sont dans la source originale, les écarts sont faibles : ±10-20 % typiquement).

**Forest** :
| Item | Ennemi | Taux |
|---|---|---|
| SOUL BANISH | BOOMA (Bartle) | 1/263-310 |
| HARISEN BATTLE FAN | BOOMA (Bartle) | 1/284 |
| RED HANDGUN | GOBOOMA (Barble) | 1/61 |
| MONKEY KING BAR | GIGOBOOMA (Tollaw) | 1/366 |
| TWIN BRAND | GIGOBOOMA (Tollaw) | 1/366 |
| Cell of Mag 502 / 213 | RAG_RAPPY (El Rappy) | 1/293 |
| Sound Source FM | AL_RAPPY (Pal Rappy) | 7/8 |
| GUARD WAVE | MOTHMANT (Mothvert) | 1/122-133 |
| RED SABER | SAVAGE_WOLF (Gulgus) | 1/66 |
| AGITO (1975) | BARBAROUS_WOLF (Gulgus-gue) | 1/126 |
| BRANCH OF PAKUPAKU | BARBAROUS_WOLF | 1/103-142 |
| THE SIGH OF A GOD | HILDEBEAR (Hildelt) | 1/50-55 |
| MADAM'S UMBRELLA | HILDEBEAR | 1/50-55 |
| FROZEN SHOOTER | HILDEBLUE (Hildetorr) | 7/8 |

**Dragon (boss)** :
| Item | Taux |
|---|---|
| Dragon's Claw | 1/39 |
| FLAME GARMENT | 1/39 |

**Caves** :
| Item | Ennemi | Taux |
|---|---|---|
| RED DAGGER | EVIL_SHARK (Vulmer) | 1/171-244 |
| CHAIN SAWD | EVIL_SHARK | 1/53 (Skyly-only) |
| RED SLICER / RED MECHGUN | GUIL_SHARK (Govulmer) | 1/66-81 |
| CADUCEUS | PAL_SHARK (Melqueek) | 1/233-320 |
| DEMONIC FORK | PAL_SHARK | 1/284 |
| TRIPOLIC SHIELD | POISON_LILY (Ob Lily) | 1/488 |
| BRIGHTNESS CIRCLE | POISON_LILY | 1/525 |
| YASMINKOV 3000R | NAR_LILY (Mil Lily) | 7/8 |
| SH2 | NANO_DRAGON | 1/155-190 |
| Parts of "68000" | NANO_DRAGON | 1/155 |
| RED SWORD / RED PARTISAN | GRASS_ASSASSIN (Crimson Assassin) | 1/61-71 |
| FLOWER CANE | PAN_ARMS | 1/63 |
| PANZER FAUST | HIDOOM | 1/57-81 |
| WINDMILL | MIGIUM | 1/63 |
| LAVIS CANNON | POFUILLY_SLIME | 1/836 |
| TWIN BLAZE | POUILLY_SLIME | 7/8 |

**De Rol Le (boss)** :
| Item | Taux |
|---|---|
| Heart of Pian | 1/47 |
| Heart of Chao | 1/47 |

**Mines** :
| Item | Ennemi | Taux |
|---|---|---|
| Parts of RoboChao | GILLCHIC (Gillchich) | 1/975 |
| Heart of Opa Opa | GILLCHIC | 1/975 |
| YASMINKOV 9200M | DUBCHIC (Dubchich) | 1/114-146 |
| TWINKLE STAR | CANADINE (Canabin) | 1/81 |
| SUMMIT MOON | CANADINE | 1/81 |
| Power VR / Modem | CANANE (Canune) | 1/86 |
| ANTI-ANDROID RIFLE | SINOW_BEAT (Sinow Blue) | 1/213-244 |
| TWIN PSYCHOGUN | SINOW_BEAT | 1/190-244 |
| S-Red's Arms / STANDSTILL SHIELD | SINOW_GOLD (Sinow Red) | 1/61-113 |
| Parts of Baranz / SH4 | GARANZ (Baranz) | 1/75 / 1/86 |

**Vol Opt (boss)** :
| Item | Taux |
|---|---|
| Joint Parts | 1/47 |

**Ruins** :
| Item | Ennemi | Taux |
|---|---|---|
| ANCIENT SABER | DIMENIAN (Arlan) | 1/107 |
| TWIN CHAKRAM | DIMENIAN | 1/569-683 |
| IMPERIAL PICK | LA_DIMENIAN (Merlan) | 1/46 |
| HANDGUN: GULD / MILLA | SO_DIMENIAN (Del-D) | 1/731 |
| YASMINKOV 2000H / 7000V | CLAW | 1/759-853 |
| GODS SHIELD SUZAKU / GENBU | BULK | 1/113 |
| GODS SHIELD SUZAKU / GENBU | BULCLAW | 1/98 |
| SEALED J-SWORD | DELSABER | 1/650 |
| HUGE BATTLE FAN | DELSABER | 1/455-506 |
| PSYCHO WAND | CHAOS_SORCERER (Gran Sorcerer) | 1/488 |
| SPREAD NEEDLE | DARK_BELRA | 1/142-190 |
| HEAVEN PUNISHER | DARK_GUNNER / DEATH_GUNNER | 1/650 |
| LAVIS BLADE | CHAOS_BRINGER (Dark Bringer) | 1/332 |
| METEOR CUDGEL | CHAOS_BRINGER | 1/166-179 |

#### Taux Boxes Ludicrous

| Zone | Item | Taux |
|---|---|---|
| Forest 1 | STAG CUTLERY, SILENCE CLAW | 1/128-146 |
| Forest 1 | PARASITE WEAR: Nelgal | 1/128-146 |
| Forest 2 | HUNTER'S SHELL | 1/256-293 |
| Forest 2 | INFERNO BAZOOKA, BRAVE KNUCKLE | 1/128-146 |
| Cave 1 | LUMINOUS FIELD | 1/585 |
| Cave 1 | TECHNICAL CROZIER | 1/293-341 |
| Cave 2 | AURA FIELD | 1/819-910 |
| Cave 2 | FLAME VISIT | 1/128-146 |
| Cave 3 | ELECTRO FRAME, DF FIELD | 1/745 |
| Cave 3 | ANGRY FIST, CHAIN SAWD | 1/114-128 |
| Mine 1 | REVIVAL GARMENT, SPIRIT GARMENT | 1/205-228 |
| Mine 2 | SMOKING PLATE, LOVE HEART | 1/745-819 |
| Mine 2 | MAGICAL PIECE | 1/293-341 |
| Mine 2 | HOLY RAY, ELYSION | 1/146-158 |
| Ruins 1 | GODS SHIELD SEIRYU | 1/745 |
| Ruins 1 | GODS SHIELD BYAKKO | 1/205-228 |
| Ruins 1 | KASAMI BRACER | 1/683-745 |
| Ruins 1 | BOOK OF KATANA 1 | 1/512 |
| Ruins 2 | SACRED CLOTH | 1/819-910 |
| Ruins 2 | PURPLE RING, GREEN RING | 1/745-819 |
| Ruins 2 | BOOK OF KATANA 2 | 1/512 |
| Ruins 3 | RICO'S GLASSES / EARRINGS | 1/745-819 |
| Ruins 3 | Virus Armor: Lafuteria | 1/910-1024 |
| Ruins 3 | BOOK OF KATANA 3 | 1/512 |

#### Taux Very Hard EP

Peu d'items documentés côté EP pour Very Hard (l'EP ne rebalance qu'Ultimate/Ludicrous). Les rates VH vanilla restent les références.

| Item | Ennemi | Taux VH (EP) |
|---|---|---|
| Hildebear's Head | HILDEBEAR | 1/43 |
| Hildeblue's Head | HILDEBLUE | 7/8 |
| P-arms's Arms | PAN_ARMS | 1/41 |
| S-beat's Arms | SINOW_BEAT | 1/95 |
| Delsaber's Right Arm | DELSABER | 1/126 |
| Delsaber's Left Arm | DELSABER | 1/126 |
| C-sorcerer's Right Arm | CHAOS_SORCERER | 1/146 |
| C-bringer's Right Arm | CHAOS_BRINGER | 1/65 |

#### Comparaison rapide vanilla v2 vs EP Ludicrous

| Item | Vanilla Ultimate | EP Ludicrous | Ratio |
|---|---|---|---|
| HOLY RAY | 11/262144 (~0.004%) | 1/146-158 (~0.67%) | **×175** |
| HANDGUN:MILLA | 7/4194304 | 1/731 | **×800** |
| Dragon's Claw | 9/16384 | 1/39 | **×48** |
| PSYCHO WAND | 1/524288 | 1/488 | **×1073** |
| LAVIS CANNON | 13/4194304 | 1/836 | **×389** |
| CHAIN SAWD (box) | 9/8388608 | 1/114-128 | **×71000** |
| MAGICAL PIECE (box) | 1/16384 | 1/293-341 | **×50** |

**Conclusion pour le rebalancing** : les rates vanilla Ultimate sont ~50× à 1000× trop faibles comparés à ce que la communauté considère jouable (EP). Pour le redesign solo on peut viser les rates EP Ludicrous (ou un peu plus serré si on veut garder de la rareté, mais pas au niveau vanilla).

### 5.5 Références

- `newserv/system/item-tables/common-table-v1-v2.json` (source primaire affinités)
- `newserv/system/item-tables/rare-table-v2.json` (source primaire rares)
- `newserv/system/item-tables/names-v2.json` (item code → nom)
- `newserv/src/ItemCreator.cc:11-23` (favored weapon hardcodé)
- pso-world.com/items.php (fiches items individuels)
- wiki.pioneer2.net (drop charts Ephinea — PSOBB mais confirme sources drop)
- psopalace.sylverant.net/drops.html (v2 Enhancement Pack drop chart — source des rates EP en §5.4)
- ragol.org/v2drops (v2 drop table — accessible via browser, pas par WebFetch)

