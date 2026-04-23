# PSO v2 Dreamcast — Recherche technique pour mod solo

## Table des matières

1. [Objectif du projet](#objectif-du-projet)
2. [Architecture réseau de PSO](#architecture-réseau-de-pso)
3. [Mécaniques de mort et pénalités](#mécaniques-de-mort-et-pénalités)
4. [NPCs compagnons — Mécanisme technique](#npcs-compagnons--mécanisme-technique)
5. [Sylverant — Implémentation existante](#sylverant--implémentation-existante)
6. [newserv — État actuel et potentiel](#newserv--état-actuel-et-potentiel)
7. [Patches client — Catalogue et faisabilité](#patches-client--catalogue-et-faisabilité)
8. [Système de loot / drop tables](#système-de-loot--drop-tables)
9. [Protocole PSO — Paquets pertinents](#protocole-pso--paquets-pertinents)
10. [Comparaison des approches](#comparaison-des-approches)
11. [Ressources et liens](#ressources-et-liens)

---

## Objectif du projet

Rendre PSO v2 Dreamcast viable en jeu purement solo :

- **Loot tables par classe** : chaque Section ID donne les drops d'une classe (Hunter, Ranger, Force), permettant à un joueur solo d'obtenir tous les items intéressants pour sa classe
- **Taux de drop améliorés** : réduire le grind pour un joueur seul
- **NPCs compagnons en freeplay** : compenser la difficulté accrue des maps online (plus de monstres que le mode offline)

Deux approches possibles :
1. Modifier les fichiers du GD-ROM (édition binaire des tables)
2. Utiliser un serveur privé (newserv) avec tables modifiées + NPCs

---

## Architecture réseau de PSO

### Client-serveur : qui fait quoi

PSO utilise une architecture **fortement côté client** :

| Responsabilité | Client | Serveur |
|----------------|--------|---------|
| IA des monstres | ✅ Calculée localement | ❌ |
| IA des NPCs compagnons | ✅ Calculée localement | ❌ |
| Pathfinding | ✅ | ❌ |
| Combat (dégâts, collisions) | ✅ | ❌ |
| Génération des drops | ❌ | ✅ (serveur décide quoi dropper) |
| Synchronisation joueurs | Envoie sa position | Broadcast aux autres |
| Spawn des entités | Reçoit l'ordre | Envoie l'ordre de spawn |
| Sauvegarde personnage | ✅ (VMU/memory card) | ❌ (sauf Blue Burst) |

**Implication clé** : le serveur n'a pas besoin de simuler l'IA des NPCs. Il envoie un paquet de spawn, et le client gère tout le reste.

### Versions du protocole

- **DC v1** : protocole de base
- **DC v2** : extensions mineures, compatible v1
- **GC** : extensions supplémentaires
- **Xbox** : similaire GC
- **Blue Burst (PC)** : sauvegarde serveur, extensions significatives

newserv gère toutes ces versions. Pour notre projet, on cible DC v2.

---

## Mécaniques de mort et pénalités

### Pénalité de mort standard (DC v1/v2)

Quand un personnage meurt sans Scape Doll :
1. L'**arme équipée** tombe au sol à la position de la mort
2. Les **meseta** tombent au sol
3. Le personnage reste mort sur place
4. En multijoueur, les coéquipiers peuvent ramasser l'arme (source de griefing historique)
5. En solo → échec de quête ou retour Pioneer 2

### Scape Doll

La Scape Doll est un item consommable qui :
- Résurrection automatique sur place avec HP/TP pleins
- L'arme ne tombe **pas**
- Le boss/combat continue (pas de reset)
- La Scape Doll est consommée et disparaît de l'inventaire

### Comportement lors des boss fights

#### Avec Scape Doll
- Résurrection immédiate dans l'arène
- Le boss **conserve ses HP actuels** (pas de reset)
- Le combat continue normalement

#### Sans Scape Doll — en solo
1. L'arme et les meseta tombent au sol dans l'arène du boss
2. Le personnage meurt → **échec de la quête**
3. Retour à Pioneer 2
4. **L'arène du boss est perdue** — impossible d'y retourner pour récupérer l'arme
5. **L'arme est perdue définitivement**
6. Si on relance la quête, le boss **reset à 100% HP**

**C'est le pire scénario pour un joueur solo** : mourir contre un boss sans Scape Doll = perdre son arme + recommencer le boss de zéro. C'est pour cette raison qu'Aleron Ives a spécifiquement désactivé le weapon drop sur la quête Hopkins #4 (Dark Falz).

#### Sans Scape Doll — en multijoueur
- Les coéquipiers vivants peuvent continuer le combat
- Un coéquipier peut ramasser l'arme tombée (griefing possible)
- La stratégie classique : placer un Telepipe avant le portail du boss pour pouvoir revenir

### Opcodes de quête pour le weapon drop

newserv documente deux opcodes dans `src/QuestScript.cc` :

| Opcode | Nom | Effet | Commande réseau | Versions |
|--------|-----|-------|-----------------|----------|
| **F80E** | `disable_weapon_drop` | Désactive le drop d'arme à la mort | envoie 6x81 au client | V2-V4 |
| **F80F** | `enable_weapon_drop` | Réactive le drop d'arme à la mort | envoie 6x82 au client | V2-V4 |

Ces opcodes :
- Prennent un `CLIENT_ID` en paramètre (quel joueur est affecté)
- Fonctionnent via des commandes réseau (le serveur dit au client de désactiver la mécanique)
- Sont supportés sur DC v2, PC, GC, Xbox
- Prouvent que le client PSO a un **flag natif** pour désactiver le weapon drop

**Implication pour le projet** : il suffit d'ajouter `disable_weapon_drop` au début de chaque quête custom pour protéger le joueur solo.

### Correspondance vérifiée : 6x69 (NPC spawn) — newserv vs Sylverant

Code Sylverant (`ship_server/src/commands.c:1846-1857`) comparé avec `G_NPCControl_6x69` de newserv :

```
Offset  Sylverant (raw bytes)       newserv (struct)              Valeur
0x00    0x69 (subcommand)           header.subcommand             0x69
0x01    0x03 (size)                 header.size                   0x03
0x02    0x01 (flag1)                header.unused (low)           ⚠️ 0x01 (pas 0x00)
0x03    0x01 (flag2)                header.unused (high)          ⚠️ 0x01 (pas 0x00)
0x04    follow (client à suivre)    param1 (low)                  ⚠️ = lobby_client_id du joueur
0x05    0x00                        param1 (high)                 0x00
0x06    client_id (slot NPC)        param2 (low)                  1-3
0x07    0x00                        param2 (high)                 0x00
0x08    0x00                        command (low)                 0 = create follower
0x09    0x00                        command (high)                0x00
0x0A    npcnum (0-63)               param3 (low)                  template index
0x0B    0x00                        param3 (high)                 0x00
```

**Divergences critiques** :
- `header.unused` : newserv initialise à 0x0000, mais Sylverant met **0x0101** — ces flags sont nécessaires
- `param1` : newserv documente "state" pour la commande 0, mais c'est en réalité le **follow ID** (quel joueur le NPC suit)
- Le commentaire newserv mentionne "player to follow" uniquement pour la commande 2, mais Sylverant l'utilise avec la commande 0

### Détails techniques de 6x81 / 6x82 (vérifiés dans le code source)

#### Structure du paquet (newserv `CommandFormats.hh:5029-5039`)

```cpp
// 6x81: Disable drop weapon on death (protected on GC NTE/V3/V4)
struct G_DisableDropWeaponOnDeath_6x81 {
  G_ClientIDHeader header;  // 4 bytes: subcommand(0x81) + size(0x01) + client_id
} __packed_ws__(G_DisableDropWeaponOnDeath_6x81, 4);

// 6x82: Enable drop weapon on death (protected on GC NTE/V3/V4)
struct G_EnableDropWeaponOnDeath_6x82 {
  G_ClientIDHeader header;  // 4 bytes: subcommand(0x82) + size(0x01) + client_id
} __packed_ws__(G_EnableDropWeaponOnDeath_6x82, 4);

// G_ClientIDHeader = { uint8_t subcommand, uint8_t size, le_uint16_t client_id }
```

Le paquet complet (encapsulé dans un 0x60/0x62) fait donc :
```
Offset  Size  Valeur     Description
0x00    1     0x60       Type de paquet (game command broadcast)
0x01    1     0x00       Flags
0x02    2     0x0008     Longueur totale (8 bytes, header DC)
0x04    1     0x81       Sous-commande (disable weapon drop)
0x05    1     0x01       Taille (1 × 4 bytes)
0x06    2     client_id  ID du joueur affecté (0-3, little-endian)
```

#### Traitement côté serveur (newserv `ReceiveSubcommands.cc:5611-5612`)

```cpp
/* 6x81 */ {NONE, NONE, 0x81, on_forward_check_game},
/* 6x82 */ {NONE, NONE, 0x82, on_forward_check_game},
```

Le handler `on_forward_check_game` est minimal :
```cpp
static asio::awaitable<void> on_forward_check_game(shared_ptr<Client> c, SubcommandMessage& msg) {
  auto l = c->require_lobby();
  if (l->is_game()) {
    forward_subcommand(c, msg);  // Broadcast à tous les clients du jeu
  }
  co_return;
}
```

**Le serveur ne fait que relayer le paquet** — aucune logique spéciale, aucune vérification de contexte (quête ou non). Il forward si le client est dans un game (pas un lobby).

#### Exécution de l'opcode F80E côté client

L'opcode F80E n'a **pas de handler côté serveur** (`case 0xF80E` n'existe pas dans `QuestScript.cc`). Le moteur de script du **client PSO** exécute l'opcode localement :
1. Le client lit l'opcode F80E dans le script de quête
2. Il change un flag interne pour désactiver le weapon drop
3. Il envoie la sous-commande 6x81 aux autres joueurs via le serveur
4. Les autres clients reçoivent 6x81 et désactivent aussi le weapon drop pour ce joueur

#### Handlers côté client (vérifiés dans `notes/handler-tables.txt`)

6x81 est géré par **toutes les versions sauf DC v1 et les premières DC** :

| Version | Adresse du handler | Supporté |
|---------|-------------------|----------|
| DC NTE, DC 11/2000, DC 01/2001 | ---------- | ❌ |
| DC v1 JP, DC v1 USA | ---------- | ❌ |
| **DC 08/2001 (= DC v2)** | **8C02BA5C** | ✅ |
| **DC v2 USA** | **8C02BA5C** | ✅ |
| PC NTE | 004CF9F0 | ✅ |
| PC Common / Final | 0057CC50 / 0057BAC0 | ✅ |
| GC (toutes) | 80205F84+ | ✅ |
| Xbox (toutes) | 002018F0+ | ✅ |
| BB (toutes) | 006CE280+ | ✅ |

**Découverte clé** : DC v2 supporte 6x81 à l'adresse `8C02BA5C`. DC v1 ne le supporte PAS.

#### Quêtes newserv utilisant déjà F80E (disable_weapon_drop)

**20 quêtes DC** utilisent déjà l'opcode F80E :
- Challenge : c88107, c8817
- Download : q051, q070, q072, q078
- Government : q151, q157, q158, q161
- Retrieval : q061, q119, q138
- Shops : q254
- VR : q080, q118

Plus de **100 quêtes au total** (toutes versions confondues) — c'est un opcode largement utilisé et éprouvé.

#### Implication pour l'approche 1b (envoi de 6x81 en freeplay)

Puisque :
1. Le handler client existe à l'adresse `8C02BA5C` dans DC v2
2. Le serveur ne fait que relayer (`on_forward_check_game` = simple forward)
3. Le handler ne vérifie que `l->is_game()` (pas de vérification "en quête")

**Il est très probable que l'envoi de 6x81 par le serveur fonctionne en freeplay**, car :
- Le client a le handler câblé indépendamment du contexte de quête
- Le serveur forward sans condition autre que "être dans un game"
- Le flag côté client est probablement un simple booléen

**C'est à confirmer par un test**, mais l'architecture est très favorable.

### Sources

- PSO-World Forum : discussion sur le weapon drop à la mort
- Pioneer 2 : discussion sur la death penalty
- PSO Palace Forum : https://psopalace.forumotion.com/t45-death-penalty
- GameFAQs : PSO Ver.2 Guide
- Phantasy Star Wiki : Scape Doll

---

## NPCs compagnons — Mécanisme technique

### Fonctionnement en mode offline

En mode offline ("One Person"), PSO permet d'avoir des NPCs dans l'équipe lors de certaines quêtes. Ces NPCs :

- Sont définis dans les scripts de quêtes
- Utilisent l'IA intégrée au moteur du jeu client
- Suivent le joueur et combattent automatiquement
- Occupent des slots joueur (1-3, le joueur est en slot 0)

### Fonctionnement en mode online (via serveur)

Le même code d'IA existe dans le client même en mode online. Il suffit de le déclencher via le bon paquet réseau. C'est ce que Sylverant a découvert et implémenté.

**Le paquet de spawn NPC** (sous-commande 0x69) active le code d'IA côté client, qui prend alors le contrôle du NPC exactement comme en mode offline.

### Comportement des NPCs

- **Rôle** : principalement des "tanks" — ils absorbent les dégâts
- **Combat** : attaquent les ennemis mais avec une efficacité limitée
- **Soins** : capacités de soin minimales
- **Suivi** : suivent le joueur désigné par le paramètre `follow`
- **Efficacité** : "far from being as effective as other players could be" — utiles mais pas un remplacement complet de vrais joueurs

### Types de NPCs disponibles

Les types 0-63 sont supportés. Ils correspondent aux différents PNJs du jeu (personnages de quêtes, etc.). La liste exacte des types et leurs correspondances visuelles/stats nécessite des tests ou la consultation de la documentation Sylverant.

### Limitations connues

- Maximum 3 NPCs (le joueur occupe le slot 0, NPCs en slots 1-3)
- Le spawn doit se faire depuis **Pioneer 2** (zone de départ, area 0)
- La partie est verrouillée en mode solo quand des NPCs sont présents
- Pas de personnalisation de l'équipement ou du niveau des NPCs
- Ne fonctionne pas en mode Battle, Challenge, ou pendant des quêtes

---

## Sylverant — Implémentation existante

### Informations générales

- **Repo** : https://github.com/Sylverant/ship_server
- **Langage** : C (97.1% du codebase)
- **Licence** : AGPL-3.0
- **Structure** : `doc/`, `l10n/`, `m4/`, `src/`
- **Documentation protocole** : https://sylverant.net/wiki/

### Commande `/npc`

**Syntaxe** : `/npc <type>,<slot>,<follow>`

| Paramètre | Description | Valeurs |
|-----------|-------------|---------|
| `type` | Type de NPC à spawner | 0-63 |
| `slot` | Slot joueur pour le NPC | 0=rouge, 1=vert, 2=jaune, 3=bleu |
| `follow` | ID du client à suivre | 0-3 (défaut : le joueur qui lance la commande) |

### Validations côté serveur

Avant de spawner un NPC, Sylverant vérifie :

1. `l->num_clients != 1` → le joueur doit être seul
2. `c->cur_area != 0` → doit être sur Pioneer 2
3. Le slot cible ne doit pas être occupé
4. Pas en lobby Battle/Challenge/Quest
5. Le `follow` doit correspondre à un client connecté

### Construction du paquet (code Sylverant)

```c
p->hdr.dc.pkt_type = GAME_COMMAND0_TYPE;  // 0x60
p->hdr.dc.pkt_len = LE16(0x0010);         // 16 bytes
p->type = SUBCMD_SPAWN_NPC;                // 0x69
p->size = 0x03;

tmp[6] = 0x01;       // Flag 1
tmp[7] = 0x01;       // Flag 2
tmp[8] = follow;     // Client ID à suivre
tmp[10] = client_id; // Slot du NPC
tmp[14] = npcnum;    // Type de NPC
```

### Envoi du paquet

```c
send_pkt_dc(c, (dc_pkt_hdr_t *)p);   // Envoi au joueur
subcmd_handle_bcast(c, p);             // Broadcast au lobby
```

En mode solo, seul le joueur reçoit le paquet (pas d'autres clients).

### Flags de lobby

Après le spawn, Sylverant marque le lobby avec :
- `LOBBY_FLAG_SINGLEPLAYER` — empêche d'autres joueurs de rejoindre
- `LOBBY_FLAG_HAS_NPC` — indique la présence de NPCs

---

## newserv — État actuel et potentiel

### Informations générales

- **Repo** : https://github.com/fuzziqersoftware/newserv
- **Auteur** : Martin Michelsen (fuzziqersoftware)
- **Langage** : C++
- **Réécriture** : depuis octobre 2018
- **Versions supportées** : DC v1/v2, PC, GC, Xbox, Blue Burst
- **Fonctionnalités** : serveur de jeu, proxy, outils de reverse-engineering
- **Build** : CMake, C++23, dépendances custom (phosg, resource_dasm)
- **Docker** : Dockerfile multi-stage inclus (Ubuntu 24.04)

### API HTTP intégrée

newserv inclut un serveur HTTP privé pour l'administration et le monitoring. Activé via `"HTTPListen": [8080]` dans `config.json`.

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `GET /` | GET | Version du serveur (JSON) — utilisable comme healthcheck |
| `POST /y/shell-exec` | POST | Exécute une commande shell (body JSON : `{"command": "..."}`) |
| `GET /y/clients` | GET | Liste complète des clients connectés avec inventaire, stats, position |
| `GET /y/rare-drops/stream` | WebSocket | Stream temps réel des rare drops |

**Exemple healthcheck** :
```bash
curl -sf http://localhost:8080/
# → {"ServerType":"newserv","BuildTime":1234567890,"BuildTimeStr":"...","Revision":"abc123"}
```

**Exemple exécution de commande** :
```bash
curl -X POST http://localhost:8080/y/shell-exec \
  -H "Content-Type: application/json" \
  -d '{"command": "help"}'
```

### Support NPC actuel

**newserv n'a PAS de commande NPC** pour le freeplay. Les fonctionnalités liées aux NPCs sont :

- **Skins NPC** (`%sedit NPC`) : change l'apparence du joueur en NPC (PSOBB uniquement) — Ninja, Rico, Sonic, Knuckles, Flowen, Elly
- **COM Episode 3** : adversaires contrôlés par ordinateur pour les combats de cartes — spécifique à Ep3, pas utilisable en jeu normal
- **NPCs de quêtes** : les quêtes peuvent inclure des entités NPC via leurs scripts, mais ce sont des NPCs scriptés, pas des compagnons

### Architecture pertinente pour l'ajout de NPCs

#### Gestion des lobbies (`src/Lobby.hh`, `src/Lobby.cc`)
- 12 slots clients par lobby
- Gestion via `std::shared_ptr<Client>`
- Système de flags extensible

#### Système de commandes (`src/ReceiveCommands.cc`)
- Pattern handler : `on_COMMAND(shared_ptr<Client> c, Channel::Message& msg)`
- Validation de taille : `check_size_t<CommandStructType>(msg.data)`
- Les commandes chat (`$command`) sont parsées et dispatchées

#### Envoi de paquets (`src/SendCommands.cc/hh`)
- Fonctions multi-dispatch :
  - `send_*_to_client()` — un seul client
  - `send_*_to_channel()` — même serveur
  - `send_*_to_lobby()` — tout le jeu
  - `send_*_to_server()` — toutes les instances

#### Gestion des entités (`src/Map.hh`)
- Hiérarchie : `MapFile` → `SuperMap` → `MapState`
- Types d'entités : `ObjectState`, `EnemyState`, `EventState`
- Flags de visibilité et cycle de vie par entité

#### IPStackSimulator (`src/IPStackSimulator.hh`)
- Simulateur de pile réseau complet
- Permet de créer des clients virtuels (`IPSSClient`) via `IPSSChannel`
- Les clients simulés sont traités comme des vrais par le reste du serveur
- Non nécessaire pour les NPCs (l'IA est côté client), mais démontre la maturité de l'architecture

#### Injection d'état artificiel (`src/ReceiveCommands.cc`)
- `send_game_item_state()`, `send_game_object_state()`, `send_game_enemy_state()`, `send_game_player_state()`
- Flag `SHOULD_SEND_ARTIFICIAL_ITEM_STATE`
- Le serveur peut déjà générer des états de jeu fabriqués

#### PlayerSubordinates (`src/PlayerSubordinates.cc/hh`, 76KB+)
- Structures de données pour les données joueur inter-versions
- `PlayerHoldState` : gestion de positionnement avec expiration et coordonnées spatiales
- Infrastructure de "subordinates" existante

### Fichiers clés à modifier pour ajouter `$npc`

| Fichier | Modification |
|---------|-------------|
| `src/ReceiveCommands.cc` | Handler de la commande `$npc` |
| `src/SendCommands.cc` | Fonction `send_spawn_npc()` |
| `src/SendCommands.hh` | Déclaration de `send_spawn_npc()` |
| `src/Lobby.hh` | Flags `LOBBY_FLAG_SINGLEPLAYER`, `LOBBY_FLAG_HAS_NPC` |
| `src/Lobby.cc` | Nettoyage des NPCs à la déconnexion |

### Pseudo-code de l'implémentation

```cpp
// Dans ReceiveCommands.cc — handler de commande chat
void handle_npc_command(shared_ptr<Client> c, const string& args) {
    auto l = c->require_lobby();

    // Validations
    if (l->count_clients() != 1)
        throw runtime_error("NPCs only work in single-player games");
    if (c->floor != 0)
        throw runtime_error("Must be on Pioneer 2");
    if (l->is_game() && (l->battle || l->challenge))
        throw runtime_error("Not available in Battle/Challenge");

    // Parser args: "type,slot[,follow]"
    uint8_t npc_type, slot, follow_id;
    parse_npc_args(args, npc_type, slot, follow_id);

    if (npc_type > 63) throw runtime_error("Invalid NPC type");
    if (slot > 3 || slot == c->lobby_client_id)
        throw runtime_error("Invalid slot");

    // Construire et envoyer le paquet
    send_spawn_npc(c, npc_type, slot, follow_id);

    // Marquer le lobby
    l->flags |= LOBBY_FLAG_SINGLEPLAYER | LOBBY_FLAG_HAS_NPC;
}

// Dans SendCommands.cc
void send_spawn_npc(shared_ptr<Client> c, uint8_t type, uint8_t slot, uint8_t follow) {
    // Paquet 0x60, sous-commande 0x69, 16 bytes
    uint8_t pkt[16] = {0};
    // Header
    pkt[0] = 0x60;  // GAME_COMMAND0_TYPE
    pkt[2] = 0x10;  // length = 16
    // Subcommand
    pkt[4] = 0x69;  // SUBCMD_SPAWN_NPC
    pkt[5] = 0x03;  // size
    pkt[6] = 0x01;  // flag 1
    pkt[7] = 0x01;  // flag 2
    pkt[8] = follow; // client to follow
    pkt[10] = slot;  // NPC slot
    pkt[14] = type;  // NPC type ID

    send_command(c, pkt, sizeof(pkt));
}
```

---

## Patches client — Catalogue et faisabilité

### Système de patches de newserv

newserv applique des patches au client PSO au moment de la connexion. Les patches sont écrits en **assembleur** (`.patch.s`) et compilés au démarrage du serveur. Ils ciblent l'architecture CPU de chaque plateforme :

| Plateforme | Architecture CPU | Codes version |
|-----------|-----------------|---------------|
| Dreamcast | SH-4 | 1___, 1OJ2, 1OJW |
| PC (DC client) | x86 | 2___, 2OJW |
| GameCube | PowerPC | 3___, 3OE1, 3OJT, 3SE0 |
| Xbox | x86 (PPC) | 4___ |
| Blue Burst | x86 | 5___, 59NL |

Les patches sont stockés dans `system/client-functions/<NomDuPatch>/` et envoyés au client via le Patch Server (`PatchDownloadSession.cc`).

### Catalogue complet des patches newserv

#### Patches disponibles pour Dreamcast v2 (2___)

| Patch | Description |
|-------|-------------|
| ItemLossPrevention | **Empêche la perte d'items si déconnexion sans sauvegarde** (PAS la mort) |
| RaresInQuests | Active les drops rares dans les quêtes |
| RareDropNotifications | Alerte visuelle/sonore quand un rare drop |
| ExtendedPlayerInfo | Informations joueur étendues |
| UltimateMapFix | Correction des maps en difficulté Ultimate |

#### Patches disponibles pour Dreamcast v1 (1___)

| Patch | Description |
|-------|-------------|
| ItemLossPrevention | Empêche la perte d'items si déconnexion sans sauvegarde |
| RaresInQuests | Active les drops rares dans les quêtes |
| DisableIdleDisconnect | Empêche la déconnexion pour inactivité |
| InvisibleMag | Rend le Mag invisible |

#### Patches GameCube (3___) — pour référence

| Patch | Description |
|-------|-------------|
| EnemyHPBars | Barres de vie des ennemis |
| DrawDistance | Distance de rendu augmentée |
| CommonBank | Banque partagée entre personnages |
| Decoction | Système de craft d'items |
| ChatFeatures | Fonctionnalités de chat améliorées |
| BugFixes | Corrections de bugs divers |
| Movement | Ajustements de mouvement |
| ItemPickup | Mécanique de ramassage d'items |
| ReticleColors | Personnalisation du réticule |
| ExtendedItemInfo | Informations d'items étendues |

#### Patches Blue Burst exclusifs (59NL)

| Patch | Description |
|-------|-------------|
| EnemyHPBars | Barres de vie des ennemis |
| EnemyDamageSync | Synchronisation des dégâts affichés |
| FastTekker | Tekker plus rapide |
| ExitAnywhere | Quitter une quête de n'importe où |
| NoRareSelling | Empêche la vente accidentelle de rares |
| MoreSaveSlots | Slots de sauvegarde supplémentaires |
| ServerEXPDisplay | Affichage de l'EXP serveur |
| StackLimits | Ajustement des limites de stack |

### Patches Sylverant (PSO Palace)

#### Dreamcast (via pso_patcher — disc de boot)

**Repo** : https://github.com/Sylverant/pso_patcher
**Auteurs** : Lawrence Sebald (BlueCrab) + Aleron Ives
**Licence** : GPL v3

##### Fonctionnement

Le pso_patcher est un **programme homebrew Dreamcast** qui sert de disc de boot :

1. L'utilisateur boot le patcher depuis un CD-R
2. Insert le GD-ROM de PSO
3. Le patcher lit IP.BIN + 1ST_READ.BIN, calcule leurs CRC32, identifie la version (7 variantes : JP/US/EU × v1/v2 + NTE)
4. Charge le binaire en RAM à `0xAC010000`
5. **Hooking du syscall GD-ROM** : remplace le vecteur à `0xAC0000BC` par un handler SH-4 custom copié à `0x8C008000` (768 bytes)
6. Boot le jeu normalement

##### Le hook GD-ROM (patch.S)

Le handler intercepte chaque appel GD-ROM et vérifie un "trigger pattern" — une valeur à une adresse mémoire qui indique que le binaire décrypté est en RAM. Quand détecté (une seule fois) :

1. Applique jusqu'à 11 paires `(adresse, valeur)` en mémoire + flush cache (`ocbp`)
2. Écrit `"sylverant.net"` par-dessus l'adresse du serveur Sega
3. Se désactive — les appels suivants passent au handler original

##### Patches par version

| Version | Nb patches | Détail |
|---------|-----------|--------|
| v1 JP | 1 | HL check : `0x8C20C474 = 0xE000000B` (`rts; mov #0, r0`) |
| v1 US/EU | 0 | — |
| v2 JP | 9-11 | HL check + 8 patches maps Ultimate (Cave/Mine) + 2 musique (optionnel) |
| v2 US | 9-11 | HL check + 8 patches maps Ultimate + 2 musique (optionnel) |
| v2 EU | 8-10 | 8 patches maps Ultimate + 2 musique (pas de HL check nécessaire) |
| NTE | 0 | — |

L'instruction `0xE000000B` en SH-4 = `mov #0x0B, r0` qui, avec l'instruction précédente patchée en `rts`, fait retourner la fonction de vérification HL avec succès.

##### Ce que le patcher ne fait PAS

- ❌ No weapon drop on death
- ❌ NPC companions
- ❌ Drop tables
- ❌ QOL patches (HP bars, rare alerts, etc.)

C'est un outil **minimaliste** : connecter à Sylverant + corriger maps Ultimate + désactiver HL check.

##### Intérêt pour le projet

Le mécanisme de hook (remplacement du vecteur GD-ROM → patch one-shot au trigger) pourrait être étendu pour ajouter des patches custom (no weapon drop, etc.) en mode offline. Il suffirait d'ajouter des paires `(adresse, valeur)` dans `patch_tables`. Cependant, cela nécessite le reverse-engineering du binaire PSO v2 DC pour trouver les adresses cibles.

Pour notre cas (jeu via newserv), l'approche `$nodrop` + commande 6x81 est plus simple et ne nécessite pas de reverse-engineering.

#### PC (téléchargements PSO Palace)

| Patch | Description |
|-------|-------------|
| No Wep Drop Trainer | **Toggle on/off du drop d'arme à la mort** (outil tiers, K_I_R_E_E_K) |
| PSO PC Offline Quest Pack | Mort de NPC ≠ échec de quête + bugfixes + cutscenes |
| Graphical Fix Pack | Corrections graphiques |
| Shield Fix | Boucliers atteignent leur défense max |
| Darkness Patch | Halo de lumière autour du personnage |
| Word Filter Patch | Désactive la censure du chat |
| Offline Map Pack | Spawns de monstres complets en offline |

#### GameCube (patches PSO Palace)

| Patch | Description |
|-------|-------------|
| Item Loss Prevention | Empêche la perte d'items non-équipés sans sauvegarde |
| Rare Alert | Notification sonore + radar pour les rares |
| Common Bank / Shop / Decoction | Banque, boutique, craft |
| Mag Alert | Notification pour le Mag |
| Draw Distance / Radar Map | Améliorations visuelles |

### Analyse : "No Weapon Drop on Death" pour DC v2

#### Ce qu'il se passe quand le personnage meurt

Le mécanisme de drop d'arme à la mort est **entièrement côté client** :

```
1. Le client détecte HP ≤ 0
2. Le client exécute la routine de mort :
   a. Retire l'arme équipée de l'inventaire (état local)
   b. Crée un item au sol à la position du personnage (état local)
   c. Envoie sous-commande 0x29 au serveur (drop/remove item)
   d. Le serveur broadcast aux autres joueurs
3. L'arme est au sol, ramassable par n'importe qui
```

**Sous-commande 0x29** (taille 0x03) : "Drop meseta/remove item from inventory"
- Utilisée pour : drop d'items, placement en banque, séparation de stacks
- Contexte de mort : le client l'envoie automatiquement pour l'arme équipée

#### Découverte : désactivation via scripts de quête (Aleron Ives)

**Aleron Ives** (mainteneur de Sylverant / PSO Palace) a implémenté la désactivation du weapon drop **dans les scripts de quêtes modifiées**, pas comme patch binaire global. C'est documenté dans les mises à jour de quêtes du PSO Palace Forum :

**Quêtes avec weapon drop désactivé** :
- **Mop-up Series (1-4)** — *"Weapon dropping is now disabled. If you die and then run out of time, the quest will no longer claim your weapon."*
- **Fragments of a Memory** — désactivé pour empêcher les fantômes de voler l'arme
- **Resurgent Darkness** (28 mai 2015) — désactivé contre les popup traps qui consomment les armes
- **Hopkins Series #4 (Dark Falz)** — désactivé pendant le boss

**Implication technique majeure** : les scripts de quête PSO ont la capacité de **désactiver le weapon drop à la mort**. newserv documente les opcodes exacts dans `src/QuestScript.cc` :
- **Opcode F80E** : `disable_weapon_drop(CLIENT_ID)` → envoie commande réseau 6x81
- **Opcode F80F** : `enable_weapon_drop(CLIENT_ID)` → envoie commande réseau 6x82

Cela signifie que :
1. Le client PSO supporte nativement un mode "pas de weapon drop" via un flag activable par le serveur
2. Ce mode est activable par un opcode dans les scripts de quête OU par envoi direct de la commande 6x81
3. Il n'est pas nécessaire de patcher le binaire du client pour les quêtes
4. Il serait potentiellement possible d'envoyer 6x81 en dehors des quêtes (freeplay) côté serveur

**Sources** :
- PSO Palace Forum : https://psopalace.forumotion.com/t666-quest-update
- Enhancement Pack : https://psopalace.forumotion.com/t206-the-enhancement-pack
- Discussion death penalty : https://psopalace.forumotion.com/t45-death-penalty

#### Le PSO v2 Enhancement Pack d'Aleron Ives

Aleron Ives a aussi créé un **Enhancement Pack** complet pour PSO v2 DC, distribué sous forme d'ISOs modifiées (USv1, USv2, USv2 EP en format CDI). Ce pack inclut :
- Drop rates corrigés (les originaux rendent 90% des items quasi-impossibles à obtenir)
- **Ludicrous Mode** — un mode de difficulté au-dessus d'Ultimate
- Statistiques d'items et d'ennemis rééquilibrées
- Offline Map Pack avec spawns complets
- Max Stat Patch pour le rééquilibrage des classes

**Sources** :
- SegaXtreme : https://segaxtreme.net/threads/phantasy-star-online-the-aleron-ives-ep.25710/
- DCEmulation : https://dcemulation.org/phpBB/viewtopic.php?t=103689

#### Trois approches possibles

##### Approche 1a : Via scripts de quête (prouvée)

Ajouter l'opcode `F80E disable_weapon_drop` au début de chaque quête custom :

1. L'opcode est documenté dans newserv (`src/QuestScript.cc`)
2. Il envoie la commande réseau 6x81 au client
3. Le client désactive le weapon drop pour la durée de la quête

**Difficulté** : Faible — l'opcode est documenté, il suffit de l'ajouter aux scripts
**Limitation** : Ne fonctionne que pendant les quêtes, pas en freeplay hors quête

##### Approche 1b : Via commande réseau 6x81 en freeplay (à tester)

Puisque l'opcode de quête envoie simplement la commande réseau 6x81 au client, newserv pourrait envoyer cette même commande **en dehors d'une quête** :

1. Quand un joueur crée une partie solo, envoyer 6x81 automatiquement
2. Ou via une commande chat `$nodrop` qui envoie 6x81

**Difficulté** : Faible — si 6x81 fonctionne en dehors du contexte d'une quête
**Risque** : Le client pourrait ignorer 6x81 s'il n'est pas en quête — **à tester**
**Si ça marche** : c'est la solution idéale, pas besoin de reverse-engineering

##### Approche 2 : Patch assembleur SH-4 dans newserv (global)

Pour couvrir aussi le freeplay (hors quête), un patch client est nécessaire :

1. **Identifier l'adresse mémoire** de la routine de mort dans le binaire PSO v2 DC
2. **Localiser l'appel** à la fonction de drop d'arme dans cette routine
3. **NOP** (remplacer par `nop` = `0x0009` en SH-4) l'instruction d'appel
4. Écrire le patch en assembleur SH-4 dans `system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s`

**Exemple de structure du patch** :
```asm
.meta name = "No weapon drop on death"
.meta description = "Prevents equipped weapon from dropping when player dies"

# Adresse à déterminer par reverse-engineering du binaire PSO v2
# NOP l'appel à la fonction de drop d'arme dans la routine de mort
entry_ptr:
reloc0:
  .offsetof start
start:
  .include WriteCodeAtAddress
  # address: [ADRESSE_À_DÉTERMINER]
  # nop (SH-4: 0x0009)
  .data 0x00090009
```

**Travail nécessaire** :
- Désassembler le binaire 1ST_READ.BIN de PSO v2 DC (architecture SH-4 SuperH)
- Trouver la routine de gestion de la mort du joueur
- Identifier l'appel conditionnel qui déclenche le drop d'arme
- Remplacer par des NOP

**Outils** : Ghidra (supporte SH-4), radare2, ou un désassembleur SH-4

**Difficulté** : Moyenne — le reverse-engineering du binaire est la partie la plus complexe. Une fois l'adresse trouvée, le patch lui-même fait quelques lignes.

**Piste** : le "No Wep Drop Trainer" de K_I_R_E_E_K (PC) modifie la même logique en x86. Bien que l'architecture soit différente, la structure du code est identique — il peut guider vers la routine SH-4 équivalente.
- Blog : https://kireekpso.wordpress.com/2013/02/27/trainers-tools-and-patchers-release-pso-v2/

##### Approche 3 : PSO Patcher modifié (disc de boot)

Comme le pso_patcher de Sylverant, créer un disc de boot DC qui applique le patch en mémoire.

**Avantage** : fonctionne aussi en mode offline
**Inconvénient** : nécessite un disc de boot séparé, plus complexe que la méthode newserv

#### Synthèse faisabilité

| Critère | 1a (scripts quête) | 1b (cmd 6x81 freeplay) | 2 (patch SH-4) | 3 (disc boot) |
|---------|--------------------|------------------------|-----------------|---------------|
| Faisable ? | **Oui, prouvé** | **Probable, à tester** | **Oui** | **Oui** |
| Prérequis | Aucun (opcode F80E connu) | Tester si 6x81 marche hors quête | RE du binaire DC v2 | RE + création disc |
| Difficulté | **Faible** | **Faible** | Moyenne | Élevée |
| Couverture | Quêtes uniquement | Global (quêtes + freeplay) | Global | Global |
| Intégration newserv | Via quêtes custom | Quelques lignes C++ | Via .patch.s natif | Indépendant |
| Références | Quêtes d'Aleron Ives | Opcode F80E de newserv | Trainer PC K_I_R_E_E_K | pso_patcher Sylverant |

**Recommandation** :
1. D'abord tester l'approche 1b (envoyer 6x81 en freeplay) — si le client l'accepte hors quête, c'est la solution parfaite
2. Sinon, appliquer l'approche 1a (opcode dans les scripts de quête) pour les quêtes
3. En dernier recours, l'approche 2 (patch SH-4) pour le freeplay

### Analyse : "NPC Death ≠ Quest Failure"

#### Mécanisme

Dans certaines quêtes avec NPC escort, la mort du NPC déclenche un échec de quête. Ce comportement est défini dans les **scripts de quête** (fichiers .qst/.bin), pas dans le code du client.

#### Solution

Modifier les scripts des quêtes concernées pour retirer la condition de vérification de mort du NPC. Sylverant le fait dans son "PSO PC Offline Quest Pack".

Dans newserv, les quêtes custom peuvent être assemblées avec la commande `assemble-quest-script`. Il suffit de :
1. Désassembler les quêtes originales
2. Retirer ou modifier les opcodes de vérification de mort NPC
3. Réassembler et distribuer via newserv

**Difficulté** : Moyenne — nécessite de comprendre le format des scripts de quêtes PSO, mais les outils existent (qedit, newserv assembler).

---

## Système de loot / drop tables

### Architecture dans newserv

newserv gère les drops via deux systèmes :

#### Common items (items communs)
- **Fichiers** : `system/item-tables/ItemPT-*`
- Format binaire hérité de PSO
- Définissent les drops standards par difficulté/épisode/zone

#### Rare items (items rares)
- **Fichiers** : `system/item-tables/rare-table-*.json`
- **Format** : JSON lisible et éditable
- Organisation hiérarchique :
  - Mode de jeu → Épisode → Difficulté → Section ID
  - Type d'ennemi (pour les drops de monstres)
  - Numéro de zone (pour les drops de boîtes)

#### Fonctionnalité multi-rare

Contrairement au PSO original, newserv permet **plusieurs items rares par ennemi** à des taux différents. Les tables par défaut utilisent un seul rare par ennemi, mais rien n'empêche d'en définir plus.

#### Multiplicateur global

Dans `system/config.json` :
```json
{
    "ServerGlobalDropRateMultiplier": 1.0
}
```

Augmenter cette valeur multiplie tous les taux de drop rare du serveur.

#### API programmatique

- `multiply_all_rates(factor)` — multiplie tous les taux
- `get_enemy_specs(mode, episode, difficulty, section_id, enemy)` — récupère les drops d'un ennemi
- `get_box_specs(mode, episode, difficulty, section_id, area)` — récupère les drops d'une boîte

#### Drops en cross-version

Quand des joueurs de versions différentes jouent ensemble, les tables de drop utilisées sont celles correspondant à la version et la Section ID du **leader de la partie**.

### Stratégie pour les tables solo par classe

Proposition d'assignation Section ID → Classe :

| Section ID | Classe cible | Justification |
|-----------|-------------|---------------|
| Viridia | Hunter | Section ID populaire pour Hunter |
| Greenill | Hunter | Variante Hunter, armes alternatives |
| Skyly | Ranger | Section ID classique Ranger |
| Bluefull | Ranger | Bons drops gun historiquement |
| Purplenum | Force | Drops techniques/cannes |
| Pinkal | Force | Section ID Force classique |
| Redria | Mixte | Polyvalent, bon pour tous |
| Oran | Mixte | Drops équilibrés |
| Yellowboze | Spécial | Items rares uniques |
| Whitill | Spécial | Items end-game |

Pour chaque Section ID, le fichier `rare-table-v2.json` (ou un fichier dédié) contiendrait les rares correspondant à la classe ciblée, avec des taux augmentés (x2 à x5 par rapport aux originaux).

---

## Protocole PSO — Paquets pertinents

### Paquet 0x60 — Game Command (broadcast)

Le paquet principal pour les actions en jeu. Envoyé par un client et broadcasté à tous les autres.

**Structure générale** :
```
Offset  Size  Description
0x00    1     Type de paquet (0x60)
0x01    1     Flags
0x02    2     Longueur totale (little-endian)
0x04    1     Type de sous-commande
0x05    1     Taille de la sous-commande (en unités de 4 bytes)
0x06+   var   Données de la sous-commande
```

### Sous-commande 0x69 — Spawn NPC

**Taille** : 0x03 (= 12 bytes de données, paquet total 16 bytes)

```
Offset  Size  Description
0x04    1     0x69 (identifiant sous-commande)
0x05    1     0x03 (taille)
0x06    1     0x01 (flag inconnu, toujours 1)
0x07    1     0x01 (flag inconnu, toujours 1)
0x08    1     ID du client à suivre (0-3)
0x09    1     0x00 (padding)
0x0A    1     Slot du NPC (0-3)
0x0B    1     0x00 (padding)
0x0C    1     0x00 (padding)
0x0D    1     0x00 (padding)
0x0E    1     Type de NPC (0-63)
0x0F    1     0x00 (padding)
```

### Autres sous-commandes pertinentes

| Sous-commande | Taille | Description |
|---------------|--------|-------------|
| 0x69 | 0x03 | Spawn NPC compagnon |
| 0x29 | 0x03 | Drop/retrait d'item de l'inventaire (inclut le drop d'arme à la mort) |
| 0x25 | 0x03 | Item équipé |
| 0x26 | 0x03 | Item déséquipé |
| 0x2C | 0x05 | Un joueur parle à un NPC |
| 0x2D | — | Lié à la mort du joueur / résurrection |
| 0x31 | 0x01 | Résurrection (Scape Doll) |

### Paquets 0x62 / 0x6C / 0x6D

- **0x62** : Game command ciblé (envoyé à un seul client)
- **0x6C** : Game command avec ID client (Ep3)
- **0x6D** : Game command avec ID client (Ep3)

Pour le spawn NPC, on utilise 0x60 (broadcast) puisqu'en mode solo il n'y a qu'un seul client.

---

## Comparaison des approches

### Option 1 : Modification des fichiers du jeu (GD-ROM)

**Avantages** :
- Pas besoin de serveur
- Fonctionne en mode offline natif
- Pas de latence réseau

**Inconvénients** :
- Édition binaire complexe des fichiers .afs/.gsl
- Pas de documentation claire des formats de tables
- Fragile — un octet incorrect corrompt le jeu
- NPCs limités aux quêtes existantes (pas de freeplay)
- Pas de QOL patches
- Pas de nouvelles quêtes
- Nécessite de graver un nouveau GD-ROM ou utiliser un ODE

### Option 2 : newserv avec modifications

**Avantages** :
- Tables de drop en JSON, facilement éditables
- NPCs en freeplay via paquet 0x69
- QOL patches inclus (ItemLossPrevention, RaresInQuests, RareDropNotifications, etc.)
- Quêtes custom supportées
- Multiplicateur de drop global
- Multi-rare par ennemi possible
- Code versionné et maintenable
- Communauté active
- Système de patches client extensible (.patch.s)

**Inconvénients** :
- Maps online avec plus de monstres (mais compensé par les NPCs)
- Sessions potentiellement plus longues
- Nécessite un serveur local (PC/Raspberry Pi)
- Nécessite une connexion réseau Dreamcast (BBA ou modem + DreamPi)
- Fonctionnalités à implémenter :
  - Commande `$npc` (~100-200 lignes C++)
  - Patch "No Weapon Drop on Death" (reverse-engineering SH-4 + quelques lignes .patch.s)

### Verdict

**newserv est l'approche recommandée.** Les avantages en termes de flexibilité, maintenabilité et fonctionnalités additionnelles l'emportent largement.

### Matrice des fonctionnalités à implémenter

| Fonctionnalité | État actuel | Difficulté | Approche |
|----------------|-------------|------------|----------|
| Loot tables par classe | À configurer | Faible | Édition des JSON `rare-table-v2.json` |
| Taux de drop améliorés | Config existante | Triviale | `ServerGlobalDropRateMultiplier` |
| NPCs en freeplay | À implémenter | Faible | Commande `$npc`, ~100-200 lignes C++ |
| No weapon drop on death (quêtes) | ✅ Supporté | **Faible** | Opcode F80E `disable_weapon_drop` dans les scripts (prouvé par Aleron Ives) |
| No weapon drop on death (freeplay) | À tester | **Faible si 6x81 marche** | Envoyer commande 6x81 hors quête, sinon patch SH-4 |
| NPC death ≠ quest failure | À implémenter | Moyenne | Modification des scripts de quêtes (prouvé par Aleron Ives) |
| Item loss prevention (déco) | ✅ Existant | — | Patch `ItemLossPrevention` déjà inclus |
| Rares dans les quêtes | ✅ Existant | — | Patch `RaresInQuests` déjà inclus |
| Alerte drop rare | ✅ Existant | — | Patch `RareDropNotifications` déjà inclus |

---

## Quêtes custom — Disponibilité et compatibilité

### Où se trouvent les fichiers de quêtes

Les repos GitHub de Sylverant (`ship_server`, `login_server`, etc.) ne contiennent **PAS** les fichiers de quêtes — Sega détient le copyright sur les quêtes originales, donc BlueCrab (le créateur de Sylverant) ne les inclut pas dans les dépôts publics.

En revanche, **newserv inclut les quêtes directement** dans son repo (`system/quests/`), organisées par catégorie avec les .bin/.dat pour toutes les versions (DC, PC, GC, Xbox, BB).

| Source | URL | Contenu | Accès |
|--------|-----|---------|-------|
| **newserv** `system/quests/` | https://github.com/fuzziqersoftware/newserv | Quêtes .bin/.dat toutes versions, toutes catégories | ✅ Public, déjà cloné localement |
| lainnet guide — pso_quests.zip | lainnet.superglobalmegacorp.com | Pack de quêtes pour déploiement serveur Sylverant | Téléchargement direct |
| PSO Palace Downloads (PC) | https://psopalace.sylverant.net/downloads_pc.html | Offline Quest Pack (Aleron Ives), Ives_PC_PSO_Quests.zip | Téléchargement direct |
| PSO Palace Downloads (DC) | https://psopalace.sylverant.net/downloads_dreamcast.html | Patches Dreamcast | Téléchargement direct |
| PSO Archive | https://psoarchive.neocities.org/quests/quests | Quêtes individuelles (Letter from Lionel, quêtes JP, etc.) | Téléchargement direct |
| Sylverant Quest List | https://sylverant.net/quest-list/ | Liste des quêtes disponibles sur le serveur Sylverant | Référence uniquement |
| Sylverant pso_tools | https://github.com/Sylverant/pso_tools | `qst_tool` pour créer/extraire des fichiers .qst | ✅ Public |
| Pioneer 2 Quest Directory | https://www.pioneer2.net/community/threads/quest-download-directory.243/ | Répertoire communautaire | Forum |
| PSO Palace Forum | https://psopalace.forumotion.com/ | Discussions et mises à jour de quêtes | Forum |

**Pour notre projet** : les quêtes sont déjà dans le clone de newserv (`newserv/system/quests/`). 20 quêtes DC utilisent déjà l'opcode F80E (`disable_weapon_drop`). Les quêtes modifiées spécifiques d'Aleron Ives sont soit déjà incluses, soit téléchargeables depuis PSO Palace en .qst et convertibles avec `newserv decode-qst`.

### Quêtes modifiées d'Aleron Ives

**Offline Quest Pack v1.1** (disponible publiquement sur PSO Palace) :
- Mort de NPC ≠ échec de quête (NPCs respawn à la position du joueur)
- Bugfixes divers
- Cutscenes Episode I & II ajoutées
- Conversion de monster parts Ver.2

**Enhancement Pack** (ISOs modifiées pour DC) :
- Drop rates corrigés
- Mode Ludicrous (difficulté au-dessus d'Ultimate)
- Stats d'items et d'ennemis rééquilibrées

**Quêtes avec `disable_weapon_drop` (F80E)** :
- Mop-up Series 1-4
- Fragments of a Memory
- Resurgent Darkness
- Hopkins Series #4 (Dark Falz)

Ces quêtes sont distribuées au format .qst standard et utilisent l'opcode client F80E — elles fonctionneront telles quelles dans newserv.

### Formats de quête supportés par newserv

| Format | Extensions | Conversion | Outil newserv |
|--------|-----------|------------|---------------|
| Compressed (natif) | .bin + .dat | Aucune | — |
| Uncompressed | .bind + .datd | Compression | `compress-prs` |
| Source (texte) | .bin.txt + .dat | Assemblage | `assemble-quest-script` |
| QST (online/download) | .qst | Extraction | `decode-qst` |
| DLQ | .bin.dlq + .dat.dlq | Décodage | `decode-dlq` |
| VMS (Dreamcast saves) | .bin.vms + .dat.vms | Décodage | `decode-vms` |
| GCI (GameCube saves) | .bin.gci + .dat.gci | Décodage | `decode-gci` |

### Workflow : importer des quêtes Sylverant dans newserv

```
1. Télécharger les fichiers .qst depuis Sylverant / PSO Palace
2. Convertir : newserv decode-qst FICHIER.qst
   → Produit des fichiers .bin et .dat
3. Placer dans system/quests/<catégorie>/
   Convention de nommage : q###-VERSION-LANGUE.EXT
   Exemple : q058-dc-e.bin + q058-dc.dat
4. (Optionnel) Créer un fichier q###.json pour les métadonnées
   (conditions de disponibilité, tables de drop custom, etc.)
5. Redémarrer newserv ou recharger les quêtes
```

**Versions** : `dc` = Dreamcast, `pc` = PC, `gc`/`gcn` = GameCube, `xb` = Xbox, `bb` = Blue Burst
**Langues** : `e` = English, `j` = Japanese, `f` = French, `g` = German, `s` = Spanish

### Compatibilité des opcodes

Les quêtes Sylverant utilisent les mêmes opcodes que newserv — c'est le **client PSO** qui exécute les scripts, pas le serveur. Donc :

- ✅ `disable_weapon_drop` (F80E) fonctionne sans modification
- ✅ Les scripts de quête sont universels entre serveurs
- ✅ Les fichiers .bin/.dat sont identiques quel que soit le serveur d'origine
- ⚠️ Les quest functions serveur (opcodes `call_server_function`) sont spécifiques à chaque serveur (Sylverant et newserv ont des implémentations différentes), mais elles ne sont utilisées que par les quêtes qui font des appels serveur avancés

### Désassemblage et modification de quêtes

Pour modifier une quête existante (ajouter `disable_weapon_drop` par exemple) :

```
1. Décompresser : newserv decompress-prs QUEST.bin QUEST.bind
2. Désassembler : newserv disassemble-quest-script QUEST.bind
   → Produit un fichier .bin.txt lisible
3. Éditer le .bin.txt : ajouter "disable_weapon_drop 0" au début
4. Réassembler : newserv assemble-quest-script QUEST.bin.txt
5. Compresser : newserv compress-prs QUEST.bind QUEST.bin
```

---

## Déploiement Docker / serveur

### Image Docker

- **Docker Hub** : `picdc/newserv-solo:latest`
- **Base** : Ubuntu 24.04
- **Taille** : ~166 Mo
- **Build** : multi-stage (compile phosg + resource_dasm + newserv dans le conteneur)
- **Healthcheck** : `GET http://localhost:8080/` toutes les 30s

### Branche et commits

Branche `feature/solo-play-enhancements` sur le fork newserv :

```
625fa53 Add .dockerignore to exclude build artifacts
30960cd Add HTTP healthcheck and enable HTTP server in Docker
20b52ce Add $npc command to spawn NPC companions in freeplay
94d8590 Add $nodrop/$drop commands to disable weapon drop on death
```

### Déploiement sur le serveur

#### Configuration du conteneur

| Paramètre | Valeur |
|-----------|--------|
| Repository | `picdc/newserv-solo:latest` |
| Network Type | **Custom: br0** (macvlan) |
| Fixed IP | IP libre sur le LAN (ex: `192.0.2.50`) |
| Volume | `/srv/donnees/newserv` → `/newserv/system` |

Le macvlan donne au conteneur **sa propre IP** sur le LAN — pas de conflit de ports avec l'hôte, le DNS (port 53) fonctionne directement, et la Dreamcast peut pointer vers cette IP.

#### Première configuration

Au premier lancement, le conteneur crée un `config.json` par défaut. L'éditer ensuite :

```bash
# Sur le serveur
nano /srv/donnees/newserv/config.json
```

Modifier ces valeurs :
```json
{
    "LocalAddress": "192.0.2.50",
    "ExternalAddress": "0.0.0.0",
    "HTTPListen": [8080]
}
```

Remplacer `192.0.2.50` par l'IP macvlan attribuée au conteneur. Redémarrer le conteneur après modification.

#### Ports exposés par newserv

Avec le macvlan, tous les ports sont directement accessibles sur l'IP du conteneur. Les principaux :

| Port | Protocole | Usage |
|------|-----------|-------|
| 53 | UDP | Serveur DNS (résolution hostname PSO → IP newserv) |
| 8080 | TCP | API HTTP (healthcheck, administration) |
| 9000-9003 | TCP | Game servers GC/DC (Japon) |
| 9064 | TCP | Game server GC/DC (US trial) |
| 9100, 9103 | TCP | PC/Console detect |
| 9200-9204 | TCP | Login/lobby servers |
| 9300 | TCP | Patch server |
| 9421 | TCP | BB game server |
| 9500 | TCP | Xbox game server |
| 10000 | TCP | PC patch server |
| 12000-12004 | TCP | BB data/login servers |
| 5057-5059 | TCP | IPStack/PPP simulators |

#### Vérification

Depuis n'importe quelle machine sur le LAN :

```bash
# Healthcheck
curl -sf http://192.0.2.50:8080/
# → {"ServerType":"newserv","BuildTime":...,"Revision":"..."}

# Liste des clients connectés
curl -sf http://192.0.2.50:8080/y/clients
# → [] (vide si personne n'est connecté)
```

#### Reconstruction de l'image

Si des modifications sont faites au code (nouvelles commandes, patches, etc.) :

```bash
cd /path/to/newserv
docker build -t picdc/newserv-solo:latest .
docker push picdc/newserv-solo:latest
# Sur le serveur : redémarrer le conteneur (il pull automatiquement ou forcer un pull)
```

---

## Ressources et liens

### Serveurs PSO

| Projet | URL | Langage | Notes |
|--------|-----|---------|-------|
| newserv | https://github.com/fuzziqersoftware/newserv | C++ | Recommandé, le plus complet |
| Sylverant ship_server | https://github.com/Sylverant/ship_server | C | A la commande `/npc` |
| Sylverant pso_patcher | https://github.com/Sylverant/pso_patcher | C/SH-4 asm | Disc de boot DC avec patches runtime |
| Tethealla 2.0 | https://github.com/dcrodman/tethealla2.0 | C | PSOBB principalement |

### Quêtes et mods

| Ressource | URL | Contenu |
|-----------|-----|---------|
| Sylverant Quest List | https://sylverant.net/quest-list/ | Liste complète des quêtes Sylverant |
| PSO Palace Downloads (PC) | https://psopalace.sylverant.net/downloads_pc.html | Offline Quest Pack, patches PC |
| PSO Palace Downloads (DC) | https://psopalace.sylverant.net/downloads_dreamcast.html | Patches Dreamcast |
| PSO Palace Forum — Quêtes | https://psopalace.forumotion.com/t666-quest-update | Mises à jour des quêtes (weapon drop, etc.) |
| PSO Palace Forum — Enhancement Pack | https://psopalace.forumotion.com/t206-the-enhancement-pack | Drop rates, Ludicrous Mode |
| Pioneer 2 Quest Directory | https://www.pioneer2.net/community/threads/quest-download-directory.243/ | Répertoire communautaire |
| K_I_R_E_E_K Blog | https://kireekpso.wordpress.com/2013/02/27/trainers-tools-and-patchers-release-pso-v2/ | Trainers et patchers PC |

### Documentation protocole

| Ressource | URL |
|-----------|-----|
| Sylverant Wiki — Protocole | https://sylverant.net/wiki/ |
| Sylverant Wiki — Paquet 0x60 | https://sylverant.net/wiki/index.php/Protocol:Packet_0x60 |
| Sylverant — Commandes serveur | https://sylverant.net/server-commands/ |
| PSO Palace — Versions | https://psopalace.sylverant.net/versions.html |

### Communauté

| Ressource | URL |
|-----------|-----|
| Pioneer 2 (forum) | https://www.pioneer2.net/community/ |
| Dreamcast-Talk (forum) | https://www.dreamcast-talk.com/forum/ |
| Ephinea (serveur PSOBB) | https://ephinea.pioneer2.net/ |

### Connexion Dreamcast à newserv (réseau local)

#### Le problème : Hunter's License check

PSO v2 JP et US vérifient le serveur Sega ("Hunter's License") avant de permettre la connexion online. Sans désactiver ce check, impossible de se connecter à un serveur privé. Les versions EU v2 et toutes les v1 n'ont pas ce problème (ou le check est déjà désactivé).

#### Méthodes de transport réseau

| Méthode | Description | Coût |
|---------|-------------|------|
| BBA (Broadband Adapter) | Adaptateur Ethernet natif, plug & play | Rare, 200-300€ |
| DreamPi | Raspberry Pi + modem USB qui émule un ISP dial-up | ~50€ |
| Émulateur (Flycast) | Pour les tests sans hardware | Gratuit |

#### 3 approches pour se connecter à un newserv local

##### Approche A : BBA + DNS newserv (la plus simple si on a un BBA)

1. Configurer `LocalAddress` dans newserv `system/config.json` = IP du serveur (ex: `192.0.2.10`)
2. newserv démarre automatiquement un serveur DNS sur le port 53
3. Dans PSO v2, paramètres réseau → DNS = IP du serveur
4. Sauvegarder en flash (via l'option "Website" dans le menu titre)
5. Se connecter

**Limitation** : nécessite de désactiver le HL check pour v2 JP/US (disc patch ou codebreaker).

##### Approche B : ISO modifiée "selfboot" (comme Aleron Ives) — recommandée avec DreamPi

Aleron Ives distribue des ISOs DC selfboot (format CDI) pré-patchées :
- HL check désactivé
- Serveur redirigé vers `sylverant.net`
- Maps Ultimate corrigées
- Quêtes modifiées incluses

**Le même principe peut être appliqué pour pointer vers un newserv local** :

**Comment le serveur est redirigé dans le binaire** :

Le hostname du serveur est une chaîne de caractères dans `1ST_READ.BIN` à un offset spécifique par version. Le pso_patcher documente ces adresses mémoire :

| Version | Adresse mémoire | Offset dans 1ST_READ.BIN | Hostname original |
|---------|----------------|--------------------------|-------------------|
| v1 JP | 0x8C28CC1A | 0x27CC1A | (serveur Sega) |
| v1 US | 0x8C2866FA | 0x2766FA | (serveur Sega) |
| v1 EU | 0x8C2861CA | 0x2761CA | (serveur Sega) |
| v2 JP | 0x8C2EC50B | 0x2DC50B | (serveur Sega) |
| v2 US | 0x8C2EEA73 | 0x2DEA73 | (serveur Sega) |
| v2 EU | 0x8C2E301B | 0x2D301B | (serveur Sega) |

Calcul : offset = adresse mémoire - `0x8C010000` (base de chargement du binaire DC)

**Pour créer sa propre ISO pointant vers newserv local** :

```
1. Extraire 1ST_READ.BIN de l'image GD-ROM (outils : GDIbuilder, gditools)
2. Ouvrir dans un éditeur hex
3. Aller à l'offset correspondant à la version (ex: 0x2DEA73 pour v2 US)
4. Remplacer le hostname Sega par l'IP/hostname de newserv
   - Ex: "192.0.2.10\0" (doit être ≤ longueur originale)
   - Ou un hostname court résolvable sur le LAN
5. Patcher aussi le HL check si nécessaire :
   - v2 JP : offset 0x226404 → écrire 0xE000000B (= rts; mov #0, r0)
   - v2 US : offset 0x22759C → écrire 0xE000000B
6. Scramble le 1ST_READ.BIN modifié (outil : scramble)
7. Reconstruire l'image CDI/GDI
8. Graver sur CD-R ou charger sur ODE (GDEMU, MODE, etc.)
```

**Outils nécessaires** :
- **GDIbuilder** : https://github.com/Sappharad/GDIbuilder — extraction/reconstruction d'images GDI
- **gditools** : bibliothèque Python pour manipuler les fichiers GDI
- **scramble** : utilitaire pour scrambler 1ST_READ.BIN (format selfboot DC)
- **Éditeur hex** : HxD, hexedit, ou similaire

##### Approche C : pso_patcher modifié + DreamPi

Modifier le pso_patcher de Sylverant pour pointer vers newserv au lieu de `sylverant.net` :

1. Éditer `pso_patcher/patcher/patch.S`, ligne 135 :
   ```asm
   .server_host:
       .string     "sylverant.net"    ! ← remplacer par l'IP locale
   ```
   Remplacer par :
   ```asm
   .server_host:
       .string     "192.0.2.10"     ! ← IP de newserv
   ```
2. Compiler le patcher (nécessite une toolchain SH-4 / KallistiOS)
3. Graver sur CD-R
4. Booter le patcher, insérer le GD-ROM de PSO v2

**Avantage** : fonctionne avec le GD-ROM original, pas besoin de modifier l'ISO
**Inconvénient** : nécessite de compiler du code SH-4 et de booter un disc séparé à chaque fois

##### Approche recommandée pour notre cas

**Approche B (ISO modifiée)** est la plus pratique :
- Un seul disc/image à gérer
- Pas de boot disc séparé
- Compatible avec GDEMU/MODE (chargement direct de l'image GDI)
- Compatible avec DreamPi (modem) ou BBA (Ethernet)
- Intègre tous les patches (HL check, serveur, maps Ultimate)

##### Configuration de newserv pour la connexion DC

Dans `system/config.json` :
```json
{
    "LocalAddress": "192.0.2.10",
    "PortConfiguration": {
        // Ports par défaut, pas besoin de changer
    }
}
```

newserv démarre automatiquement :
- Serveur DNS sur le port UDP 53 (si l'ISO utilise DNS au lieu d'une IP hardcodée)
- Patch server pour les patches client (.patch.s)
- Login server + ship server pour le jeu

##### Configuration Flycast (émulateur, pour les tests)

Dans `~/.config/flycast/emu.cfg` sous `[network]` :
```
DNS = 192.0.2.145
EmulateBBA = yes
Enable = yes
```

Si newserv tourne sur la même machine que Flycast, utiliser le script `patch_flycast_memory.py` fourni avec newserv, ou utiliser scanmem sous Linux pour patcher l'exécutable en mémoire.

##### Génération de serial number DC

PSO v2 DC nécessite un serial number valide pour débloquer le mode online. newserv inclut un générateur :

```bash
./build/newserv generate-dc-serial-number <domain> <subdomain>
# domain:    0 = JP, 1 = US, 2 = EU
# subdomain: 0 = v1, 1 = v2
```

Exemple pour PSO v2 US :
```bash
./build/newserv generate-dc-serial-number 1 1
# → XXXXXXXX
```

Dans PSO v2, aller dans les paramètres réseau et entrer :
- **Serial Number** : le numéro généré (ex: `XXXXXXXX`)
- **Access Key** : n'importe quelle chaîne (ex: `AAAAAAAA`)

newserv crée automatiquement un compte à la première connexion basé sur le serial fourni.

### Guides connexion

| Ressource | URL |
|-----------|-----|
| ConsoleMods Wiki — PSO Connection Guide | https://consolemods.org/wiki/Dreamcast:Phantasy_Star_Online_Connection_Guide |
| Dreamcast Live — Connection Guide | https://dreamcastlive.net/connection-guide/ |
| Dreamcast Live — DreamPi Tutorial | https://dreamcastlive.net/dreampi-tutorial/ |
| Dreamcast Wiki — Creating bootable disc | https://dreamcast.wiki/Creating_a_bootable_Dreamcast_disc |
| Dreamcast-Talk — Extracting CDI Images | https://www.dreamcast-talk.com/forum/viewtopic.php?t=8045 |
| Sylverant — Connecting | https://sylverant.net/connecting-to-sylverant/ |
| Ragol PSO — DC Connect Guide | https://ragol.org/dc-connect |
