#!/usr/bin/env python3
"""EP Ludicrous rate lookup table.

Maps (enemy_internal_name, item_name) -> Fraction probability.
Used to override vanilla rates at Ultimate in the redesigned JSON.

Source: psopalace.sylverant.net/drops.html (Ludicrous Mode).
Section-specific variations are averaged/modalized; the table gives
a single canonical rate per (enemy, item).
"""

from fractions import Fraction


def f(num, den):
    return Fraction(num, den)


# Ultimate / Ludicrous rates — enemies
# Using the modal (most frequent) rate across sections, or the mid-range if
# rates vary. Variations are typically ±15 %.
EP_ULTIMATE_ENEMY = {
    # Forest
    ('BOOMA', 'SOUL BANISH'):          f(1, 284),
    ('BOOMA', 'HARISEN BATTLE FAN'):   f(1, 284),
    ('GOBOOMA', 'RED HANDGUN'):        f(1, 61),
    ('GIGOBOOMA', 'MONKEY KING BAR'):  f(1, 366),
    ('GIGOBOOMA', 'TWIN BRAND'):       f(1, 366),
    ('RAG_RAPPY', 'Cell of Mag 502'):  f(1, 293),
    ('RAG_RAPPY', 'Cell of MAG 213'):  f(1, 293),
    ('AL_RAPPY', 'Sound Source FM'):   f(7, 8),
    ('MOTHMANT', 'GUARD WAVE'):        f(1, 133),
    ('MONEST', 'GUARD WAVE'):          f(1, 133),
    ('SAVAGE_WOLF', 'RED SABER'):      f(1, 66),
    ('BARBAROUS_WOLF', 'AGITO'):       f(1, 126),
    ('BARBAROUS_WOLF', 'BRANCH OF PAKUPAKU'): f(1, 126),
    ('BARBAROUS_WOLF', 'GODS SHIELD BYAKKO'): f(7, 524288),  # not EP — keep vanilla
    ('HILDEBEAR', 'THE SIGH OF A GOD'): f(1, 55),
    ('HILDEBEAR', "MADAM'S UMBRELLA"): f(1, 55),
    ('HILDEBLUE', 'FROZEN SHOOTER'):   f(7, 8),
    # Dragon
    ('DRAGON', "Dragon's Claw"):       f(1, 39),
    ('DRAGON', 'FLAME GARMENT'):       f(1, 39),
    ('DRAGON', 'LUMINOUS FIELD'):      f(1, 39),   # inferred: same tier
    # Caves
    ('EVIL_SHARK', 'RED DAGGER'):      f(1, 213),
    ('EVIL_SHARK', 'CHAIN SAWD'):      f(1, 53),
    ('GUIL_SHARK', 'RED SLICER'):      f(1, 73),
    ('GUIL_SHARK', 'RED MECHGUN'):     f(1, 73),
    ('PAL_SHARK', 'CADUCEUS'):         f(1, 284),
    ('PAL_SHARK', 'DEMONIC FORK'):     f(1, 284),
    ('PAL_SHARK', 'KASAMI BRACER'):    f(1, 284),  # same tier inference
    ('POISON_LILY', 'TRIPOLIC SHIELD'): f(1, 488),
    ('POISON_LILY', 'BRIGHTNESS CIRCLE'): f(1, 525),
    ('NAR_LILY', 'YASMINKOV 3000R'):   f(7, 8),
    ('NANO_DRAGON', 'SH2'):            f(1, 190),
    ('NANO_DRAGON', 'Parts of "68000"'): f(1, 155),
    ('GRASS_ASSASSIN', 'RED SWORD'):   f(1, 66),
    ('GRASS_ASSASSIN', 'RED PARTISAN'): f(1, 66),
    ('PAN_ARMS', 'FLOWER CANE'):       f(1, 63),
    ('PAN_ARMS', "P-arm's Arms"):      f(1, 63),   # inferred: same tier
    ('HIDOOM', 'PANZER FAUST'):        f(1, 71),
    ('MIGIUM', 'WINDMILL'):            f(1, 63),
    ('POFUILLY_SLIME', 'LAVIS CANNON'): f(1, 836),
    ('POUILLY_SLIME', 'TWIN BLAZE'):   f(7, 8),
    # De Rol Le
    ('DE_ROL_LE', 'Heart of Pian'):    f(1, 47),
    ('DE_ROL_LE', 'Heart of Chao'):    f(1, 47),
    # Mines
    ('GILLCHIC', 'Parts of RoboChao'): f(1, 975),
    ('GILLCHIC', 'Heart of Opa Opa'):  f(1, 975),
    ('DUBCHIC', 'YASMINKOV 9200M'):    f(1, 146),
    ('CANADINE', 'TWINKLE STAR'):      f(1, 81),
    ('CANADINE', 'SUMMIT MOON'):       f(1, 81),
    ('CANADINE_GROUP', 'TWINKLE STAR'): f(1, 81),
    ('CANADINE_GROUP', 'SUMMIT MOON'): f(1, 81),
    ('CANANE', 'Power VR'):            f(1, 86),
    ('CANANE', 'Modem'):               f(1, 86),
    ('SINOW_BEAT', 'ANTI ANDROID RIFLE'): f(1, 244),
    ('SINOW_BEAT', 'TWIN PSYCHOGUN'):  f(1, 244),
    ('SINOW_BEAT', "S-beat's Arms"):   f(1, 95),   # inferred from VH EP
    ('SINOW_GOLD', "S-Red's Arms"):    f(1, 61),
    ('SINOW_GOLD', "S-red's Arms"):    f(1, 61),
    ('SINOW_GOLD', 'STANDSTILL SHIELD'): f(1, 113),
    ('GARANZ', 'Parts of Baranz'):     f(1, 75),
    ('GARANZ', 'SH4'):                 f(1, 86),
    # Vol Opt
    ('VOL_OPT_2', 'Joint Parts'):      f(1, 47),
    # Ruins
    ('DIMENIAN', 'ANCIENT SABER'):     f(1, 107),
    ('DIMENIAN', 'TWIN CHAKRAM'):      f(1, 621),
    ('LA_DIMENIAN', 'IMPERIAL PICK'):  f(1, 46),
    ('SO_DIMENIAN', 'HANDGUN:GULD'):   f(1, 731),
    ('SO_DIMENIAN', 'HANDGUN:MILLA'):  f(1, 731),
    ('CLAW', 'YASMINKOV 2000H'):       f(1, 759),
    ('CLAW', 'YASMINKOV 7000V'):       f(1, 759),
    ('BULK', 'GODS SHIELD SUZAKU'):    f(1, 113),
    ('BULK', 'GODS SHIELD GENBU'):     f(1, 113),
    ('BULCLAW', 'GODS SHIELD SUZAKU'): f(1, 98),
    ('BULCLAW', 'GODS SHIELD GENBU'):  f(1, 98),
    ('BULCLAW', 'GODS SHIELD SEIRYU'): f(1, 98),   # inferred
    ('BULCLAW', 'GODS SHIELD BYAKKO'): f(1, 98),   # inferred
    ('DELSABER', 'SEALED J-SWORD'):    f(1, 650),
    ('DELSABER', 'HUGE BATTLE FAN'):   f(1, 455),
    ('DELSABER', "Delsaber's Right Arm"): f(1, 126),
    ('DELSABER', "Delsaber's Left Arm"):  f(1, 126),
    ('CHAOS_SORCERER', 'PSYCHO WAND'): f(1, 488),
    ('CHAOS_SORCERER', "C-sorcerer's Right Arm"): f(1, 146),
    ('CHAOS_SORCERER', "Sorcerer's Right Arm"): f(1, 146),
    ('CHAOS_SORCERER', 'TECHNICAL CROZIER'): f(1, 315),  # Cave-box tier
    ('DARK_BELRA', 'SPREAD NEEDLE'):   f(1, 171),
    ('DARK_BELRA', "Belra's Right Arm"): f(1, 171),
    ('DARK_GUNNER', 'HEAVEN PUNISHER'): f(1, 650),
    ('DEATH_GUNNER', 'HEAVEN PUNISHER'): f(1, 650),
    ('CHAOS_BRINGER', 'LAVIS BLADE'):  f(1, 332),
    ('CHAOS_BRINGER', 'METEOR CUDGEL'): f(1, 179),
    ('CHAOS_BRINGER', "C-bringer's Right Arm"): f(1, 65),
}


