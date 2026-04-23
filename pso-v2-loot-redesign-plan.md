# PSO v2 — Plan de redesign des tables de loot (mode solo)

_Dernière mise à jour : 2026-04-17_

Ce document capture les décisions prises sur la spécialisation des Section IDs par classe, pour éviter de devoir les redémêler à chaque reprise de la tâche.

## Objectif

Spécialiser les 10 Section IDs par classe de joueur pour rendre le choix de section significatif en solo :

- **3 Hunter**, **3 Ranger**, **3 Force**, **1 mixte** à terme
- Les 3 sections d'une même classe finiront avec des **tables de loot identiques** (l'idée est de multiplier les "bonnes" sections plutôt que d'en avoir 1 seule par classe)

## Périmètre de la première passe

On redesign **trois sections**, une par classe, qui serviront de canon pour leur classe :

| Classe | Section canonique |
|---|---|
| Hunter | **Skyly** |
| Ranger | **Purplenum** |
| Force | **Pinkal** |

Choix justifiés par `pso-v2-loot-reference.md` §1 :
- Skyly : Hunter 45% (Sword favori hardcodé)
- Purplenum : Ranger 38% (Mechgun favori hardcodé)
- Pinkal : Force 33% (Cane favori hardcodé — la seule section vraiment Force-flavored)

Les 7 autres sections restent inchangées pour cette passe. Un plan ultérieur étendra les tables aux 2 autres sections de chaque classe (+1 mixte pour Viridia/Redria/Yellowboze/Whitill à décider).

## Source de vérité sur les données

- **Données brutes** : `newserv/system/item-tables/rare-table-v2.json` et `common-table-v1-v2.json`
- **Doc de référence** : `./pso-v2-loot-reference.md` (257 rares, classification, drop matrix)
- **Ultimate compte** : Ultimate est bien une difficulté de v2 (ajout phare de la v2), à traiter comme les autres

## Contrainte structurelle découverte

**Un ennemi réel ne peut avoir qu'un seul rare par (section, difficulté).** Seuls les "Box-*" (coffres de zone) acceptent plusieurs drops par slot — 111 entries multi-drops dans la table, toutes pour des boxes. Donc la table cible reste `(section × ennemi × diff) → 1 item max`.

## Algorithme de redesign

Pour **chaque (difficulté D, ennemi E)** présent dans `rare-table-v2.json` :

1. **Pool** = union des items droppant de E à D sur les 10 sections d'origine (typiquement 1 à 3 items distincts).

2. **Classification** de chaque item du pool :
   - `H-only` : Sword, Dagger, Partisan, Slicer, Double Saber, Photon Claw, Knuckle, Axe, Twin Saber, J-Blade, + rares Hunter spéciaux (Chain Sawd, Magical Piece, Sealed J-Sword, etc.)
   - `R-only` : Rifle, Mechgun, Shot, Launchers, + rares Ranger spéciaux (Caduceus en Ranger, Suppressed Gun, Yasminkov, Frozen Shooter, etc.)
   - `F-only` : Cane, Rod, Wand, + rares Force spéciaux (Psycho Wand, Technical Crozier, Heaven Punisher si F, etc.)
   - `flex` : Saber (accessible H+F), Handgun (accessible aux 3)
   - `neutral` : Frame (armor), Barrier (shield), Unit, Mag, Tool

3. **Attribution (un item par section cible)**, ordre de priorité :

   | Section | Priorité 1 | Priorité 2 | Priorité 3 | Priorité 4 | Priorité 5 |
   |---|---|---|---|---|---|
   | **Skyly (H)** | H-only | Saber | Neutral | Handgun | (rien) |
   | **Purplenum (R)** | R-only | Handgun | Neutral | Saber | (rien) |
   | **Pinkal (F)** | F-only | Neutral | Saber | Handgun | (rien) |

   _Rationale : armures/shields/units/mag/tool passent avant les flex-weapons parce qu'ils sont universellement utiles, alors qu'un Saber ou un Handgun en fallback a une utilité limitée pour un Ranger/Force end-game._

4. **Désambiguïsation (plusieurs candidats de même classe)** : si le pool contient plusieurs items de la classe cible (ex : DRAGON_SLAYER et LAST_SURVIVOR sont tous deux H-only), choisir celui qui drop **sur le plus de sections actuellement** (le "canonique"). Départage : le plus rare (plus petite probabilité).

