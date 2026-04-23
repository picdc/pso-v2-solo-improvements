# `.psochar` — outils de decode / verify / patch

_Dernière mise à jour : 2026-04-23_

## Contexte

newserv sauvegarde un personnage joueur dans un fichier `.psochar` (14 748 octets fixe, little-endian). C'est le format utilisé par `$backupchar` et les backups auto du serveur.

Use case concret : sur le serveur solo, un personnage (Perso, RAmar lvl 30) avait été mal sauvegardé par le client PSO v2 Enhancement Pack. L'utilisateur voulait reconstruire le personnage au lvl 32 avec 2 armes spécifiques (Repeater +6 natif +20%, Blaster +1) à partir du backup existant, sans repasser par le client.

Les 3 scripts dans `../scripts/` (chemins depuis `docs/`) :

- **`decode-psochar.py`** — dumpe les champs lisibles (niveau, exp, stats, inventaire, mag, guild card, costume, techniques).
- **`verify-psochar.py`** — cross-check des stats vs niveau/classe depuis les tables d'XP et stats de PSO v2 (`PlayerTable-pc-v2.prs`). Flaggue les incohérences.
- **`patch-psochar.py`** — patch niveau + EXP + ajoute des items à l'inventaire. Recompute les stats à partir des deltas de niveau de la table.

## Format `.psochar` résumé

Structure globale (source : [PlayerFilesManager.cc](../newserv/src/PlayerFilesManager.cc) dans newserv) :

| Offset | Taille | Contenu |
|---|---|---|
| 0x0000 | 8 | Header PSOCHARFile (magic + version) |
| 0x0008 | 0x4DC | PSOBBCharacterFile (inventaire, disp data, bank) |
| 0x04E4 | ... | SystemFile + TeamFile |
| 0x399C | — | fin (14748 total) |

### PSOBBCharacterFile (à `char_start = 0x08`)

| Offset (relatif) | Taille | Contenu |
|---|---|---|
| 0x000 | 0x34C | PlayerInventory (30 × slot 0x1C) |
| 0x34C | 0x190 | PlayerDispDataBB |
| 0x4DC | — | fin (0x4D4 bytes) |

### PlayerDispDataBB (à `disp_start = char_start + 0x34C`)

| Offset (relatif) | Taille | Contenu |
|---|---|---|
| 0x00 | 0x24 | PlayerStats |
| 0x24 | 0x16C | DispData (name, section id, classe, costume, techniques) |

### PlayerStats (7×u16 + quelques u32)

| Offset | Taille | Champ |
|---|---|---|
| 0x00 | 2 | ATP |
| 0x02 | 2 | MST |
| 0x04 | 2 | EVP |
| 0x06 | 2 | HP |
| 0x08 | 2 | DFP |
| 0x0A | 2 | ATA |
| 0x0C | 2 | LCK |
| 0x0E-0x17 | — | réservé (0) |
| 0x18 | 4 | `stored_level` (u32, 0-199 = display lvl 1-200) |
| 0x1C | 4 | `exp` (cumulé u32) |
| 0x20 | 4 | `meseta` (u32) |

### PlayerInventoryItem (0x1C bytes/slot)

| Offset | Taille | Contenu |
|---|---|---|
| 0x00 | 1 | `present` (1 = slot occupé, 2 = équipé) |
| 0x01 | 3 | `unknown_a1`, `ext1`, `ext2` |
| 0x04 | 4 | `flags` (u32) |
| 0x08 | 12 | `data1` (item data, ex: `00 08 02 06 00 00 01 14 00 00 00 00` = Repeater +6 natif +20%) |
| 0x14 | 4 | `item_id` (u32) |
| 0x18 | 4 | `data2` (toujours 0 pour les armes) |

## Workflow typique

```bash
# 1. Décoder le fichier existant pour voir son contenu
python3 scripts/decode-psochar.py data/backup_player_XXXXXXXXXX_0.psochar

# 2. Préparer la table de stats v2 (si patch-psochar en a besoin pour recalculer)
./newserv/build/newserv decompress-prs \
    newserv/system/level-tables/PlayerTable-pc-v2.prs /tmp/playertable-v2.bin

# 3. Patcher (éditer TARGET_DISPLAY_LEVEL, TARGET_EXP, ITEMS_TO_ADD en tête du script)
python3 scripts/patch-psochar.py

# 4. Vérifier la cohérence du patched
python3 scripts/verify-psochar.py data/backup_player_XXXXXXXXXX_0.PATCHED.psochar
```

### Encodage d'un item dans `ITEMS_TO_ADD`

`data1` = 12 bytes. Pour une arme :

```
00 ZZ ZZ GG  SS NN AA BB  AA BB AA BB
│  │  │  │   │  │  │  │
│  │  │  │   │  │  └──┴──┴──┘ attributs (paire (attr_id, bonus_u8) × 3 max)
│  │  │  │   │  └─────────── inconnu (0)
│  │  │  │   └────────────── inconnu (0)
│  │  │  └──────────────── grind (+N)
│  └──┴─────────────────── item type (weapon family + sub-type, ex: 0x0802 = Mechgun Repeater)
└─────────────────────── catégorie (0 = arme)
```

Exemples validés en jeu :
- **Repeater +6 natif +20%** : `00 08 02 06 00 00 01 14 00 00 00 00`
  - family=Mechgun (0x08), type=Repeater (0x02), grind=6, attr1=(Native=0x01, +20=0x14)
- **Blaster +1** : `00 07 02 01 00 00 00 00 00 00 00 00`
  - family=Rifle (0x07), type=Blaster (0x02), grind=1, pas d'attributs

Pour connaître les codes item, utiliser `./newserv/build/newserv describe-item "Repeater +6 Native/+20%"` qui sort directement la hex string.

## Backup de référence disponible

`../data/backup_player_XXXXXXXXXX_0.psochar` — Perso (RAmar, class 3, lvl 30 → 32 après patch)
`../data/backup_player_XXXXXXXXXX_0.PATCHED.psochar` — résultat du patch appliqué (lvl 32 + 2 armes)

## Limitations / points de vigilance

- **Dépendance `/tmp/playertable-v2.bin`** : `patch-psochar.py` charge ce fichier pour les deltas de stats par niveau. Si il manque, le script échoue proprement avec un message explicite (pas silencieusement).
- **Scope classe** : `patch-psochar.py` est aujourd'hui hardcodé pour **RAmar (class 3)** et calcule les stats à partir des deltas RAmar. Pour patcher une autre classe, ajuster `RAMAR_*` et la classe cible dans le script.
- **Pas de re-signing / checksum** : les `.psochar` n'ont pas de signature, donc un patch binaire direct est suffisant. Si un jour newserv ajoute un checksum, les scripts devront le recalculer.
- **`present` vaut 1 ou 2** : 1 = item présent non équipé, 2 = équipé. `verify-psochar.py` accepte les deux valeurs.
