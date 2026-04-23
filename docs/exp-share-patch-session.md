# Session RE : Patch "EXP share" pour PSO v2 DC

_Dernière mise à jour : 2026-04-18_

## Objectif

Écrire un patch SH-4 qui force le client PSO v2 à **attribuer l'EXP au joueur humain quel que soit qui a tagué l'ennemi**. Cas d'usage : en solo avec NPCs offensifs (spawn via `$npc`), les NPCs peuvent tuer un ennemi sans que le joueur ne l'ait tagué, et normalement le client ne donne pas d'EXP dans ce cas.

Ce patch serait le second patch client du mod solo (après `NoWeaponDrop`).

## Contexte critique

**L'EXP en PSO v2 est 100% côté client.** Cf. `newserv/src/ReceiveSubcommands.cc:4128-4130` — le commentaire confirme explicitement que l'EXP n'est décidée côté serveur que pour BB. Pour v2/v3, le client seul décide quel joueur reçoit combien d'EXP en fonction du flag "ever_hit_by_me" qu'il maintient localement.

Conséquence : pas de solution côté serveur. Il faut patcher le client.

## Setup en cours

- **Dump RAM** : `../dumps/pso-ram.bin` (16 MB, exporté depuis Ghidra le 2026-04-18 10:56).
- **Projet Ghidra** : `../pso-dc-v2.rep/` (17 MB binaire + 82 KB metadata, analyse persistée ; ignorée par git).
- **Scripts Python d'analyse** :
  - `pso-v2-find-subcmd-dispatch.py` (scan de function pointer tables)
  - `pso-v2-inspect-dispatch.py` (inspection détaillée)
  - `pso-v2-find-enemy-class.py` (analyse vtable clusters)
- **Patch précédent** (déjà fait, référence) : `newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s` + writeup `no-weapon-drop-patch-writeup.md`.

## Acquis (structures déjà RE'd)

### Player struct
- **Pointeur array** : `PTR_PTR_8c02bab8` (dans binaire, à VA 0x8C02BAB8)
- **Contenu** : `0x8C42D92C` (pointe vers un array de 4 slots, indexé par client_id)
- **Premier player live** : `0x8CFA2AE0` (= `array[0]`, le joueur humain)
- **Offset `flags`** : 0x350 (contient le bit 0x10000000 = no-weapon-drop)
- **Setter du flag** : `FUN_8c02bac0` (analysé)
- **Reader du flag** : `0x8C02BBA0` (analysé, c'est ce qu'on patch dans NoWeaponDrop)

### Table de dispatch des subcommands
- **Adresse** : `0x8C2F8CD0`
- **Format** : 256 entrées × 8 octets {handler_ptr, metadata}
- **Handlers connus** : 6x81 → `0x8C02BA5C`, 6x82 → `0x8C02BB28` (confirmés via bytes)
- **Handler 6x0A (update enemy state)** : pas clairement dans la table (entrées 0x04-0x0F ressemblent à du data/string). Possiblement dispatched via un switch séparé.

### Vtables C++
- **Cluster enemy classes** : `0x8C26C504 - 0x8C26F000` (60 vtables, 3 familles de classes)
- **Méthodes virtuelles partagées** à l'index 0x0A : simples getters `return this + offset` (0x324 pour une famille, 0x78 pour une autre)
- **Vtable du player** : pointée via `0x8C2F3014` dans le player struct. Zone spéciale qui contient :
  - Strings : "TObj", "Player", "PolyMotionData", "Level Down", "Level Up", "j_levelup.adx", "total", "C4", "C1d", "death", ".adx"
  - **12 handlers d'événements** (structure : {sentinel 0xFFFFFFFF, fn_ptr, padding} × 12) : `0x8C02DAC4`, `0x8C02DB60`, `0x8C02DBCC` (0x164 bytes), `0x8C02DD30`, `0x8C02DD8C`, `0x8C02DDC8`, `0x8C02DE60` (0x130), `0x8C02DF90` (0x108), `0x8C02E098`, `0x8C02E154`, `0x8C02E168`, `0x8C02E17C`

### Popup "Level Up!"
- **String** : `"Level Up!"` à `0x8C335C6B` (pointée depuis descripteur UI)
- **Descripteurs popup** à `0x8C335A98`, `0x8C335AE0`, `0x8C335B28` (stride 0x48, tous pointent vers la même fonction render)
- **Fonction de render** : `FUN_8c1d7b80` (confirmée via pseudocode — copie "Level Up!" dans la popup, gère l'affichage)
- **Fonction de setup batch HUD** : `0x8C1D64CC` (instancie tous les popups au chargement, contient XRef à 0x8C335A98 via `0x8C1D64FC` : `mov.l @(0x4, r7)=>DAT_8C335A98, r4`)
- **Callers de 0x8C1D64CC** (6 callers) : `0x8C1D6158`, `0x8C1D6240`, `0x8C1D6378`, `0x8C1D63A4`, `0x8C1D642C`, `0x8C1D64BC`

## État de l'investigation

### Ce qu'on cherche à trouver

1. **L'offset EXP dans le player struct** (probablement < 0x100, bien avant l'offset flags 0x350).
2. **La routine qui award EXP** à la mort d'un ennemi.
3. **Le check `ever_hit_by_client_id(me)`** dans cette routine — c'est le check à neutraliser.

### Piste explorée puis écartée : les 12 handlers de `0x8C2F3080+`

Les handlers à `0x8C02DAC4 - 0x8C02E17C` dans la vtable `0x8C2F3080+` **n'ont rien à voir avec le level-up**. Analyse de `FUN_8c02dbcc` (via pseudo-code Ghidra + résolution des constantes) :

```c
FUN_8c02dbcc(player, event_struct) {
  // sanity loop
  play_sound(base + 0xE0);  // "RcvLogin"
  if (event->sub_type == 0) {
    copy 8 bytes from event to player + 0xA6C;
    player + 0xA7C = 1;  // "event pending" flag
    play_sound(base + 0xE9);  // "Logined"
  } else switch (event->sub_type) {
    case 1-6: play_sound(...) with Japanese error strings
    default: play_sound("login failed")
  }
  if (callback @ player + 0xB128) callback(sub_type);
}
```

Strings résolues via base `0x8C2F3738 + offset` (toutes en Shift-JIS Japonais sauf main/sub_0) :
- main (0xE0) : **"RcvLogin"**
- sub_0 (0xE9) : **"Logined"**
- sub_1-6 : erreurs login ("server full", "login rejected", "password error", "ver2 password error", "login failed")

**Donc la classe à `0x8C2F3014` n'est PAS `TObjPlayer`** mais un gestionnaire réseau/lobby (probablement `TObjLobbyClient` ou `LobbyReceiver`). Les strings "Level Up" / "j_levelup.adx" qu'on voyait à proximité font partie du métadonnées d'une **autre** classe co-localisée dans le même block data.

Cette piste est définitivement écartée.

### Piste initiale : popup "Level Up!" (partiellement écartée)

- **`FUN_8c1d7b80`** est bien la fonction de render de la popup
- **`0x8C1D64CC`** instancie tous les popups du HUD en batch (setup)
- Les callers (`0x8C1D6158`, `0x8C1D6240`, etc.) sont probablement l'init du HUD scene, pas le trigger de level-up.

### Pistes écartées ou improductives