5. **Probabilité retenue** : pour (section cible, item retenu), prendre la proba d'origine telle qu'elle était sur la section si l'item y dropait déjà ; sinon la **médiane** des probas existantes sur les sections où il drop.

6. **Ajout de lignes** : si E n'avait pas de drop rare sur une section cible actuellement, on ajoute une nouvelle entrée dès qu'un item de classe adéquate existe dans le pool (cf. HOLY RAY / CHAOS_BRINGER qui droppe sur 5 sections mais pas Purplenum → on ajoute Purplenum/CHAOS_BRINGER → HOLY RAY).

7. **Marge "zone à zone" (optionnelle)** : si après application, une section cible se retrouve sans aucun drop sur E alors que d'autres ennemis de la même (zone, difficulté) ont un rare de la bonne classe assigné, on peut **dupliquer** cet item sur E. À n'activer que si le résultat est visiblement trop pauvre — en pratique probablement pas nécessaire.

## Règles de bord

- **Items impossibles à placer** : si le pool de E contient uniquement du H-only, Pinkal et Purplenum n'auront pas de drop rare sur E. C'est OK — ça préserve l'identité de classe de l'ennemi (ex : DRAGON ne drop que des épées Hunter → Dragon est un ennemi "Hunter" pur).
- **Un même item peut être attribué à plusieurs sections cibles** s'il est flex ou neutral. Ex : ADDSLOT (tool) peut finir sur les 3 sections.
- **Les 7 sections non-cibles ne changent pas** dans cette passe. Après validation sur les 3 canoniques, on dupliquera leurs tables sur les 2 autres sections de chaque classe (→ 9 sections spécialisées + 1 mixte).

## Classification des types d'armes (source de vérité)

Basée sur le préfixe d'item code et, pour les types ≥ 0x0D, sur le nom canonique. Voir `pso-v2-loot-reference.md` §2 pour la liste exhaustive.

| Type byte | Sous-type | Classe |
|---|---|---|
| 0x01 | Saber | flex (H+F) |
| 0x02 | Sword | H |
| 0x03 | Dagger | H |
| 0x04 | Partisan | H |
| 0x05 | Slicer | H |
| 0x06 | Handgun | flex (all) |
| 0x07 | Rifle | R |
| 0x08 | Mechgun | R |
| 0x09 | Shot | R |
| 0x0A | Cane | F |
| 0x0B | Rod | F |
| 0x0C | Wand | F |
| 0x0D | Photon Claw | H |
| 0x0E | Double Saber | H |
| 0x0F | Knuckle | H |
| 0x10 | Axe (Agito) | H |
| 0x11 | Twin Saber (Soul Banish) | H |
| 0x12 | J-Cutter (Spread Needle) | H |
| 0x13-0x15 | Launchers (Holy Ray, Inferno Bazooka, Flame Visit) | R |
| 0x1D | Psycho-type (Psycho Wand) | F |
| 0x1E | Heaven Punisher | R |
| 0x1F | Lavis Cannon | H |
| 0x20+ | spéciaux v2 — voir classification case par case dans le ref doc |

## Livrable de la passe en cours

Un script Python qui produit un fichier JSON mis à jour `rare-table-v2-redesigned.json` (ou un patch/diff sur le fichier existant) avec les 3 sections Skyly/Purplenum/Pinkal modifiées selon l'algo. Validation manuelle avant de remplacer le fichier source.

Ensuite : tester en jeu sur Flycast/Dreamcast pour vérifier que le drop pattern se sent class-specialized sans être déséquilibré.

## Décisions en attente

- **Whitill** (Slicer, Hunter 44%) : devient 2e Hunter de la duplication, ou section mixte ?
- **Viridia/Redria/Yellowboze** : répartition finale entre les 3 classes + 1 mixte à trancher.
- **Ultimate** : on redesign-t-il Ultimate en même temps que Normal/Hard/VeryHard, ou on le fait dans une 2e passe dédiée end-game ?

## Historique

- **2026-04-17** : décision de la liste des 3 sections canoniques + algorithme 1-drop-par-ennemi. Correction de l'erreur "Ultimate n'existe pas en v2" (il existe bien, c'est l'ajout phare).
