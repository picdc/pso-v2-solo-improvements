# PSO v2 Dreamcast — Mod solo

_Dernière mise à jour : 2026-08-07_

Ce dépôt regroupe le travail de modification de Phantasy Star Online Ver.2 (Dreamcast) pour le rendre jouable en solo sur un serveur [newserv](https://github.com/fuzziqersoftware/newserv) privé. L'objectif est de conserver l'expérience PSO sans la contrainte d'avoir 3 autres joueurs en ligne.

Le travail s'articule en **six axes** :

| # | Axe | Statut |
|---|---|---|
| 1 | Infrastructure — héberger le serveur, connecter une vraie Dreamcast | ✅ Fait |
| 2 | Gameplay — compagnons NPC (`$npc` / `$npcs` / `$setnpcs`), `$npc` pendant les quêtes, `$create` | ✅ Fait |
| 3 | Patchs client SH-4 — `NoWeaponDrop`, `ExpShare` | ✅ Fait (les deux patches mergés et activables via `AutoPatches`) |
| 4 | Rebalancing loot — spécialisation par classe via section IDs, rates Enhancement Pack | ✅ Données + staging, ⏳ test en jeu |
| 5 | Tooling `.psochar` — décoder, vérifier, patcher un backup de personnage | ✅ Fait |
| 6 | Release CDI — boot-disc custom qui embarque `NoWeaponDrop` + drop tables modifiées | ⏳ Design fait, build pending (KOS/SH-4) |

Arborescence du repo :

- **[docs/](docs/)** — writeups, références techniques, rapports.
- **[scripts/](scripts/)** — scripts Python (loot, RE, patching).
- **[dumps/](dumps/)** — snapshots RAM de PSO v2 DC (exportés depuis Ghidra / GDB).
- **[data/](data/)** — fichiers de données (backups `.psochar`, tables JSON, fichiers extraits du CDI).
- **[newserv](https://github.com/picdc/newserv)** — fork newserv (dépôt à part, à cloner dans `newserv/`), avec tous les patchs serveur.
- `cdirip/`, `flycast/`, `libpsoarchive/`, `libsylverant/`, `login_server/`, `mksdiso/`, `npcdata-extract/`, `pso_patcher/`, `shipgate/`, `sylverant-ship/` — outils externes / dépendances.
- `offline-quest-dumps/`, `offline-quests/`, `quest-dumps/` — dumps de scripts de quêtes (online newserv + offline CDI).

Le projet Ghidra (`pso-dc-v2.gpr` + `pso-dc-v2.rep/`) est volontairement hors versioning (cf. `.gitignore`).

---

## 1. Vue d'ensemble et recherche initiale

**[pso-solo-mod-research](docs/pso-solo-mod-research.md)** — Recherche technique de départ. Comparaison des serveurs privés (newserv vs Sylverant), faisabilité de chacune des pistes (NPCs, loot, no-weapon-drop), inventaire des hooks newserv utilisables. À lire en premier pour comprendre comment le projet est structuré.

**[sylverant-architecture](docs/sylverant-architecture.md)** — Analyse détaillée du ship server Sylverant (concurrent de newserv) et de son mécanisme de NPCs. Utilisé pour comprendre les commandes client 6xXX et les approches existantes avant d'implémenter la commande `$npc` côté newserv.

**[pso-v2-npc-reference](docs/pso-v2-npc-reference.md)** — Référence des 64 NPCs spawnables via `$npc <type>`, avec leur base level extrait du RAM dump (`0x8C31789A`, table `TNpcPlayer_params`) et le level final calculé par difficulté. Inclut les classes connues et la commande `$setnpcs` pour sauvegarder une liste préférée.

**[pso-v2-npc-full-reference](docs/pso-v2-npc-full-reference.md)** — Référence étendue : noms, classes, stats au spawn (extraits de `NPCPLAYERCHAR.DAT`), et références croisées avec les quêtes online+offline qui spawn des NPCs (scan des bins via `extract_npc_spawn_slots`).

**[pso-v2-memory-layout](docs/pso-v2-memory-layout.md)** — Référence de la carte mémoire PSO v2 DC : bounds du heap dynamique (malloc9/free9 à `0x8C379C6A`/`0x8C379D38`, heap à `0x8C5DDC20 - 0x8D000000`), zones statiques safe pour injecter du code (padding dans le binaire), globals connus, fonctions utiles, et méthodologie de recherche. Essentiel pour concevoir de nouveaux patches SH-4 avec trampolines.

---

## 2. Infrastructure et connectivité

**[dc-dreampi-setup](docs/dc-dreampi-setup.md)** — Procédure complète pour connecter une Dreamcast physique au serveur newserv local via DreamPi (proxy DNS + modem PPP). Inclut la config dnsmasq de override DNS, l'adresse locale à exposer, et les pièges rencontrés.

Le serveur tourne en Docker (`picdc/newserv-solo`) sur le serveur ; la Dreamcast compose le numéro ISP, DreamPi résout `gamespy-gp.psobb.sega.net` vers l'IP locale, et le client PSO se connecte.

---

## 3. Gameplay — commandes serveur pour le solo

Toutes ces commandes sont implémentées côté newserv (pas côté client). Elles sont utilisables en chat une fois connecté en partie solo.

### 3.1 NPCs compagnons

| Commande | Description | Commit newserv |
|---|---|---|
| `$npc <type> [slot]` | Spawner un NPC (0-63) dans un slot libre (1-3). Le slot peut être explicite ou auto-assigné. | `20b52ce`, `d25b2c8`, `fa02ad2` |
| `$npcs` | Spawner la liste préférée de l'utilisateur (ou le défaut serveur) en un coup. | `40625fe` |
| `$setnpcs <t1> <t2> <t3>` | Configurer sa liste préférée de 3 NPCs (persistée sur le compte). | `8911a84`, `b6be05b` |

**Nouveau** : `$npc` fonctionne désormais **pendant les quêtes** — voir [npc-during-quests](docs/npc-during-quests.md). Les préconditions `QUEST_IN_PROGRESS` et `floor != 0` ont été retirées, et un scan statique du bin de quête (`extract_npc_spawn_slots`) filtre automatiquement les slots que la quête va elle-même occuper.

Détails complets des NPCs (stats, classes, usage en quêtes) : [pso-v2-npc-reference](docs/pso-v2-npc-reference.md) et [pso-v2-npc-full-reference](docs/pso-v2-npc-full-reference.md).

### 3.2 Création de partie — `$create`

`$create <name> [password] [difficulty]` crée une partie directement depuis le lobby, sans repasser par le dialogue PSO create-team. Commit `8911a84`, enrichi par `db0a38d` (argument de difficulté : `normal`, `hard`, `vhard`, `ultimate` + aliases, auto-détecté parmi les tokens).

### 3.3 Commandes retirées

`$nodrop` / `$drop` (6x81/6x82 envoyés par le serveur) ne fonctionnent pas en freeplay sur DC v2 — le subcommand 6x81 est meant-to-be-from-client, pas from-server. Commandes retirées au commit `8a5d97f`. Remplacées par le patch SH-4 `NoWeaponDrop` (cf. §4.1) ou l'opcode F80E (`disable_weapon_drop`) à inclure dans les quêtes customisées.

### 3.4 Persistance et auto-chargement des flags de quête

Sur DC v2 (et GC/Xbox), les `quest_flags` du personnage démarrent vides en
RAM à chaque connexion — l'échange standard ne les transporte pas. Trois
commits successifs règlent ça côté online :

- `ad9a171` — `$savechar`/l'auto-save mergent correctement les flags posés
  en jeu (via `gset`/`gclear` réels, pas seulement `$qset`/`$qclear`) dans
  le `.psochar` persisté, pour toutes les versions non-BB.
- `b856845` — auto-save automatique à chaque sortie de partie
  (`backup_player_<id>_auto_<ts>.psochar`) + commande `$loadchar auto`.
- Auto-load à la connexion (commit `a4cd5c4`, branche
  `feature/solo-play-enhancements`) — restaure automatiquement les
  `quest_flags` depuis la sauvegarde la plus récente dès l'arrivée en
  lobby, sans action du joueur, sans jamais toucher au reste du personnage
  (inventaire, stats, banque...).

**[quest-flags-auto-load](docs/quest-flags-auto-load.md)** — Writeup complet :
mécanisme, choix de conception (pourquoi pas un rejeu `$qset`/`$qclear`,
pourquoi restaurer seulement `quest_flags` et jamais un `$loadchar` complet),
fichiers modifiés, procédure de test. Fait suite à l'investigation
**[offline-quest-gating](docs/offline-quest-gating.md)**, qui documente le
problème d'origine et pourquoi ceci ne résout que la persistance *online*
inter-sessions — pas le pontage vers le mode *offline* natif (VMU), qui reste
un chantier séparé et non commencé.

---

## 4. Patchs client SH-4

Les patchs SH-4 modifient le binaire PSO chargé en RAM, via le système de patches `.patch.s` de newserv (cf. [no-weapon-drop-patch-writeup](docs/no-weapon-drop-patch-writeup.md) pour le workflow complet de patching).

### 4.1 `NoWeaponDrop` — perte d'arme à la mort

**[no-weapon-drop-patch-writeup](docs/no-weapon-drop-patch-writeup.md)** — Writeup complet de reverse engineering du patch. Détaille :
- Le setup Flycast+GDB pour dumper la RAM PSO déchiffrée.
- L'analyse Ghidra du binaire SH-4.
- La découverte du handler 6x81 à `0x8C02BA5C`, du flag `player->[0x350] & 0x10000000`, et du reader à `0x8C02BBA0`.
- L'écriture du patch newserv qui override le reader pour toujours retourner 1.

Status : ✅ **validé in-game et mergé** (commit newserv `d4d63e9`). Fichier : `newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s`. Activé via `AutoPatches` dans `newserv/system/config.json`.

### 4.2 `ExpShare` — EXP attribué au humain même si NPC tag l'ennemi

**[exp-share-patch-session](docs/exp-share-patch-session.md)** — Session RE pour le second patch client. Objectif : forcer le client à attribuer l'EXP au joueur humain quel que soit qui a tagué l'ennemi (nécessaire pour que les NPCs offensifs apportent de l'EXP).

Les approches serveur (forge de 6x0A / 6x46 avec un client_id humain) sont confirmées infaisables — la logique de kill/EXP sur v2 est **100% locale au client**. Seul le patch SH-4 client fonctionne.

Status : ✅ **validé in-game et mergé** (commit newserv `dd63bf3`). Fichier : `newserv/system/client-functions/ExpShare/ExpShare.2___.patch.s`. Activable via `AutoPatches`. Ne **pas** activer en multi-player (redirige tous les EXP vers l'humain local).

---

## 5. Rebalancing loot — spécialisation par classe

C'est le chantier le plus volumineux. Objectif : assigner chaque Section ID à une classe de personnage (3 Hunter / 3 Ranger / 3 Force / 1 mixte à terme) et rendre l'Ultimate jouable avec des taux de drop raisonnables.

### 5.1 Données et décisions

**[pso-v2-loot-reference](docs/pso-v2-loot-reference.md)** — **Document de référence central** (140 Ko). Compile :
- §1 Affinité d'armes communes par Section ID (extrait de `BaseWeaponTypeProbTable`).
- §2 Inventaire complet des 257 rares classifiés (Hunter-only, Ranger-only, Force-only, flex, neutral).
- §3 Matrice détaillée des drops par item (ennemi × difficulté × section).
- §4 Croisement avec pso-world.com / wiki.pioneer2.net.
- §5.1–5.3 Annexes (ennemis exclusifs, types d'armes spéciaux, répartition par difficulté).
- §5.4 Taux de drop Enhancement Pack (mapping noms, rates Ludicrous = Ultimate) — source pour le rebalancing.

**[pso-v2-loot-redesign-plan](docs/pso-v2-loot-redesign-plan.md)** — Spec de l'algorithme de redesign. Définit les 3 sections canoniques, la classification par classe jouable, l'algorithme Phase 1/2, les règles de bord, et l'historique des décisions.

### 5.2 Outils (dans `scripts/`)

| Script | Rôle |
|---|---|
| `scripts/pso-v2-loot-redesign.py` | Génère `data/rare-table-v2-redesigned.json` à partir de la table vanilla. Implémente Phase 1 + Phase 2a/b/c |
| `scripts/pso-v2-loot-missing-items.py` | Audit : pour chaque section cible, liste les items manquants après redesign |
| `scripts/pso-v2-loot-review-table.py` | Génère un tableau markdown side-by-side (avant/après) par zone × difficulté × section |
| `scripts/pso-v2-ep-rates.py` | Lookup table des rates Enhancement Pack Ludicrous |
| `scripts/pso-v2-apply-ep-rates.py` | Post-traitement : remplace les probas du JSON redesign par les rates EP quand disponibles |

Pipeline complet :
```bash
python3 scripts/pso-v2-loot-redesign.py       # phase 1/2 → data/rare-table-v2-redesigned.json
python3 scripts/pso-v2-apply-ep-rates.py      # post-apply rates EP
python3 scripts/pso-v2-loot-review-table.py   # génère le tableau avant/après
python3 scripts/pso-v2-loot-missing-items.py  # confirme 0 manquants
```

### 5.3 Sorties (rapports regénérables)

| Fichier | Contenu |
|---|---|
| [pso-v2-loot-redesign-report](docs/pso-v2-loot-redesign-report.md) | Diff Phase 1/2 — avant → après avec raison du choix |
| [pso-v2-loot-review-table](docs/pso-v2-loot-review-table.md) | Tables side-by-side par zone × difficulté |
| [pso-v2-loot-missing-items](docs/pso-v2-loot-missing-items.md) | Liste des items non placés (doit être vide après Phase 2) |
| [pso-v2-ep-rates-applied-report](docs/pso-v2-ep-rates-applied-report.md) | Diff des rates : vanilla → EP par (section, diff, ennemi, item) |

### 5.4 JSON de staging

`data/rare-table-v2-redesigned.json` (1.1 MB) — prêt à être copié vers `newserv/system/item-tables/rare-table-v2.json` pour déploiement. **N'est pas encore appliqué** — étape de test en jeu à faire avant.

---

## 6. Tooling `.psochar`

**[psochar-tooling](docs/psochar-tooling.md)** — Documentation des 3 scripts pour inspecter et modifier les fichiers `.psochar` (backups de personnages newserv).

| Script | Rôle |
|---|---|
| `scripts/decode-psochar.py` | Dumpe le contenu lisible d'un `.psochar` (niveau, EXP, stats, inventaire, mag, techniques) |
| `scripts/verify-psochar.py` | Cross-check des stats vs niveau/classe pour flagger les incohérences |
| `scripts/patch-psochar.py` | Patch niveau + EXP + ajoute des items (armes, tools) à l'inventaire |

Use case validé : reconstruction d'un perso Perso (RAmar) lvl 30 → 32 avec ajout de Repeater +6 natif +20% et Blaster +1 directement dans le backup, sans repasser par le client. Cf. `data/backup_player_XXXXXXXXXX_0*.psochar`.

---

## 7. RE inventaire NPC (exploratoire, en pause)

**[pso-v2-npc-inventory-re](docs/pso-v2-npc-inventory-re.md)** — Session RE en cours : trouver dans le binaire PSO v2 DC l'offset et le format de l'inventaire d'un NPC `TObjPlayer`, pour pouvoir écrire un patch SH-4 `RestockNpcsDC` qui recharge les consommables des NPCs.

Status : candidats compteurs identifiés (flags `+0x3C0`/`+0x3C2` testés mais pas le bon emplacement). Pas de solution complète à ce jour — document conservé comme référence de session.

---

## 8. Release CDI — build custom PSO v2 solo edition

**[build-custom-cdi](docs/build-custom-cdi.md)** — Runbook pour produire un package distribuable combinant le patch SH-4 NoWeaponDrop et le redesign loot pour offline play.

Deux pistes parallèles :
- **NoWeaponDrop** via modification du **Sylverant PSO Patcher** (`pso_patcher/`) — un boot-disc homebrew qui patch PSO en RAM après décryptage. Ajout d'une entrée `0x8C02BBA0, 0xE001000B` dans `patches.h`. **Design validé, build en attente** (toolchain KOS/SH-4 non installée).
- **Drop tables offline** via modification du CDI EP : `ITEMRT.AFS` re-généré depuis `data/rare-table-v2-redesigned.cdi.json` via `newserv convert-rare-item-set`. Conversion path validée ; rebuild ISO non testé.

Scripts associés : `scripts/collapse-rare-table-monsters.py` (pré-processing JSON), `scripts/patch-noweapondrop-static.py` (approche alternative, non-recommandée car PSO v2 est auto-chiffré sur disque).

Découverte clé : impossible de patcher statiquement le binaire sur le CDI — PSO décrypte son propre exécutable en RAM, la signature NoWeaponDrop n'existe qu'à runtime à `0x8C02BBA0`. Le Sylverant Patcher résout ça proprement en hookant le syscall GD-ROM et en patchant après décryptage.

---

## Ordre de lecture recommandé

Pour quelqu'un qui découvre le projet :

1. **[pso-solo-mod-research](docs/pso-solo-mod-research.md)** — pour comprendre pourquoi et comment.
2. **[sylverant-architecture](docs/sylverant-architecture.md)** — si intéressé par le côté serveur/réseau.
3. **[no-weapon-drop-patch-writeup](docs/no-weapon-drop-patch-writeup.md)** — exemple complet de reverse engineering client.
4. **[pso-v2-loot-reference](docs/pso-v2-loot-reference.md)** §§ 1-3 — les données de base sur les loots.
5. **[pso-v2-loot-redesign-plan](docs/pso-v2-loot-redesign-plan.md)** — l'algorithme de redesign.
6. **[pso-v2-loot-review-table](docs/pso-v2-loot-review-table.md)** — ce qui change concrètement.
7. **[dc-dreampi-setup](docs/dc-dreampi-setup.md)** — uniquement si on branche une vraie Dreamcast.

## Historique récent (newserv)

Commits récents qui implémentent les features listées ci-dessus :

| Hash | Commit | Section README |
|---|---|---|
| `a4cd5c4` | Auto-load quest flags from the most recent backup on login | §3.4 |
| `b856845` | Add auto-save on game exit + `$loadchar auto` | §3.4 |
| `ad9a171` | Persist server-side quest_flags via $savechar (mask-based merge) | §3.4 |
| `d6b5ce1` | Allow `$npc`/`$npcs` to spawn NPCs during quests | §3.1 |
| `db0a38d` | Add difficulty argument to `$create` | §3.2 |
| `dd63bf3` | Add ExpShare client patch for DC v2 | §4.2 |
| `d4d63e9` | Add NoWeaponDrop client patch for DC v2 | §4.1 |
| `8911a84` | Add `$setnpcs` and `$create` commands | §3.1, §3.2 |
| `b6be05b` | Add `preferred_npcs` field to Account | §3.1 |
| `40625fe` | Add `$npcs` command | §3.1 |
| `8a5d97f` | Remove `$nodrop`/`$drop` (don't work in freeplay) | §3.3 |
| `fa02ad2` | Track NPC slots to allow multiple NPCs | §3.1 (base) |
| `20b52ce` | Add `$npc` command (initial) | §3.1 |

## Travail restant

- **Tests en jeu** des 3 sections redesignées (Skyly/Purplenum/Pinkal) : vérifier que les drops EP-rate sont atteints et bien équilibrés.
- **Validation visuelle** des multi-drops : confirmer que newserv gère bien plusieurs drops par ennemi sans glitch côté client v2.
- **Déploiement** du redesign loot : copier `data/rare-table-v2-redesigned.json` vers `newserv/system/item-tables/rare-table-v2.json`, rebuild Docker, redéployer.
- **Phase suivante redesign loot** : dupliquer les tables sur les 2 autres sections Hunter + 2 Ranger + 2 Force (total 9 spécialisées + 1 mixte).
- **Attribution finale de la 10ème section** (Viridia / Redria / Yellowboze / Whitill — mixte ou rattachée à une classe).
- **Suite RE inventaire NPC** : trouver le vrai compteur pour implémenter `RestockNpcsDC`.
- **Test en jeu de l'auto-load des flags de quête** (§3.4) : compilé avec succès mais jamais exercé contre une vraie session Dreamcast/Flycast — suivre la procédure de test dans [quest-flags-auto-load](docs/quest-flags-auto-load.md).
- **Pontage online → offline des flags de quête** : non commencé. Nécessiterait de reverse-engineerer le format de sauvegarde offline (VMS) pour y écrire directement les flags — cf. la fin de [quest-flags-auto-load](docs/quest-flags-auto-load.md).

## Infrastructure de travail

- **Repo newserv** : dépôt à part, à cloner dans `newserv/` (fork `picdc/newserv` depuis `fuzziqersoftware/newserv`).
- **Image Docker** : `picdc/newserv-solo:latest` (Docker Hub).
- **Déploiement** : serveur, macvlan 192.0.2.145.
- **Client test** : Flycast avec GDB activé (cf. [no-weapon-drop-patch-writeup](docs/no-weapon-drop-patch-writeup.md) §setup).
- **Ghidra** : projet `pso-dc-v2.gpr` à la racine (gitignored, reproductible).