- **XRefs sur 0x8C02BA5C** : aucune trouvée directement (dispatch table indirect, Ghidra ne résout pas).
- **Table de niveaux (EXP thresholds)** : scan n'a rien donné — format non-trivial ou encodé.
- **Strings "exp" / "experience"** : aucune dans le binaire (compilé en release).
- **Popups comme trigger** : `0x8C1D64CC` fait du setup batch, pas un trigger spécifique au level-up.
- **Vtable `0x8C2F3080+`** : c'est la vtable d'un handler réseau, pas du player game class.
- **Forge serveur 6x0A** (Plan B, 2026-04-18) : testé, ne fonctionne pas — le client v2 n'utilise pas le `client_id` du flag 0x60 pour attribuer le tag local.
- **Forge serveur 6x46 "Attack Finished"** (Plan C, 2026-04-18) : implémenté avec `client_id` explicite dans le header + target list, avec et sans outer flag. Testé en jeu, ne fonctionne pas non plus. **Conclusion définitive** : aucune approche côté serveur ne peut influencer la décision EXP du client v2.
  - Raison profonde : le client v2 fait la logique de kill/EXP **100% en local** avant d'envoyer le 6x0A au serveur. La séquence est : NPC AI attaque → damage appliqué localement → enemy meurt localement → check tag local → EXP attribué ou non → puis sync via 6x0A. Notre forge arrive après, donc trop tard. Les échos serveur-side n'influencent pas le kill local.
  - Le code du hook (`AutoTagHumanPlayerInSolo` dans `ReceiveSubcommands.cc` + `ServerState`) est conservé comme **code mort opt-in** (default `false` dans config). On peut le supprimer ou le garder comme historique — il ne fait rien si le flag est off.

### Prochaines pistes possibles (Plan A — SH-4 client patch, maintenant obligatoire)

Puisque les approches serveur-side sont écartées, on doit faire le patch client SH-4. Nouvelles stratégies proposées (la chasse au "level-up handler" a échoué avec les 12 fonctions `0x8C02DAC4+`) :

1. **Chercher le WRITE sur le champ EXP du player struct** (approche directe, la plus prometteuse).
   - Le player struct est >= 2.7 KB (offset 0xA7C accédé).
   - EXP est sûrement à un offset < 0x400 (parmi les stats du joueur).
   - Script : scanner le binaire pour le pattern SH-4 `mov.l @(disp, rX), rY ; add rZ, rY ; mov.l rY, @(disp, rX)` (read-add-write sur un offset struct), où rX est vraisemblablement le `this` player.
   - Filtrer les matches par offset : ignorer les offsets utilisés ailleurs pour de la math générique (ex: 0x00, 0x04, 0x08).
   - Pour chaque candidat, regarder le contexte — si c'est dans une fonction qui est appelée sur un kill d'enemy, bingo.

2. **Chercher la table des valeurs EXP par type d'ennemi (BattleParamEntry client-side)**.
   - PSO v2 a une table embarquée dans le client avec `base_exp` per (enemy_type, difficulty).
   - Valeurs connues (Normal) : Booma=18, Rag Rappy=30, Dragon=1100, Dark Falz=3000...
   - Scanner des séquences u32 ou u16 contenant ces valeurs proches les unes des autres.
   - Une fois trouvée, trouver les XRefs → fonction qui lit EXP base → code EXP award.

3. **Analyser `FUN_8c1d7b80`** plus en détail : on sait qu'il lit depuis `this+0x30` (pointeur vers popup instance data) et `this+0x70`. Ces deux fields contiennent probablement les infos du level-up (nouveau level, EXP gagnée). Qui écrit dedans = le trigger de level-up.

4. **Chercher la fonction de mort d'enemy (destroy/despawn)**.
   - Quand un enemy atteint HP=0, le client appelle un `enemy->on_death()` ou similaire.
   - Cette fonction attribue EXP aux joueurs taggués + déspawn l'enemy.
   - Pattern à chercher : fonction qui itère sur les joueurs (indices 0-3), check le tag flag, et ajoute une valeur au player struct.

### Strategy concrète pour la reprise

Commencer par **#1** — scan binaire pour "EXP += delta" pattern. C'est l'approche la plus directe et la plus susceptible de donner un résultat rapide. Si on trouve la fonction qui modifie le champ EXP, on remonte par XRefs à sa caller = la routine d'EXP award = là où le check tag est fait.

## Progrès session 2026-04-18 (2e partie)

### Acquis importants

En scannant les comparaisons avec 199 (cap de level = 200-1), on a trouvé **la boucle level-up du client v2** :

- **`FUN_0x8C0249FC`** : **LEVEL-UP LOOP** (le cœur)
  - Contient `r12 += 1 ; mov.l #0xC7, r0 ; cmp/gt r0, r12 ; bf <skip>` = `level++ ; if (level > 199) break`
  - Appelle `0x8C02C320` (probablement get enemy/stats param) avec r11 comme arg
  - Appelle `0x8C1A77C8` (probablement stats-for-level lookup) avec r12 (level) comme arg
  - Le jmp cible `0x8C024C2C` quand cap atteint

- **`FUN_0x8C02718C`** : **LEVEL-UP CHECK** (wrapper)
  - Appelé à chaque frame depuis `FUN_0x8C0216F4` (player update loop)
  - Fait un check `tst r0, r0 ; bt <skip>` puis `jsr 0x8C0249FC` (level-up loop)
  - Appelle aussi `0x8C02A194` (post-level-up hook, probablement popup/sound)
  - Accède à `player + 0x350` (flags — confirmé depuis le patch NoWeaponDrop)

- **`FUN_0x8C0216F4`** : **PLAYER FRAME UPDATE** (called periodically)
  - Séquence d'appels à de nombreuses fonctions d'update
  - Inclut `0x8C02718C` (level-up check) et de nombreux autres

- **Adresses littérales `0xC7` (= 199) dans le code** (20 occurrences) — toutes sont des level cap checks. Dans l'ordre, les blocs denses sont à `0x8C024xxx`, `0x8C027xxx`, `0x8C03Cxxx`, `0x8C1A0xxx`, `0x8C1A7xxx`.

### Ce qu'on n'a PAS encore trouvé

La chasse ciblait la boucle de level-up, mais le **vrai `exp += delta`** se produit dans la **routine de mort d'enemy**, pas dans le player frame update. C'est là aussi qu'est le tag check.

**Piste à creuser ensuite** :
- Le gain d'EXP (`exp += enemy->base_exp`) se fait quand un enemy meurt. Il faut trouver :
  - La fonction de mort d'enemy (contient le code d'award EXP)
  - Le tag check `if (enemy->hit_by & (1 << my_slot))` dans cette fonction
- Chemin suggéré : chercher les writes au champ EXP du player struct. Pour trouver l'offset EXP :
  1. Puisque `FUN_0x8C02718C` compare quelque chose à un threshold pour décider du level-up, la comparaison doit utiliser l'EXP courant du player. Désassembler la fonction plus en profondeur et tracer où elle lit le champ EXP.
  2. Ou : le level-up loop `FUN_0x8C0249FC` appelle `FUN_0x8C02C320(r11)` — r11 pourrait être une struct contenant le current exp. Tracer.

### Adresses utiles (pour reprise)

- Level-up loop: `0x8C0249FC` (level cap = 199)
- Level-up check wrapper: `0x8C02718C` (appelé chaque frame)
- Player frame update: `0x8C0216F4`
- Post level-up hook: `0x8C02A194`
- Get param (inside loop): `0x8C02C320`
- Stats-for-level: `0x8C1A77C8`
- Autre block de level cap checks: `0x8C027790-0x8C027B80`, `0x8C03C446-0x8C03C48E`, `0x8C1A0AB2-0x8C1A0B7E`, `0x8C1A7770-0x8C1A785C`

## Progrès session 2026-04-18 (3e partie) — Structure du player struct trouvée

### 🎯 Stats sub-struct identifié

Dans le code du level-up loop `FUN_0x8C0249FC`, à l'instruction 0x8C024A62-0x8C024A68 on voit :
```asm
r0 = 0x184
r0 = *(this + 0x184)         ; ptr vers stats sub-struct
r0 = *(r0 + 0x1C)             ; CURRENT EXP
```

**Player struct layout confirmé** :
- **`player + 0x184`** = pointeur vers le **stats sub-struct**
- Dans le stats sub-struct :
  - **`+0x18`** = **level** (u32, starts at 0 for "Lv.1")
  - **`+0x1C`** = **current EXP** (u32, cap at 99_999_999 = 0x05F5E0FF)

