# PSO v2 DC — RE de l'inventaire NPC

_Document continu, mis à jour à chaque découverte._
_Dernière mise à jour : 2026-04-22_

## Objectif

Trouver dans le binaire PSO v2 DC :
1. **Offset de l'inventaire** dans une instance TObjPlayer NPC
2. **Format des items** (structure ItemData côté client, count field, stride)
3. Assez d'infos pour écrire une fonction SH-4 `RestockNpcsDC` qui remet les compteurs à plein

## Baseline — découvertes déjà établies

### Adresses connues (confirmed par sessions RE antérieures)

| Symbole | Adresse | Notes |
|---|---|---|
| Binary region | 0x8C010000 - 0x8C5DDC20 | code + data du binaire PSO |
| Heap region | 0x8C5DDC20 - 0x8D000000 | allocations runtime |
| `TObjPlayer_vtable` | 0x8C26C83C | utilisée par humains + NPCs `$npc` |
| `TObjPlayerNpc_vtable` | 0x8C283BE0 | PAS utilisée par `$npc` (probablement NPCs de quête) |
| `TObjPlayer_str` ("TObjPlayer\0") | 0x8C2F3014 | RTTI-like, stocké à instance+0 |
| `npcplayerchar_dat_str` ("npcplayerchar.dat") | 0x8C31B550 | référencée depuis 0x8C111ADC |
| `npcplayerchar_dat_loaded` | ~0x8C4E8000 | buffer où le fichier est chargé |
| `player_array` | 0x8C42D92C | 4 × ptr32 (slots 0..3) |
| `local_slot` | 0x8C428D48 | u32, slot du joueur humain |
| `malloc9` | 0x8C379C6A | allocator |
| `free9` | 0x8C379D38 | |
| `ai_params_table` | 0x8C31789A | 64 × 40 bytes |
| `ExpShare_trampoline` (notre patch) | 0x8C296BA0 | zone padding libre ~10 KB |

### Instance TObjPlayer observée

| Offset dans instance | Contenu |
|---|---|
| +0x00 | pointeur vers `TObjPlayer_str` (0x8C2F3014) |
| +0x08 | pointeur vers le joueur humain (0x8CFB7150 dans notre dump) |
| +0x10 | pointeur (0x8CFA0090) |
| +0x18 | pointeur vers vtable (0x8C26C83C) |
| +0x1ED4 | début d'un array embedded de sub-structs (stride ~0x180) |
| ... | reste du ~0x3000 bytes à caractériser |

**Matha NPC** (FOmarl, npc_type=19, lvl 8 en Normal) dans nos 3 dumps :
- Adresse instance : 0x8CFBC3B0
- Nom "MATHA" trouvable à instance+0x7E4 (copie du template npcplayerchar.dat)

### Subcommand 6x69 (G_NPCControl_6x69) — 12 bytes

| Offset | Taille | Champ | Valeur `$npc` (command=3) |
|---|---|---|---|
| +0x00 | 4 | header (byte 0=0x69, byte 1=0x03) | |
| +0x04 | 2 | `param1` | lobby_client_id |
| +0x06 | 2 | `param2` | **slot** (0-3) |
| +0x08 | 2 | `command` | **3** (attacker NPC) |
| +0x0A | 2 | `param3` | **npc_template_index** (0-63) |

**100% de l'init inventaire est client-side** — le serveur n'envoie que slot + template index.

### Dumps disponibles

- `../dumps/pso-ram-fo-npc.bin` — Matha fresh à l'arrivée Ragol
- `../dumps/pso-ram-npc-use-monomate.bin` — après 1 Monomate consommé
- `../dumps/pso-ram-npc-use-monofluid.bin` — après 1 Monofluid consommé

## Tentatives infructueuses

### ❌ Diff value-based des 3 dumps Matha

Scan de la heap entière pour byte/u16/u32 qui décrémente N→N-1→N-1 avec valeur ≤ 10 : **0 candidat propre**.

Seul candidat byte isolé (0x8CFBE414 : 30→30→29) : low-byte d'un pointeur self-référentiel (structure d'effets/animations, pas compteur d'items).

### ❌ Hypothèse packing 4-bit

Scan pour byte où upper nibble décrémente sur mate ET lower nibble sur fluid : 1 match à 0x8CE87A86 (0x81→0x80→0x70), mais dans une zone de particules où 60+ bytes churn alentour. Faux positif.

### 📝 Conclusion

L'inventaire existe (confirmé : NPCs ne soignent plus après un moment) mais n'est pas trivialement visible par diff. Besoin de RE le code d'init.

## Session log

### 2026-04-21 — Démarrage Phase 1 (handler 6x69)

**Tentative 1 — scan Python de dispatch tables**
Script : `find-subcmd-dispatch-table.py`. Scan pour régions 1024 bytes de pointeurs tous dans code range + diversité ≥ 100.
Résultat : 22,785 candidats (trop bruité) → même avec filtre diversité, domine les vtables C++ et data tables. Pas utilisable sans critère supplémentaire.

**Tentative 2 — Ghidra décompilation (via user)**
Demandé décompilation de la fonction contenant 0x8C111ADC (load site de npcplayerchar.dat). User a partagé `FUN_8C1D64CC` — probablement mal ciblée (adresse différente). Analyse :
- 4 blocs lazy-init identiques copiant 0x24 bytes depuis pointeurs globaux (0x8C1D66FC..0x8C1D6748)
- Puis lecture d'un "command" à param_1+0x70 et switch sur {0,1,2,3} ×  {2,3}
- Pour cVar1=3 (attacker, notre cas) : appelle `PTR_FUN_8C1D6758` ou `PTR_FUN_8C1D675C`
- **Hypothèse** : c'est un dispatcher NPC état-machine en post-parsing, pas le constructor direct. Les fonctions 6758/675C sont candidates pour "spawn NPC attacker" mais à confirmer.