# Box rates — Ludicrous
# Key: (box_name, item_name)
EP_ULTIMATE_BOX = {
    # Forest
    ('Box-Forest1', 'STAG CUTLERY'):             f(1, 146),
    ('Box-Forest1', 'SILENCE CLAW'):             f(1, 146),
    ('Box-Forest1', 'PARASITE WEAR:Nelgal'):     f(1, 146),
    ('Box-Forest1', 'TP Material'):              f(1, 85),
    ('Box-Forest2', "HANTER'S SHELL"):           f(1, 293),
    ('Box-Forest2', 'INFERNO BAZOOKA'):          f(1, 146),
    ('Box-Forest2', 'BRAVE KNUCKLE'):            f(1, 146),
    ('Box-Forest2', 'TP Material'):              f(1, 85),
    # Caves
    ('Box-Cave1', 'LUMINOUS FIELD'):             f(1, 585),
    ('Box-Cave1', 'TECHNICAL CROZIER'):          f(1, 315),
    ('Box-Cave1', 'TP Material'):                f(1, 57),
    ('Box-Cave2', 'AURA FIELD'):                 f(1, 910),
    ('Box-Cave2', 'FLAME VISIT'):                f(1, 146),
    ('Box-Cave2', 'TP Material'):                f(1, 57),
    ('Box-Cave3', 'ELECTRO FRAME'):              f(1, 745),
    ('Box-Cave3', 'DF FIELD'):                   f(1, 745),
    ('Box-Cave3', 'ANGRY FIST'):                 f(1, 114),
    ('Box-Cave3', 'CHAIN SAWD'):                 f(1, 114),
    ('Box-Cave3', 'TP Material'):                f(1, 57),
    # Mines
    ('Box-Mine1', 'REVIVAL GARMENT'):            f(1, 228),
    ('Box-Mine1', 'SPIRIT GARMENT'):             f(1, 228),
    ('Box-Mine2', 'SMOKING PLATE'):              f(1, 819),
    ('Box-Mine2', 'LOVE HEART'):                 f(1, 819),
    ('Box-Mine2', 'MAGICAL PIECE'):              f(1, 315),
    ('Box-Mine2', 'HOLY RAY'):                   f(1, 158),
    ('Box-Mine2', 'ELYSION'):                    f(1, 158),
    # Ruins
    ('Box-Ruins1', 'GODS SHIELD SEIRYU'):        f(1, 745),
    ('Box-Ruins1', 'KASAMI BRACER'):             f(1, 745),
    ('Box-Ruins1', 'GODS SHIELD BYAKKO'):        f(1, 228),
    ('Box-Ruins1', 'Book of KATANA1'):           f(1, 512),
    ('Box-Ruins1', 'Book of KATANA 1'):          f(1, 512),
    ('Box-Ruins1', 'HOLY RAY'):                  f(1, 158),
    ('Box-Ruins1', 'MAGICAL PIECE'):             f(1, 315),
    ('Box-Ruins2', 'SACRED CLOTH'):              f(1, 910),
    ('Box-Ruins2', 'PURPLE RING'):               f(1, 819),
    ('Box-Ruins2', 'GREEN RING'):                f(1, 819),
    ('Box-Ruins2', 'Book of KATANA2'):           f(1, 512),
    ('Box-Ruins2', 'Book of KATANA 2'):          f(1, 512),
    ('Box-Ruins3', "RIKO'S GLASSES"):            f(1, 819),
    ('Box-Ruins3', "RIKO'S EARRING"):            f(1, 819),
    ('Box-Ruins3', 'VIRUS ARMOR:Lafuteria'):     f(1, 1024),
    ('Box-Ruins3', 'Book of KATANA3'):           f(1, 512),
    ('Box-Ruins3', 'Book of KATANA 3'):          f(1, 512),
}


# Very Hard rates from EP (boss arms/heads)
EP_VH = {
    ('HILDEBEAR', "Hildebear's Head"): f(1, 43),
    ('HILDEBLUE', "Hildeblue's Head"): f(7, 8),
    ('PAN_ARMS', "P-arm's Arms"):      f(1, 41),
    ('SINOW_BEAT', "S-beat's Arms"):   f(1, 95),
    ('DELSABER', "Delsaber's Right Arm"): f(1, 126),
    ('DELSABER', "Delsaber's Left Arm"):  f(1, 126),
    ('CHAOS_SORCERER', "C-sorcerer's Right Arm"): f(1, 146),
    ('CHAOS_BRINGER', "C-bringer's Right Arm"): f(1, 65),
}


def lookup(enemy, item_name, difficulty):
    """Look up the EP rate for (enemy, item). Return Fraction or None."""
    if difficulty == 'Ultimate':
        if enemy.startswith('Box-'):
            return EP_ULTIMATE_BOX.get((enemy, item_name))
        return EP_ULTIMATE_ENEMY.get((enemy, item_name))
    if difficulty == 'VeryHard':
        return EP_VH.get((enemy, item_name))
    return None