Vérifié sur le player live à `0x8CFA2AE0` :
- `*(0x8CFA2AE0 + 0x184)` = `0x8CFA36E0` ← stats sub-struct
- `*(0x8CFA36E0 + 0x18)` = 0 (level 0 = "Lv.1")
- `*(0x8CFA36E0 + 0x1C)` = 8 (=current EXP, recently killed an enemy)

### 🎯 Fonction "add_to_stat_at_0x1C" identifiée

**`FUN_0x8C04AC84`** : fonction générique qui ajoute r5 au field à `(*(this+0x184) + 0x1C)`. Implémentation concise :
```asm
r0 = 0x184
r3 = 0x05F5E0FF              ; cap 99_999_999
r6 = *(r4 + 0x184)            ; stats sub-struct
r1 = *(r6 + 0x1C)             ; EXP
r1 += r5                       ; EXP += delta  ← INCRÉMENT
*(r6 + 0x1C) = r1
if (new_EXP > cap) cap
return 0 ou 1
```

**Pour la player class, cette fonction écrit l'EXP.** Mais c'est un **virtual method partagé** par beaucoup de classes (143 refs dans des vtables, les refs sont toutes des entries de vtables, pas des callers directs en code).

### ⚠️ Complication : vtable dispatch

Les 143 refs à 0x8C04AC84 sont dans des **vtables** (data region 0x8C26x-0x8C28xxxx). Les appelants réels font du dispatch via vtable :
```asm
mov.l @(X, rY), r_vt     ; charge vtable
mov.l @(Z, r_vt), r_fn   ; charge l'entry Z (= 0x8C04AC84)
jsr @r_fn
```

Sans connaître l'offset Z, on ne peut pas trouver les appelants directs via scan byte.

### Prochaines pistes à essayer

1. **Finding the LOCAL PLAYER slot global** : le client a sûrement une variable globale qui dit quel slot est le joueur local. Trouver cette variable permettrait de patcher `FUN_0x8C04AC84` pour forcer la réécriture vers le player local, peu importe le `r4` entrant. C'est le plan le plus direct.

2. **Patch direct de `FUN_0x8C04AC84`** : à l'entrée, remplacer `r4` par un pointeur hardcodé/trouvé vers le local player. Tous les awards d'EXP iraient au local player.

3. **Chercher le enemy death handler** : iterator sur les 4 slots avec tag check. Le "enemy.hit_by_mask" est aussi un candidat — au lieu de patcher EXP, patcher ce mask pour toujours inclure le local slot.

4. **Alternative lazy** : patcher `FUN_0x8C04AC84` pour FORCER l'ajout d'EXP sur TOUS les slots quand appelée. Ainsi, quand NPC slot 2 est l'eligible, l'EXP est quand même donné au slot 1 (humain).

### Adresses critiques pour la reprise

- **`FUN_0x8C04AC84`** : fonction d'add EXP (à patcher, probablement)
- **`FUN_0x8C04AC6E`** : sibling "subtract" function (0x5831 = sub r3, r1 — probable "lose EXP")
- **`FUN_0x8C04ACCC`** : sibling meseta add (cap 0x3E7 = 999, offset 0x1A0)
- **`PTR_PTR_8c02bab8`** = 0x8C42D92C (player array, already known)
- Toutes les vtables qui référencent 0x8C04AC84 sont dans `0x8C26x`-`0x8C28xxxx`

## Progrès session 2026-04-18 (4e partie)

### 🎯 Globals critiques trouvés

- **`*0x8C428D48`** = **LOCAL CLIENT SLOT** (u32, value = 0/1/2/3)
  - Valeur dans le dump : 0 (le joueur était au slot 0)
  - 644 code locations réfèrent ce global (c'est THE local slot indicator)
  - Confirmé via le 6x46 handler qui compare la client_id du packet avec ce global pour décider "is this my own attack"

- **`*0x8C4732C8`** = global probablement "network state" ou "in-game flag" (= 0 dans le dump)

### 🎯 Handler 6x46 (Attack Finished) identifié

**`FUN_0x8C1F06F4`** : handler client-side pour les packets 6x46. Fonctionne ainsi :
1. Lit `packet->client_id` (u16) et le compare à `*0x8C428D48` (local slot)
2. Si c'est notre propre attaque → skip (no processing)
3. Sinon appelle en cascade :
   - `FUN_0x8C021EF8(r4=client_id)` → retourne un struct (dans r0→r14)
   - `FUN_0x8C02A6D4(r4=struct)` → returns bool (go/no-go)
   - `FUN_0x8C1E92F4(r4=struct, r5=19, r6=0)` → le vrai processing (apply damage + tag)

### Table de dispatch des subcommands

Confirmée à `0x8C2F8CD0`, 8 bytes par entrée {handler, meta}. Handlers identifiés :
- 6x40 `0x8C054448` — attaque spéciale
- 6x43 `0x8C1EFF6C` — attack type 1
- 6x44 `0x8C1EE52C` — attack type 2
- 6x45 `0x8C1F02CC` — attack type 3
- **6x46 `0x8C1F06F4`** — attack finished (on traite)
- 6x48 `0x8C1F0A68` — cast technique complete
- 6x81 `0x8C02BA5C` — no-weapon-drop (déjà patché)

### Pistes pour le patch (à poursuivre)

**Plan M — Patch dans `FUN_0x8C1E92F4`** (le main processing du 6x46) :
- Cette fonction reçoit le struct + subcmd, applique damage + tag sur l'enemy
- Si on trouve dans cette fonction l'instruction qui OR le bit de tag dans le mask de l'enemy, on patch pour aussi OR le bit du local slot
- Pattern à chercher : `mov.l @(off, r_enemy), r_mask ; or r_bit, r_mask ; mov.l r_mask, @(off, r_enemy)`

**Plan N — Override packet client_id au début du handler 6x46** :
- Hacky mais simple : forcer `r0` (= packet client_id) à être = local slot au début du handler
- Risque : en multi-player, toutes les attaques remote seraient créditées au local
- Acceptable pour solo uniquement

**Plan O — Patch de `FUN_0x8C04AC84` avec class check** :
- Ajouter en début : si `*r4 == 0x8C2F3014` (player class descriptor), override r4 to player_array[local_slot]
- Plus propre mais nécessite plus de bytes (trampoline)

Prochaine étape concrète à suivre : **analyser `FUN_0x8C1E92F4`** (le main processing) pour trouver le tag OR, ou **analyser `FUN_0x8C021EF8`** (get-player-by-id).

## Progrès session 2026-04-18 (5e partie, après reprise)

### Chasse aux tag-setters via "1 << slot"

On a cherché le pattern SH-4 **`mov #1, rX ; shld rY, rX ; or rX, rZ`** (= `mask |= (1 << slot)`) — pattern canonique du tag-set.

**8 candidats trouvés** :
- `0x8C028C92` : `*(r4+0x6D8) |= (1 << r5)` — fonction leaf sans prologue
- `0x8C03D2F4` : shift par r1 (= 8 pré-set), `or r0, r3`
- `0x8C0839A2` : `*r4 |= (1 << r13)` — offset 0 du struct
- `0x8C16285E` : `*r4 |= (1 << r1)` — r1 pré-set avec `add #16`
- `0x8C177BAA`, `0x8C177C76` : shift par r1 (pré-set = 8)
- `0x8C1BE384`, `0x8C1BE45E` : set un bit dans un GLOBAL à `0x8C4F3660`

### Analyse du candidat `0x8C028C90` — fausse piste

Structure du candidat #1 :
```asm
FUN_0x8C028C90:           ; leaf function
  r0 = 0x6D8
  mov #1, r1
  shld r5, r1             ; r1 = 1 << (r5 & 0x1F)
  r3 = *(r4 + 0x6D8)
  or r1, r3
  rts
  *(r4 + 0x6D8) = r3      ; delay slot
```

Caller trouvé à `0x8C026460` :
```asm
; get player from array
r1 = local_slot
r14 = player_array[r1]
r5 = 0x406                 ; = 1030, mais shld n'utilise que low 5 bits = 6 → bit 0x40
jsr FUN_0x8C028C90          ; set bit 0x40 in *(player + 0x6D8)
mov r14, r4
; then also set bit 0x200 in player->flags (offset 0x350)
r0 = 0x350
r1 = 0x200                  ; bit 0x200 = "hit by attack" flag
r3 = *(r14 + 0x350)
r3 |= 0x200
*(r14 + 0x350) = r3
```

**Conclusion** : c'est une fonction **"player takes damage"** (marque le player comme hit), PAS le enemy tag setter qu'on cherche.

### Où chercher ensuite

L'enemy tag mask (qui permet l'EXP share) est probablement dans un champ dédié de l'enemy struct (pas la même structure que le player). Les pistes à reprendre :

