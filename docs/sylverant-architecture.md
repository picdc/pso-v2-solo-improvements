# Sylverant Ship Server — Architecture et analyse technique

## Vue d'ensemble

Sylverant est un écosystème de serveurs PSO composé de :

| Composant | Rôle | Dépendance |
|-----------|------|------------|
| **login_server** | Authentification des joueurs | shipgate, MySQL |
| **shipgate** | Serveur central de coordination | MySQL, GnuTLS |
| **ship_server** | Serveur de jeu (lobbies, quêtes, combat) | shipgate, login_server |
| **patch_server** | Distribution de patches aux clients | — |
| **libsylverant** | Bibliothèque core (config, protocole) | libxml2 |
| **libpsoarchive** | Manipulation des archives PSO (.qst, .afs, .gsl) | — |

**Le ship_server ne peut PAS fonctionner seul** — il nécessite une connexion au shipgate.

## Repos GitHub

- https://github.com/Sylverant/ship_server
- https://github.com/Sylverant/login_server
- https://github.com/Sylverant/shipgate
- https://github.com/Sylverant/patch_server
- https://github.com/Sylverant/libsylverant
- https://github.com/Sylverant/libpsoarchive
- https://github.com/Sylverant/pso_patcher
- https://github.com/Sylverant/pso_tools

## Architecture réseau du ship_server

### Blocks

Le serveur est divisé en "blocks" — des instances parallèles qui gèrent chacune des lobbies.

```
Ship Server
├── Block 1 (port base_port + 6)
│   ├── 15-20 lobbies (chat/coordination, 12 clients max)
│   └── N game lobbies (4 clients max)
├── Block 2 (port base_port + 12)
│   └── ...
└── Block N (port base_port + N*6)
    └── ...
```

Chaque block écoute sur 6 ports (un par version client) :
- DC port, PC port, GC port, EP3 port, BB port, Xbox port

### Versions client

```c
CLIENT_VERSION_DCV1 = 0    // Dreamcast v1
CLIENT_VERSION_DCV2 = 1    // Dreamcast v2
CLIENT_VERSION_PC   = 2    // PC
CLIENT_VERSION_GC   = 3    // Gamecube
CLIENT_VERSION_EP3  = 4    // Gamecube Episode 3
CLIENT_VERSION_BB   = 5    // Blue Burst (Windows)
CLIENT_VERSION_XBOX = 6    // Xbox
```

## Configuration

Sylverant utilise des fichiers XML (parsés via libxml2) :

- `ship-config.xml` : config principale (ports, shipgate, blocks)
- `quest.xml` : liste des quêtes disponibles
- Répertoire `quests/` : fichiers .qst
- Répertoire `info/` : messages d'information
- Répertoire `l10n/` : localisation

Chemin par défaut : `/usr/local/share/sylverant/`

## Dépendances de build

```
Obligatoires :
- libsylverant (core library)
- libpsoarchive (quest/archive handling)
- libxml2 (config parsing)
- gnutls >= 2.0 (TLS pour shipgate)
- pthread (multithreading)

Optionnelles :
- lua-5.3 (scripting avec --enable-scripting)
- mini18n (internationalization)
- libiconv
```

## Build

```bash
# 1. Build les libs d'abord
cd libsylverant && autoreconf --install && ./configure && make && sudo make install
cd libpsoarchive && autoreconf --install && ./configure && make && sudo make install

# 2. Build le ship_server
cd ship_server && autoreconf --install && ./configure && make && sudo make install

# 3. Lancer (nécessite shipgate + login_server)
ship_server -C /path/to/config.xml --nodaemon --verbose
```

## Lancer Sylverant en local

**Pré-requis** : MySQL/MariaDB, GnuTLS, tous les composants Sylverant.

Guide de référence : https://lainnet.arcesia.net/blog/2024_02_02_n01.html

**Résumé** :
1. Installer MySQL, créer la base Sylverant
2. Build et lancer `shipgate`
3. Build et lancer `login_server`
4. Build et lancer `ship_server`
5. Configurer les DNS ou le pso_patcher pour rediriger les clients

**C'est significativement plus complexe que newserv** (qui est un binaire unique auto-suffisant).

---

# Analyse détaillée : Slots joueur DC/PC

## La convention Sega : slot 1 pour le premier joueur DC/PC

### Code Sylverant (`lobby.c:819-850`)

