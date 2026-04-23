# PSO v2 Dreamcast — Mod solo : index des documents

_Dernière mise à jour : 2026-04-19_

Ce dossier regroupe le travail de modification de Phantasy Star Online Ver.2 (Dreamcast) pour le rendre jouable en solo sur un serveur [newserv](https://github.com/fuzziqersoftware/newserv) privé. L'objectif est de conserver l'expérience PSO mais sans la contrainte d'avoir 3 autres joueurs en ligne.

Le travail s'articule en **quatre grands axes** :

| # | Axe | Statut |
|---|---|---|
| 1 | Infrastructure — héberger le serveur, connecter une vraie Dreamcast | ✅ Fait |
| 2 | Gameplay — compagnons NPC pour remplir les slots 2/3/4, commande $create | ✅ Fait |
| 3 | Patch client — désactiver la perte d'arme à la mort (SH-4 runtime patch) | ✅ Fait |
| 4 | Rebalancing loot — spécialiser les sections par classe, rates jouables | ✅ Données + staging, ⏳ test en jeu |

---

## 1. Vue d'ensemble et recherche initiale

**[pso-solo-mod-research.md](pso-solo-mod-research.md)** — Recherche technique de départ. Comparaison des serveurs privés (newserv vs Sylverant), faisabilité de chacune des pistes (NPCs, loot, no-weapon-drop), inventaire des hooks newserv utilisables. À lire en premier pour comprendre comment le projet est structuré.

**[sylverant-architecture.md](sylverant-architecture.md)** — Analyse détaillée du ship server Sylverant (concurrent de newserv) et de son mécanisme de NPCs. Utilisé pour comprendre les commandes client 6xXX et les approches existantes avant d'implémenter la commande `$npc` côté newserv.

**[pso-v2-npc-reference.md](pso-v2-npc-reference.md)** — Référence des 64 NPCs spawnables via `$npc <type>`, avec leur base level extrait du RAM dump (`0x8C2FD644`) et le level final calculé par difficulté. Inclut les classes connues et la commande `$setnpcs` pour sauvegarder une liste préférée.

**[pso-v2-memory-layout.md](pso-v2-memory-layout.md)** — Référence de la carte mémoire PSO v2 DC : bounds du heap dynamique (malloc9/free9 à `0x8C379C6A`/`0x8C379D38`, heap à `0x8C5DDC20 - 0x8D000000`), zones statiques safe pour injecter du code (padding dans le binaire), globals connus, fonctions utiles, et méthodologie de recherche. Essentiel pour concevoir de nouveaux patches SH-4 avec trampolines.

---

## 2. Infrastructure et connectivité

**[dc-dreampi-setup.md](dc-dreampi-setup.md)** — Procédure complète pour connecter une Dreamcast physique au serveur newserv local via DreamPi (proxy DNS + modem PPP). Inclut la config dnsmasq de override DNS, l'adresse locale à exposer, et les pièges rencontrés.

Le serveur tourne en Docker (`picdc/newserv-solo`) sur le serveur ; la Dreamcast compose le numéro ISP, DreamPi résolve `gamespy-gp.psobb.sega.net` vers l'IP locale, et le client PSO se connecte.

---

## 3. Patch SH-4 "No Weapon Drop"

**[no-weapon-drop-patch-writeup.md](no-weapon-drop-patch-writeup.md)** — Writeup complet de reverse engineering du patch. Détaille :
- Le setup Flycast+GDB pour dumper la RAM PSO déchiffrée.
- L'analyse Ghidra du binaire SH-4.
- La découverte du handler 6x81 (disable weapon drop) à `0x8C02BA5C`, du flag `player->[0x350] & 0x10000000`, et du reader à `0x8C02BBA0`.
- L'écriture du patch newserv `.patch.s` qui override le reader pour toujours retourner 1.

**Patch en production** : `newserv/system/client-functions/NoWeaponDrop/NoWeaponDrop.2___.patch.s`, activé via `AutoPatches` dans `system/config.json`.

### 3bis. Patch SH-4 "EXP share" (en cours — blocage serveur confirmé)

**[exp-share-patch-session.md](exp-share-patch-session.md)** — Sauvegarde de session RE pour le second patch client. Objectif : forcer le client à attribuer l'EXP au joueur humain quel que soit qui a tagué l'ennemi (nécessaire pour que les NPCs offensifs apportent de l'EXP).

**Approches serveur testées et écartées** :
- Plan B (forge 6x0A) : ne fonctionne pas, le client n'utilise pas le flag outer 0x60 pour le tag.
- Plan C (forge 6x46 "Attack Finished" avec client_id explicite) : ne fonctionne pas non plus. Confirmé en test : le client v2 fait toute la logique de kill/EXP en **local** avant le sync serveur, donc aucun packet serveur-side ne peut influencer la décision.

Le code serveur opt-in (`AutoTagHumanPlayerInSolo` dans `system/config.json`, default `false`) est **conservé comme code mort** (désactivable).

**Seule approche viable** : patch SH-4 client (Plan A). Session contient les acquis structurels (offsets, adresses, callers) et les prochaines pistes à explorer — notamment chasse directe du write sur le champ EXP du player struct.

---

## 4. Rebalancing loot — spécialisation par classe

C'est le chantier le plus volumineux. Objectif : assigner chaque Section ID à une classe de personnage (3 Hunter / 3 Ranger / 3 Force / 1 mixte à terme) et rendre l'Ultimate jouable avec des taux de drop raisonnables.

### 4.1 Données et décisions

**[pso-v2-loot-reference.md](pso-v2-loot-reference.md)** — **Document de référence central** (140 Ko). Compile :
- §1 Affinité d'armes communes par Section ID (extrait de `BaseWeaponTypeProbTable`)
- §2 Inventaire complet des 257 rares classifiés (Hunter-only, Ranger-only, Force-only, flex, neutral)
- §3 Matrice détaillée des drops par item (ennemi × difficulté × section)
- §4 Croisement avec pso-world.com / wiki.pioneer2.net
- §5.1–5.3 Annexes (ennemis exclusifs, types d'armes spéciaux, répartition par difficulté)
- §5.4 **Taux de drop Enhancement Pack** (mapping noms, rates Ludicrous = Ultimate) — source pour le rebalancing

**[pso-v2-loot-redesign-plan.md](pso-v2-loot-redesign-plan.md)** — Spec de l'algorithme de redesign. Définit :
- Les 3 sections canoniques (Skyly=H, Purplenum=R, Pinkal=F)
- La classification par classe jouable
- L'algorithme Phase 1 (swap 1 drop/ennemi) et Phase 2 (zone-à-zone + multi-drop fallback)
- Les règles de bord (items impossibles à placer, items partagés, etc.)
- L'historique des décisions prises en cours de route

### 4.2 Outils (scripts Python réutilisables)

| Script | Rôle |
|---|---|
| `pso-v2-loot-redesign.py` | Génère `rare-table-v2-redesigned.json` à partir de la table vanilla. Implémente Phase 1 (un drop par ennemi par classe) + Phase 2a (items de classe manquants) + Phase 2b (flex weapons Saber/Handgun) + Phase 2c (items neutres) |
| `pso-v2-loot-missing-items.py` | Audit : pour chaque section cible, liste les items de sa classe + neutres qui ne sont pas accessibles après redesign |
| `pso-v2-loot-review-table.py` | Génère un tableau markdown side-by-side (avant/après) par zone × difficulté × section |
| `pso-v2-ep-rates.py` | Lookup table des rates Enhancement Pack Ludicrous |
| `pso-v2-apply-ep-rates.py` | Post-traitement : remplace les probas du JSON redesign par les rates EP quand disponibles |

**Pipeline complet** :
```bash
python3 pso-v2-loot-redesign.py        # phase 1/2 → JSON staging
python3 pso-v2-apply-ep-rates.py       # post-apply rates EP
python3 pso-v2-loot-review-table.py    # génère le tableau avant/après
python3 pso-v2-loot-missing-items.py   # confirme 0 manquants
```

### 4.3 Sorties (rapports regénérables)

| Fichier | Contenu |
|---|---|
| [pso-v2-loot-redesign-report.md](pso-v2-loot-redesign-report.md) | Diff Phase 1/2 — pour chaque (diff, ennemi, section), "avant → après" avec raison du choix (kept, zone vide, multi-drop, etc.) |
| [pso-v2-loot-review-table.md](pso-v2-loot-review-table.md) | Tables side-by-side par zone × difficulté pour les 3 sections cibles. Format : `Ennemi \| Skyly avant \| Skyly après \| Purplenum avant \| Purplenum après \| Pinkal avant \| Pinkal après` |
| [pso-v2-loot-missing-items.md](pso-v2-loot-missing-items.md) | Liste des items qui n'atterrissent pas sur la section cible pour leur classe (doit être vide après Phase 2) + pareil pour neutres |
| [pso-v2-ep-rates-applied-report.md](pso-v2-ep-rates-applied-report.md) | Diff des rates : avant vanilla → après EP, par (section, diff, ennemi, item) |

### 4.4 JSON de staging

`rare-table-v2-redesigned.json` (1.1 MB) — prêt à être copié vers `newserv/system/item-tables/rare-table-v2.json` pour déploiement. **N'est pas encore appliqué** — étape de test en jeu à faire avant.

---

## Ordre de lecture recommandé

Pour quelqu'un qui découvre le projet :

1. **[pso-solo-mod-research.md](pso-solo-mod-research.md)** — pour comprendre pourquoi et comment on fait ce qu'on fait.
2. **[sylverant-architecture.md](sylverant-architecture.md)** — si intéressé par le côté serveur/réseau.
3. **[no-weapon-drop-patch-writeup.md](no-weapon-drop-patch-writeup.md)** — exemple complet de reverse engineering client, bien détaillé pédagogiquement.
4. **[pso-v2-loot-reference.md](pso-v2-loot-reference.md)** §§ 1-3 — les données de base sur les loots.
5. **[pso-v2-loot-redesign-plan.md](pso-v2-loot-redesign-plan.md)** — l'algorithme de redesign.
6. **[pso-v2-loot-review-table.md](pso-v2-loot-review-table.md)** — pour voir concrètement ce qui change.
7. **[dc-dreampi-setup.md](dc-dreampi-setup.md)** — uniquement si on branche une vraie Dreamcast.

## Travail restant

- **Tests en jeu** des 3 sections redesignées (Skyly/Purplenum/Pinkal) : vérifier que les drops EP-rate sont atteints et bien équilibrés.
- **Validation visuelle** des multi-drops : confirmer que newserv gère bien plusieurs drops par ennemi sans glitch côté client v2.
- **Déploiement** : copier `rare-table-v2-redesigned.json` vers `newserv/system/item-tables/rare-table-v2.json`, rebuild Docker, redéployer.
- **Phase suivante** : dupliquer les tables sur les 2 autres sections Hunter + 2 Ranger + 2 Force (total 9 spécialisées + 1 mixte).
- **Open question** : attribution finale de la 10ème section (Viridia / Redria / Yellowboze / Whitill — mixte ou rattachée à une classe).

## Infrastructure de travail

- **Repo** : `newserv/` (fork fuzziqersoftware/newserv)
- **Image Docker** : `picdc/newserv-solo` (sur Docker Hub)
- **Déploiement** : serveur, macvlan 192.0.2.145
- **Client test** : Flycast avec GDB activé (cf. [no-weapon-drop-patch-writeup.md](no-weapon-drop-patch-writeup.md) §setup)
