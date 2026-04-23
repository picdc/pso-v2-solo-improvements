# PSO v2 DC — `$npc` pendant les quêtes

_Dernière mise à jour : 2026-04-23_

## Contexte

La commande `$npc <type>` ([pso-v2-npc-reference.md](pso-v2-npc-reference.md)) permet de spawner un NPC compagnon dans un slot 1-3 en freeplay. Par défaut le NPC disparaît dès qu'une quête démarre : le client PSO **purge ses entités** au quest-load (comportement gravé dans le binaire client, pas un choix serveur).

Objectif : permettre d'avoir des NPCs qui participent à une quête (combat, follow-through dans les zones).

## Approche v1 (abandonnée) : auto-respawn après quest barrier

Principe : dès que la quête est chargée côté client, renvoyer un `6x69` pour chaque NPC que le serveur avait trackés avant la quête, afin de les recréer au même slot.

Implémentation testée :
- Helper `respawn_npcs_for_quest(lobby)` dans `../newserv/src/SendCommands.cc`, dispatché en coroutine détachée depuis `on_quest_loaded` (qui couvre les deux paths : barrière V3+ et path immédiat V1/V2).
- Scanner le script de quête via `extract_npc_spawn_slots` pour identifier les slots que la quête va elle-même réclamer et ne pas réinjecter un `$npc` NPC dessus.

**Résultat** : testé sur "Retrieve LOST SWORD" DC V2 — les NPCs ne réapparaissaient pas. Raison exacte non identifiée (possible timing / état interne client). Approche écartée au profit de v2 qui est plus simple et plus debuggable.

## Approche v2 (retenue) : autoriser `$npc` pendant la quête

Principe : ne rien automatiser. L'utilisateur tape `$npc <type>` **pendant** la quête (sur n'importe quel étage) quand il veut son compagnon. Le serveur :
1. Accepte la commande (les préconditions `QUEST_IN_PROGRESS` et `floor != 0` sont supprimées).
2. Scanne le bin de la quête en cours pour savoir quels slots la quête va réclamer elle-même.
3. Refuse un slot explicite conflictant ("$C4Slot reserved\nby the quest") ou l'évite en auto-assign.

Avantage : visible, debuggable, pas de magie de timing.
Inconvénient : l'utilisateur doit retaper `$npc` à chaque quête (pas persistant entre quêtes).

## Implémentation (commit `d6b5ce1`)

Tous les chemins sont relatifs à la racine du repo.

### `newserv/src/Lobby.hh:131`
```cpp
// NPC type per slot (0..63 = NPC template index, -1 = slot free of $npc NPC).
std::array<int8_t, 4> npc_types = {-1, -1, -1, -1};
```
Rename `npc_slots` (bitmask u8) → `npc_types` (type par slot).

### `newserv/src/ChatCommands.cc:3213-3348`
- Suppression des préconditions `QUEST_IN_PROGRESS` et `floor != 0` dans `cc_npc` et `cc_npcs`.
- Ajout du helper statique `get_quest_claimed_npc_slots(lobby, client)` qui encapsule le scan du bin de quête.
- `$npc <type> [slot]` :
  - Slot explicite : refuse si occupé OU si réservé par la quête.
  - Auto : itère 3→0, saute slots occupés ET slots réservés par la quête.
- `$npcs` : même logique pour la liste préférée.

### `newserv/src/QuestScript.hh` + `newserv/src/QuestScript.cc:5638+`
```cpp
std::optional<std::set<uint8_t>> extract_npc_spawn_slots(
    const void* bin_data, size_t bin_size, Version version);
```
Désassemble le script via `disassemble_quest_script`, scanne les opcodes NPC-spawn :

| Opcode | Nom | Encodage slot |
|---|---|---|
| 0x60 | `npc_crt` | premier immédiat |
| 0x66 | `npc_crp` | dernier registre du set (regs[5]) |
| 0x7B | `npc_crtpk` | premier immédiat |
| 0x7C | `npc_crppk` | dernier registre (regs[6]) |
| 0x7D | `npc_crptalk` | dernier registre (regs[5]) |
| 0x7F | `npc_crp_id` | dernier registre (regs[6]) |
| 0xCE | `npc_crptalk_id` | dernier registre (regs[6]) |

Pour les opcodes reg-set, la fonction remonte jusqu'à 30 lignes en arrière pour trouver le `leti rN, imm` qui a chargé le slot dans ce registre.

Retourne :
- `set<uint8_t>` des slots réclamés (possiblement vide) — cas nominal.
- `nullopt` si un slot est dynamique (pas de `leti` littéral trouvé) → les callers décident quoi faire (ChatCommands log et autorise).

## Comportement observé

Testé in-game sur **Retrieve Lost HEAT SWORD** (DC V2) avec 3 `$npc` en cours de quête : NPCs apparaissent, follow, combattent. Aucun glitch, aucun crash.

Scope :
- **DC V2 solo uniquement** (match des préconditions existantes de `$npc` : single-player, non-BATTLE/CHALLENGE).
- Pas testé sur DC V1, PC V2, GC V3, BB V4 — les callers/clients peuvent avoir des paths différents.

## Piège rencontré : ABI mismatch sur changement de struct layout

Le patch initial était testé avec un build incrémental (`cmake --build build`) après le rename `npc_slots` → `npc_types`. Le binaire produit **faisait boucler infiniment le client** sur le loading de quête, même sans jamais utiliser `$npc`.

Cause : CMake n'a pas recompilé **toutes** les translation units qui incluaient `Lobby.hh` — certains `.o` gardaient l'ancien layout du struct. Le linker ne détecte pas ce genre de mismatch (pas de diagnostic ODR). Au runtime, certains accès à des champs **après** `npc_types` dans `Lobby` (`drop_mode`, `item_creator`, etc.) lisaient à des offsets décalés → état corrompu.

**Fix** : toujours `rm -rf build && cmake -B build -S . && cmake --build build` quand on change le layout d'une struct header-exposée. Vérifié par bisect étape-par-étape après ce reset.

Cette règle est aussi sauvegardée comme feedback auto-memory pour les futures sessions Claude Code.

## Limitations connues / pistes futures

- **Fallback `nullopt`** : quand le scan retourne `nullopt` (slot dynamique), le serveur autorise quand même. Dans la pratique les quêtes PSO v2 DC utilisent presque toujours des slots littéraux (`leti rN, 0x03`), donc le fallback est rarement hit — mais à tester si on ajoute des quêtes personnalisées.
- **NPCs et quest NPCs partagent la même représentation côté client** (6x69 create_follower). Rien n'empêcherait un `$npc` d'écraser un NPC de quête si les deux sont créés sur le même slot dans un ordre inattendu — le filtre proactif qu'on fait est donc préventif, pas défensif.
- **Pas d'auto-persistence entre quêtes** : l'utilisateur retape `$npc` à chaque fois. On pourrait stocker `npc_types` dans la session et réinjecter automatiquement, mais l'approche v1 a montré que le timing est fragile.