```c
/* First client goes in slot 1, not 0 on DC/PC. Why Sega did this, who
   knows? Also slot 1 gets priority for all DC/PC teams, even if slot 0 is
   empty. */
if(!l->clients[1] && l->version < CLIENT_VERSION_GC &&
   l->type == LOBBY_TYPE_GAME) {
    l->clients[1] = c;
    c->cur_lobby = l;
    c->client_id = 1;
    // ...
    if(l->num_clients == 1)
        l->leader_id = c->client_id;  // leader = 1
    return 0;
}
```

**Conditions** :
- `l->version < CLIENT_VERSION_GC` → DC v1, DC v2, ou PC
- `l->type == LOBBY_TYPE_GAME` → seulement dans les games, pas les lobbies de chat
- `!l->clients[1]` → slot 1 est libre

**Résultat** : le premier joueur DC/PC dans un game va toujours en slot 1.

### Pourquoi ?

Le commentaire dit "Why Sega did this, who knows?" C'est un choix de design de Sega dans le client PSO DC/PC. Le client s'attend à ce que le premier joueur soit en slot 1. Sylverant respecte cette convention. newserv ne le fait pas.

### Impact sur le paquet Join Game (0x64)

#### Sylverant (`ship_packets.c:3599-3654`)

```c
pkt->client_id = c->client_id;  // = 1 pour le premier joueur DC/PC
pkt->leader_id = l->leader_id;  // = 1

for(i = 0; i < 4; ++i) {
    if(l->clients[i]) {
        pkt->players[i].tag = LE32(0x00010000);
        pkt->players[i].guildcard = LE32(l->clients[i]->guildcard);
        pkt->players[i].client_id = LE32(i);
        // ...
    }
}
```

Résultat pour un solo DC v2 :
- `pkt->client_id = 1`
- `pkt->leader_id = 1`
- `pkt->players[0]` = vide
- `pkt->players[1]` = données du joueur (tag, guildcard, nom)
- `pkt->players[2]` = vide
- `pkt->players[3]` = vide

#### newserv (`SendCommands.cc:2077-2081`)

```cpp
cmd.client_id = c->lobby_client_id;  // = 0 pour le premier joueur
cmd.leader_id = l->leader_id;        // = 0
// lobby_data[0] = données du joueur
// lobby_data[1..3] = vide
```

Résultat pour un solo DC v2 :
- `cmd.client_id = 0`
- `cmd.leader_id = 0`
- `lobby_data[0]` = données du joueur
- `lobby_data[1..3]` = vide

### Différence critique

| | Sylverant | newserv |
|---|-----------|---------|
| `client_id` dans le 0x64 | **1** | **0** |
| `leader_id` | **1** | **0** |
| `players[0]` / `lobby_data[0]` | Vide | **Joueur** |
| `players[1]` / `lobby_data[1]` | **Joueur** | Vide |

---

# Analyse détaillée : Commande /npc

## Flow complet pour `/npc 9` sur DC v2 en solo

### 1. État du lobby

```
l->clients[0] = NULL
l->clients[1] = joueur (client_id = 1)
l->clients[2] = NULL
l->clients[3] = NULL
l->max_clients = 4
l->num_clients = 1
l->leader_id = 1
```

### 2. Parsing et defaults (`commands.c:1801-1821`)

```c
count = sscanf(params, "%d,%d,%d", &npcnum, &client_id, &follow);
// count = 1, npcnum = 9

if(count == 1) {
    for(client_id = l->max_clients - 1; client_id >= 0; --client_id) {
        if(!l->clients[client_id]) break;
    }
    // client_id = 3 (slot 3 est libre, trouvé en premier en descendant)
    follow = c->client_id;  // follow = 1
}
```

### 3. Validations (`commands.c:1823-1838`)

```c
if(npcnum < 0 || npcnum > 63)                           // 9 ✓
if(client_id < 0 || client_id >= l->max_clients          // 3 < 4 ✓
   || l->clients[client_id])                              // NULL ✓
if(follow < 0 || follow >= l->max_clients                 // 1 < 4 ✓
   || !l->clients[follow])                                // != NULL ✓
```

### 4. Flags lobby

```c
l->flags |= LOBBY_FLAG_SINGLEPLAYER | LOBBY_FLAG_HAS_NPC;
```

### 5. Construction du paquet (16 bytes)

