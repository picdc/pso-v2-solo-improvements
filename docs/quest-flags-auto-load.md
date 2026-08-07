# Auto-load des flags de quête à la connexion

_Dernière mise à jour : 2026-08-07_

## Contexte

[offline-quest-gating](offline-quest-gating.md) documente en détail le problème
de fond : sur DC v2 (et plus généralement toutes les versions non-BB — GC,
Xbox), le personnage en RAM côté client démarre avec des `quest_flags` **vides
à chaque connexion**. L'échange standard 0x61/0x98 ne transporte pas ce champ
(`ReceiveCommands.cc:3388`), et `Client::load_all_files()` ne le peuple pas non
plus au login (`Client.cc:868`). Concrètement, tant que le joueur n'a rien fait
depuis sa dernière connexion, le serveur ne sait pas quelles zones/quêtes
il a déjà débloquées — le gating `AvailableIf` et toute logique de quête
conditionnée par un flag se comportent comme si rien n'avait jamais été fait.

Deux commits antérieurs avaient déjà réglé la moitié du problème, côté
**écriture** :

- `ad9a171` — *Persist server-side quest_flags via $savechar (mask-based
  merge)* : synchronise `character_file->quest_flags` avec les vrais `gset`/
  `gclear` envoyés par le client pendant une quête (pas seulement les
  `$qset`/`$qclear` de debug), pour **toutes** les versions (avant : BB
  uniquement).
- `b856845` — *Add auto-save on game exit + `$loadchar auto`* : sauvegarde
  automatiquement le personnage (avec ses `quest_flags`, grâce au commit
  précédent) à chaque sortie de partie, dans `system/players/backup_player_
  <id>_auto_<timestamp>.psochar`.

Donc les flags posés en jeu online finissent bien, de façon fiable, dans un
`.psochar` sur disque. Ce qui manquait : les **relire**. La seule voie
existante était manuelle — `$loadchar N` ou `$loadchar auto`
(`ChatCommands.cc:1550`) — et il fallait s'en souvenir à chaque connexion.

## La fonctionnalité ajoutée

Un auto-load des `quest_flags` déclenché automatiquement à la connexion, sans
action du joueur. Commit `a4cd5c4` sur la branche `feature/solo-play-
enhancements` de `newserv/`.

### Déclenchement

`ReceiveCommands.cc`, dans `on_84` (sélection de lobby), branche
`!c->lobby.lock()` — le point où le client vient de recevoir son premier lobby
stable après connexion. C'est exactement le même point d'ancrage que
l'auto-save (`trigger_auto_save`), déjà présent juste au-dessus. Un nouveau
flag one-shot `Client::Flag::AUTO_LOAD_ATTEMPTED` garantit que ça ne se
déclenche **qu'une fois par connexion** — pas à chaque retour de partie, ce
qui éviterait un aller-retour réseau inutile à chaque sortie de quête.

### Mécanisme (`trigger_auto_load`, `ReceiveCommands.cc`)

1. Trouve la sauvegarde la plus récente du compte via
   `Client::find_most_recent_backup()` (nouveau, `Client.cc`) — contrairement
   à `find_latest_auto_backup` (namespace auto-save uniquement, trié par
   timestamp intégré au nom de fichier), celle-ci considère **aussi** les
   slots numérotés `$savechar` et compare tout par mtime du fichier. Rien
   trouvé → on s'arrête là, silencieusement.
2. Récupère le **véritable état RAM courant** du client via
   `send_get_player_info(c, true)` (patch `GetExtendedPlayerInfo`) — pas
   `c->character_data`, qui peut être partiel/périmé pour les versions
   non-BB.
3. Charge le fichier de sauvegarde trouvé à l'étape 1.
4. Pour chacun des `4 × 0x400` bits de `quest_flags` (4 difficultés), compare
   le bit du backup à celui du snapshot RAM courant, et **positionne
   individuellement** (`.set()`/`.clear()`) chaque bit qui diffère sur la
   copie du snapshot courant. Tout le reste du snapshot (inventaire, stats,
   apparence, banque, guild card, symbol chats...) reste tel quel.
5. Pousse le résultat vers le client via `SetExtendedPlayerInfo`
   (`send_set_extended_player_info`, voir plus bas).
