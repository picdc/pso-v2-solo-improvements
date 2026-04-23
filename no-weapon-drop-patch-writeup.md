# Reverse-engineering du patch "No Weapon Drop" pour PSO v2 DC

## Contexte et objectif

PSO v2 sur Dreamcast a une mécanique punitive : quand le personnage meurt sans Scape Doll, son **arme équipée tombe au sol**. En multijoueur c'est une source de griefing, en solo c'est du pur frustration (tu perds ton arme rare en boss si tu n'as pas de Scape Doll).

Le **client** PSO supporte nativement un flag interne `0x10000000` qui désactive ce comportement. C'est exposé via :
- L'**opcode F80E** dans les scripts de quête (`disable_weapon_drop`)
- La **sous-commande 6x81** au niveau réseau

Le flag ne marche qu'**en contexte de quête** — l'opcode de quête modifie un state local au runtime. En freeplay (pas de quête), aucun mécanisme n'active le flag.

**Objectif** : écrire un patch client `.patch.s` qui force le comportement "no weapon drop" **en permanence**, distribué automatiquement par newserv à la connexion via la commande réseau `0xB2`.

## Approche générale

Un patch newserv est du **code SH-4** qui écrit des bytes à des adresses mémoire spécifiques du client après le chargement. Pour l'écrire, il faut :

1. **Comprendre le format des patches** newserv
2. **Extraire le binaire client** déchiffré pour pouvoir l'analyser
3. **Trouver l'adresse mémoire** où le client décide de dropper l'arme
4. **Déterminer le patch minimal** qui neutralise cette décision
5. **Écrire le fichier `.patch.s`** avec la bonne syntaxe

## Étape 0 : connaissances préliminaires

Avant de commencer, plusieurs éléments de notre recherche précédente ont guidé l'enquête :

### Le flag `0x10000000` et l'offset `0x350`

Dans `newserv/src/ReceiveSubcommands.cc` (ligne 1179), une table de documentation des player flags PSO :
```
10000000 01000000 = if set, player does not drop weapon on death
```

Format : `<DC_flag> <GC/BB_flag>`. Sur DC v2, le flag est à la **bit 28** (`0x10000000`). Sur GC/BB, à la **bit 24** (`0x01000000`). On cherche donc une manipulation de ce bit spécifique.

### Les handlers client 6x81/6x82

`newserv/notes/handler-tables.txt` liste **les adresses mémoire des handlers de chaque sous-commande pour chaque version du client**. Cette table est précieuse :

```
6x81  ---------- ... 8C02BA5C-7 8C02BA5C-7 ...
6x82  ---------- ... 8C02BB28-7 8C02BB28-7 ...
cmd   DC-NTE     ... DC082001   DCv2USA    ...
```

→ **Handler 6x81** (set flag) à `0x8C02BA5C`
→ **Handler 6x82** (clear flag) à `0x8C02BB28`

Le flag est donc bien manipulé par le client à partir de ces deux adresses. C'est le **point d'entrée** de notre analyse.

### Le format des patches newserv

Les patches sont dans `newserv/system/client-functions/<Name>/<Name>.<versions>.patch.s`. Exemple minimal (inspiré de `ItemLossPrevention.2___.patch.s`) :

```asm
.meta name="..."
.meta description="..."
.versions 2OJ4 2OJ5 2OJF 2OEF 2OPF    ; versions DC v2 (JP Proto, JP, JP Final, US, PAL)

entry_ptr:
reloc0:
  .offsetof start
start:
  .include  WriteCodeBlocksDC          ; helper: boucle qui écrit les blocs à leurs adresses

  .align    4
  .data     <VERS 0xADDR_JP1 0xADDR_JP2 ... 0xADDR_US ...>   ; adresse cible par version
  .data     SIZE_BYTES                                       ; taille du bloc à patcher
  [instructions SH-4 à écrire]

  .data     0x00000000                  ; terminateur (address=0, size=0)
  .data     0x00000000
```

**Syntaxe SH-4 newserv spécifique** (découverte en lisant les patches existants) :
- `rets` (pas `rts`)
- `mov Rn, imm` (destination en premier, style Intel — pas `mov #imm, Rn`)
- `mov.l [Rm], Rn` = load, `mov.l Rn, [Rm]` = store (crochets = indirection)

## Étape 1 : extraire le binaire client

### Le problème de l'extraction directe

Le `1ST_READ.BIN` de PSO v2 DC est **scramblé** par le format MIL-CD de la Dreamcast, **ET** l'Ives pack ajoute une couche **MAG'94 encryption**. Une extraction naïve depuis le CDI via `cdirip` donne un binaire inutilisable :
- Le filesystem du CDI extrait a une structure non-standard (LBAs pointant hors de la track)
- Le binaire lui-même serait chiffré même si on réussissait à l'extraire

### La solution : dump de la RAM via GDB sur Flycast

**Quand PSO est chargé dans l'émulateur, le binaire est déjà déchiffré en RAM**. Il suffit de dumper cette RAM. Flycast a un **serveur GDB intégré** qui le permet.

#### Recompilation de Flycast avec GDB

Le paquet officiel (AUR sur Arch) n'active pas `ENABLE_GDB_SERVER` par défaut. J'ai donc recompilé :

```bash
git clone --depth 1 -b v2.6 https://github.com/flyinghead/flycast.git
cd flycast && git submodule update --init --depth=1
cmake -B build -G Ninja -DENABLE_GDB_SERVER=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

Résultat : binaire `build/flycast` (31 Mo) avec support GDB.

#### Dump mémoire

1. Lancer Flycast, activer "GDB Server" dans `Settings → Advanced`
2. Lancer PSO v2 jusqu'au menu titre (ou plus — à ce stade le binaire est chargé)
3. Depuis un terminal :

```bash
gdb -q -batch \
  -ex "set arch sh4" \
  -ex "set endian little" \
  -ex "target remote localhost:3263" \
  -ex "dump binary memory /tmp/pso-ram.bin 0x8C000000 0x8D000000"
```

Ça dump 16 Mo de RAM Dreamcast (à partir de l'adresse de base `0x8C000000`) dans `/tmp/pso-ram.bin`.

**Vérification rapide** : les bytes à l'offset du handler 6x81 (`0x2BA5C` dans le dump, correspondant à l'adresse mémoire `0x8C02BA5C`) ressemblent à du code SH-4 valide :
```
22 4F 13 D0 00 E5 02 61 ...
```
→ `22 4F` = `sts.l pr, @-r15` (prologue typique de fonction SH-4). ✓

## Étape 2 : analyse initiale du handler 6x81

### Chargement dans Ghidra

Ghidra supporte nativement SH-4. Import du dump avec :
- Language : `SuperH:LE:32:SH-4:default`
- Base Address : **`0x8C000000`** (crucial — correspond à l'adresse RAM Dreamcast)
- Format : Raw Binary

Auto-analyse → ~10 minutes.

### Trouver le dispatcher

Navigation à `0x8C02BA5C` (handler 6x81). Au début, Ghidra n'avait pas décompilé cette fonction — le literal pool juste avant l'a arrêté. Forcer avec `F` (Create Function) → obtient la décompilation.

Résultat du **dispatcher 6x81** :

```c
void UndefinedFunction_8c02ba5c(int param_1)
{
  bool bVar3 = false;
  if ((*(int *)PTR_DAT_8c02baac == 0) &&
     ((uint)*(ushort *)(param_1 + 2) == *(uint *)PTR_DAT_8c02bab0)) {
    bVar3 = true;
  }
  if (!bVar3) {
    uVar1 = (uint)*(ushort *)(param_1 + 2);  // client_id from packet
    if (uVar1 == DAT_8c02bab4) {
      iVar2 = 0;
    } else if (uVar1 < 0xc) {
      iVar2 = *(int *)(PTR_PTR_8c02bab8 + uVar1 * 4);  // lookup par client_id
    } else {
      iVar2 = 0;
    }
    if (iVar2 != 0) {
      (*(code *)PTR_FUN_8c02babc)();  // CALL via function pointer
    }
  }
}
```

Ce n'est pas directement le "set flag" — c'est un **dispatcher** qui valide le client_id et appelle une fonction via pointeur. La vraie logique est dans `PTR_FUN_8c02babc` qui pointe vers `FUN_8c02bac0`.

### Le vrai setter

`FUN_8c02bac0` décompile en :

```c
void FUN_8c02bac0(int param_1)
{
  *(uint *)(DAT_8c02bacc + param_1) |= DAT_8c02bad0;
}
```

Vérification des constantes :
- `DAT_8c02bacc` = `0x00000350` → **offset du champ flags dans la struct player**
- `DAT_8c02bad0` = `0x10000000` → **valeur du flag "no weapon drop"**

Traduction : `player[param_1]->flags_at_offset_0x350 |= 0x10000000`.

**Confirmation** : on sait maintenant que le flag est à l'offset `0x350` dans la struct player, et que le bit `0x10000000` le représente. ✓

## Étape 3 : trouver la routine de décision à la mort

C'est là que ça se complique. Le setter à `0x8C02BAC0` SET le flag, mais il faut trouver où le flag est **LU** lors de la mort pour décider si l'arme tombe.

### Problème : les literal pools

En SH-4, les constantes sont stockées dans des "literal pools" adjacents à chaque fonction. Quand je cherche les **références** aux constantes `DAT_8c02bacc` et `DAT_8c02bad0`, Ghidra n'en trouve que depuis `FUN_8c02bac0` lui-même. Le code qui lit le flag **a ses propres copies** de `0x350` et `0x10000000` dans son propre literal pool ailleurs.

Il faut donc scanner le binaire à la main.

### Scan des littéraux

Script Python pour trouver toutes les occurrences de `0x10000000` (bytes `00 00 00 10` en little-endian) alignées sur 4 bytes dans le dump :

```python
for i in range(0x10000, len(data) - 4, 4):
    if data[i:i+4] == b'\x00\x00\x00\x10':
        print(f"0x{0x8C000000 + i:08X}")
```

Résultat : **268 occurrences**. Trop pour examiner à la main.

### Filtrage par corrélation avec `0x350`

Idée : les literal pools des fonctions qui manipulent le flag contiennent **à la fois** `0x350` (offset) **et** `0x10000000` (flag value), souvent adjacents. J'ai cherché toutes les occurrences de `0x350` (bytes `50 03 00 00`) avec un `0x10000000` dans les 64 bytes qui suivent :

Résultat (filtré) : ~20 candidats. Parmi eux :
- `0x8C02BACC` / `0x8C02BAD0` → littéraux du setter connu
- `0x8C02BB98` / `0x8C02BBB8` → littéraux d'une fonction juste après le handler 6x82

Le dernier couple est particulièrement intéressant : **à quelques bytes du handler 6x82**, donc dans la même zone logique.

### Analyse de la zone `0x8C02BB8C-0x8C02BBB0`

Désassemblage SH-4 manuel (via un petit script Python implémentant les opcodes principaux : `mov.l`, `tst`, `and`, `or`, `rts`, etc.) :

```asm
; --- handler 6x82 clearer ---
0x8C02BB8C: mov.l @(0x8, pc), r0   ; r0 = 0x00000350
0x8C02BB8E: mov.l @(0xc, pc), r1   ; r1 = 0xEFFFFFFF (~0x10000000)
0x8C02BB90: mov.l @(r0, r4), r3    ; r3 = player->flags
0x8C02BB92: and r1, r3              ; clear bit 0x10000000
0x8C02BB94: rts
0x8C02BB96: mov.l r3, @(r0, r4)    ; store back (delay slot)

; --- nouvelle fonction ---
0x8C02BBA0: mov.l @(0x10, pc), r0   ; r0 = 0x00000350
0x8C02BBA2: mov.l @(r0, r4), r3     ; r3 = player->flags
0x8C02BBA4: mov.l @(0x10, pc), r0   ; r0 = 0x10000000
0x8C02BBA6: and r0, r3               ; r3 &= 0x10000000
0x8C02BBA8: tst r3, r3               ; T = (r3 == 0)
0x8C02BBAA: subc r1, r1              ; r1 = -T (trick: produit 0 ou -1)
0x8C02BBAC: add #1, r1                ; r1 += 1 (produit 1 ou 0)
0x8C02BBAE: rts
0x8C02BBB0: mov r1, r0                ; r0 = r1 (delay slot, return value)
```

C'est exactement le **reader** qu'on cherchait :
- Lit `player->flags_at_0x350`
- AND avec `0x10000000`
- Retourne `1` si le flag est set, `0` sinon

L'idiome `tst r3,r3 ; subc r1,r1 ; add #1,r1` est une façon rapide SH-4 de convertir la T-flag en valeur booléenne (0 ou 1).

### Recherche des callers

Le reader est à `0x8C02BBA0`. Trouvons qui l'appelle. En SH-4, un appel via pointeur est souvent précédé d'un `mov.l @(disp, pc), rN` qui charge l'adresse depuis un literal pool. Je cherche donc les **références à la valeur `0x8C02BBA0`** (bytes `A0 BB 02 8C` en little-endian) dans tout le dump :

```python
for i in range(len(data) - 4):
    if data[i:i+4] == (0x8C02BBA0).to_bytes(4, 'little'):
        print(f"0x{0x8C000000 + i:08X}")
```

**Résultat : UNE SEULE référence** à `0x8C023A1C`. Parfait — un unique caller.

### Analyse du caller

À `0x8C023A1C` se trouve la valeur `0x8C02BBA0` dans le literal pool d'une fonction plus grande. L'instruction qui charge cette valeur est à `0x8C023974` :

```asm
0x8C023974: mov.l @(0xa4, pc), r0   ; r0 = 0x8C02BBA0 (notre reader)
0x8C023976: jsr @r0                   ; CALL reader
0x8C023978: mov #0, r14                ; delay slot
0x8C02397A: tst r0, r0                 ; T = (r0 == 0)
0x8C02397C: bf +0xc                    ; si T=0 (flag SET) → saute le drop
0x8C02397E: mov.l @(0xa0, pc), r0     ; ... début du code de drop d'arme
0x8C023980: mov.l @(0xa0, pc), r6
0x8C023982: mov.l @(r0, r13), r4
0x8C023984: mov.l @(0xa0, pc), r0
0x8C023986: jsr @r0                    ; appelle une fonction ("drop weapon")
0x8C023988: mov r13, r5
0x8C02398A: mov r0, r14                ; sauvegarde résultat
; ... [continuation]
0x8C02398C: [target du bf : code commun après le drop]
```

Analyse de la logique :
- Le reader retourne `1` si le flag est SET, `0` si CLEAR
- `tst r0, r0` met T=1 si r0=0 (flag clear), T=0 si r0=1 (flag set)
- `bf +0xc` saute si T=0 → **saute si flag SET**
- Sinon fall-through → **exécute le drop d'arme**

**Conclusion** : c'est bien le code de la routine de mort/drop.

## Étape 4 : écrire le patch

### Stratégie

Plusieurs options possibles :

1. **Patcher le caller** : remplacer `bf +0xc` par `bra +0xc` (saut inconditionnel). Inconvénient : `bra` a un delay slot qui va exécuter la première instruction du bloc drop.
2. **Patcher le reader** : le forcer à toujours retourner `1` pour que le caller saute toujours le drop.
3. **NOP le code de drop** : remplacer les 16 bytes du bloc drop par des NOPs.

**Option 2 est la plus propre** : 4 bytes à patcher, pas d'effet de bord sur le delay slot, réversible facilement.

### Le patch

Remplacer les 4 premiers bytes du reader à `0x8C02BBA0` par :
```asm
rets           ; 0x000B → bytes: 0B 00
mov r0, 1      ; 0xE001 → bytes: 01 E0 (delay slot)
```

Le reader devient une "leaf function" qui fait `return 1;` immédiatement. Le caller reçoit toujours `r0 = 1`, donc `tst r0, r0` met T=0, donc `bf +0xc` saute toujours → **le code de drop n'est jamais exécuté**.

### Le fichier `.patch.s`

```asm
.meta name="No weapon drop"
.meta description="Disables weapon\ndropping on death\n(freeplay and quest)"

.versions 2OJ4 2OJ5 2OJF 2OEF 2OPF

entry_ptr:
reloc0:
  .offsetof start
start:
  .include  WriteCodeBlocksDC

  .align    4
  .data     <VERS 0x8C02BBA0 0x8C02BBA0 0x8C02BBA0 0x8C02BBA0 0x8C02BBA0>
  .data     4
  rets
  mov       r0, 1

  .align    4
  .data     0x00000000
  .data     0x00000000
```

### Piège de syntaxe

Première tentative : j'avais écrit `rts` et `mov #1, r0` (syntaxe SH-4 standard). Compilation a échoué avec `unordered_map::at`.

En regardant des patches existants (`ExitAnywhere.2___.patch.s`), j'ai découvert que newserv utilise une syntaxe **custom style Intel** :
- `rts` → **`rets`**
- `mov #imm, Rn` → **`mov Rn, imm`** (destination en premier)
- Adresses indirectes : `[Rm]` au lieu de `@Rm`

Une fois corrigé, le patch compile.

### Activation dans la config

Dans `system/config.json` :
```json
"AutoPatches": [
    "ItemLossPrevention",
    "NoWeaponDrop"
],
```

Au prochain lancement, newserv envoie automatiquement le patch à chaque client DC v2 qui se connecte (via la commande réseau `0xB2`).

## Récapitulatif des outils utilisés

| Outil | Rôle |
|-------|------|
| **Flycast** (recompilé avec GDB) | Émulateur Dreamcast, exécute PSO jusqu'au point où le binaire est en RAM |
| **GDB** (support SH-4 natif) | Dump la mémoire de l'émulateur pendant que PSO tourne |
| **Ghidra** | Désassemblage et décompilation SH-4 pour analyser les handlers connus |
| **Python** (scripts ad hoc) | Scans de littéraux et de références croisées dans le dump brut |
| **handler-tables.txt** (newserv) | Adresses précompilées des handlers de chaque sous-commande par version |
| **newserv assembler** (SH-4 custom) | Compile le `.patch.s` en machine code et emballage du paquet 0xB2 |

## Points clés à retenir

1. **Ne pas essayer d'extraire un binaire chiffré** — laisser l'émulateur le déchiffrer en RAM et dumper depuis là. Gain de temps énorme.

2. **Exploiter les points d'entrée connus** : `handler-tables.txt` donne les adresses des handlers 6x81/6x82, qui sont directement liés au flag recherché. Sans ça, j'aurais dû chercher le bit `0x10000000` sans ancrage.

3. **Les literal pools SH-4** : chaque fonction a ses propres copies des constantes. Ne pas se fier aux XRefs de Ghidra sur les `DAT_xxx` — il faut scanner le binaire brut pour trouver toutes les occurrences d'une constante.

4. **Corrélation des littéraux** : chercher `0x350` et `0x10000000` adjacents (dans la même fenêtre de 64 bytes) filtre énormément les candidats.

5. **Chercher la fonction la moins appelée** : le reader a **un seul caller**, ce qui le rendait évident. Une fonction très appelée serait probablement un utility générique, pas la routine spécifique qu'on vise.

6. **Préférer patcher des fonctions "helper"** plutôt que le code de logique principale : plus simple, moins d'effets de bord, patch minimal.

7. **Vérifier la syntaxe de l'assembleur** du serveur : chaque outil a ses conventions. Lire les patches existants avant d'en écrire un.