```c
memset(p, 0, 0x10);
p->hdr.dc.pkt_type = 0x60;     // GAME_COMMAND0_TYPE
p->hdr.dc.pkt_len = 0x0010;    // 16 bytes LE
p->type = 0x69;                 // SUBCMD_SPAWN_NPC
p->size = 0x03;                 // 3 dwords

tmp[6]  = 0x01;                 // flag inconnu
tmp[7]  = 0x01;                 // flag inconnu
tmp[8]  = follow;               // = 1 (joueur en slot 1)
tmp[10] = client_id;            // = 3 (NPC en slot 3)
tmp[14] = npcnum;               // = 9 (ASH)
```

**Paquet complet** (hex) :
```
60 00 10 00 69 03 01 01 01 00 03 00 00 00 09 00
^header DC  ^subcmd    ^flags ^follow ^slot ^cmd  ^npc
```

**Subcommand body** (12 bytes, sans header DC) :
```
69 03 01 01 01 00 03 00 00 00 09 00
```

### 6. Envoi

```c
send_pkt_dc(c, (dc_pkt_hdr_t *)p);   // Envoi direct au joueur (copie brute pour DC)
subcmd_handle_bcast(c, p);             // Broadcast (vide en solo)
```

### 7. Broadcast handler (`subcmd.c:3219-3243`)

```c
handle_spawn_npc(c, pkt):
  if(l->type == LOBBY_TYPE_LOBBY) return -1;  // pas en lobby ✓
  if(l->num_clients > 1) return -1;           // pas en multi ✓
  return subcmd_send_lobby_dc(l, c, pkt, 0);  // forward aux autres (personne en solo)
```

`subcmd_send_lobby_dc` (`subcmd.c:4524-4546`) :
- Itère sur `l->clients[0..3]`
- Skip `l->clients[i] == c` (le joueur)
- Skip `l->clients[i] == NULL`
- En solo : rien à envoyer

### Résultat

Le client DC v2 reçoit le paquet 6x69 avec :
- **follow = 1** → "suis le joueur en slot 1" (qui EXISTE côté client)
- **slot = 3** → "place le NPC en slot 3" (qui est VIDE côté client)
- **npcnum = 9** → "utilise le template ASH"

Le NPC apparaît en slot 3 et suit le joueur en slot 1. ✓

---

# Comparaison avec newserv

## Ce que newserv fait actuellement

Le joueur est en slot 0 (pas 1). Quand on envoie 6x69 avec follow=0, slot=3 :

- **follow = 0** → "suis le joueur en slot 0"
- Mais côté client, le joueur a été mis en slot 0 par le 0x64
- Question : est-ce que le client PSO DC v2 accepte d'être en slot 0 ?

## Ce qui ne fonctionne pas avec newserv

Les tests montrent :
- `follow=0, slot=1` → modèle du joueur remplacé par le NPC (model swap)
- `follow=0, slot=3` → idem (model swap)
- `follow=1, slot=3` → joueur disparaît, NPC invisible
- `command=3` (attacker) → idem

## Hypothèse

Le client PSO DC v2 **ignore** le `client_id` du paquet 0x64 et se place **toujours en slot 1** (convention Sega hardcodée). Même si newserv dit "tu es en slot 0", le client se met en slot 1.

Quand on envoie follow=0, le client cherche un joueur en slot 0 — il n'y en a pas (le client se voit en slot 1). Ça crée un comportement indéfini → model swap.

Quand on envoie follow=1, le client cherche un joueur en slot 1 — c'est lui-même. Mais slot=3 pour le NPC pourrait causer un autre problème si le serveur n'a pas correctement initialisé les slots dans le 0x64.

## Fix appliqué : slot 1 pour DC/PC

`Lobby::add_client` dans newserv a été modifié pour placer les clients DC/PC en slot 1 dans les games (comme Sylverant). Ce fix a résolu le problème principal : le NPC suit et combat le joueur.

## Problème restant : deux entités NPC

### Observation

Quand on envoie 6x69 avec `follow=1, slot=3, npc_type=9` :
- **Slot 0** : NPC sans nom, niveau 1, sans arme, mais **ACTIF** (suit le joueur, attaque les monstres)
- **Slot 3** : NPC nommé "ASH", niveau 28, avec arme, mais **INACTIF** (ne bouge pas)

### Analyse

Le client PSO DC v2 semble créer **deux entités** lors du traitement de la commande 6x69 :

1. **L'entité "données"** (slot spécifié par param2=3) : le NPC avec les bonnes stats, nom, et équipement, chargé depuis le template NPC. C'est l'entité "officielle" qui apparaît dans le HUD. Mais elle est inerte.

