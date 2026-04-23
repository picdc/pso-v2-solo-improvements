# PSO v2 DC — Memory Layout Reference

_Dernière mise à jour : 2026-04-19 (session GDB + malloc9 RE)_

Référence des régions mémoire de PSO v2 Dreamcast US (2OEF), utile pour concevoir des patches SH-4 (trampolines, hooks code, data injection).

## Vue d'ensemble (16 MB RAM Dreamcast)

Dreamcast a 16 MB de RAM mappée à `0x8C000000 - 0x8CFFFFFF`.

| Range | Taille | Contenu |
|---|---|---|
| `0x8C000000 - 0x8C00FFFF` | 64 KB | System area, OS stack, exception vectors |
| `0x8C010000 - 0x8C5DDC1F` | ~5.9 MB | **Binaire du jeu** (.text, .rodata, .data, .bss) — **zone statique, safe pour patches** |
| `0x8C5DDC20 - 0x8CFFFFFF` | ~10.1 MB | **Heap dynamique** (malloc9/free9) — **danger pour patches** |

## Heap dynamique — détails

Le jeu utilise un allocateur custom nommé **malloc9** / **free9** :

- **`0x8C379C6A`** : `malloc9(size)` → retourne `void*` ou null
- **`0x8C379D38`** : `free9(ptr)`

Bounds du heap exposés dans 3 globals :

- **`*0x8C578230`** = `0x8C5DDC20` (heap pointer — base ou cursor, à clarifier)
- **`*0x8C578234`** = `0x00A223E0` (**10,625,504 bytes = ~10.1 MB** — taille du heap)
- **`*0x8C578238`** = `0x8C5DDC20` (heap base fixe)

Fin du heap : `0x8C5DDC20 + 0x00A223E0 = 0x8D000000` (pile la fin de la RAM Dreamcast).

Ces 3 valeurs sont **constantes** entre les 3 dumps RAM que nous avons capturés à des moments différents (pré-game, en combat avec enemies actifs, post-kill) — confirmant que le heap a une taille fixe allouée au startup du jeu et ne se re-dimensionne pas pendant le jeu.

## Objets alloués dans le heap — observés

| Type | Adresses observées | Source |
|---|---|---|
| `TObjPlayer` (local humain) | `0x8CFA2AE0`, `0x8CFB7150` | différents slots/sessions |
| `TObjPlayer` (NPC via `$npc`) | `0x8CFBA8B0`, `0x8CFBA930` | slot 3 |
| `TObjEneBeast` (Booma) | `0x8CFC4440 - 0x8CFC55A0` et voisins | cluster de 4 |
| Divers `TObj*` (items, HUD, effects) | `0x8CFAxxxx - 0x8CFCxxxx` | 369 instances dans un dump |

Règle générale : **tout objet avec vtable pointant dans `0x8C26Cxxx - 0x8C28xxxx` et descripteur `0x8C2Fxxxx - 0x8C33xxxx` est un objet heap et vit dans `0x8CF00000+`** (partie haute du heap).

## Zones safe pour patches (padding dans le binaire)

Trouvés par scan de runs de zéros consécutifs dans la zone statique (`0x8C010000 - 0x8C5DDC1F`). Ces zones sont typiquement du **padding entre tables de strings/resources** et sont **stables à travers les 3 dumps**.