1. **Candidat `0x8C0839A2`** : `*r4 |= (1 << r13)` où r13 est le shift. Si r4 est un enemy et r13 le slot, c'est potentiellement notre tag-setter. Mais offset 0 du struct = vtable pointer habituellement, donc c'est suspect.

2. **Analyser l'enemy class via ses vtables** : les vtables sont à `0x8C26C504+`. Trouver un enemy live dans la RAM (en spawner un et re-dumper) permettrait de voir son layout et identifier le mask.

3. **Analyser la chaîne 6x46** : `FUN_0x8C1F06F4 → FUN_0x8C021EF8 → FUN_0x8C02A6D4 → FUN_0x8C1E92F4`. La dernière est un big switch (24 cas) avec r5=19 pour notre cas. Naviguer case 19 pour voir le vrai processing.

4. **Approche "damage application"** : chercher qui incrémente `enemy.total_damage` (synced via 6x0A field). Ce code tag aussi l'enemy. Pattern : add/sub sur un field u16 d'un struct.

### Adresses CRITIQUES à conserver pour la reprise

**Confirmées** :
- `0x8C02BA5C` : handler 6x81 (no-weapon-drop flag setter, PATCHÉ)
- `0x8C02BBA0` : reader du flag no-weapon-drop (PATCHÉ)
- `0x8C1F06F4` : handler 6x46 (attack finished)
- `0x8C04AC84` : `*(*(r4+0x184) + 0x1C) += r5` — fonction add EXP player (via vtable, 143 refs)
- `0x8C0249FC` : level-up loop (level cap = 199)
- `0x8C02718C` : level-up check wrapper (chaque frame)
- `0x8C0216F4` : player frame update

**Globals clés** :
- `*0x8C02BAB8 → 0x8C42D92C` : player array (4 slots)
- `*0x8C428D48` : **LOCAL CLIENT SLOT** (0-3)
- `*0x8C4732C8` : network state flag
- `0x8C2F3014` : player class descriptor (starts with "TObjPlayer" string)

**Player struct layout** (pour `player+0x184 → stats_sub` à `0x8CFA36E0`) :
- `+0x000` : class descriptor ptr (= 0x8C2F3014)
- `+0x184` : ptr to stats sub-struct
  - stats_sub `+0x18` : level (u32)
  - stats_sub `+0x1C` : EXP (u32, cap = 99_999_999)
- `+0x350` : flags (bits: 0x200=hit, 0x10000000=no-weapon-drop)
- `+0x6D8` : mask (bit 0x40 set on hit, by `FUN_0x8C028C90`)

### Pour reprendre

Ouvrir Ghidra sur `pso-dc-v2.rep`, naviguer à `FUN_0x8C1E92F4` (à 0x8C1E92F4), suivre le switch case 19 (jump table entry 19 = 0x8C1E941E par calcul précédent), et tracer jusqu'au tag-set côté enemy.

Alternative : redumper la RAM avec un enemy actif (ex: juste tuer un ennemi dans une salle, puis dump), pour voir le layout de l'enemy struct.

## Progrès session 2026-04-18 (6e partie — deep dispatch analysis)

### Chaîne 6x46 tracée

- **`FUN_0x8C1F06F4`** (6x46 handler) : wrapper, check si attack est remote
  - Appelle `FUN_0x8C021EF8(client_id)` → récupère struct
  - Appelle `FUN_0x8C02A6D4(struct)` → validator
  - Si valide, appelle `FUN_0x8C1E92F4(struct, r5=19, r6=0)`

- **`FUN_0x8C1E92F4`** : big switch sur r5/r1 (24 cases)
  - Jump table à `0x8C1E9314`, 24 entries de 4 bytes
  - Case 19 → `0x8C1E941E` → appelle `FUN_0x8C1F0460`

- **`FUN_0x8C1F0460`** : **another big switch** (9 cases) sur r1
  - Jump table à `0x8C1F0478`
  - Cases appellent : `FUN_0x8C1F0510` (case 0), `FUN_0x8C1F05A8`, `FUN_0x8C1F05AC`, `FUN_0x8C1F05F8`, `FUN_0x8C1F0634`, `FUN_0x8C1F0750`, `FUN_0x8C1F080C`, `FUN_0x8C1F0874`

- **`FUN_0x8C1F0510`** (case 0 du sous-switch) :
  - Check `*(struct + 0x34)` & 0x800 — is dead flag
  - Si mort : update flag à offset 0x7E0, appelle `FUN_0x8C1E92F4` (récursif!) avec r5=15

### 6x0A handler identifié

Via pattern scan (mov.w @(6, r4), r0 + autres reads packet) :
- **`FUN_0x8C012EFC`** : **handler 6x0A côté client** !
  - Copie 12 bytes du packet (offset 0-11) vers stack
  - Test si difficulty == 3 (via global `*0x8C480EC0`) — = Ultimate
  - Si Ultimate : preserve low 6 bits du game_flags existant (exactement comme le comment dans `CommandFormats.hh:3719`)
  - Puis continue avec logique complexe

- **`*0x8C480EC0`** = **difficulty global** (value 3 = Ultimate)

### Hit-mask updater trouvé mais per-class

- **`FUN_0x8C083942`** : met à jour `*(enemy + 0x118)` (bitmask 4-bit) en itérant les slots
  - IF branch (0x8C0839A0-0x8C0839B2) : set bit via `mask |= (1 << i)`
  - ELSE branch (0x8C0839C4-0x8C0839D2) : clear bit via `not + and`
  - Check fait via `FUN_0x8C03D3C4(entry)` — décide si slot i est taggué
  - **Patch simple identifié** : 0x8C0839CE change `not r0, r0` (0x6007) → `nop` (0x0009), 0x8C0839D0 change `and r0, r1` (0x2109) → `or r0, r1` (0x210B). Effet : le bit est toujours SET, jamais CLEARED. Patch = 4 bytes.
  - **MAIS** : `0x8C083942` est **UNIQUE à une seule classe d'enemy** (1 ref dans vtable à 0x8C26FAE4, pas dans d'autres). Chaque classe d'enemy a sa propre implémentation du tag-updater au même slot vtable [1].

### Enemy struct layout (partiellement déduit)

Pour une classe d'enemy (celle de vtable 0x8C26FAE0) :
- `+0x34` : game_flags (incl bit 0x800 = dead, cf. docs 6x0A)
- `+0xF8` : input à un autre process function
- `+0x104` : array de "player entries" (4 × 4 bytes)
- `+0x114` : loop limit (nombre de slots à check)
- `+0x118` : hit-by-players bitmask (4-bit)
- `+0x11C`, `+0x120` : autres bitmasks liés
- `+0x7E0` : state field modifié quand dead

### Pistes à relancer (prochaine session)