2. **L'entité "AI/acteur"** (slot 0, toujours) : un NPC générique de niveau 1 sans équipement, mais avec l'IA active (suit le joueur, combat). C'est l'entité qui joue réellement.

### Hypothèses

1. **Comportement attendu du client** : c'est peut-être normal. Dans les quêtes offline, le slot 0 est libre (joueur en slot 1) et le NPC y va automatiquement. Le slot spécifié par param2 pourrait être un "placeholder" pour les données du NPC qui sont affichées dans le HUD.

2. **Deux phases de création** : le client pourrait normalement recevoir d'abord un 6x69 (création de l'entité données) puis une autre commande (ou données de quête) qui initialise l'IA dans le bon slot. En quête offline, le moteur de script gère cette séquence. Via `/npc`, Sylverant ne fait que la première étape et le client crée l'AI dans le slot par défaut (0).

3. **Sylverant a le même comportement** : les utilisateurs de Sylverant voient peut-être aussi deux NPCs mais ne le signalent pas car le NPC actif fonctionne correctement.

### Handler table flags

Les suffixes dans handler-tables.txt sont des flags de permission :
```
1 = allowed in lobby
2 = allowed in game on Pioneer 2
4 = allowed in game on non-Pioneer 2
```

- `6x69` avec `-7` = `1+2+4` = autorisé partout
- `6x5A` avec `-6` = `2+4` = autorisé en game seulement

### Résultat du test sur Sylverant public (2026-04-13)

**Testé sur sylverant.net avec Flycast + ISO Ives DC v2 US.**

`/npc 9` sur Sylverant produit **un seul NPC** qui suit et combat correctement. Pas de fantôme, pas de deuxième entité.

**Conclusion : le problème des deux entités est spécifique à notre implémentation dans newserv.**

La différence n'est pas dans les bytes du paquet 6x69 (identiques). Elle est dans le contexte : soit l'état du lobby, soit le paquet de join game (0x64), soit un autre aspect du setup serveur qui diffère entre Sylverant et newserv.

### Différence trouvée : champ ip_address dans le paquet Join Game (0x64)

**C'est la piste la plus prometteuse pour expliquer les deux entités NPC.**

#### Sylverant (`ship_packets.c`)
```c
memset(pkt, 0, DC_GAME_JOIN_LENGTH);   // Tout à zéro d'abord
// ...
pkt->players[i].ip_addr = 0xFFFFFFFF;  // Pour chaque joueur actif
```

Résultat pour un game solo DC v2 :
- `players[0].ip_addr = 0x00000000` (slot vide, memset)
- `players[1].ip_addr = 0xFFFFFFFF` (joueur actif)
- `players[2].ip_addr = 0x00000000` (slot vide)
- `players[3].ip_addr = 0x00000000` (slot vide)

`0xFFFFFFFF` signifie "pas de connexion directe, passer par le serveur" — valeur standard PSO.

#### newserv (`SendCommands.cc` + `PlayerSubordinates.hh`)
```cpp
// PlayerLobbyDataDCGC default:
be_uint32_t ip_address = 0x7F000001;  // 127.0.0.1 par défaut !

// populate_lobby_data_for_client NE MODIFIE PAS ip_address
// .clear() met ip_address = 0 pour les slots vides
```

Résultat pour un game solo DC v2 :
- `lobby_data[0].ip_address = 0x00000000` (slot vide, .clear())
- `lobby_data[1].ip_address = 0x7F000001` (joueur, valeur par défaut non modifiée !)
- `lobby_data[2].ip_address = 0x00000000`
- `lobby_data[3].ip_address = 0x00000000`

**`0x7F000001` (127.0.0.1) est l'adresse de loopback !** Le client DC v2 pourrait l'interpréter comme une adresse spéciale/invalide et créer un état incohérent.

#### Impact potentiel sur les NPCs

Si le client utilise `ip_address` pour déterminer si un joueur est "réel" ou "virtuel", alors une valeur incorrecte pourrait :
- Faire croire au client qu'il y a déjà une entité dans un slot
- Créer une entité fantôme lors du spawn NPC
- Provoquer un dédoublement de l'entité NPC

#### Fix proposé

Dans `populate_lobby_data_for_client`, ajouter :
```cpp
ret.ip_address = 0xFFFFFFFF;  // Comme Sylverant
```