| Adresse | Taille (bytes) | Nature (d'après contexte) |
|---|---|---|
| **`0x8C296BA0`** | **10,964** | Padding entre 2 tables Shift-JIS. **Utilisé pour trampoline ExpShare v2** |
| `0x8C290A76` | 100 | |
| `0x8C2913E0` | 128 | |
| `0x8C2936CE` | 290 | |
| `0x8C2B7D34` | 320 | |
| `0x8C299D9A` | 218 | |
| `0x8C2B15FA` | 122 | |

**Vérification recommandée avant usage** : dump la RAM à plusieurs moments (après différents events in-game : entrée boss, cinématique, quest, Pioneer 2 vs dungeons) et confirmer que la zone reste zéro partout.

## Zones à ÉVITER absolument

- **`0x8C5DDC20` et au-dessus** : heap managé par malloc9, peut être alloué à n'importe quel moment.
- **`0x8C000000 - 0x8C00FFFF`** : exception vectors et system — écraser casse la console.
- **Zones avec .data dynamique** : même dans le binaire statique, certaines zones sont write-once au chargement du fichier/level. Si on écrase, elles sont réécrites au prochain load.

## Globals connus (non exhaustif)

Liste des globals déjà identifiés lors des sessions RE, utiles pour patches futurs :

| Adresse | Type | Nom / Contenu |
|---|---|---|
| `*0x8C428D48` | u32 | **LOCAL_CLIENT_SLOT** (0..3, = slot du joueur humain local) |
| `*0x8C42D92C` | `TObjPlayer*[4]` | **player_array** (indexé par slot) |
| `*0x8C480EC0` | u32 | **difficulty** (0=Normal, 1=Hard, 2=VH, 3=Ultimate) |
| `*0x8C4732C8` | u32 | network state / in-game flag |
| `*0x8C2EE530` | u32 | inconnu (gate au EXP distributor) |
| `*0x8C527F40` | u32 | inconnu (gate au EXP distributor) |
| `*0x8C4ED300` | u32 | inconnu (gate au EXP distributor) |
| `0x8C2F3014` | class desc | `TObjPlayer` (descripteur de classe player) |
| `0x8C26C83C` | vtable | player vtable (slot 17 = add_exp wrapper) |
| `0x8C283BE0` | vtable | NPC player vtable |
| `0x8C272EB4` | vtable | `TObjEneBeast` (Booma) |
| `0x8C31789A` | table | NPC params (64 × 40 bytes, base level à offset 0) |
| `0x8C578230` | u32* | heap global : pointer |
| `0x8C578234` | u32 | heap global : **size = 0x00A223E0** |
| `0x8C578238` | u32* | heap global : base = 0x8C5DDC20 |

## Fonctions utiles pour patches

| Adresse | Rôle |
|---|---|
| `0x8C021EF8` | `get_player_by_id(id)` → `TObjPlayer*` (0 si id=0xFFFF ou >=12) |
| `0x8C02B258` | `player.add_exp(this, delta)` (vtable slot 17) |
| `0x8C04AC84` | `add_exp_raw(this, delta)` (cap 99,999,999) |
| `0x8C01288C` | EXP distributor (appelé sur enemy death) |
| `0x8C379C6A` | malloc9 |
| `0x8C379D38` | free9 |

## Reproductibilité — comment retrouver ces infos

### Heap bounds

1. Disasm la fonction malloc9 à `0x8C379C6A`.
2. Les 3 premières literals PC-relative chargées (typiquement dans les 80 premières instructions) sont les globals de heap state (base, size, cursor).
3. Read ces globals depuis un dump RAM (ex: `*0x8C578230`, `*0x8C578234`).

### Zones zero-run

```python
import struct
with open('/path/to/pso-ram.bin', 'rb') as f:
    data = f.read()
run_start = None
run_len = 0
found = []
min_run = 0x40  # 64 bytes minimum
for i in range(0, len(data), 2):
    if data[i] == 0 and data[i+1] == 0:
        if run_start is None:
            run_start = 0x8C000000 + i
        run_len += 2
    else:
        if run_len >= min_run and run_start is not None:
            found.append((run_start, run_len))
        run_start = None
        run_len = 0
# Filtrer pour statique seulement (hors heap)
static = [f for f in found if 0x8C010000 <= f[0] < 0x8C5DDC20]
```

### Cross-check dynamique

Pour valider qu'une zone candidate est statique (pas allouée dynamiquement) :
1. Dump RAM à 3+ moments différents (pré-game, combat, post-kill, boss fight, cinématique…)
2. Check que la zone est zéro dans tous les dumps.
3. Si un dump montre des bytes non-zéro → la zone est utilisée par le jeu, pas safe.

## Registre des patches newserv PSO v2 DC

Inventaire des patches `.2___.patch.s` disponibles, par technique utilisée et adresses touchées. Utile pour éviter les conflits entre patches et comprendre les techniques existantes avant d'en écrire un nouveau.

### Vue d'ensemble

| Patch | Rôle | Technique | Adresses touchées (US 2OEF) |
|---|---|---|---|
| **NoWeaponDrop** | Désactive la perte d'arme à la mort | Remplacement de fonction (4 bytes) | `0x8C02BBA0` |
| **ItemLossPrevention** | Disable item loss on unclean logoff | Nop de checks sur 11 sites | `0x8C0280AA`, `0x8C16BDFE`, `0x8C17F1DC`, `0x8C17F2BA`, `0x8C180D0A`, `0x8C180DB0`, `0x8C181BC4`, `0x8C181C92`, `0x8C182BC6`, `0x8C182BF4`, `0x8C1834D0` |
| **RaresInQuests** | Permet rares >8★ dans quests | 2 × nop (instruction replacement) | `0x8C21A28C`, `0x8C21A300` |
| **UltimateMapFix** | Ajoute maps manquantes en Ultimate | Table pointer redirection + data dans IP.BIN padding | Pointeurs à `0x8C32FED0/E0/E8/F0` → nouvelles tables à `0x8C008100/30/60/90/200` |
| **RareDropNotifications** | Affiche rares sur map + son | Call site redirection + custom code in existing region | Call sites `0x8C1944E4`, `0x8C0734A0` → custom code à `0x8C02DD1C`, `0x8C02DFD8`, `0x8C02E14C`, `0x8C02E19C` |
| **ExpShare** (v2, cette session) | Award EXP au human même sur kill NPC | Epilogue hook + trampoline dans zero-padding | `0x8C012980` (hook) + `0x8C296BA0` (trampoline) |
| ExitAnywhere | Implements `$exit` chat command | Fonction autonome (pas un memory patch) | — (exécuté via RunFunctionDC command, lit `0x8C4ED300`, `0x8C4ED344`, `0x8C4E8D88`) |
| ExtendedPlayerInfo | Get/Set data persistence | Fonction autonome (pas un memory patch) | — (utilise `malloc9` à `0x8C379C6A`) |

### Techniques de patching SH-4 (catalogue)

Les patches newserv exploitent 6 techniques distinctes. Pour chaque technique, savoir laquelle utiliser dépend de la complexité du fix et de l'espace disponible.

#### 1. Remplacement de fonction entière (simple)

**Exemple** : `NoWeaponDrop` à `0x8C02BBA0` — réécrit les 4 premiers bytes pour que la fonction devienne `rts; mov r0, 1` (toujours retourne 1).

**Utilisable quand** : la fonction à modifier est courte et peut être remplacée entièrement par un comportement constant (retourne toujours 0 ou 1, ignore l'argument, etc.).

**Taille du patch** : 2-4 bytes.

```
; At function entry :
rts           ; 000B
mov r0, 1     ; E001   (delay slot, sets return value)
```

#### 2. Nop d'instructions (multi-sites)

**Exemple** : `ItemLossPrevention`, `RaresInQuests`. Remplace des instructions spécifiques (typiquement des `and r0, 0xFE` ou des branches conditionnelles) par des `nop` (0x0009) pour désactiver des checks.

**Utilisable quand** : le comportement à changer est une série de gates conditionnels qu'il suffit de neutraliser.

**Taille du patch** : 2 bytes par site. Très petit.

#### 3. Remplacement de table de pointeurs

**Exemple** : `UltimateMapFix`. Au lieu de modifier les tables de map existantes (que le jeu réassigne à chaque loadmap), il :
- Écrit 4 nouvelles tables dans la zone de padding de l'IP.BIN (`0x8C008100-0x8C0081EF`, ~240 bytes)
- Change les pointeurs de table existants à `0x8C32FED0/E0/E8/F0` pour pointer vers les nouvelles tables

**Utilisable quand** : on veut étendre/remplacer des données structurées (tables, arrays). Permet d'ajouter sans toucher au code.

**Zone exploitée** : **IP.BIN padding à `0x8C008100-0x8C008FFF`** — après le header "SEGA SEGAKATANA..." (256 bytes de metadata CD-ROM), il y a du padding libre dans le premier cylinder du binary.

#### 4. Call site redirection + custom code in-place

**Exemple** : `RareDropNotifications`. Remplace l'adresse cible de 2 `call` sites existants (`0x8C1944E4`, `0x8C0734A0`) pour rediriger vers du code custom placé à `0x8C02DD1C`, `0x8C02DFD8`, etc.

**Zone exploitée** : le code custom est écrit dans une région du binaire qui semble contenir des **event handlers lobby-client (réseau)** jugés inutiles par fuzziqer (strings "Logined", "login failed" en japonais pour des erreurs de login DC v1 legacy). Adresses `0x8C02DAC4-0x8C02E17C`.

**⚠ Risque** : on écrase du vrai code. Si ces handlers sont utilisés dans certains scenarios réseau, ça peut crasher. Fuzziqer a fait ce choix en connaissance de cause.

**Utilisable quand** : on a besoin de beaucoup de code custom (>100 bytes) et on est prêt à overwriter du code identifié comme unused.

#### 5. Trampoline dans zone de padding (notre technique, la plus safe)

**Exemple** : `ExpShare` v2. Écrase l'epilogue d'une fonction avec un `jmp @r0` vers une région de zeros du binaire, où on place le code trampoline complet.

**Zone exploitée** : **padding entre tables de strings Shift-JIS à `0x8C296BA0`** (~10 KB de zeros contigus). Vérifié stable dans 3 dumps RAM distants.

**Avantages** :
- N'écrase aucun code fonctionnel (juste du padding).
- Permet du code arbitrairement complexe.
- Pas de risque de heap collision (largement en dessous de 0x8C5DDC20).

**Taille du patch** : variable, souvent 12 bytes (hook) + 20-50 bytes (trampoline).

#### 6. Fonction autonome (pas un memory patch)

**Exemple** : `ExitAnywhere`, `GetExtendedPlayerInfo`. Ces fichiers N'ÉCRIVENT PAS en mémoire — ils sont exécutés directement par le command `B2 RunFunction` quand une chat command est tapée. Le code SH-4 effectue une action (comme allouer et envoyer un packet via `malloc9`) puis retourne.

**Pas pour patcher le jeu** — pour étendre les fonctionnalités server-driven.

### Zones de scratch connues (ordre de préférence)

Par **sûreté décroissante** pour y écrire du code/data custom :

1. **`0x8C296BA0 - 0x8C299673`** (~10 KB) — padding entre tables Shift-JIS. **Utilisé par ExpShare v2**. Vérifié stable.
2. **`0x8C008100 - 0x8C008FFF`** — padding après IP.BIN header. **Utilisé par UltimateMapFix**. Prob stable (zone CD-ROM metadata, pas touchée par game logic).
3. **`0x8C290A76`** (100 bytes), **`0x8C2913E0`** (128), **`0x8C2936CE`** (290), **`0x8C2B7D34`** (320) — petits padding entre data tables. Non utilisés par patches existants, disponibles.
4. **`0x8C02DAC4 - 0x8C02E17C`** — event handlers lobby-client (environ 0x6B8 bytes). **Utilisé par RareDropNotifications**. ⚠ Risqué : c'est du code, pas du padding, peut être exécuté dans des scenarios réseau edge-case.

**Important** : toute zone candidate nouvelle DOIT être vérifiée via multi-dump (pré-game, mid-combat, boss, cinématique) pour confirmer qu'elle reste zero.

### Collision check entre patches

Aucune collision d'adresses entre les patches actifs. Mapping des zones :

```
0x8C008100-0x8C0081EF : UltimateMapFix (new map tables)
0x8C012980-0x8C01298C : ExpShare (epilogue hook)
0x8C0280AA            : ItemLossPrevention (nop)
0x8C02BBA0-0x8C02BBA4 : NoWeaponDrop (replace function)
0x8C02DD1C-0x8C02E1DC : RareDropNotifications (custom code, overwrites old handlers)
0x8C0734A0            : RareDropNotifications (call site redirect)
0x8C16BDFE            : ItemLossPrevention (sett)
0x8C17F1DC-0x8C1834D0 : ItemLossPrevention (multiple nop sites)
0x8C1944E4            : RareDropNotifications (call site redirect)
0x8C21A28C, 0x8C21A300: RaresInQuests (2× nop)
0x8C296BA0-0x8C296BCB : ExpShare (trampoline)
0x8C32FED0-0x8C32FEF0 : UltimateMapFix (pointer table updates)
```

## Références

- Fichier de session ExpShare : `exp-share-patch-session.md`
- Patch utilisant le trampoline : `newserv/system/client-functions/ExpShare/ExpShare.2___.patch.s`
- Méthodologie de patching SH-4 : `no-weapon-drop-patch-writeup.md`