**Option 1 — Plan S : patch `FUN_0x8C04AC84` avec class check**
- Ajouter en début de cette fonction : si `*r4 == 0x8C2F3014` (player class), redirect r4 to player_array[local_slot]
- Effet : tous les `award_exp(player, delta)` vont au local player, peu importe l'entrée
- Challenge : nécessite trampoline (insertion de ~10 instructions). Newserv's patch format peut allouer du code ?

**Option 2 — Central tag-setter** : y a-t-il une fonction centrale shared par tous les enemies ? Check les 143 vtables qui référencent FUN_0x8C04AC84 et chercher d'autres méthodes CENTRALES partagées. La méthode index [4] = `0x8C033470` est partagée 1116 fois — c'est un base class method. Peut-être que la logique de tag passe par là.

**Option 3 — Accepter la limitation serveur-side** : modifier le DESIGN pour que les NPCs ne tuent jamais seul — forcer un hit final du joueur. Pas techniquement un patch mais ça contournerait le problème.

### Adresses additionnelles à conserver

- `0x8C012EFC` : **6x0A client-side handler** (update enemy state)
- `0x8C1E92F4` : big switch handler (called from 6x46 case 19)
- `0x8C1F0460` : sub-switch handler (9 cases) 
- `0x8C1F0510` : enemy-dead handler (case 0 of sub-switch)
- `0x8C083942` : per-class hit-mask updater (1 enemy class only)
- `0x8C03D3C4` : "is slot tagged" check (called from hit-mask updater, thunks to 0x8C03D3D8)
- `*0x8C480EC0` : **difficulty global** (3 = Ultimate)
- Vtable 0x8C26FAE0 : enemy class (with hit-mask updater at index 1)
- `0x8C033470` : shared base class method (1116 vtables)

### Patch simple possible (pour un seul enemy)

Si on voulait tester l'approche en patchant UN SEUL enemy (pour validation du concept) :

```
.meta name="Test EXP share (one enemy)"
.versions 2OEF
entry_ptr:
reloc0:
  .offsetof start
start:
  .include  WriteCodeBlocksDC
  .align    4
  .data     0x8C0839CE
  .data     2
  nop
  .align    4
  .data     0x8C0839D0
  .data     2
  or        r0, r1
  .align    4
  .data     0x00000000
  .data     0x00000000
```

Mais avant de le faire, vérifier dans quelle classe d'enemy on est (via vtable 0x8C26FAE0). Si c'est un enemy commun (ex: BOOMA), on peut tester l'EXP share sur ce type spécifiquement.

## Progrès session 2026-04-18 (5e partie)

### Scan de tag-set patterns (`mov #1; shld; ...; or`) — 8 candidates

Scan pour le pattern "bit |= 1 << slot" a donné 8 matches :
- `0x8C028C92` : `*(r4+0x6D8) |= (1 << r5)` — leaf function à 0x8C028C90
- `0x8C03D2F4`, `0x8C177BAA`, `0x8C177C76` : pattern avec `mov #8, r1` — probablement shift par 8 (pas une slot)
- `0x8C0839A2` : `*r4 |= (1 << r13)` — offset 0
- `0x8C16285E` : `*r4 |= (1 << r1)` — offset 0
- `0x8C1BE384`, `0x8C1BE45E` : `*0x8C4F3660 |= (1 << r5)` — **globals bitmask**

### Analyse de `FUN_0x8C028C90` (suspect #1)

Code :
```asm
r0 = 0x6D8
mov #1, r1
shld r5, r1
r3 = *(r4 + 0x6D8)
r3 |= r1
rts
*(r4 + 0x6D8) = r3
```

1 caller trouvé (via literal load) : **`0x8C026474`** dans fonction à `0x8C0263A4`.

Le caller à `0x8C026450` :
```
local_slot = *0x8C428D48       ; global local slot
if local_slot == 0xFFFF : skip
if local_slot == 12 : skip
local_player = player_array[local_slot]    ; via 0x8C42D92C
r4 = local_player, r5 = 0x406 (1030)
jsr 0x8C028C90                             ; tag *(local_player + 0x6D8) |= (1 << (0x406 & 0x1F = 6))
if (local_player) {
    *(local_player + 0x350) |= 0x200       ; flags bit 0x200 (hit by attack)
}
```