**Adresses candidate à investiguer** : `PTR_FUN_8C1D6758`, `PTR_FUN_8C1D675C` (via déréférencement Ghidra).

**Prochaine étape** : demander la vraie fonction contenant 0x8C111ADC (load site) + xrefs à `player_array` pour trouver le vrai handler NPC spawn.

**Tentative 3 — Ghidra FUN_8C111A90 (fonction contenant 0x8C111ADC)**

```c
void FUN_8c111a90(int param_1, undefined4 param_2) {
  undefined1 auStack_4c [68];   // buffer 0x44 bytes
  if (param_1 < 0x19) {          // index 0-24
    (*PTR_FUN_8c111ad8)(param_2);                            // = 0x8C12B4B0
    (*PTR_FUN_8c111ae0)(auStack_4c, npcplayerchar_dat + 0x1D, param_2);  // = 0x8C12B410
    (*PTR_FUN_8c111ae8)(0x8C318298 + param_1 * 0x40, auStack_4c);        // = 0x8C18EC88
  }
}
```

**Analyse** : ce n'est PAS le loader de `npcplayerchar.dat`. L'arg passé au loader est `string_ptr + 0x1D` = 0x8C31B56D, une autre string (à identifier). Ghidra a référencé la string la plus proche dans le pool littéral, mais l'offset réel pointe ailleurs.

Layout du string pool à 0x8C31B550 :
- +0x00 = "npcplayerchar.dat\0" (18 bytes)
- +0x12 = "TNpcPlayer\0" (11 bytes)
- +0x1D = **string inconnue** (à identifier)

Cette fonction gère une table de 25 entrées × 64 bytes à 0x8C318298. Probablement une autre ressource (charset data ? level data ?), pas les NPCs.

**Action** : demander au user la string à 0x8C31B56D et les vrais xrefs à la string 0x8C31B550 (pas 0x8C111ADC).

**Découverte 4 — la string à 0x8C31B56D est `"%s"`** (format printf). FUN_8c111a90 est un loader GÉNÉRIQUE, pas spécifique à npcplayerchar.dat. L'arg passé au sprintf est juste `"%s"` utilisé pour formater un filename quelconque.

**Découverte 5 — Registre de fichiers à 0x8C31B4C0**

Table de pointeurs vers strings dans 0x8C31A000-0x8C31B000, finissant par :
- 0x8C31B518 : pointeur vers "npcplayerchar.dat"
- 0x8C31B51C : pointeur vers "TNpcPlayer"

Le format exact reste à déterminer (paires filename/classname ?), mais c'est une table centralisée de fichiers de classes de game objects.

**Découverte 6 — Vrai site de chargement de npcplayerchar.dat** : code à 0x8C10C04E

Le littéral 0x8C31B518 (entry registry de npcplayerchar.dat) est référencé depuis code à 0x8C10C1DC. En remontant, trouvé le prologue de fonction à **0x8C10C04E**.

**Littéraux du pool** de cette fonction :
| Adresse | Valeur | Interprétation |
|---|---|---|
| 0x8C10C1C4 | 0x8C4E87E4 | ptr dans buffer npcplayerchar.dat |
| 0x8C10C1C8 | 0x00001400 | **= 5120 = taille npcplayerchar.dat (64×80)** |
| 0x8C10C1CC | 0x8C18E3B4 | fn ptr |
| 0x8C10C1D0 | 0x8C4E8CA4 | autre ptr dans buffer |
| 0x8C10C1D4 | 0x8C4E87E8 | **ptr = adresse de MATHA dans buffer** |
| 0x8C10C1D8 | 0x8C4E8C54 | autre ptr |
| 0x8C10C1DC | 0x8C31B518 | entry registry |
| 0x8C10C1E0 | 0x8C10C850 | fn ptr local |
| 0x8C10C1E4 | 0x8C18E370 | fn ptr |

MATHA était à 0x8C4E87E8 (file offset 0x5F0 = 19*80). Donc npcplayerchar.dat est chargé à 0x8C4E81F8 (= 0x8C4E87E8 - 0x5F0).

**Action** : demander décompilation Ghidra de FUN à 0x8C10C04E.

**Découverte 7 — FUN_8c10c04c = Template NPC Preparer**

Fonction décompilée. Prend `param_1 = npc_type` (0-63), retourne un template NPC customisé selon difficulté.

**Logique :**
1. Alloue buffer 0x1400 bytes (= taille npcplayerchar.dat) si pas déjà chargé
2. `load_file(registry[npcplayerchar.dat], buffer)` — lit le fichier depuis disque
3. `memcpy(0x8C4E87E8, buffer + npc_type * 0x50, 80)` — copie entry vers scratch
4. `free(buffer)` après usage
5. Calcule level :
   - Normal : level = ai_params[npc_type].field_+2 + 0
   - Hard : + 25
   - VH : + 50
   - Ultimate : + DAT_8c10c1f0 (probablement 150)
   - Cap à DAT_8c10c1f4 (probablement 199)
6. Dispatch par difficulté : appelle `PTR_FUN_8c10c200(class_byte, 5, per_npc_table[npc_type], level, output)`
   - `class_byte = scratch[0x31]` (= champ class dans npcplayerchar.dat ✓ confirme notre parsing)
   - `per_npc_table` : 4 tables différentes pour Normal/Hard/VH/Ultimate
7. `memcpy(output_buffer + 0x370, scratch, 80)` — copie finale du template préparé