6. Met à jour l'état serveur pour rester cohérent : `Client::
   adopt_character_data()` (nouveau) remplace `c->character_data` par le
   snapshot mergé et réinitialise `c->quest_flags_modified` à zéro — même
   logique que celle déjà utilisée par `load_backup_character_from_filename`
   pour `$loadchar`.
7. Message HUD discret (`"$C7Quest flags\nauto-loaded"`) uniquement si des
   bits ont effectivement changé. Silencieux dans tous les cas d'échec/
   absence de backup — ça tourne à chaque connexion, ça ne doit pas être
   bruyant.

### Refactor associé

La logique de dispatch par version (DC_V2/GC_NTE/GC_V3/XB_V3 → cast vers le
bon type de `Character` → appel `SetExtendedPlayerInfo`) était jusque-là
codée en dur dans un lambda local à `$loadchar`. Elle a été extraite en
`send_set_extended_player_info(shared_ptr<Client>, shared_ptr<const
PSOBBCharacterFile>)` dans `SendCommands.cc`/`.hh` (pendant naturel de
`send_get_player_info` déjà existant), pour être réutilisée par `$loadchar`
et par `trigger_auto_load` sans dupliquer ~40 lignes. La branche Ep3
(`GC_EP3_NTE`/`GC_EP3`) de `$loadchar` reste à part : son type de personnage
(`PSOGCEp3CharacterFile::Character`) est différent, non `PSOBBCharacterFile`.

## Choix de conception

### Pourquoi ne pas rejouer `$qset`/`$qclear` bit à bit ?

Première idée envisagée : au lieu de reconstruire et pousser tout un snapshot
de personnage via `SetExtendedPlayerInfo`, rejouer un `$qset`/`$qclear` (donc
un 6x75 par bit différent) pour chaque flag du backup — mécanisme déjà
existant et éprouvé (`command_qset_qclear`, `ChatCommands.cc:2046`).

Rejeté : `command_qset_qclear` exige `check_is_game(true)` — un flag de quête
est intrinsèquement lié à la `difficulty` **d'une partie en cours**
(`l->difficulty`, `l->quest_flag_values`). Le point de déclenchement choisi
(`on_84`, juste après le login, avant toute partie) n'a justement **pas** ce
contexte. `SetExtendedPlayerInfo` reste donc la seule voie qui écrit
directement la couche persistante sans dépendre d'être en jeu — c'est
d'ailleurs pour la même raison que `$loadchar` l'utilise déjà plutôt que de
rejouer des `gset`.

### Pourquoi un set/clear bit à bit plutôt qu'un remplacement de bloc entier ?

Une simple assignation (`merged->quest_flags = backup->quest_flags`) aurait
donné exactement le même résultat binaire. Le choix de boucler bit à bit et
d'appeler explicitement `.set()`/`.clear()` est une question de lisibilité et
de cohérence avec le reste du code (`command_qset_qclear`, le merge par
masque de `ad9a171`) plutôt qu'une différence fonctionnelle.

### Pourquoi ne restaurer QUE `quest_flags` (jamais un `$loadchar` complet) ?

C'est le point de sécurité central. `$loadchar` remplace **toute** la
structure du personnage par le contenu verbatim du backup — dangereux à
déclencher automatiquement, puisqu'un backup peut être plus vieux que l'état
courant (le joueur a pu monter de niveau, looter un item, etc. depuis).

Ici, seul le champ `quest_flags` du snapshot **vivant** est modifié ; tout le
reste (inventaire, stats, apparence, banque...) provient du snapshot RAM
actuel, inchangé. Résultat : peu importe à quel point le personnage a divergé
du backup depuis qu'il a été pris, l'auto-load ne peut jamais faire régresser
une vraie progression. C'est aussi pour cette raison qu'aucune vérification
« le personnage n'a pas changé » n'est nécessaire avant de restaurer — elle
aurait été utile pour un remplacement complet façon `$loadchar`, elle ne
protège contre rien ici puisque rien d'autre que `quest_flags` n'est jamais
touché.

## Fichiers modifiés

| Fichier | Changement |
|---|---|
| `src/Client.hh` / `src/Client.cc` | `Flag::AUTO_LOAD_ATTEMPTED`, `find_most_recent_backup()`, `adopt_character_data()` |
| `src/SendCommands.hh` / `src/SendCommands.cc` | `send_set_extended_player_info()` extrait du lambda de `$loadchar` |
| `src/ChatCommands.cc` | `$loadchar` appelle le helper extrait (comportement inchangé) |
| `src/ReceiveCommands.cc` | `trigger_auto_load()`, câblé dans `on_84` |

## Ce que ça ne résout pas

Cette fonctionnalité règle la persistance **online inter-sessions** (les
flags posés pendant une partie survivent à une déconnexion/reconnexion sur
newserv). Elle ne répond **pas** à la question d'origine de cette
investigation — faire en sorte que des flags posés en ligne comptent pour le
mode **offline** natif (VMU, sans serveur). Cette limite est structurelle au
jeu lui-même : online et offline utilisent deux pistes de progression
séparées par design (confirmé par plusieurs sources communautaires PSO — voir
la discussion qui a précédé cette feature). La rejoindre nécessiterait de
reverse-engineerer et d'écrire directement dans le format de sauvegarde
offline (VMS), un chantier distinct, non commencé.

## Comment tester

Pas de moyen de valider ceci sans une session Dreamcast/Flycast réelle contre
le serveur. Procédure à suivre manuellement :

1. Se connecter, `$debug`, `$qset 65 67 6B` dans une partie, puis quitter la
   partie (déclenche l'auto-save existant — message HUD attendu).
2. Se déconnecter complètement, se reconnecter avec le même compte/personnage
   (sans rien changer).
3. Le message `"$C7Quest flags\nauto-loaded"` doit apparaître peu après
   l'arrivée en lobby ; `$qcheck 65`/`67`/`6B` doit reporter les flags comme
   posés.
4. Régression : avant de se déconnecter, ramasser un item ou monter de
   niveau (toujours en ligne) — à la reconnexion, l'item/niveau doit être
   **conservé** (pas écrasé par le backup) alors que les flags sont bien
   restaurés : preuve que seul `quest_flags` est jamais touché.
5. `$loadchar` (manuel) doit continuer à fonctionner comme avant le refactor.