**Conclusion** : cette fonction tag le **LOCAL PLAYER** (pas l'enemy). Elle met le bit 6 dans le field 0x6D8 et le bit 0x200 dans les flags. Probable rôle : marquer le local player comme "hit" pour l'animation.

**Pas le tag enemy** qu'on cherche.

### Globales bitmask à `0x8C4F3660`

`FUN_0x8C1BE384` et `FUN_0x8C1BE45E` settent un bit dans un global bitmask à `0x8C4F3660`. À investiguer — peut-être "joueurs présents" ou "slots occupés".

### Piste restante

Les 7 autres candidats du scan ne sont pas de bons tag-enemy candidates. Pour trouver le tag enemy, il faut :

1. **Analyser le switch case 19 de `FUN_0x8C1E92F4`** : c'est le point d'entrée du processing 6x46. Le case 19 route vers `0x8C1E941E` (d'après la table de cases). Désassembler cette addr et suivre jusqu'à trouver où un bit est OR'd dans le struct enemy.

2. **Alternative : scan plus large** — chercher `|= (1 << slot)` où slot est chargé depuis le packet ou passé en argument, et où l'offset de store est "large" (> 0x100, typique pour enemy fields).

### Stratégie pragmatique restante

Vu la difficulté à trouver le tag enemy, la **solution la plus simple** reste probablement :
- **Plan P — Patcher `FUN_0x8C04AC84` pour toujours rediriger vers local player si c'est un player class**

Comment : au début de la fonction, vérifier si `*r4 == 0x8C2F3014` (player class descriptor). Si oui, remplacer r4 par `player_array[local_slot]`. Sinon, continuer normalement.

Ça nécessite ~20 bytes de patch + 3 literaux → 32 bytes. Il faut :
- Soit un trampoline (jsr vers bloc ajouté par newserv)
- Soit réutiliser un "hole" dans le binaire (rare)

Le système de patch newserv (`WriteCodeBlocksDC`) permet de définir plusieurs blocs de code à des adresses absolues. On peut ajouter notre logique à une adresse inutilisée (si on en trouve une), ou hook le début de `FUN_0x8C04AC84` avec un `bra` vers notre code.

**Status patch : pas encore écrit. Session sauvegardée ici pour reprise ultérieure.**

## 2026-04-18 (reprise) — PATCH ÉCRIT ✅

### Nouvelle découverte

Notre chasse aux vtable-15 callers était basée sur une mauvaise hypothèse (le slot 15 des 143 vtables n'étaient pas uniformément 0x8C04AC84). Après re-scan :

- **Player vtable réelle** = `0x8C26C83C` (pointée depuis `player+0x18`, PAS `player+0`).
- Dans cette vtable : **slot 17 (off 0x44) = `0x8C02B258`** = **add_exp wrapper**.
- Slot 18 (off 0x48) = `0x8C04ACAC` = subtract EXP.
- `0x8C04AC84` (ADD raw) n'apparaît PAS dans la vtable du player — il est appelé en interne ou dans d'autres vtables.

**`0x8C02B258` n'a QUE 2 références** dans toute la ROM :
- `0x8C26C880` : vtable du player humain (class `TObjPlayerLocal` vraisemblablement)
- `0x8C283C24` : vtable d'une classe quasi-identique (slots 2-4 diffèrent) — c'est **la classe NPC** (`TObjPlayerNPC` ou équivalent, utilisée par `$npc`)

Donc **TOUT gain d'EXP côté joueur passe par `0x8C02B258`**, que le player soit le local humain OU un NPC.

### Plan retenu : Plan S (redirection à la source)

Au lieu de patcher l'enemy-death handler (qui itère hit_mask × player_array), on patch **l'entrée de `0x8C02B258`** pour qu'elle redirige TOUJOURS vers le local player, peu importe la cible d'origine.

Fonctionnement du patch :
1. Réécriture des 28 premiers bytes de `0x8C02B258`
2. Override `r4` avec `player_array[local_slot]` (= local human player)
3. Tail-call `0x8C04AC84` (add_exp_raw) qui fait l'add + cap à 99,999,999
4. Skip le hook pre-add `0x8C032AD0` et le lookup de cap `0x8C1A7808` (sans conséquence pratique — level-up géré ailleurs)

Résultat : 
- Si un NPC tue un enemy et le client route l'EXP vers le NPC → redirigé vers local player ✓
- Si le local player est tagué normalement → redirigé vers... local player ✓ (no-op)
- Multi-player : rompu (tous les gains EXP vont au local) — patch pour solo uniquement

### Désassemblage du patch (28 bytes à 0x8C02B258)

```
0x8C02B258: D003  mov.l @(0xC, pc), r0   ; r0 = &local_slot
0x8C02B25A: 6002  mov.l @r0, r0           ; r0 = local_slot
0x8C02B25C: 4008  shll2 r0                ; r0 = slot * 4
0x8C02B25E: D103  mov.l @(0xC, pc), r1   ; r1 = player_array base
0x8C02B260: 041E  mov.l @(r0, r1), r4    ; r4 = player_array[slot]
0x8C02B262: D003  mov.l @(0xC, pc), r0   ; r0 = add_exp_raw
0x8C02B264: 402B  jmp @r0                 ; tail call
0x8C02B266: 0009  nop                     ; delay slot
0x8C02B268: 8C428D48                      ; (literal) &local_slot
0x8C02B26C: 8C42D92C                      ; (literal) player_array
0x8C02B270: 8C04AC84                      ; (literal) add_exp_raw
```

### Fichiers livrés

- `newserv/system/client-functions/ExpShare/ExpShare.2___.patch.s` : le patch DSL
- Binary string : `03D00260084003D11E0403D02B400900488D428C2CD9428C84AC048C`

### Déploiement

1. Build local OK : `./build/newserv` compile sans erreur le patch (log : "Compiling client functions" sans erreur).
2. Pour le serveur : soit rebuild l'image Docker et push, soit copier directement `ExpShare.2___.patch.s` dans `/srv/donnees/newserv-solo/system/client-functions/ExpShare/` + restart container.
3. Activer le patch : soit via le menu in-game (Option → Patches → "EXP share"), soit en ajoutant `"ExpShare"` à la liste `AutoPatches` dans `config.json`.

### Test in-game

Une fois déployé :
- `$npc hum ranger` pour spawner un NPC offensif
- Se faire tuer un enemy par le NPC sans le toucher
- Vérifier dans le HUD que le level up/EXP progresse
- Test supplémentaire : tuer soi-même (le comportement normal ne doit pas être cassé)

### Limitations connues

- **Patch désactive multi-player** : si plusieurs humains sont connectés, leurs EXP seront toutes routées vers le local humain. À ne pas activer en multi.
- **N'intercepte que le gain via add_exp vtable slot 17** : si le jeu a d'autres chemins pour ajouter de l'EXP (quest rewards ?), ils ne passeront peut-être pas par là. À vérifier à l'usage.
- **Skip le hook pre-add** `0x8C032AD0` qui peut déclencher des effets visuels/sonores ; on verra si c'est notable en jeu.

## 2026-04-19 — Tests in-game + diagnostic runtime (pause, à reprendre)

### Tests in-game effectués

Patch `ExpShare.2___.patch.s` (28 bytes à `0x8C02B258`) **appliqué et activé in-game**. Résultats :

- **Test 1 — Kill solo par humain** : ✅ fonctionne, gain EXP normal → le patch est transparent, add_exp est bien appelé dans ce chemin.
- **Test 3 — Kill mixte (humain tag + NPC finit)** : ✅ fonctionne, humain gagne EXP.
- **Test 2 — Kill par NPC seul (NOL)** : ❌ pas d'EXP. Les NPCs ne montent jamais de niveau en temps normal.

### Dumps RAM live capturés (pour analyse ultérieure)

Tous sous `../dumps/` :
- **`pso-ram-npc-tag.bin`** : NOL attaque un Booma, humain ne touche pas, enemy encore vivant.
- **`pso-ram-human-plus-npc.bin`** : humain tape 1 coup + NOL attaque, enemy encore vivant.
- **`pso-ram-death-no-bp.bin`** : après que NOL ait tué un enemy, capturé "rapidement" (pas de breakpoint).

### Configuration pendant les tests

- Humain au **slot 1** (`*0x8C428D48 = 1`), vtable `0x8C26C83C`, stats à `*(player+0x184)`.
- NOL au **slot 3**, vtable `0x8C26C83C` (MÊME que humain — NOL est instanciée comme `TObjPlayer`, pas comme la classe NPC à vtable `0x8C283BE0`).
- Enemies dans Forest 1 : `TObjEneBeast` (vtable `0x8C272EB4`, descriptor `0x8C313652`), stride ~0x400 bytes.

### Structure enemy — champs suspects identifiés

Diff comparatif (enemy untouched vs attacked par NOL vs attacked par humain+NOL) :

| Offset | Untouched | NOL seule | Humain+NOL | Dead (post-kill) |
|--------|-----------|-----------|------------|------------------|
| `+0x100` (HP-like) | 0x3F000000 (0.5) | 0x3F4CCCCD (0.8) | 0x3F4CCCCD | 0x00000000 |
| `+0x34` (flags) | 0x20900100 | 0x20800100 | 0x20800100 | 0x20B00A00 (bit 0x800 = dead) |
| `+0x108` | 0x3F800000 (1.0) | 0 | 0 | - |
| `+0x17C` | 0x60/0x3F | 0 | 0 | - |
| `+0x1B4` | 0xFFFF0008 | 0x00030008 | 0x00030008 | - |
| **`+0x1B8` (tag mask)** | 0 | **2 (bit 1 = HUMAIN)** | 2 | 2 |
| **`+0x1D4`** | 2 ou 3 | **5** | **9** | 21 (0x15, progresse) |

### Découverte clé (contre-intuitive) — `+0x1B8` tagge le HUMAIN même quand seule NOL attaque

Quand NOL (slot 3, NPC local-controlled) attaque un enemy sans que l'humain touche, `enemy+0x1B8` obtient le **bit 1 (slot humain)** set — pas le bit 3 de NOL. Explication probable : le tag system associe les actions au "local client" plutôt qu'à l'entité spécifique qui attaque. Le tag se propage donc déjà correctement à l'humain.

**Implication majeure** : le patch à `0x8C02B258` n'était PAS la solution. La barrière à l'EXP award n'est pas "le humain n'est pas taggué" — c'est autre chose. Hypothèses restantes :
- L'EXP distributor ne lit pas `+0x1B8`, il lit un autre champ
- Le distributor lit `+0x1B8` mais a une condition secondaire (ex : "dernier attaquant = humain ?") qui échoue
- Le distributor n'est pas appelé du tout dans le chemin "kill local par NPC"

### Expérience breakpoint (aucun BP fire)

Connecté GDB à Flycast (`localhost:3263`), posé 2 BPs :
- `break *0x8C02B258` (add_exp wrapper)
- `break *0x8C1EF0F4` (6x46 sub-type 15 = enemy-dead handler)

Laissé NOL tuer un Booma sans toucher. **Aucun des 2 BPs n'a fire** alors que l'enemy est bien mort (`+0x34 bit 0x800` set dans le dump post-death). Interprétations possibles :

1. **`add_exp` non appelé sur kill NPC** : cohérent avec tous les autres signaux. ✓ confirmé.
2. **Le kill NPC n'emprunte pas le chemin 6x46** : puisque NOL court sur le client local, les dégâts/mort sont appliqués via un path local différent (pas le remote-attack handler).
3. **Alternative : dynarec bypass** : `Dynarec.Enabled = yes` dans `emu.cfg` peut faire que les BP GDB sur code SH-4 sont skipés. Non testé/invalidé formellement.

### Seed de map reproductible trouvée

Via `/tmp/newserv.log` :
```
[Game:15] Using random seed 101305DF from system generator
[Game:15] Using random variations: 00:[0,0],01:[0,0],02:[0,0],03:[0,0],04:[2,0],05:[0,1],06:[0,0],07:[2,1],08:[1,0],09:[0,0],0A:[2,0],0B:[0,0],0C:[0,0],0D:[0,0],0E:[0,0],0F:[5,0]
```

Commande in-game avant création de game (en lobby) : `$rand 101305DF` (cheat flag `OverrideRandomSeed` déjà autorisé via `CheatModeBehavior: OnByDefault`). Permet de reproduire exactement la même map + mêmes spawns pour débug.

### Plans d'action restants (pour reprise ultérieure)

**Plan A (pragmatique, 0 RE)** : accepter la limitation. Test 3 fonctionne, donc macro input Flycast ou autofire léger pour "tagger" chaque enemy en entrant en combat → NPCs finissent → EXP. Pas de patch SH-4 additionnel requis.

**Plan B (RE plus poussée, plusieurs heures)** :
1. Désactiver dynarec dans `emu.cfg` (`Dynarec.Enabled = no`), valider que les BP GDB fonctionnent par un BP sur `0x8C0216F4` (player frame update).
2. Si BP fonctionnent, step through pendant un kill NPC pour localiser le "death handler local" (différent de `0x8C1EF0F4`).
3. Patcher ce handler pour forcer l'appel à `add_exp(local_player, base_exp)` en fin de mort.

**Plan C (server-side, le plus simple à implémenter)** : ajouter `$giveexp <amount>` comme chat command dans `newserv/src/ChatCommands.cc` (~50 lignes). Ne résout pas le problème client-side mais permet à l'utilisateur de s'auto-créditer manuellement après chaque room cleared.

### Fichiers pertinents pour la reprise

- Dumps : `../dumps/pso-ram-npc-tag.bin`, `../dumps/pso-ram-human-plus-npc.bin`, `../dumps/pso-ram-death-no-bp.bin`
- Patch actuel : `../newserv/system/client-functions/ExpShare/ExpShare.2___.patch.s` (validé in-game et mergé dans newserv — commit `dd63bf3`)

## Reprise de session

Pour reprendre ce travail plus tard :

1. **Ouvrir Ghidra** avec le projet `pso-dc-v2.gpr` à la racine du repo (fichier ignoré par git, pas versionné).
2. **Lire ce fichier** pour le contexte complet (approches écartées + prochaines pistes).
3. **Lire** [no-weapon-drop-patch-writeup.md](no-weapon-drop-patch-writeup.md) pour la méthodologie générale (dump, analyse, patch).
4. **Reprendre à** : Plan B étape 1 — désactiver dynarec, valider BP, identifier le local death handler par trace step-by-step.

Si la RAM dump est effacée : elle est sauvée dans Ghidra (`../pso-dc-v2.rep/idata/00/~00000002.db/db.1.gbf`, 17 MB). Si on veut un fichier brut, ré-exporter via `File → Export Program → Binary → ../dumps/pso-ram.bin`.

Si Ghidra est fermé et qu'on veut re-dumper depuis Flycast :
1. Démarrer Flycast avec PSO v2 US
2. Entrer dans un jeu (pas juste au title screen)
3. Lancer GDB : `gdb-multiarch` → `set arch sh4` → `set endian little` → `target remote localhost:3263`
4. Dumper : `dump binary memory dumps/pso-ram.bin 0x8C000000 0x8D000000` (depuis la racine du repo)

## Références

- **Setup Flycast GDB** : [dc-dreampi-setup.md](dc-dreampi-setup.md) (port 3263 configuré via `~/.config/flycast/emu.cfg`)
- **Méthodologie de patching** : [no-weapon-drop-patch-writeup.md](no-weapon-drop-patch-writeup.md) (exemple complet end-to-end)
- **newserv patch format** : `../newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s`
- **SH-4 assembly reference** : Renesas SH-4 Instruction Set Manual

## 2026-04-19 (suite) — Session runtime GDB, distributor trouvé

### Workaround dynarec validé

Flycast avec `Dynarec.Enabled = yes` bypass les BP GDB instruction (le JIT ne ré-invalide pas les blocs cache au write du BP). **Workaround** : après connexion GDB, envoyer `Ctrl+C` — le stub désactive automatiquement le dynarec pour la suite. Pas besoin de modifier la config. Confirmé par analyse source `flycast/core/debug/debug_agent.h:250` (`insertMatchpoint` + l'effet de l'interrupt) et par test pratique (BP sur `0x8C0216F4` fire immédiatement après Ctrl+C + continue).

Note : watchpoints (`watch *addr`) **non implémentés** dans le stub Flycast (renvoient string vide). Uniquement BPs instruction + single-step.

### Étape 2 — `add_exp` confirmé appelé sur kill solo humain

BP sur `0x8C02B258` fire au kill Booma solo (sans NPC). Registres au break :

```
r4  = 0x8CFB7150  ← humain (this)
r5  = 5           ← delta EXP (base_exp Booma en Normal)
r12 = 0x8CFC32D0  ← enemy tué (heap)
r14 = 0x8CFB7150  ← this (again)
pr  = 0x8C012954  ← caller return address
```

**Caller direct (0x8C012946-54)** :

```asm
0x8C012946: mov r14, r4              ; r4 = this = humain
0x8C012948: mov.l @(0x18, r4), r0    ; r0 = vtable ptr
0x8C01294A: mov #0x44, r2            ; r2 = offset vtable slot 17
0x8C01294C: add r0, r2               ; r2 = vtable + 0x44
0x8C01294E: mov.l @r2, r0            ; r0 = vtable[17] = 0x8C02B258 (add_exp)
0x8C012950: jsr @r0
0x8C012952: mov r13, r5              ; r5 = delta (delay slot)
0x8C012954: <-- PR points here
```

Pattern `mov #0x44, r2; add r0, r2; mov.l @r2, r0` utilise r2 comme registre intermédiaire. Explique pourquoi notre scan statique (qui cherchait `mov.l @(disp, rVT), rFn` ou `mov #0x44, r0; mov.l @(r0, rVT), rFn`) n'avait trouvé aucun caller — il faut chercher ce pattern-là.

### 🎯 Fonction EXP distributor identifiée à `0x8C01288C`

Analyse statique du caller parent (code before 0x8C012946) :

```asm
0x8C01288C: mov r4, r12              ; ENTRY : r12 = enemy ptr (arg)
0x8C01288E: sts.l pr, @-r15
0x8C012890-2: r1 = *(u16)(enemy + 0x306)  ; entity id du killer
0x8C012894-A: jsr FUN_0x8C021EF8(r4=id)   ; get_player_by_id
0x8C01289C: r14 = r0                      ; player ptr ou null
0x8C01289E-A0: BAIL #1 si r14 == null   → bt 0x8C012980 (RTS)
0x8C0128A2: r1 = *(player + 0x34)         ; player flags
0x8C0128A4-6: r1 &= 0x800
0x8C0128A8-AA: BAIL #2 si bit 0x800 cleared → bf 0x8C012980
0x8C0128AE-B6: BAIL #3 si *(player + 0x37C) != *(enemy + 0x1B6)
... branches intermédiaires, calls vers 0x8C244718, 0x8C02BC00, 0x8C04ACCC (=SUB_EXP raw) ...
0x8C012918-44: 3 gates conditionnels sur globals :
  - *0x8C2EE530 != 0 (skip branch)
  - *0x8C527F40 != 0 + r11 != 0 (skip branch)
  - *0x8C4ED300 != 0 (skip branch)
0x8C012946: SUCCÈS → appelle add_exp via vtable[0x44]
0x8C012950: jsr add_exp
```

### Étape 3 confirmée en partie — fonction fire aussi sur kill NPC

BP sur `0x8C01288C` fire sur **kill par NOL seule** (user n'a pas touché). Registres :

```
r4  = 0x8CFC6DD0  ← enemy tué
r14 = 0x8CFC6DD0  ← same (arg passé)
r12 = 0xFFFFFFFE  ← -2 (sentinel, sera overwritten par instr suivante)
r11 = 0xFFFFFFFD  ← -3 (sentinel)
pr  = 0x8C012A00  ← caller return address (code parent qui trigger le distributor)
```

**Confirmation** : la fonction distributor `0x8C01288C` est bien invoquée sur kill NPC. Le blocage est donc quelque part entre l'entrée et le `jsr add_exp` à `0x8C012950` — un des 3 bail-outs (null check, bit 0x800, id compare) ou un des 3 gates globaux.

### pr = 0x8C012A00 — caller parent pertinent

Cette adresse pointe après le `jsr 0x8C01288C` du code qui DÉTECTE la mort et trigger la distribution EXP. À analyser statiquement pour comprendre le trigger local (différent de 6x46 qui est remote).

### Résultat expérience : BAIL 1 confirmé

BP sur `0x8C0128A0` fire sur kill NPC (ASH, `$npc 9`). Registres :
- r0 = 0, r1 = 0xFFFF, r4 = 0xFFFF, r14 = 0, pc = 0x8C0128A0, pr = 0x8C01289C

`enemy+0x306 = 0xFFFF` (sentinel "aucun attacker humain"), `get_player_by_id(0xFFFF)` renvoie immédiatement null (early return à `0x8C021EFC`), donc `r14 = null` → bail out.

## Patch ExpShare v2 écrit

Le patch v1 (28 bytes à `0x8C02B258`) était inefficace (add_exp n'est jamais appelé en kill NPC). **Remplacé par v2** qui patch directement le bail-out du distributor.

### Stratégie

Utiliser `WriteCodeBlocksDC` pour écrire 2 blocs :

**Block 1 — overwrite épilogue du distributor à `0x8C012980` (12 bytes)** :
- Original : séquence `lds.l @r15+, pr ; mov.l @r15+, r11/12/13 ; rts ; mov.l @r15+, r14` (6 instructions + pas de literal).
- Remplacement : `mov.l @(pc+4), r0 ; jmp @r0 ; nop ; nop ; .data 0x8C296BA0` (3 instructions + 4 bytes literal = 12 bytes exact).
- Tout bail (1, 2, 3, normal exit) passe désormais par notre trampoline au lieu de l'epilogue.

**Block 2 — trampoline à `0x8C296BA0` (44 bytes)** :
```asm
tst r14, r14              ; 2EE8
bt fix_null               ; 8905 (→ 0x8C296BB0)
; si r14 != 0 : epilogue original
lds.l @r15+, pr           ; 4F26
mov.l @r15+, r11          ; 6BF6
mov.l @r15+, r12          ; 6CF6
mov.l @r15+, r13          ; 6DF6
rts                        ; 000B
mov.l @r15+, r14          ; 6EF6
fix_null:
; si r14 == 0 : charger humain et resume
mov.l @(pc+0xC), r0       ; D003 → r0 = &local_slot (0x8C428D48)
mov.l @r0, r0              ; 6002 → r0 = local_slot
shll2 r0                   ; 4008 → r0 *= 4
mov.l @(pc+0xC), r1       ; D103 → r1 = &player_array (0x8C42D92C)
mov.l @(r0, r1), r14      ; 0E1E → r14 = player_array[local_slot]
mov.l @(pc+0xC), r0       ; D003 → r0 = resume addr (0x8C0128A2)
jmp @r0                    ; 402B
nop                        ; 0009 (delay slot)
.data 0x8C428D48
.data 0x8C42D92C
.data 0x8C0128A2
```

### Zone trampoline : `0x8C296BA0` — justification

Région de padding entre deux tables Shift-JIS de strings :
- Avant 0x8C296BA0 : strings Shift-JIS (0xD0-0xEF bytes typiques pour hiragana/katakana)
- `0x8C296BA0` → zéros pendant 0x2AD4 bytes (~10KB)
- Après 0x8C299674 : autre bloc de texte

Zone vérifiée stable dans 3 dumps pris à des moments différents (avant game, pendant game avec enemies, post-kill). Pas de collision avec les autres patches actifs (NoWeaponDrop à 0x8C02BBA0, ItemLossPrevention à 0x8C028xxx/0x8C16xxx/0x8C18xxx, UltimateMapFix à 0x8C008xxx/0x8C32xxx, etc.).

### Risques connus (à tester)

1. **BAIL 2 (bit 0x800 sur human->+0x34)** : le dump courant montre bit 0x800 = 0 sur humain, mais c'est peut-être un état transient set uniquement au moment du kill. Si Test 1 (kill humain) fonctionne, le bit est set à ce moment. Notre redirection doit donc passer BAIL 2 aussi.

2. **BAIL 3 (comparaison `*(*0x8C45C904) == humain+0x37C`)** : même logique, ça passe en Test 1 donc devrait passer avec humain redirection.

3. **Effets de bord du skip des IF branches 0x8C0128B8-0x8C012906** : ces blocs exécutent entre BAIL 3 et SUCCESS, ils pourraient modifier l'état jeu (animations, sons). En Test 1 ils tournent ; en Test 2 post-fix, ils tournent aussi (même chemin complet). Pas de problème attendu.

### Fichier patch

`../newserv/system/client-functions/ExpShare/ExpShare.2___.patch.s` — réécrit complètement. Compile sans erreur via `./build/newserv` ("Compiling client functions" succeeds).

### Tests validés in-game ✅ (2026-04-19)

Les 3 tests passent :
1. **Test 1 (régression)** ✓ : solo humain kill un Booma → EXP normal.
2. **Test 2 (le fix principal)** ✓ : `$npc 9` (ASH), ASH kill seul sans que l'humain touche → **EXP bien attribué au humain**.
3. **Test 3 (régression)** ✓ : humain tag + NPC finit → EXP normal.

Aucun crash, aucun comportement aberrant. Les risques hypothétiques (BAIL 2 sur bit 0x800, BAIL 3 sur id compare) **ne se matérialisent pas** en pratique — ces flags/identifiants sont apparemment set sur le humain à tout moment où le distributor tourne.

### Patch ExpShare v2 — Status : **validé in-game**

`../newserv/system/client-functions/ExpShare/ExpShare.2___.patch.s` peut désormais être ajouté à `AutoPatches` dans `system/config.json` pour activation automatique (avec `NoWeaponDrop` et `ItemLossPrevention`). Note : à ne **pas** activer si multi-player (tous les EXP seraient redirigés vers le humain local).

### Investigation complémentaire : bounds du heap PSO v2 DC

Pour confirmer formellement que la zone trampoline `0x8C296BA0` est safe (pas dans le heap dynamique) :

- **malloc9** à `0x8C379C6A`, **free9** à `0x8C379D38`
- Heap bounds stockés dans les globals :
  - `*0x8C578230` = `0x8C5DDC20` (base/cursor)
  - `*0x8C578234` = `0x00A223E0` = ~10.1 MB (taille)
  - `*0x8C578238` = `0x8C5DDC20` (base fixe)
- **Heap range** : `0x8C5DDC20 - 0x8D000000` (fin RAM Dreamcast)
- **Notre trampoline** à `0x8C296BA0` est **3.3 MB en dessous du heap** → dans la zone statique du binaire → inaccessible à malloc9.

Valeurs identiques dans 3 dumps RAM pris à des moments différents → heap size fixe allouée au startup.

Documentation complète dans **`pso-v2-memory-layout.md`** (crée lors de cette session, référence globale pour futurs patches).