**Constantes extraites :**
| Littéral | Adresse | Valeur/Rôle |
|---|---|---|
| DAT_8c10c1c4 | 0x8C4E87E0 | ptr vers buffer malloc'd (null initially) |
| DAT_8c10c1c8 | 0x1400 | taille allocation (5120) |
| PTR_FUN_8c10c1cc | → 0x8C18E3B4 | malloc9 ou équivalent |
| DAT_8c10c1d0 | 0x8C4E8CA4 | cache flag |
| DAT_8c10c1d4 | **0x8C4E87E8** | scratch buffer 80 bytes template en cours |
| DAT_8c10c1d8 | 0x8C4E8C54 | backup/cache template |
| PTR_PTR_8c10c1dc | → 0x8C31B518 | registry entry npcplayerchar.dat ✓ |
| PTR_FUN_8c10c1e0 | → ? | file loader fn |
| PTR_FUN_8c10c1e4 | → ? | free fn |
| DAT_8c10c1e8 | → ? | difficulty (0-3) global |
| DAT_8c10c1f0 | ? | bonus level Ultimate (probablement 150) |
| PTR_DAT_8c10c1ec | → 0x8C31789A | AI params table ✓ |
| DAT_8c10c1f4 | ? | level cap (probablement 199) |
| PTR_DAT_8c10c1f8 | → **0x8C4E8838** | output buffer NPC préparé |
| PTR_PTR_8c10c1fc | → ? | per-NPC table Normal |
| PTR_FUN_8c10c200 | → **?** | **fn init stats+inventaire (CANDIDAT CLÉ)** |
| PTR_PTR_8c10c204 | → ? | per-NPC table Hard |
| PTR_PTR_8c10c208 | → ? | per-NPC table VH |
| PTR_PTR_8c10c20c | → ? | per-NPC table Ultimate |
| DAT_8c10c210 | 0x370 | offset dans output buffer pour le copy |

**Insight CLÉ** : `PTR_FUN_8c10c200` est probablement la fonction `init_npc_stats_and_items()` car :
- Elle prend `class` + `level` + données per-NPC
- Elle écrit dans un output buffer (le template préparé)
- Le template préparé est ensuite copié dans l'instance TObjPlayer

Si cette fonction écrit les items initiaux, on est là où il faut. À décompiler ensuite.

**Action** : décompiler PTR_FUN_8c10c200.

