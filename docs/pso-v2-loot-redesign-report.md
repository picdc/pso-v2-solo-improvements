# Rapport de redesign loot v2 — diff par section/ennemi

_Généré par `pso-v2-loot-redesign.py`._

Sections redesign : Skyly (H), Purplenum (R), Pinkal (F).
## Stats Phase 1
- **Skyly** : 141 kept, 23 added, 40 removed, 15 enemies cleared
- **Purplenum** : 119 kept, 30 added, 65 removed, 31 enemies cleared
- **Pinkal** : 118 kept, 24 added, 64 removed, 38 enemies cleared

## Stats Phase 2
- **Skyly** : classe z=8/m=7, flex z=1/m=2, neutre z=2/m=51
- **Purplenum** : classe z=10/m=0, flex z=2/m=1, neutre z=8/m=40
- **Pinkal** : classe z=3/m=0, flex z=5/m=1, neutre z=13/m=30

Les autres sections ne sont pas modifiées.

## Difficulté : Normal

- **Purplenum/Box-Cave1** : 0x000400 Partisan (7/8192) → -
- **Pinkal/Box-Cave1** : 0x000400 Partisan (7/2048) → -
- **Skyly/Box-Cave2** : 0x000700 Rifle (7/2048) → -
- **Pinkal/Box-Cave2** : 0x000700 Rifle (3/8192) → -
- **Skyly/Box-Mine1** : 0x000B00 Rod (7/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (9/1024) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (9/1024) _[neutral (box-slot) [kept]]_
- **Purplenum/Box-Mine1** : 0x000B00 Rod (7/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (9/1024) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (9/1024) _[neutral (box-slot) [kept]]_
- **Skyly/Box-Mine2** : 0x000C00 Wand (7/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (1/256) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (1/256) _[neutral (box-slot) [kept]]_
- **Purplenum/Box-Mine2** : 0x000C00 Wand (7/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (1/256) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (1/256) _[neutral (box-slot) [kept]]_
- **Pinkal/Box-Mine2** : 0x000C00 Wand (13/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (1/256) → 0x000C00 Wand (7/2048) _[F (box-slot) [kept]]_, 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (1/256) _[neutral (box-slot) [kept]]_
- **Purplenum/Box-Ruins1** : 0x000500 Slicer (7/2048) → -
- **Pinkal/Box-Ruins1** : 0x000500 Slicer (7/2048) → -
- **Skyly/Box-Ruins2** : 0x000900 Shot (7/2048) → -
- **Pinkal/Box-Ruins2** : 0x000900 Shot (7/2048) → -
- **Purplenum/CHAOS_BRINGER** : 0x000D00 PHOTON CLAW (13/1024) → -
- **Pinkal/CHAOS_BRINGER** : 0x000E00 DOUBLE SABER (7/512) → -
- **Skyly/CHAOS_SORCERER** : 0x000C04 FIRE SCEPTER:AGNI (11/32768) → -
- **Purplenum/CHAOS_SORCERER** : 0x000C05 ICE STAFF:DAGON (11/32768) → -
- **Skyly/CLAW** : 0x000605 VARISTA (7/8192) → 0x000107 DURANDAL (7/8192) _[flex-sa (drops on 4 sections)]_
- **Purplenum/CLAW** : 0x000107 DURANDAL (7/8192) → 0x000605 VARISTA (7/8192) _[flex-hg (drops on 3 sections)]_
- **Purplenum/DARK_BELRA** : 0x001003 AGITO (1/128) → -
- **Pinkal/DARK_BELRA** : 0x001004 AGITO (1/128) → -
- **Pinkal/DELSABER** : 0x030D03 Delsaber's Right Arm (13/1024) → 0x030D03 Delsaber's Right Arm (7/512) _[neutral (drops on 10 sections) [kept]]_
- **Skyly/DUBCHIC** : 0x000603 Railgun (5/4096) → 0x000103 Pallasch (5/4096) _[flex-sa (drops on 3 sections)]_
- **Purplenum/DUBCHIC** : 0x000A03 Club (5/4096) → 0x000603 Railgun (5/4096) _[flex-hg (drops on 4 sections)]_
- **Pinkal/DUBCHIC** : 0x000103 Pallasch (5/4096) → 0x000A03 Club (5/4096) _[F (drops on 3 sections)]_
- **Purplenum/SO_DIMENIAN** : 0x000F00 BRAVE KNUCKLE (3/262144) → -
- **Pinkal/SO_DIMENIAN** : 0x000F00 BRAVE KNUCKLE (3/262144) → -

## Difficulté : Hard

- **Purplenum/AL_RAPPY** : 0x010222 REGENERATE GEAR (9/16) → 0x010222 REGENERATE GEAR (5/8) _[neutral (drops on 10 sections) [kept]]_
- **Pinkal/BARBAROUS_WOLF** : - → 0x010219 LIGHT RELIEF (13/8192) _[neutral (drops on 5 sections)]_
- **Skyly/BOOMA** : 0x000A05 MACE OF ADAMAN (1/8192) → -
- **Purplenum/BOOMA** : 0x000A05 MACE OF ADAMAN (1/8192) → -
- **Skyly/Box-Cave2** : 0x000A02 Mace (7/2048) → -
- **Purplenum/Box-Cave2** : 0x000A02 Mace (7/2048) → -
- **Purplenum/Box-Cave3** : 0x000502 Cutter (7/2048) → -
- **Pinkal/Box-Cave3** : 0x000502 Cutter (7/2048) → -
- **Skyly/Box-Mine1** : 0x000203 Claymore (13/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (7/2048) → 0x000203 Claymore (7/2048) _[H (box-slot) [kept]]_, 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (7/2048) _[neutral (box-slot) [kept]]_
- **Purplenum/Box-Mine1** : 0x000203 Claymore (7/8192), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (7/2048) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (7/2048) _[neutral (box-slot) [kept]]_
- **Pinkal/Box-Mine1** : 0x000203 Claymore (7/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (7/2048) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (7/2048) _[neutral (box-slot) [kept]]_
- **Skyly/Box-Mine2** : 0x000703 Beam (7/2048), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (5/1024) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (5/1024) _[neutral (box-slot) [kept]]_
- **Pinkal/Box-Mine2** : 0x000703 Beam (3/8192), 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (5/1024) → 0x020000 Mag LV0 0/0/0/0 0% 0IQ (red) (5/1024) _[neutral (box-slot) [kept]]_
- **Purplenum/Box-Ruins1** : 0x000403 Berdys (7/8192) → -
- **Pinkal/Box-Ruins1** : 0x000403 Berdys (7/2048) → -
- **Purplenum/Box-Ruins2** : 0x000304 Ripper (7/2048) → -
- **Pinkal/Box-Ruins2** : 0x000304 Ripper (7/2048) → -
- **Skyly/CHAOS_BRINGER** : 0x001500 FLAME VISIT (13/1048576) → -
- **Pinkal/CHAOS_BRINGER** : 0x001300 HOLY RAY (13/1048576) → -
- **Skyly/CHAOS_SORCERER** : 0x002500 TECHNICAL CROZIER (11/65536) → 0x002300 STING TIP (11/65536) _[H (drops on 5 sections)]_
- **Purplenum/CHAOS_SORCERER** : 0x002500 TECHNICAL CROZIER (11/65536) → -
- **Pinkal/CHAOS_SORCERER** : 0x002300 STING TIP (11/65536) → 0x002500 TECHNICAL CROZIER (11/65536) _[F (drops on 5 sections)]_
- **Purplenum/DARK_BELRA** : 0x001002 AGITO (3/1024) → -
- **Pinkal/DARK_BELRA** : 0x001003 AGITO (5/512) → -
- **Purplenum/DIMENIAN** : 0x000F00 BRAVE KNUCKLE (3/262144) → 0x010334 HP/Generate (3/262144) _[neutral (drops on 1 section)]_
- **Pinkal/DIMENIAN** : 0x000F00 BRAVE KNUCKLE (3/262144) → 0x010334 HP/Generate (3/262144) _[neutral (drops on 1 section)]_
- **Purplenum/DRAGON** : 0x000207 DRAGON SLAYER (7/32) → -
- **Pinkal/DRAGON** : 0x000207 DRAGON SLAYER (7/32) → -
- **Skyly/EVIL_SHARK** : 0x000B04 BATTLE VERGE (9/16384) → -
- **Purplenum/EVIL_SHARK** : 0x000B04 BATTLE VERGE (9/16384) → -
- **Purplenum/GARANZ** : 0x000D00 PHOTON CLAW (5/256) → -
- **Pinkal/GARANZ** : 0x000D00 PHOTON CLAW (5/256) → -
- **Skyly/GILLCHIC** : 0x002600 SUPPRESSED GUN (7/8192) → -
- **Pinkal/GILLCHIC** : 0x002600 SUPPRESSED GUN (7/8192) → -
- **Skyly/GRASS_ASSASSIN** : 0x000105 DB'S SABER (7/4096) → 0x000105 DB'S SABER (7/8192) _[flex-sa (drops on 2 sections) [kept]]_
- **Purplenum/GUIL_SHARK** : 0x001004 AGITO (7/262144) → 0x01011B REVIVAL GARMENT (7/262144) _[neutral (drops on 5 sections)]_
- **Pinkal/PAL_SHARK** : 0x000605 VARISTA (1/1024) → 0x000B05 BRAVE HAMMER (1/1024) _[F (drops on 1 section)]_
- **Purplenum/POISON_LILY** : 0x001004 AGITO (7/262144) → 0x01011B REVIVAL GARMENT (7/262144) _[neutral (drops on 5 sections)]_
- **Skyly/SAVAGE_WOLF** : - → 0x010115 Divinity Armor (5/4096) _[neutral (drops on 6 sections)]_
- **Purplenum/SAVAGE_WOLF** : - → 0x010115 Divinity Armor (5/4096) _[neutral (drops on 6 sections)]_
- **Purplenum/SO_DIMENIAN** : 0x000E01 STAG CUTLERY (11/131072) → -
- **Pinkal/SO_DIMENIAN** : 0x000D01 SILENCE CLAW (11/131072) → -

## Difficulté : VeryHard

- **Purplenum/BOOMA** : 0x000F00 BRAVE KNUCKLE (11/1024) → 0x030C03 Heart of Opa Opa (7/2097152) _[neutral (drops on 2 sections)]_
- **Pinkal/BOOMA** : 0x000F00 BRAVE KNUCKLE (11/1024) → 0x030C03 Heart of Opa Opa (7/2097152) _[neutral (drops on 2 sections)]_
- **Purplenum/BULCLAW** : 0x000F02 GOD HAND (3/262144) → -
- **Pinkal/BULCLAW** : 0x000F02 GOD HAND (3/262144) → -
- **Pinkal/BULK** : 0x002600 SUPPRESSED GUN (5/2048) → -
- **Purplenum/Box-Cave2** : 0x001006 AGITO (9/16384) → -
- **Pinkal/Box-Cave2** : 0x001002 AGITO (9/16384) → -
- **Purplenum/CHAOS_BRINGER** : 0x030D05 Delsabre's Left Arm (1/524288) → 0x001E00 HEAVEN PUNISHER (1/524288) _[R (drops on 2 sections)]_
- **Pinkal/CHAOS_BRINGER** : 0x004E00 PANZER FAUST (1/524288) → 0x030D05 Delsabre's Left Arm (1/524288) _[neutral (drops on 2 sections)]_
- **Skyly/CHAOS_SORCERER** : 0x002500 TECHNICAL CROZIER (1/8192) → 0x030D00 Sorcerer's Right Arm (9/2097152) _[neutral (drops on 3 sections)]_
- **Skyly/CLAW** : 0x001200 SPREAD NEEDLE (1/32768) → 0x003D00 BERDYSH (1/524288) _[H (drops on 1 section)]_
- **Purplenum/CLAW** : 0x003D00 BERDYSH (1/524288) → 0x001200 SPREAD NEEDLE (1/32768) _[R (drops on 9 sections)]_
- **Pinkal/CLAW** : 0x001200 SPREAD NEEDLE (1/32768) → -
- **Purplenum/DARK_GUNNER** : 0x01021B FORCE WALL (9/65536) → 0x004900 TWIN PSYCHOGUN (1/524288) _[R (drops on 1 section)]_
- **Purplenum/DEATH_GUNNER** : 0x010217 S-PARTS ver1.16 (7/16384) → 0x004500 FROZEN SHOOTER (1/524288) _[R (drops on 1 section)]_
- **Skyly/DELSABER** : 0x030D03 Delsaber's Right Arm (5/512) → 0x003300 SEALED J-SWORD (1/524288) _[H (drops on 1 section)]_
- **Pinkal/DIMENIAN** : 0x002400 MAGICAL PIECE (13/16384) → 0x010122 PARASITE WEAR:Vajulla (13/16384) _[neutral (drops on 1 section)]_
- **Purplenum/DRAGON** : 0x000207 DRAGON SLAYER (3/16) → -
- **Pinkal/DRAGON** : 0x000207 DRAGON SLAYER (3/16) → -
- **Skyly/GARANZ** : 0x001500 FLAME VISIT (5/4096) → -
- **Pinkal/GARANZ** : 0x001400 INFERNO BAZOOKA (5/4096) → -
- **Purplenum/GILLCHIC** : 0x000D00 PHOTON CLAW (13/1024) → -
- **Pinkal/GILLCHIC** : 0x000E00 DOUBLE SABER (13/1024) → -
- **Purplenum/GUIL_SHARK** : 0x000205 FLOWEN'S SWORD (7/8192) → 0x000606 CUSTOM RAY ver.OO (11/1024) _[flex-hg (drops on 2 sections)]_
- **Pinkal/GUIL_SHARK** : 0x000606 CUSTOM RAY ver.OO (11/1024) → 0x030C04 Heart of Pian (7/65536) _[neutral (drops on 2 sections)]_
- **Purplenum/LA_DIMENIAN** : 0x002400 MAGICAL PIECE (1/4096) → -
- **Purplenum/PAL_SHARK** : 0x000E00 DOUBLE SABER (11/1024) → -
- **Pinkal/PAL_SHARK** : 0x000D00 PHOTON CLAW (11/1024) → -
- **Skyly/PAN_ARMS** : 0x030D02 P-arm's Arms (9/4194304) → 0x000107 DURANDAL (5/512) _[flex-sa (drops on 1 section)]_
- **Purplenum/PAN_ARMS** : 0x030D02 P-arm's Arms (9/2097152) → 0x000607 BRAVACE (5/512) _[flex-hg (drops on 2 sections)]_
- **Pinkal/PAN_ARMS** : 0x030D02 P-arm's Arms (9/4194304) → 0x000A06 CLUB OF ZUMIURAN (5/512) _[F (drops on 2 sections)]_
- **Skyly/POFUILLY_SLIME** : 0x004500 FROZEN SHOOTER (1/524288) → 0x01011E D-PARTS ver1.01 (7/1024) _[neutral (drops on 8 sections)]_
- **Purplenum/POFUILLY_SLIME** : 0x01011E D-PARTS ver1.01 (7/1024) → 0x004500 FROZEN SHOOTER (1/524288) _[R (drops on 1 section)]_
- **Pinkal/POISON_LILY** : 0x01011B REVIVAL GARMENT (5/4096) → 0x01011B REVIVAL GARMENT (9/8192) _[neutral (drops on 2 sections) [kept]]_
- **Skyly/POUILLY_SLIME** : 0x001500 FLAME VISIT (13/16) → -
- **Pinkal/POUILLY_SLIME** : 0x001500 FLAME VISIT (13/16) → -
- **Skyly/SAVAGE_WOLF** : 0x001004 AGITO (9/1024) → 0x001004 AGITO (1/1024) _[H (drops on 4 sections) [kept]]_
- **Purplenum/SAVAGE_WOLF** : 0x001005 AGITO (9/1024) → -
- **Pinkal/SAVAGE_WOLF** : 0x001006 AGITO (1/1024) → -
- **Purplenum/SINOW_BEAT** : 0x030D01 S-beat's Arms (9/2097152) → 0x030D01 S-beat's Arms (9/4194304) _[neutral (drops on 5 sections) [kept]]_
- **Purplenum/SO_DIMENIAN** : 0x002100 CHAIN SAWD (9/65536) → 0x030C05 Heart of Chao (11/8388608) _[neutral (drops on 2 sections)]_
- **Pinkal/SO_DIMENIAN** : 0x002100 CHAIN SAWD (9/65536) → 0x030C05 Heart of Chao (11/8388608) _[neutral (drops on 2 sections)]_

## Difficulté : Ultimate

- **Skyly/BULCLAW** : 0x01022E GODS SHIELD BYAKKO (11/4194304) → 0x003A00 MADAM'S PARASOL (7/2097152) _[H (drops on 1 section)]_
- **Purplenum/Box-Cave1** : 0x002300 STING TIP (3/8192), 0x010119 RANGER FIELD (7/1024) → 0x010119 RANGER FIELD (7/1024) _[neutral (box-slot) [kept]]_, 0x010133 SACRED CLOTH (11/262144) _[neutral (box-slot)]_
- **Skyly/Box-Cave2** : 0x002600 SUPPRESSED GUN (1/512) → 0x010230 HANTER'S SHELL (11/262144) _[neutral (box-slot)]_
- **Pinkal/Box-Cave2** : 0x001500 FLAME VISIT (1/512) → 0x010230 HANTER'S SHELL (11/262144) _[neutral (box-slot)]_
- **Purplenum/Box-Cave3** : 0x000F01 ANGRY FIST (13/2048), 0x01012A DF FIELD (13/1048576) → 0x01012A DF FIELD (13/1048576) _[neutral (box-slot) [kept]]_, 0x010132 ELECTRO FRAME (13/1048576) _[neutral (box-slot)]_
- **Pinkal/Box-Cave3** : 0x000F01 ANGRY FIST (13/2048), 0x010132 ELECTRO FRAME (13/1048576) → 0x010132 ELECTRO FRAME (13/1048576) _[neutral (box-slot) [kept]]_, 0x01012A DF FIELD (13/1048576) _[neutral (box-slot)]_
- **Skyly/Box-Forest1** : 0x000E01 STAG CUTLERY (5/1024), 0x010121 PARASITE WEAR:Nelgal (7/1024) → 0x000E01 STAG CUTLERY (5/1024) _[H (box-slot) [kept]]_, 0x000D01 SILENCE CLAW (5/1024) _[H (box-slot)]_
- **Purplenum/Box-Forest1** : 0x000E01 STAG CUTLERY (5/1024), 0x010121 PARASITE WEAR:Nelgal (7/1024) → 0x010121 PARASITE WEAR:Nelgal (7/1024) _[neutral (box-slot) [kept]]_
- **Pinkal/Box-Forest1** : 0x000D01 SILENCE CLAW (5/1024), 0x010121 PARASITE WEAR:Nelgal (7/1024) → 0x010121 PARASITE WEAR:Nelgal (7/1024) _[neutral (box-slot) [kept]]_
- **Purplenum/Box-Forest2** : 0x002000 VICTOR AXE (5/1024), 0x010230 HANTER'S SHELL (11/262144) → 0x010230 HANTER'S SHELL (11/262144) _[neutral (box-slot) [kept]]_, 0x010235 SECURE FEET (11/262144) _[neutral (box-slot)]_
- **Pinkal/Box-Forest2** : 0x002000 VICTOR AXE (5/1024), 0x010235 SECURE FEET (11/262144) → 0x010235 SECURE FEET (11/262144) _[neutral (box-slot) [kept]]_, 0x010133 SACRED CLOTH (11/262144) _[neutral (box-slot)]_
- **Purplenum/Box-Mine2** : 0x002400 MAGICAL PIECE (1/16384), 0x002C00 ELYSION (13/131072), 0x01012D LOVE HEART (7/1048576) → 0x01012D LOVE HEART (7/1048576) _[neutral (box-slot) [kept]]_, 0x010134 SMOKING PLATE (7/1048576) _[neutral (box-slot)]_
- **Pinkal/Box-Mine2** : 0x002400 MAGICAL PIECE (1/16384), 0x010134 SMOKING PLATE (7/1048576) → 0x002C00 ELYSION (13/131072) _[F (box-slot)]_, 0x010134 SMOKING PLATE (7/1048576) _[neutral (box-slot) [kept]]_
- **Purplenum/Box-Ruins1** : 0x002100 CHAIN SAWD (11/262144) → 0x001300 HOLY RAY (11/262144) _[R (box-slot)]_
- **Pinkal/Box-Ruins1** : 0x002400 MAGICAL PIECE (11/262144) → 0x010134 SMOKING PLATE (7/1048576) _[neutral (box-slot)]_
- **Skyly/Box-Ruins2** : 0x001400 INFERNO BAZOOKA (1/16384), 0x010236 PURPLE RING (7/65536) → 0x010236 PURPLE RING (7/65536) _[neutral (box-slot) [kept]]_, 0x010237 GREEN RING (7/65536) _[neutral (box-slot)]_
- **Pinkal/Box-Ruins2** : 0x001400 INFERNO BAZOOKA (1/16384), 0x010237 GREEN RING (7/65536) → 0x010237 GREEN RING (7/65536) _[neutral (box-slot) [kept]]_, 0x010236 PURPLE RING (7/65536) _[neutral (box-slot)]_
- **Purplenum/CANADINE** : 0x005C00 TWINKLE STAR (9/256) → 0x01011B REVIVAL GARMENT (7/1024) _[neutral (drops on 1 section)]_
- **Purplenum/CANADINE_GROUP** : 0x005C00 TWINKLE STAR (9/256) → 0x01011B REVIVAL GARMENT (7/1024) _[neutral (drops on 1 section)]_
- **Purplenum/CANANE** : 0x003E00 RED PARTISAN (11/131072) → -
- **Pinkal/CANANE** : 0x003E00 RED PARTISAN (11/131072) → -
- **Skyly/CHAOS_BRINGER** : 0x002E00 METEOR CUDGEL (3/8192) → 0x002E00 METEOR CUDGEL (11/4194304) _[H (drops on 2 sections) [kept]]_
- **Purplenum/CHAOS_SORCERER** : 0x005000 WINDMILL (9/2097152) → -
- **Skyly/CLAW** : 0x006A00 YASMINKOV 2000H (7/8192) → 0x005700 DEMONIC FORK (13/131072) _[H (drops on 1 section)]_
- **Pinkal/CLAW** : 0x005700 DEMONIC FORK (13/131072) → 0x010133 SACRED CLOTH (13/131072) _[neutral (drops on 4 sections)]_
- **Skyly/DARK_GUNNER** : 0x001E00 HEAVEN PUNISHER (13/4194304) → -
- **Pinkal/DARK_GUNNER** : 0x001E00 HEAVEN PUNISHER (13/4194304) → -
- **Purplenum/DELSABER** : 0x002400 MAGICAL PIECE (7/1024) → 0x001300 HOLY RAY (7/1024) _[R (drops on 1 section)]_
- **Pinkal/DELSABER** : 0x001300 HOLY RAY (7/1024) → 0x030D03 Delsaber's Right Arm (5/512) _[neutral (drops on 1 section)]_
- **Purplenum/DIMENIAN** : 0x004100 RED SLICER (9/524288) → 0x010217 S-PARTS ver1.16 (7/1024) _[neutral (drops on 1 section)]_
- **Skyly/DUBCHIC** : 0x004600 ANTI ANDROID RIFLE (7/256) → 0x010123 SENSE PLATE (7/1024) _[neutral (drops on 1 section)]_
- **Pinkal/DUBCHIC** : 0x006C00 YASMINKOV 9200M (1/512) → 0x010123 SENSE PLATE (7/1024) _[neutral (drops on 1 section)]_
- **Purplenum/EVIL_SHARK** : 0x003900 RED DAGGER (1/512) → -
- **Pinkal/EVIL_SHARK** : 0x003900 RED DAGGER (1/512) → -
- **Skyly/GARANZ** : 0x030E17 SH4 (7/1048576) → 0x003600 TWIN CHAKRAM (9/16384) _[H (drops on 2 sections)]_
- **Pinkal/GARANZ** : 0x003600 TWIN CHAKRAM (9/16384) → 0x030E17 SH4 (7/1048576) _[neutral (drops on 5 sections)]_
- **Skyly/GIGOBOOMA** : 0x005600 PLANTAIN LEAF (11/8192) → 0x002F00 MONKEY KING BAR (7/262144) _[H (drops on 3 sections)]_
- **Purplenum/GIGOBOOMA** : 0x005600 PLANTAIN LEAF (11/8192) → 0x010117 Celestial Armor (7/1024) _[neutral (drops on 1 section)]_
- **Skyly/GOBOOMA** : 0x004400 RED HANDGUN (11/256) → -
- **Pinkal/GOBOOMA** : 0x004400 RED HANDGUN (11/256) → -
- **Purplenum/GRASS_ASSASSIN** : 0x003400 RED SWORD (1/512) → -
- **Pinkal/GRASS_ASSASSIN** : 0x003400 RED SWORD (1/512) → -
- **Skyly/GUIL_SHARK** : 0x005100 EVIL CURST (9/2097152) → 0x010123 SENSE PLATE (7/1024) _[neutral (drops on 1 section)]_
- **Purplenum/GUIL_SHARK** : 0x005100 EVIL CURST (9/2097152) → 0x010123 SENSE PLATE (7/1024) _[neutral (drops on 1 section)]_
- **Purplenum/HIDOOM** : 0x002A00 AKIKO'S WOK (5/32768) → 0x004E00 PANZER FAUST (5/1048576) _[R (drops on 5 sections)]_
- **Pinkal/HIDOOM** : 0x004E00 PANZER FAUST (5/1048576) → -
- **Skyly/HILDEBEAR** : 0x01011A FORCE FIELD (7/1024) → 0x003B00 MADAM'S UMBRELLA (7/65536) _[H (drops on 5 sections)]_
- **Purplenum/HILDEBEAR** : 0x005B00 THE SIGH OF A GOD (3/131072) → 0x01011A FORCE FIELD (7/1024) _[neutral (drops on 1 section)]_
- **Pinkal/HILDEBEAR** : 0x003B00 MADAM'S UMBRELLA (7/65536) → 0x005B00 THE SIGH OF A GOD (3/131072) _[F (drops on 4 sections)]_
- **Skyly/HILDEBLUE** : 0x004500 FROZEN SHOOTER (3/256) → -
- **Pinkal/HILDEBLUE** : 0x004500 FROZEN SHOOTER (3/256) → -
- **Purplenum/LA_DIMENIAN** : 0x003C00 IMPERIAL PICK (1/16) → 0x01012F VIRUS ARMOR:Lafuteria (13/2097152) _[neutral (drops on 1 section)]_
- **Pinkal/LA_DIMENIAN** : 0x003C00 IMPERIAL PICK (1/16) → 0x01012F VIRUS ARMOR:Lafuteria (13/2097152) _[neutral (drops on 1 section)]_
- **Skyly/MIGIUM** : 0x004E00 PANZER FAUST (5/1048576) → 0x002800 HARISEN BATTLE FAN (13/8192) _[H (drops on 4 sections)]_
- **Pinkal/MIGIUM** : 0x002800 HARISEN BATTLE FAN (13/8192) → 0x01021B FORCE WALL (7/1024) _[neutral (drops on 1 section)]_
- **Skyly/NAR_LILY** : 0x006500 YASMINKOV 3000R (11/256) → -
- **Pinkal/NAR_LILY** : 0x006500 YASMINKOV 3000R (11/256) → -
- **Skyly/PAL_SHARK** : 0x004C00 RED MECHGUN (9/262144) → 0x01022B KASAMI BRACER (7/262144) _[neutral (drops on 4 sections)]_
- **Purplenum/POFUILLY_SLIME** : 0x001F00 LAVIS CANNON (13/4194304) → -
- **Pinkal/POFUILLY_SLIME** : 0x001F00 LAVIS CANNON (13/4194304) → -
- **Purplenum/POUILLY_SLIME** : 0x005E00 TWIN BLAZE (9/1024) → -
- **Pinkal/POUILLY_SLIME** : 0x005E00 TWIN BLAZE (9/1024) → -
- **Skyly/RAG_RAPPY** : 0x010214 Celestial Shield (7/1024) → 0x003D00 BERDYSH (11/524288) _[H (drops on 4 sections)]_
- **Purplenum/RAG_RAPPY** : 0x003D00 BERDYSH (11/524288) → 0x010214 Celestial Shield (7/1024) _[neutral (drops on 1 section)]_
- **Purplenum/SAVAGE_WOLF** : 0x002700 ANCIENT SABER (11/256) → -
- **Pinkal/SAVAGE_WOLF** : 0x002D00 RED SABER (11/256) → -
- **Skyly/SINOW_BEAT** : 0x030E11 High-level Mag Cell, Eno (3/262144) → 0x006100 PANTHER'S CLAW (9/4194304) _[H (drops on 1 section)]_
- **Skyly/SO_DIMENIAN** : 0x006B00 YASMINKOV 7000V (13/262144) → -
- **Pinkal/SO_DIMENIAN** : 0x004900 TWIN PSYCHOGUN (13/1048576) → -


## Phase 2 : placement des items manquants

_Pour chaque item de classe manquant après la Phase 1, on cherche un slot vide dans la même (difficulté, zone) sur la section cible. Sinon, on empile sur l'ennemi d'origine (multi-drop). Les items neutres (armor/shield/unit/mag/tool) sont placés sur les 3 sections._

### Phase 2a — items de classe

#### Skyly (H)

- 0x000305 **BLADE DANCE** → Hard/Skyly/GILLCHIC _13/32768_ (slot vide zone Mines, origine DUBCHIC)
- 0x000306 **BLOODY ART** → Hard/Skyly/CHAOS_BRINGER _5/16384_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000307 **CROSS SCAR** → VeryHard/Skyly/GARANZ _7/1024_ (slot vide zone Mines, origine Box-Mine2)
- 0x000402 **Glaive** → Normal/Skyly/CHAOS_SORCERER _5/4096_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000405 **BRIONAC** → Hard/Skyly/DUBCHIC _13/32768_ (multi-drop, zone Mines pleine)
- 0x000406 **VJAYA** → VeryHard/Skyly/POUILLY_SLIME _5/1024_ (slot vide zone Caves, origine Box-Cave3)
- 0x000407 **GAE BOLG** → Hard/Skyly/CLAW _5/16384_ (multi-drop, zone Ruins pleine)
- 0x000505 **SLICER OF ASSASSIN** → Hard/Skyly/DUBCHIC _13/32768_ (multi-drop, zone Mines pleine)
- 0x000506 **DISKA OF LIBERATOR** → Hard/Skyly/LA_DIMENIAN _5/16384_ (multi-drop, zone Ruins pleine)
- 0x000507 **DISKA OF BRAVEMAN** → Hard/Skyly/CLAW _5/16384_ (multi-drop, zone Ruins pleine)
- 0x001101 **SOUL BANISH** → VeryHard/Skyly/DIMENIAN _13/16384_ (multi-drop, zone Ruins pleine)
- 0x002D00 **RED SABER** → Ultimate/Skyly/GOBOOMA _11/256_ (slot vide zone Forest, origine SAVAGE_WOLF)
- 0x003800 **LAVIS BLADE** → Ultimate/Skyly/DARK_GUNNER _7/4194304_ (slot vide zone Ruins, origine CHAOS_BRINGER)
- 0x003900 **RED DAGGER** → Ultimate/Skyly/NAR_LILY _1/512_ (slot vide zone Caves, origine EVIL_SHARK)
- 0x003F00 **FLIGHT CUTTER** → Ultimate/Skyly/GRASS_ASSASSIN _11/4194304_ (multi-drop, zone Caves pleine)

_Résumé classe Skyly : zone=8, multi-drop=7_

#### Purplenum (R)

- 0x000702 **Blaster** → Normal/Purplenum/CHAOS_BRINGER _5/4096_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000705 **VISKï½°235W** → Hard/Purplenum/GARANZ _13/32768_ (slot vide zone Mines, origine DUBCHIC)
- 0x000706 **WALSï½°MK2** → Hard/Purplenum/CHAOS_SORCERER _5/16384_ (slot vide zone Ruins, origine CLAW)
- 0x000707 **JUSTYï½°23ST** → Hard/Purplenum/DARK_BELRA _5/16384_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000902 **Cannon** → Normal/Purplenum/CHAOS_SORCERER _5/4096_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000905 **CRUSH BULLET** → VeryHard/Purplenum/BULCLAW _5/2048_ (slot vide zone Ruins, origine BULK)
- 0x000906 **METEOR SMASH** → Hard/Purplenum/SO_DIMENIAN _5/16384_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000907 **FINAL IMPACT** → VeryHard/Purplenum/GILLCHIC _5/1024_ (slot vide zone Mines, origine Box-Mine2)
- 0x004300 **HANDGUN:MILLA** → Ultimate/Purplenum/CHAOS_SORCERER _7/4194304_ (slot vide zone Ruins, origine CHAOS_BRINGER)
- 0x006C00 **YASMINKOV 9200M** → Ultimate/Purplenum/CANANE _1/512_ (slot vide zone Mines, origine DUBCHIC)

_Résumé classe Purplenum : zone=10, multi-drop=0_

#### Pinkal (F)

- 0x000B06 **ALIVE AQHU** → Hard/Pinkal/CHAOS_BRINGER _5/16384_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x005100 **EVIL CURST** → VeryHard/Pinkal/BULCLAW _1/524288_ (slot vide zone Ruins, origine CHAOS_SORCERER)
- 0x005C00 **TWINKLE STAR** → Ultimate/Pinkal/CANANE _9/256_ (slot vide zone Mines, origine CANADINE)

_Résumé classe Pinkal : zone=3, multi-drop=0_

### Phase 2b — flex weapons (Saber / Handgun)

#### Skyly

- 0x000602 **Lockgun** (Handgun) → Normal/Skyly/LA_DIMENIAN _5/4096_ (multi-drop, zone Ruins pleine)
- 0x000605 **VARISTA** (Handgun) → Hard/Skyly/EVIL_SHARK _1/1024_ (slot vide zone Caves, origine PAL_SHARK)
- 0x000606 **CUSTOM RAY ver.OO** (Handgun) → Hard/Skyly/PAL_SHARK _1/1024_ (multi-drop, zone Caves pleine)

_Résumé flex Skyly : zone=1, multi-drop=2_

#### Purplenum

- 0x000602 **Lockgun** (Handgun) → Normal/Purplenum/DARK_BELRA _5/4096_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000103 **Pallasch** (Saber) → Normal/Purplenum/DUBCHIC _5/4096_ (multi-drop, zone Mines pleine)
- 0x000105 **DB'S SABER** (Saber) → Hard/Purplenum/BOOMA _5/4096_ (slot vide zone Forest, origine HILDEBEAR)

_Résumé flex Purplenum : zone=2, multi-drop=1_

#### Pinkal

- 0x000103 **Pallasch** (Saber) → Normal/Pinkal/DUBCHIC _5/4096_ (multi-drop, zone Mines pleine)
- 0x000107 **DURANDAL** (Saber) → Normal/Pinkal/CHAOS_BRINGER _7/8192_ (slot vide zone Ruins, origine CLAW)
- 0x000602 **Lockgun** (Handgun) → Normal/Pinkal/DARK_BELRA _5/4096_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x000605 **VARISTA** (Handgun) → Normal/Pinkal/SO_DIMENIAN _7/8192_ (slot vide zone Ruins, origine CLAW)
- 0x000606 **CUSTOM RAY ver.OO** (Handgun) → VeryHard/Pinkal/PAL_SHARK _11/1024_ (slot vide zone Caves, origine GUIL_SHARK)
- 0x000607 **BRAVACE** (Handgun) → VeryHard/Pinkal/BULK _5/512_ (slot vide zone Ruins, origine PAN_ARMS)

_Résumé flex Pinkal : zone=5, multi-drop=1_

### Phase 2c — items neutres (armor/shield/unit/mag/tool)

#### Skyly

- 0x01010C **Dragon Frame** → Normal/Skyly/LA_DIMENIAN _5/4096_ (multi-drop, zone Ruins pleine)
- 0x010117 **Celestial Armor** → Ultimate/Skyly/HILDEBLUE _7/1024_ (slot vide zone Forest, origine GIGOBOOMA)
- 0x01011D **STINK FRAME** → VeryHard/Skyly/POISON_LILY _5/4096_ (multi-drop, zone Caves pleine)
- 0x01011F **D-PARTS ver2.10** → VeryHard/Skyly/POFUILLY_SLIME _7/8192_ (multi-drop, zone Caves pleine)
- 0x010121 **PARASITE WEAR:Nelgal** → Hard/Skyly/CLAW _5/16384_ (multi-drop, zone Ruins pleine)
- 0x010122 **PARASITE WEAR:Vajulla** → VeryHard/Skyly/DIMENIAN _13/16384_ (multi-drop, zone Ruins pleine)
- 0x010124 **GRAVITON PLATE** → Hard/Skyly/CANANE _5/16384_ (multi-drop, zone Mines pleine)
- 0x010127 **CUSTOM FRAME ver.OO** → VeryHard/Skyly/POISON_LILY _5/4096_ (multi-drop, zone Caves pleine)
- 0x01012B **LUMINOUS FIELD** → Ultimate/Skyly/DRAGON _9/8192_ (multi-drop, zone Dragon pleine)
- 0x01012F **VIRUS ARMOR:Lafuteria** → Ultimate/Skyly/SO_DIMENIAN _13/2097152_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x010130 **BRIGHTNESS CIRCLE** → Ultimate/Skyly/POISON_LILY _7/65536_ (multi-drop, zone Caves pleine)
- 0x010131 **AURA FIELD** → Ultimate/Skyly/DARK_BELRA _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x010132 **ELECTRO FRAME** → Ultimate/Skyly/Box-Cave3 _13/1048576_ (multi-drop, zone Caves pleine)
- 0x010133 **SACRED CLOTH** → Ultimate/Skyly/Box-Forest2 _11/262144_ (multi-drop, zone Forest pleine)
- 0x010134 **SMOKING PLATE** → Ultimate/Skyly/Box-Mine2 _7/1048576_ (multi-drop, zone Mines pleine)
- 0x010218 **S-PARTS ver2.01** → VeryHard/Skyly/DEATH_GUNNER _7/16384_ (multi-drop, zone Ruins pleine)
- 0x01021B **FORCE WALL** → VeryHard/Skyly/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021C **RANGER WALL** → VeryHard/Skyly/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021E **ATTRIBUTE WALL** → VeryHard/Skyly/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x010220 **COMBAT GEAR** → VeryHard/Skyly/NANO_DRAGON _5/4096_ (multi-drop, zone Caves pleine)
- 0x010223 **REGENE GEAR ADV.** → VeryHard/Skyly/CANADINE _13/524288_ (multi-drop, zone Mines pleine)
- 0x010225 **CUSTOM BARRIER ver.OO** → Hard/Skyly/DARK_GUNNER _13/32768_ (multi-drop, zone Ruins pleine)
- 0x010226 **DB'S SHIELD** → VeryHard/Skyly/GIGOBOOMA _5/4096_ (multi-drop, zone Forest pleine)
- 0x010227 **RED RING** → Ultimate/Skyly/DARK_FALZ_2 _9/8192_ (multi-drop, zone Dark Falz pleine)
- 0x010229 **STANDSTILL SHIELD** → Ultimate/Skyly/SINOW_GOLD _7/131072_ (multi-drop, zone Mines pleine)
- 0x01022C **GODS SHIELD SUZAKU** → Ultimate/Skyly/BULCLAW _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x01022D **GODS SHIELD GENBU** → Ultimate/Skyly/BULCLAW _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x01022F **GODS SHIELD SEIRYU** → Ultimate/Skyly/BULCLAW _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x010231 **RIKO'S GLASSES** → Ultimate/Skyly/DARK_FALZ_2 _9/8192_ (multi-drop, zone Dark Falz pleine)
- 0x010312 **Dragon/HP** → Normal/Skyly/SINOW_GOLD _3/2048_ (multi-drop, zone Mines pleine)
- 0x01031D **God/Luck** → Normal/Skyly/BULCLAW _5/4096_ (multi-drop, zone Ruins pleine)
- 0x010320 **God/Ability** → VeryHard/Skyly/NAR_LILY _1/32_ (multi-drop, zone Caves pleine)
- 0x010333 **HP/Restorate** → Normal/Skyly/POUILLY_SLIME _13/32_ (multi-drop, zone Caves pleine)
- 0x010335 **HP/Revival** → VeryHard/Skyly/NAR_LILY _1/32_ (multi-drop, zone Caves pleine)
- 0x010337 **TP/Generate** → Hard/Skyly/SINOW_GOLD _9/4096_ (multi-drop, zone Mines pleine)
- 0x010338 **TP/Revival** → VeryHard/Skyly/HIDOOM _11/8192_ (multi-drop, zone Ruins pleine)
- 0x010340 **Devil/Battle** → Hard/Skyly/POFUILLY_SLIME _9/131072_ (multi-drop, zone Caves pleine)
- 0x010341 **God/Battle** → VeryHard/Skyly/MIGIUM _11/8192_ (multi-drop, zone Ruins pleine)
- 0x030B00 **Power Material** → Normal/Skyly/HILDEBEAR _9/4096_ (multi-drop, zone Forest pleine)
- 0x030C01 **Cell of MAG 213** → VeryHard/Skyly/GOBOOMA _9/65536_ (multi-drop, zone Forest pleine)
- 0x030C05 **Heart of Chao** → VeryHard/Skyly/SO_DIMENIAN _11/8388608_ (multi-drop, zone Ruins pleine)
- 0x030D04 **C-bringer's Right Arm** → VeryHard/Skyly/DELSABER _3/4096_ (multi-drop, zone Ruins pleine)
- 0x030D05 **Delsabre's Left Arm** → VeryHard/Skyly/CHAOS_BRINGER _1/524288_ (multi-drop, zone Ruins pleine)
- 0x030D08 **Book of KATANA3** → Normal/Skyly/SINOW_BEAT _5/2048_ (multi-drop, zone Mines pleine)
- 0x030E01 **Dragon's Claw** → Ultimate/Skyly/DRAGON _9/16384_ (multi-drop, zone Dragon pleine)
- 0x030E04 **Parts of Baranz** → Ultimate/Skyly/GARANZ _13/4194304_ (multi-drop, zone Mines pleine)
- 0x030E05 **Belra's Right Arm** → Ultimate/Skyly/DARK_BELRA _5/2097152_ (multi-drop, zone Ruins pleine)
- 0x030E11 **High-level Mag Cell, Eno** → Ultimate/Skyly/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E12 **High-level Mag Armor, Uru** → Ultimate/Skyly/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E13 **Special Gene Flou** → Ultimate/Skyly/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E15 **Parts of "68000"** → Ultimate/Skyly/NANO_DRAGON _3/8192_ (multi-drop, zone Caves pleine)
- 0x030E17 **SH4** → Ultimate/Skyly/GARANZ _7/1048576_ (multi-drop, zone Mines pleine)
- 0x030E19 **Power VR** → Ultimate/Skyly/DARK_BELRA _11/4194304_ (multi-drop, zone Ruins pleine)

_Résumé neutres Skyly : zone=2, multi-drop=51_

#### Purplenum

- 0x01010C **Dragon Frame** → Normal/Purplenum/SO_DIMENIAN _5/4096_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x010118 **HUNTER FIELD** → VeryHard/Purplenum/SAVAGE_WOLF _1/256_ (slot vide zone Forest, origine RAG_RAPPY)
- 0x01011C **SPIRIT GARMENT** → VeryHard/Purplenum/PAL_SHARK _5/4096_ (slot vide zone Caves, origine POISON_LILY)
- 0x01011D **STINK FRAME** → VeryHard/Purplenum/POISON_LILY _5/4096_ (multi-drop, zone Caves pleine)
- 0x01011E **D-PARTS ver1.01** → Hard/Purplenum/EVIL_SHARK _7/8192_ (slot vide zone Caves, origine NANO_DRAGON)
- 0x01011F **D-PARTS ver2.10** → VeryHard/Purplenum/POFUILLY_SLIME _7/8192_ (multi-drop, zone Caves pleine)
- 0x010122 **PARASITE WEAR:Vajulla** → VeryHard/Purplenum/LA_DIMENIAN _13/16384_ (slot vide zone Ruins, origine DIMENIAN)
- 0x010125 **ATTRIBUTE PLATE** → Hard/Purplenum/CANANE _5/16384_ (multi-drop, zone Mines pleine)
- 0x010127 **CUSTOM FRAME ver.OO** → VeryHard/Purplenum/POISON_LILY _5/4096_ (multi-drop, zone Caves pleine)
- 0x010128 **DB'S ARMOR** → Hard/Purplenum/DARK_GUNNER _13/32768_ (multi-drop, zone Ruins pleine)
- 0x01012E **FLAME GARMENT** → Ultimate/Purplenum/DRAGON _9/8192_ (multi-drop, zone Dragon pleine)
- 0x010130 **BRIGHTNESS CIRCLE** → Ultimate/Purplenum/EVIL_SHARK _7/65536_ (slot vide zone Caves, origine POISON_LILY)
- 0x010131 **AURA FIELD** → Ultimate/Purplenum/DARK_BELRA _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x010218 **S-PARTS ver2.01** → VeryHard/Purplenum/DEATH_GUNNER _7/16384_ (multi-drop, zone Ruins pleine)
- 0x01021B **FORCE WALL** → VeryHard/Purplenum/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021C **RANGER WALL** → VeryHard/Purplenum/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021D **HUNTER WALL** → VeryHard/Purplenum/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021E **ATTRIBUTE WALL** → VeryHard/Purplenum/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021F **SECRET GEAR** → VeryHard/Purplenum/NANO_DRAGON _5/4096_ (multi-drop, zone Caves pleine)
- 0x010220 **COMBAT GEAR** → VeryHard/Purplenum/NANO_DRAGON _5/4096_ (multi-drop, zone Caves pleine)
- 0x010223 **REGENE GEAR ADV.** → VeryHard/Purplenum/CANADINE _13/524288_ (multi-drop, zone Mines pleine)
- 0x010227 **RED RING** → Ultimate/Purplenum/DARK_FALZ_2 _9/8192_ (multi-drop, zone Dark Falz pleine)
- 0x01022B **KASAMI BRACER** → Ultimate/Purplenum/GRASS_ASSASSIN _7/262144_ (slot vide zone Caves, origine PAL_SHARK)
- 0x01022D **GODS SHIELD GENBU** → Ultimate/Purplenum/BULCLAW _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x01022F **GODS SHIELD SEIRYU** → Ultimate/Purplenum/BULCLAW _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x010232 **RIKO'S EARRING** → Ultimate/Purplenum/DARK_FALZ_2 _9/8192_ (multi-drop, zone Dark Falz pleine)
- 0x010237 **GREEN RING** → Ultimate/Purplenum/Box-Ruins2 _7/65536_ (multi-drop, zone Ruins pleine)
- 0x010312 **Dragon/HP** → Normal/Purplenum/SINOW_GOLD _3/2048_ (multi-drop, zone Mines pleine)
- 0x01031D **God/Luck** → Normal/Purplenum/BULCLAW _5/4096_ (multi-drop, zone Ruins pleine)
- 0x010333 **HP/Restorate** → Normal/Purplenum/POUILLY_SLIME _13/32_ (multi-drop, zone Caves pleine)
- 0x010335 **HP/Revival** → VeryHard/Purplenum/NAR_LILY _1/32_ (multi-drop, zone Caves pleine)
- 0x010337 **TP/Generate** → Hard/Purplenum/SINOW_GOLD _9/4096_ (multi-drop, zone Mines pleine)
- 0x01033E **God/Technique** → VeryHard/Purplenum/MIGIUM _11/8192_ (multi-drop, zone Ruins pleine)
- 0x010340 **Devil/Battle** → Hard/Purplenum/POFUILLY_SLIME _9/131072_ (multi-drop, zone Caves pleine)
- 0x010341 **God/Battle** → VeryHard/Purplenum/MIGIUM _11/8192_ (multi-drop, zone Ruins pleine)
- 0x030B02 **Evade Material** → Normal/Purplenum/NANO_DRAGON _3/2048_ (multi-drop, zone Caves pleine)
- 0x030C01 **Cell of MAG 213** → VeryHard/Purplenum/GOBOOMA _9/65536_ (multi-drop, zone Forest pleine)
- 0x030D05 **Delsabre's Left Arm** → VeryHard/Purplenum/CHAOS_BRINGER _1/524288_ (multi-drop, zone Ruins pleine)
- 0x030D07 **Book of KATANA2** → Normal/Purplenum/SINOW_BEAT _5/2048_ (multi-drop, zone Mines pleine)
- 0x030E00 **S-red's Arms** → Ultimate/Purplenum/SINOW_GOLD _7/4194304_ (multi-drop, zone Mines pleine)
- 0x030E01 **Dragon's Claw** → Ultimate/Purplenum/DRAGON _9/16384_ (multi-drop, zone Dragon pleine)
- 0x030E05 **Belra's Right Arm** → Ultimate/Purplenum/DARK_BELRA _5/2097152_ (multi-drop, zone Ruins pleine)
- 0x030E11 **High-level Mag Cell, Eno** → Ultimate/Purplenum/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E13 **Special Gene Flou** → Ultimate/Purplenum/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E15 **Parts of "68000"** → Ultimate/Purplenum/POFUILLY_SLIME _3/8192_ (slot vide zone Caves, origine NANO_DRAGON)
- 0x030E17 **SH4** → Ultimate/Purplenum/GARANZ _7/1048576_ (multi-drop, zone Mines pleine)
- 0x030E18 **Modem** → Ultimate/Purplenum/DARK_BELRA _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x030E19 **Power VR** → Ultimate/Purplenum/DARK_BELRA _11/4194304_ (multi-drop, zone Ruins pleine)

_Résumé neutres Purplenum : zone=8, multi-drop=40_

#### Pinkal

- 0x01010C **Dragon Frame** → Normal/Pinkal/LA_DIMENIAN _5/4096_ (multi-drop, zone Ruins pleine)
- 0x010118 **HUNTER FIELD** → VeryHard/Pinkal/SAVAGE_WOLF _1/256_ (slot vide zone Forest, origine RAG_RAPPY)
- 0x01011C **SPIRIT GARMENT** → Hard/Pinkal/DARK_BELRA _5/16384_ (slot vide zone Ruins, origine LA_DIMENIAN)
- 0x01011D **STINK FRAME** → VeryHard/Pinkal/POUILLY_SLIME _5/4096_ (slot vide zone Caves, origine POISON_LILY)
- 0x01011F **D-PARTS ver2.10** → VeryHard/Pinkal/POFUILLY_SLIME _7/8192_ (multi-drop, zone Caves pleine)
- 0x010125 **ATTRIBUTE PLATE** → Hard/Pinkal/GARANZ _5/16384_ (slot vide zone Mines, origine CANANE)
- 0x010127 **CUSTOM FRAME ver.OO** → VeryHard/Pinkal/POISON_LILY _5/4096_ (multi-drop, zone Caves pleine)
- 0x01012B **LUMINOUS FIELD** → Ultimate/Pinkal/DRAGON _9/8192_ (multi-drop, zone Dragon pleine)
- 0x01012D **LOVE HEART** → Ultimate/Pinkal/Box-Mine2 _7/1048576_ (multi-drop, zone Mines pleine)
- 0x01012E **FLAME GARMENT** → Ultimate/Pinkal/DRAGON _9/8192_ (multi-drop, zone Dragon pleine)
- 0x010131 **AURA FIELD** → Ultimate/Pinkal/DARK_GUNNER _11/4194304_ (slot vide zone Ruins, origine DARK_BELRA)
- 0x010218 **S-PARTS ver2.01** → VeryHard/Pinkal/CLAW _7/16384_ (slot vide zone Ruins, origine DEATH_GUNNER)
- 0x01021D **HUNTER WALL** → VeryHard/Pinkal/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021E **ATTRIBUTE WALL** → VeryHard/Pinkal/DARK_GUNNER _9/65536_ (multi-drop, zone Ruins pleine)
- 0x01021F **SECRET GEAR** → VeryHard/Pinkal/NANO_DRAGON _5/4096_ (multi-drop, zone Caves pleine)
- 0x010220 **COMBAT GEAR** → VeryHard/Pinkal/NANO_DRAGON _5/4096_ (multi-drop, zone Caves pleine)
- 0x010223 **REGENE GEAR ADV.** → VeryHard/Pinkal/GARANZ _13/524288_ (slot vide zone Mines, origine CANADINE)
- 0x010225 **CUSTOM BARRIER ver.OO** → Hard/Pinkal/SO_DIMENIAN _13/32768_ (slot vide zone Ruins, origine DARK_GUNNER)
- 0x010227 **RED RING** → Ultimate/Pinkal/DARK_FALZ_2 _9/8192_ (multi-drop, zone Dark Falz pleine)
- 0x010228 **TRIPOLIC SHIELD** → Ultimate/Pinkal/EVIL_SHARK _7/65536_ (slot vide zone Caves, origine POISON_LILY)
- 0x01022C **GODS SHIELD SUZAKU** → Ultimate/Pinkal/HIDOOM _11/4194304_ (slot vide zone Ruins, origine BULCLAW)
- 0x01022D **GODS SHIELD GENBU** → Ultimate/Pinkal/SO_DIMENIAN _11/4194304_ (slot vide zone Ruins, origine BULCLAW)
- 0x01022F **GODS SHIELD SEIRYU** → Ultimate/Pinkal/BULCLAW _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x010231 **RIKO'S GLASSES** → Ultimate/Pinkal/DARK_FALZ_2 _9/8192_ (multi-drop, zone Dark Falz pleine)
- 0x010312 **Dragon/HP** → Normal/Pinkal/SINOW_GOLD _3/2048_ (multi-drop, zone Mines pleine)
- 0x010336 **TP/Restorate** → Normal/Pinkal/POUILLY_SLIME _13/32_ (multi-drop, zone Caves pleine)
- 0x01033D **Devil/Technique** → Hard/Pinkal/POFUILLY_SLIME _9/131072_ (multi-drop, zone Caves pleine)
- 0x01033E **God/Technique** → VeryHard/Pinkal/MIGIUM _11/8192_ (multi-drop, zone Ruins pleine)
- 0x010341 **God/Battle** → VeryHard/Pinkal/MIGIUM _11/8192_ (multi-drop, zone Ruins pleine)
- 0x010342 **State/Maintenance** → Normal/Pinkal/BULCLAW _5/4096_ (multi-drop, zone Ruins pleine)
- 0x030B00 **Power Material** → Normal/Pinkal/HILDEBEAR _9/4096_ (multi-drop, zone Forest pleine)
- 0x030C00 **Cell of MAG 502** → VeryHard/Pinkal/GOBOOMA _9/65536_ (multi-drop, zone Forest pleine)
- 0x030D00 **Sorcerer's Right Arm** → VeryHard/Pinkal/CHAOS_SORCERER _9/2097152_ (multi-drop, zone Ruins pleine)
- 0x030D04 **C-bringer's Right Arm** → VeryHard/Pinkal/DELSABER _3/4096_ (multi-drop, zone Ruins pleine)
- 0x030D08 **Book of KATANA3** → Hard/Pinkal/GILLCHIC _3/256_ (slot vide zone Mines, origine SINOW_BEAT)
- 0x030E00 **S-red's Arms** → Ultimate/Pinkal/SINOW_GOLD _7/4194304_ (multi-drop, zone Mines pleine)
- 0x030E04 **Parts of Baranz** → Ultimate/Pinkal/GARANZ _13/4194304_ (multi-drop, zone Mines pleine)
- 0x030E11 **High-level Mag Cell, Eno** → Ultimate/Pinkal/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E12 **High-level Mag Armor, Uru** → Ultimate/Pinkal/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E13 **Special Gene Flou** → Ultimate/Pinkal/SINOW_BEAT _3/262144_ (multi-drop, zone Mines pleine)
- 0x030E16 **SH2** → Ultimate/Pinkal/GRASS_ASSASSIN _11/131072_ (slot vide zone Caves, origine NANO_DRAGON)
- 0x030E18 **Modem** → Ultimate/Pinkal/DARK_BELRA _11/4194304_ (multi-drop, zone Ruins pleine)
- 0x030E19 **Power VR** → Ultimate/Pinkal/DARK_BELRA _11/4194304_ (multi-drop, zone Ruins pleine)

_Résumé neutres Pinkal : zone=13, multi-drop=30_