**Découverte 8 — PTR_FUN_8c10c200 = FUN_8c028430 (copieur d'items, 28-byte stride)**

```c
FUN_8c028430(count, src_items, param_3, dst_buffer) {
  dst[0] = count;                  // header byte
  ptr = dst + 4;
  for (i = 0; i < count; i++) {
    copy 28 bytes (0x1C) from src to ptr  // 1 item = 28 bytes
    ptr += 0x1C; src += 0x1C;
  }
  post_callback(dst, param_3);      // finalize
}
```

Confirme **stride item = 28 bytes (0x1C)** comme PlayerInventoryItem.

**Découverte 9 — Template NPC inventory format**

Buffer préparé à **0x8C4E8838** (per-NPC) :
- header : count (u8) à +0, padding à +1-3
- items array à partir de +4, stride 28 bytes

**Item struct (28 bytes) :**
| Offset | Taille | Champ |
|---|---|---|
| +0x00 | u32 | flags (0x01 = present) |
| +0x04 | u32 | item_id (zéro dans template) |
| +0x08 | 4 bytes | ItemData code (cat, sub, subsub, flags) |
| +0x0C | u8 | 0 (padding) |
| +0x0D | u8 | **count** (pour tools) |
| +0x0E | 2 bytes | data1 extra |
| +0x10 | 4 bytes | 0 (padding) |
| +0x14 | u8 | slot_index |
| +0x15 | 2 bytes | 0x61 0x00 (constant) |
| +0x17 | 5 bytes | padding/extra |

**Pour Matha (FOmarl, npc_type=19)**, 5 items dans le template :
1. Weapon (cat=0, sub=0x0C, subsub=1) — pas de count
2. Frame armor (cat=1, sub=1, subsub=6)
3. Unit/shield (cat=1, sub=2, subsub=7)
4. Monomate × **10** (cat=3, sub=0, subsub=1)
5. Monofluid × **10** (cat=3, sub=1, subsub=1)

**Table per-NPC hardcoded à 0x8C318xxx-0x8C31Bxxx** : ~39 templates Monomate trouvés. Chaque npc_type a son array de 5 items hardcoded dans le binaire.

**Découverte 10 — INVENTAIRE LIVE : compteurs "used" dans l'instance TObjPlayer**

Aucun compteur `remaining = 10, 9, ...` dans la heap. Au lieu, les NPCs trackent **combien d'items ont été utilisés**. Le restant = `template_count - used`.

**Localisation confirmée via diff des 3 dumps Matha** :

| Offset dans TObjPlayer | Valeurs fresh/mate/fluid | Interprétation |
|---|---|---|
| +0x3BD | 0xFF → 0x00 → 0x00 | **flag "any item used"** (set 0 sur premier usage) |
| +0x3C0 | 0 → 0 → 1 | **monofluid_used** (u8) |
| +0x3C2 | 0 → 1 → 1 | **monomate_used** (u8) |

**Limites actuelles de notre savoir** :
- Les offsets +0x3C0/+0x3C2 sont pour un FOmarl avec inventaire (weapon, armor, unit, mate×10, fluid×10)
- On n'a pas testé d'autres classes (HUmar, RAcast, etc.) qui pourraient avoir inventaire différent
- On n'a pas vérifié si les offsets sont FIXES ou CLASS-dependent
- Autres items possibles (atomizers, scape dolls) auraient leur propre counter à offsets non identifiés

**Implication pour `$restock`** :
- Écrire `0` aux bytes `+0x3BD, +0x3C0, +0x3C2` dans chaque instance NPC devrait restaurer leur inventaire
- Il faudrait identifier TOUS les counters pour couvrir toutes les classes (HUmar, RAcast, FOnewm, etc.)

**Action suivante** : valider les offsets sont class-independent avec un 2e set de dumps (NPC différent) OU décompiler la fonction qui incrémente ces counters pour comprendre la structure complète.

**Découverte 11 — Zone d'item-use code à 0x8C1B7xxx-0x8C1B9xxx**

Scan du binaire pour références à l'offset 0x3C2 (= `mate_used`) : 25 locations dont une majorité clustées dans 0x8C1B7000-0x8C1B9000. Liste des fonctions identifiées (via recherche de prologue `sts.l pr, @-r15`) :

| Writer @ | Function start | Type |
|---|---|---|
| 0x8C1B7C6A | 0x8C1B7994 | store `mov.w r5, @(r0+0x3C2, r4)` |
| 0x8C1B7F2C | 0x8C1B7F18 | store `0xFFFF` (clear function) |
| 0x8C1B7F62 | 0x8C1B7F5A | read |
| 0x8C1B810E | 0x8C1B7F5A | read + cmp |
| 0x8C1B8184 | 0x8C1B7F5A | read + cmp |
| 0x8C1B83AC | 0x8C1B8356 | read |
| 0x8C1B8B6A | 0x8C1B8AF2 | store `mov.w r1, @(r0+0x3C2, r14)` |
| 0x8C1B890A | 0x8C1B888C | read + cmp |
| 0x8C1B8ED4 | 0x8C1B8ED0 | read + cmp/eq |
| 0x8C1B90F2 | 0x8C1B90EC | read + cmp |

**Découverte 12 — Fonction clear-inventory à 0x8C1B7F18**

```asm
0x8c1b7f18: sts.l pr, @-r15
           ...
           r1 = 0xFFFF
           r0 = 0x3C0 → mov.w r1, @(r0, r4)    ; instance+0x3C0 = 0xFFFF
           r0 = 0x3C2 → mov.w r1, @(r0, r4)    ; instance+0x3C2 = 0xFFFF
           jsr @0x8C1B871C
           r5 = 3
           rts
```

Writes 0xFFFF (= "slot disabled") to both counter positions. Signifie que lorsque l'instance est cleared, les counters sont mis à 0xFFFF (max) = disabled. Notre dump fresh avait 0 à +0x3C0/+0x3C2, pas 0xFFFF, donc cette fonction n'est PAS appelée sur init normal (peut-être juste quand l'NPC est despawned).

**Découverte 13 — 77 patterns read-increment-write u16 dans le binaire**

Parmi ceux-ci, seul `0x8C13D5E4` a un literal 0x3Cx nearby. Context :
```asm
0x8c13d5e2: mov.l @(0x40,pc), r0    ; r0 = 0x3B8
0x8c13d5e4: mov.w @(r0, r14), r1     ; r1 = instance[+0x3B8]
0x8c13d5e6: add #1, r1                 
0x8c13d5e8: mov.w r1, @(r0, r14)      ; instance[+0x3B8] = r1+1
```

**Problème** : incrément à offset **0x3B8**, pas 0x3C2. Et dans Matha, +0x3B8 contient le pointeur 0x8CFBD320 (stable, pas un counter).

Donc ce n'est PAS la fonction qui incrémente `mate_used` pour Matha. Soit cette fonction opère sur un autre struct (sub-object), soit les offsets +0x3C0/+0x3C2 ne sont pas incrémentés par un read-modify-write simple.

**Hypothèse** : le increment de mate_used pourrait être fait via :
- Une fonction qui increment sans read (ex: un `add #1, @mem`)
- Un increment sur un registre maintenu en mémoire intermédiaire
- Ou via pointeur indirect

**Action** : demander Ghidra sur les 3 fonctions candidates dans 0x8C1B7xxx-0x8C1B9xxx (0x8C1B7F5A, 0x8C1B8AF2, 0x8C1B8ED0).

**Découverte 14 — Ghidra sur fonctions candidates**

- **0x8C1B7F5A** : pas une fonction (dead zone)
- **0x8C1B8AEC (FUN_8c1b8aec)** : décode des bitfields de param_2 (shifts >>5, >>10, >>15) et les stocke à DAT_8c1b8c04 + param_1, DAT_8c1b8c08 + param_1, etc. Pas le compteur item-use.
- **0x8C1B8EA4 (FUN_8c1b8ea4)** : fonction math qui calcule un squared float. Sans rapport.

Les fonctions dans 0x8C1B7xxx-0x8C1B9xxx qui touchent +0x3C2 opèrent sur un **struct différent** de l'instance TObjPlayer (ce qui explique pourquoi le même offset numérique appliqué différemment). 

**Découverte 15 — Pointeur direct vers 0x8CFBC770 (fluid_used)**

Scan du heap pour pointeurs vers Matha+0x3C0..+0x3D0 : exactement **1 référence** à 0x8CADEF0C.

**Entry à 0x8CADEF0C (68 bytes)** :
```
+0x00: ptr 0x8CFBC770         ← POINTS TO fluid_used !
+0x04: 0x88 (= 136)
+0x08: 0x000603BC             ← ID 0xBC + type 0x06
+0x0C: 0x000043BC
+0x10: 0x35 (= 53)
+0x14: float 77.98 (X pos?)
+0x18: 0x00000000
+0x1C: float -208.0 (Y pos?)
+0x20: 0x00000000
+0x24: 1
+0x28: 0
+0x2C-34: 3× float 1.0 (scale)
+0x38-40: zeros
```

**Interprétation** : la struct à 0x8CADE820-0x8CADF200+ est un **array d'entités/objets 3D** (stride 0x40-0x44 bytes), chacun avec position, scale, et pointer. L'entrée 0xBC pointe vers Matha+0x3C0 — probablement un "indicator" visuel lié à Matha (comme un icône health bar ou status effect).

**NOT inventory counter** — c'est un rendering/anim descriptor.

**Découverte 16 — Hypothèse révisée : flags binaires, pas counters**

Le fait que `+0x3C0` et `+0x3C2` aient seulement passé de 0 à 1 (pas 2, 3, ...) dans nos dumps pourrait indiquer que ce sont des **flags booléens** ("item X utilisé cette vie") plutôt que des counters.

Cette hypothèse expliquerait :
- "NPCs arrêtent de se soigner" = quand tous les flags sont set, plus aucun item disponible
- Pas de counter visible qui décrémenterait proprement par 1

**Limite** : on n'a pas de dump avec 2+ mates utilisés par Matha pour confirmer. Si dans un 2e dump avec 3 mates utilisés, +0x3C2 est toujours 1, c'est un flag. Si c'est 3, c'est un counter.

**Action** : décompiler FUN_8c1b7994 (contient le write à 0x8C1B7C6A où `mov.w r5, @(r0+0x3C2, r4)`). Si r5 est `1` constant → flag. Si r5 est `old_value + 1` → counter.

**Découverte 17 — FUN_8c1b798c = Constructor d'une AUTRE NPC type (vtable 0x8C280434)**

La fonction décompilée par Ghidra est un constructeur C++ complet. Il :
1. Appelle le constructeur parent via `(*PTR_FUN_8c1b7cc4)(param_2)` (= FUN_8c012008)
2. Set `param_2[6] = 0x8C280434` (vtable à offset +0x18)  
3. Set `*param_2 = 0x8C332F54` (class name pointer à offset +0)
4. Alloue malloc9(0x18) deux fois (sub-objets)
5. **Écrit 0xFFFF aux offsets +0x3C0 et +0x3C2** (via `DAT_8c1b7dc0 = 0x3C0`, `DAT_8c1b7dc4 = 0x3C2`, valeur = `DAT_8c1b7dac = 0xFFFF`)

**Problème majeur** : ce constructeur utilise la vtable **0x8C280434**, pas 0x8C26C83C (la vtable de Matha). Donc c'est un TROISIÈME TYPE de NPC distinct.

Vtables identifiées dans le binaire :
- **0x8C26C83C** : TObjPlayer (utilisée par `$npc` attacker NPCs incl. Matha)
- **0x8C283BE0** : TObjPlayerNpc (probablement NPCs de quête)
- **0x8C280434** : ??? (nouveau, construit par FUN_8c1b798c)

Les 4 seules références à la vtable 0x8C26C83C sont dans 0x8C01EC18, 0x8C01F30C, 0x8C01F85C, 0x8C01FAB0. C'est une petite région, à investiguer pour trouver Matha's constructor.

**Découverte 18 — Offsets confirmés**

Constantes dans le constructeur générique NPC :
| DAT address | Value | Interprétation |
|---|---|---|
| DAT_8c1b7dac | 0xFFFF | valeur "slot disabled" |
| DAT_8c1b7dc0 | 0x3C0 | **fluid_counter offset** ✓ |
| DAT_8c1b7dc4 | 0x3C2 | **mate_counter offset** ✓ |
| DAT_8c1b7dcc | 0x3D0 | other offset |
| DAT_8c1b7dd0 | 0x3CC | other offset |
| DAT_8c1b7dd4 | 0x3E4 | other offset |
| DAT_8c1b7dd8 | 0x3C4 | **possible 3rd counter?** |

L'offset 0x3C4 dans ce constructeur est aussi un "counter slot", ce qui suggère qu'il y a potentiellement **3 slots de counters** : +0x3C0, +0x3C2, +0x3C4. Matha n'utilise que 2 (fluid + mate), le 3e pourrait être pour atomizers/scape dolls/etc.

**Conclusions pour `$restock`** :

On a assez d'info pour l'implémentation :
- **Compteurs confirmés** : +0x3C0 (fluid), +0x3C2 (mate), probablement +0x3C4 (3e consumable)
- **Flag de reset** : +0x3BD (0xFF = never used, 0 = some item used)
- **Reset = écrire 0 aux compteurs** (pas 0xFFFF, ça c'est "disable slot")

Layout probable :
```c
struct TObjPlayer_inventory_counters {
  u8  _pad[0x3BC - 0x00];
  u8  _0x3BC;                 // stable
  u8  any_item_used_flag;     // +0x3BD, 0xFF = never used
  u16 _pad_3BE;               // padding
  u16 fluid_used_count;       // +0x3C0, u16 (short)
  u16 mate_used_count;        // +0x3C2, u16 (short)
  u16 atomizer_used_count;    // +0x3C4 (speculative, u16)
  u16 _pad[?];
  // ... more fields
};
```

Pour `$restock` : écrire `0` aux u16 `+0x3C0`, `+0x3C2`, `+0x3C4` et `0xFF` au u8 `+0x3BD`.

---

## ⚠️ Découverte 19 — Validation empirique INFIRME l'interprétation "counter" (2026-04-22)

Session live avec Matha spawnée à 0x8CFBB670 (adresse runtime de cette session — **rappel : l'adresse change à chaque spawn**).

### Validation initiale (OK)

| Lecture | Résultat | Interprétation |
|---|---|---|
| `0x8CFBB670` (Matha+0x00) | `14 30 2F 8C` | ptr 0x8C2F3014 = class "TObjPlayer" ✓ |
| `0x8CFBB688` (Matha+0x18) | `3C C8 26 8C` | vtable 0x8C26C83C (TObjPlayer) ✓ |
| `0x8CFBBA2C` (Matha+0x3BC) fresh | `1D FF 00 00` | byte +0x3BD = 0xFF ✓ (flag actif) |
| `0x8CFBBA30` (Matha+0x3C0) fresh | `00 00 00 00` | tous counters à 0 ✓ |

→ La structure d'identification (class name + vtable + offsets +0x3BD/+0x3C0/+0x3C2) est confirmée cohérente avec nos dumps précédents.

### Test de comportement live (CONTRADICTOIRE)

Séquence d'actions + lectures de `0x8CFBBA30` (= Matha+0x3C0, lit 4 bytes u32) :

| Étape | Items utilisés (cumulé) | 4 bytes lus | byte +0x3C0 | byte +0x3C2 |
|---|---|---|---|---|
| Fresh | 0 | `00 00 00 00` | 0 | 0 |
| +1 monofluid | 1 fluid | `00 00 01 00` | 0 | **1** |
| +1 monomate | 1 fluid, 1 mate | `00 00 01 00` | 0 | 1 |
| +1 monomate | 1 fluid, 2 mates | `01 00 01 00` | **1** | 1 |
| +2 monomates | 1 fluid, 4 mates | `00 00 01 00` | **0** | 1 |

Et après tout ça : `0x8CFBBA2C = 1D 00 00 00` → byte +0x3BD = 0x00 (flag "any item used" cleared).

### Interprétation corrigée

**Les bytes +0x3C0 et +0x3C2 NE SONT PAS des compteurs d'items :**

- **+0x3BD** (flag `any_item_used`) : `0xFF → 0x00` au 1er usage, stable ensuite. **Boolean confirmé.**
- **+0x3C2** (byte) : `0 → 1` au 1er usage quel qu'il soit (fluid OU mate), stable ensuite. **Boolean "item was used" redundant avec +0x3BD.**
- **+0x3C0** (byte) : **oscille** (0 → 1 → 0 entre readings). Probable **flag transient d'état d'animation** (mid-use vs idle). Pas un compteur.

### Conséquences importantes

1. **Nos dumps RAM précédents étaient trompeurs.** Le "counter mate" qu'on pensait voir à +0x3C2 était en fait un flag boolean qui passait juste de 0 à 1. Le "counter fluid" à +0x3C0 était un snapshot momentané de l'état d'animation.

2. **L'ordre des dumps n'importait pas** : le 1er item utilisé aurait mis +0x3C2 à 1 peu importe son type. C'est pour ça que l'interprétation mate/fluid était ambiguë.

3. **Le VRAI compteur d'items reste à trouver.** Matha a utilisé 5 items (1 fluid + 4 mates) et on n'a pas vu de byte qui incrémente monotoniquement. Le counter doit être :
   - À un autre offset dans Matha's instance (pas +0x3C0 / +0x3C2)
   - Dans une allocation séparée pointée depuis Matha
   - Dans la zone "prepared template" (0x8C4E8838 dans notre dump précédent), où les bytes de count (= 10 dans le template) décrémenteraient avec chaque usage

4. **La structure C que j'avais proposée était fausse** et `$restock` basé sur elle NE MARCHERAIT PAS pour restocker. Il faut retrouver le vrai compteur avant d'implémenter.

---

## Plan révisé — retrouver le vrai compteur

### Hypothèses à tester

**Hypothèse A : Counter dans l'allocation préparée 0x8C4E8xxx**
Le buffer préparé (= templates copie résultante de FUN_8c10c04c) contient 5 items avec leurs counts (10 Monomates, 10 Monofluids). À chaque usage, le count correspondant décrémenterait dans ce buffer. À vérifier : relire le buffer à 0x8C4E8838 après tests d'items.

**Hypothèse B : Counter dans un nouvel offset inconnu**
Scan à faire : comparer Matha instance (0..0x3000) entre fresh et après 5 items utilisés. Chercher un byte qui vaut exactement 5, 10, 15, ou un décrément de ~5. Besoin d'un dump RAM live (pas juste `$readmem`).

**Hypothèse C : Counter dans une heap-allocation séparée pointée**
Walker tous les pointeurs heap dans l'instance Matha. Pour chaque, lire les 64 premiers bytes et chercher un pattern d'items avec counts. Le RE d'une fonction "use item" donnerait cette information directement.

### Actions pour prochaine session

1. **Re-dump RAM** avec Matha fraiche (0 items utilisés) + Matha après N items utilisés (idéalement N différents de 1, comme 5)
2. **Diff complet heap** avec nouvelle tolérance : chercher bytes qui décrémentent de N (pas juste -1)
3. **Examiner le buffer 0x8C4E8838** (prepared template) dans les 2 dumps — si les items' count bytes décrémentent, on a notre cible
4. **Ghidra** : décompiler la fonction appelée quand un NPC "uses item" (search for Monomate code `0x03000100` as literal, or functions that modify HP and item counts)

### Ce qui reste valide

Malgré cette erreur d'interprétation, ces découvertes restent solides :

- ✅ Identification NPCs via `local_slot` + `player_array` + double vtable/class check
- ✅ Structure NPC TObjPlayer header (class name ptr, vtable à +0x18)
- ✅ Template NPC format (80 bytes par entry dans npcplayerchar.dat)
- ✅ Per-NPC inventory templates (5 items × 28 bytes à 0x8C318xxx)
- ✅ Loader npcplayerchar.dat via FUN_8c10c04c
- ✅ Prepared buffer à 0x8C4E8838 (sortie du preparator)
- ✅ Mécanisme `send_function_call` / `$readmem` pour inspection live

### Ce qu'il faut refaire

- ❌ Interprétation de +0x3C0 / +0x3C2 comme counters → **rejetée**
- ❌ Layout struct `TObjPlayer_inventory_counters` → **invalide**
- ❌ Patch `$restock` basé sur ces offsets → **ne pas implémenter tel quel**

## Scripts Python créés

- `../scripts/parse-npcplayerchar.py` — parser du fichier NPC
- `../scripts/find-subcmd-dispatch-table.py` — scan dispatch table (Phase 1)
- `pso-v2-npc-full-reference.md` — référence complète NPCs

## Prochaines étapes (à ordonner selon priorités user)

1. ⏳ **Re-validation après nouveaux dumps** : avec items consommés en plus grand nombre, refaire un diff propre pour trouver le vrai compteur
2. ⏳ **Inspection du buffer préparé 0x8C4E8838** live via `$readmem` après usages
3. ⏳ **RE de la fonction "NPC use item"** dans Ghidra (recherche via xrefs à Monomate code 0x00010003)
4. ⏳ **Implémentation** `$restock` reportée jusqu'à découverte du vrai compteur

Plan complet de la session conservé hors-repo (dossier privé Claude Code).

---

## Session 2026-04-24 — Ghidra Phase C

### Résultat Phase A (re-send 6x69 sur slot occupé)

**Échec.** Implémenté `cc_restock` qui re-envoie `6x69 (command=3, slot=X, npc_type=Y)` sur le slot occupé. Effet en jeu : **le personnage du joueur se transforme en Matha et un ghost apparaît à la place de Matha**. Le client interprète `raw[4]=lobby_client_id=0` comme "cible de remplacement" quand le slot est déjà rempli.

Patch retiré. Conclusion : le client ne refresh pas un NPC existant via 6x69, il faut un autre mécanisme.

### Phase B — 3-way diff sur NOL (HUnewearl, npc_type 0)

Dumps à `dumps/pso-ram-nol-{T0,T1,T2}.bin` (T0 = fresh, T1 = +1 Monomate + 4 kills, T2 = +2 Monomates). Instance NOL à `0x8CFBB870` (slot 3).

Scripts : `../scripts/diff-nol-3way.py`, `../scripts/diff-nol-find7.py`.

**Hypothèse réfutée : +0x2C / +0x32 étaient des counters Monomate.** En réalité :
- Fresh : `0x10` (16, pas 10 comme la précédente session avec Matha)
- T1 : `0x2C → 15`, `0x32 → 11` (delta `-1` et `-5` — corrélé aux 4 kills, pas aux Monomates)
- T2 : `0x2C → 15`, `0x32 → 11` (stable — 2e Monomate ne les change pas)

**Les 2 offsets sont tied aux kills d'ennemis, pas aux items.**

Scans monotones `10→9→8` et `7→6→5` sur whole RAM → trop de faux positifs (zones audio 0x8C48Bxxx, particles 0x8CE70000). Seul candidat propre dans l'instance NOL : `+0x1B44 : 179→178→177` (déjà documenté comme byte lu par AI `cmp`, probablement frame/action counter).

**Conclusion** : le counter n'est pas diffable. Passage à Ghidra (Phase C).

### Phase C — Ghidra xrefs

#### Xrefs sur `FUN_8c028430` (item copier, 28-byte stride)

14 xrefs au total :

**Cluster A** (connu = template preparer chain) :
- `0x8c10bf7e..0x8c10bfe6` (5 jsr dans une boucle de preparer)
- `0x8c10c038` (PTR_FUN pool)
- `0x8c10c134..0x8c10c19c` (5 jsr dans une autre branche)
- `0x8c10c200` (PTR_FUN pool = ref depuis FUN_8c10c04c)

**Cluster B** (nouveau) :
- `0x8c252f2e` (jsr dans `FUN_8c252f20`)
- `0x8c253040` (PTR_FUN pool)

#### Xrefs sur le buffer préparé `0x8C4E8838`

3 xrefs :
- `0x8c10c030` (connu, pool du preparer)
- `0x8c10c1f8` (connu, pool du preparer)
- `0x8c28db84` (**nouveau**, pool de `FUN_8c28db2e`)

#### Fonctions décompilées (Cluster B)

**`FUN_8c252f20`** — spawner d'entités génériques avec positions 3D, allocations d'objets, vtable calls. L'appel à `FUN_8c028430` y copie des données non-inventaire (probablement keyframes/particules). **Fausse piste pour l'inventaire NPC.**

**`FUN_8c28db2e`** — init/reset de l'inventaire joueur à 30 slots :
```c
void FUN_8c28db2e(int param_1) {
  (*(code *)PTR_FUN_8c28db88)(PTR_DAT_8c28db84 + param_1);
  (*(code *)PTR_FUN_8c28db88)(PTR_DAT_8c28db84 + DAT_8c28db8c);
  for (iVar3 = 0; iVar3 < 0x1e; iVar3 = iVar3 + 1) {
    PTR_DAT_8c28db84[iVar3 * 0x1c + 4] = 0;
    puVar1[iVar3 * 0x1c + 5] = 0xff;       // empty slot marker
    *(undefined4 *)(puVar1 + iVar3 * 0x1c + 8) = 0;
    puVar1[iVar3 * 0x1c + 7] = 0;
    puVar1[iVar3 * 0x1c + 6] = 0;
    (*(code *)puVar2)(puVar1 + iVar3 * 0x1c + 0xc);
  }
}
```

Pattern d'init : byte+0 = 0, byte+1 = **0xFF** (empty marker), bytes +2,+3 = 0, u32+4 = 0. 0x1E = 30 slots × 0x1C bytes = layout PlayerInventory PSO classique (30 items max).

**Insight** : `0x8C4E8838` est **dual-purpose** — 5 slots pour le template NPC (écrits par le preparer), ET 30 slots pour l'inventaire joueur (écrits par cette fonction). Pas la live inventory per-NPC.

### Phase C — carte complète du spawn path

Chaîne de fonctions identifiée :

```
FUN_8c16df98 (spawner global, 4 jsr à FUN_8c10c04c pour 4 slots NPC)
  → alloue 0x0C7C bytes (taille instance TObjPlayer) via FUN_8c122ac8(heap_ctx)
  → FUN_8c10c04c(npc_type) prépare le template dans 0x8C4E8838
  → FUN_8c01e920(instance, class_tag_string, 3, 6, prepared_buf)
       initializes fields, ends with chain of sub-calls:
         - FUN_8c020e38(instance, prepared_buf)             # stats setup
         - FUN_8c01eec4(instance, prepared_buf)
         - FUN_8c01eecc(instance, prepared_buf + 0x3C0)
         - FUN_8c01fd90(instance, items_ptr, item_count)    # PTR_FUN_8c01eed0
             - FUN_8c023f00(instance, items, count): assigne des IDs aux items
             - FUN_8c023df0(instance, items, count): boucle add_item
                 - FUN_8c023e44(instance, item_ptr):
                     # condition: (item+4) & 8 != 0
                     # item_obj = thunk_FUN_8c1635ac(item+8)
                     # slot = item_obj->vtable[0x80]()
                     # if slot free: instance[0xBCC + slot*4] = item_obj
         - FUN_8c020e38 (stats setup, 19 entries)
         - FUN_8c01eedc, FUN_8c01eee0 (misc field copies)
```

**Offsets dans l'instance (0x0C7C bytes total)** :

| Offset | Contenu |
|---|---|
| +0x00 | ptr vers class name string ("TObjPlayer") |
| +0x18 | vtable ptr (0x8C26C83C pour `$npc`) |
| +0x20 | ushort = class (HUnewearl=1, FOmarl=6, etc.) |
| +0x19C | ushort field from prepared_buf[1] |
| +0x308 | u16 = 6 (set par FUN_8c16df98) |
| +0x350 | u32 flag field (bit 0x200000 = add_item en cours, 0x40000 = iVar4==1 special) |
| +0x384 | ushort counter (reset avant add_item loop) |
| **+0xBCC** | **array de pointeurs vers item objects** (stride 4 bytes) |

### Découverte clé — architecture inventaire NPC

L'inventaire n'est PAS un array inline de 28-byte item structs dans l'instance. C'est un **array de pointeurs** (au offset `+0xBCC`) vers des **item objects** heap-alloués séparément (via `thunk_FUN_8c1635ac`). Chaque item object a sa propre vtable et son propre state interne.

**MAIS** : FUN_8c023e44 (la fonction add_item) a un check `(item_template+4) & 8 != 0`. Seuls les items avec bit 3 du field `id` set (valeur 8 ou plus) sont installés :
- Items 0-2 (Weapon/Frame/Unit) du template ont `id = 8` → **installés** (slots 2, 3, 6).
- Items 3-4 (Monomate/Monofluid) du template ont `id = 0` → **skippés** (pas dans l'item array).

**Les consommables ne sont donc PAS dans `instance + 0xBCC`.** Ils sont trackés ailleurs — endroit non identifié après exploration exhaustive.

### Où les consommables NE sont PAS

- ❌ Dans `instance + 0xBCC` (item object pointer array) — installation explicitement skippée par le flag check.
- ❌ Dans le prepared buffer `0x8C4E8838` — c'est un template immuable (confirmé par 3 dumps).
- ❌ Dans les offsets `+0x2C`, `+0x32`, `+0x3BD`, `+0x3C0`, `+0x3C2` de l'instance — tous testés et réfutés.
- ❌ Dans aucun des 195 pointeurs heap de l'instance (scan par signature Monomate).
- ❌ Dans aucun autre byte de l'instance `+0..+0x3000` avec pattern monotone T0→T1→T2 correlé aux uses.

### Hypothèses pour expliquer "NPCs arrêtent de soigner"

Puisque le counter n'est pas trouvé par diff ni par tracing du spawn path, possibilités :

1. **Pas de counter strict** — l'AI utilise une probabilité basée sur HP ratio + cooldown. Observation "NPCs arrêtent" = cooldown très long ou probabilité qui chute avec le temps.
2. **Counter dans un array global** indexé par NPC slot, alloué séparément de l'instance.
3. **Counter dans le buffer préparé à un offset qu'on n'a pas trouvé** (par exemple zone +0x3C0..+0x3FF).
4. **Tracking par animations** — +0xF0/+0x102/+0x122/+0x125 changent lors d'un Monomate use, pourraient être animation state. +0x125 passe de 153 à 0 entre T1 et T2, consistent avec "heal remaining to apply" (Monomate heal ~150 HP).

### Conclusion — `$restock` en pause

Après 3 phases (re-send 6x69, diff RAM, Ghidra), on a une carte complète du **spawn path** mais pas de la **consumable use path**. La piste `$restock` demanderait :
- Soit une session hardware-watchpoint GDB pour attraper l'instruction de décrement (complexe sur SH-4/Flycast).
- Soit un test live exhaustif (vider complètement les consommables d'un NPC et observer comment le jeu empêche les use suivants).
- Soit un pivot (forcer `id=8` sur Monomate pour qu'il soit installé dans le pointer array — nouveau path à valider).

### État des scripts/dumps

**Scripts créés (dans `../scripts/`)** :
- `diff-nol-5mates.py` — diff binaire T0 vs 5mates (session initiale)
- `diff-nol-3way.py` — 3-way diff T0/T1/T2 (cette session)
- `diff-nol-find7.py` — scan RAM pour patterns 7→6→5 ou 10→9→8

**Dumps créés (dans `../dumps/`)** :
- `pso-ram-nol-INIT.bin`, `pso-ram-nol-5mates.bin` (2026-04-23)
- `pso-ram-nol-T0.bin`, `pso-ram-nol-T1.bin`, `pso-ram-nol-T2.bin` (2026-04-24)

**Reprise possible** : les 5 dumps + les 3 scripts permettent de refaire n'importe quelle analyse offline sans relancer le jeu.

