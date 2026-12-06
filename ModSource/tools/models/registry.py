"""Mob registry: modules decorate a builder with @mob("<id>"); the builder returns a geo.Model."""
MOBS = {}

ROSTER = [
    "fishbone_d", "hexapodus", "acidwire", "shrieker", "grand_fisher",
    "gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga",
    "adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci", "adjuchas_sung_sun",
    "vasto_harribel", "vasto_baraggan", "vasto_ulquiorra", "vasto_white", "vasto_horned",
    "plus",
]

# Hitbox (width, height) in blocks, from Design/HollowRoster.md "Size and strength"
HITBOX = {
    "fishbone_d": (2.0, 2.6), "hexapodus": (1.8, 1.4), "acidwire": (1.2, 2.6), "shrieker": (1.4, 1.6),
    "grand_fisher": (2.8, 2.8), "gillian": (4.0, 10.0), "forest_gillian": (4.0, 9.0),
    "evolving_gillian": (4.0, 10.5), "hooleer": (8.0, 9.0), "runuganga": (6.0, 8.0),
    "adjuchas_grimmjow": (1.4, 1.4), "adjuchas_shawlong": (0.9, 2.7), "adjuchas_yylfordt": (1.8, 2.0),
    "adjuchas_apacci": (1.2, 2.2), "adjuchas_sung_sun": (1.2, 1.6), "vasto_harribel": (0.8, 2.0),
    "vasto_baraggan": (1.3, 2.3), "vasto_ulquiorra": (0.8, 2.0), "vasto_white": (0.9, 2.1),
    "vasto_horned": (0.9, 2.1), "plus": (0.6, 1.8),
}

# First-generation animation set (mobs not yet rebuilt to the new shape rules)
REQUIRED = ["misc.idle", "move.walk", "attack.strike", "attack.cast", "misc.die"]
FLIERS = {"shrieker", "vasto_ulquiorra"}

# Mobs rebuilt to the "Shape rules for every model" section (second generation). They must provide the
# full animation table from Design/HollowRoster.md.
CONVERTED = {"fishbone_d", "grand_fisher", "gillian", "vasto_ulquiorra",
             "adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci", "adjuchas_sung_sun", "hexapodus", "acidwire", "shrieker", "forest_gillian", "evolving_gillian", "hooleer", "runuganga", "vasto_harribel", "vasto_baraggan", "vasto_white", "vasto_horned", "plus"}
ROARERS = {"gillian", "forest_gillian", "evolving_gillian", "hooleer", "runuganga",
           "adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt", "adjuchas_apacci", "adjuchas_sung_sun",
           "vasto_harribel", "vasto_baraggan", "vasto_ulquiorra", "vasto_white", "vasto_horned"}
REQUIRED_V2 = ["misc.idle", "move.walk", "attack.strike", "attack.cast", "attack.special", "misc.hurt", "misc.die"]


def required_anims(mid):
    if mid in NPC_ROYAL:
        return list(ROYAL_ANIMS)
    if mid in PASSIVES:
        return list(PASSIVES[mid])
    if mid in NPC_BATCH2:
        return npc2_anims(mid)
    if mid in NPC_STRUCT:
        return npc3_anims(mid)
    if mid in MOUNTS:
        return list(MOUNTS[mid])
    if mid in NPC_ROSTER:
        return npc_anims(mid)
    if mid == "plus":
        return ["misc.idle", "move.walk"] + (["misc.konso"] if mid in CONVERTED else [])
    if mid in CONVERTED:
        return REQUIRED_V2 + (["misc.roar"] if mid in ROARERS else []) + (["move.fly"] if mid in FLIERS else [])
    return REQUIRED + (["move.fly"] if mid in FLIERS else [])


def mob(mid):
    def deco(fn):
        MOBS[mid] = fn
        return fn
    return deco


# ---------------------------------------------------------------------------- player-shaped NPCs (tools/models/npcs)
NPC_ROSTER = [
    "soul_reaper", "jidanbo", "captain_soi_fon", "captain_byakuya", "captain_hitsugaya", "captain_kenpachi",
    "captain_yamamoto", "arrancar", "espada_grimmjow", "espada_grimmjow_released", "espada_nnoitra",
    "espada_nnoitra_released", "espada_ulquiorra", "espada_ulquiorra_released", "espada_ulquiorra_segunda",
    "espada_starrk", "espada_starrk_released", "urahara",
]
# Hitbox (width, height) in blocks, from entity/NpcKind.java (released forms use the base entity's box)
HITBOX.update({
    "soul_reaper": (0.6, 1.9), "jidanbo": (1.6, 3.2), "captain_soi_fon": (0.6, 1.7), "captain_byakuya": (0.6, 1.9),
    "captain_hitsugaya": (0.5, 1.4), "captain_kenpachi": (0.7, 2.1), "captain_yamamoto": (0.6, 1.9),
    "arrancar": (0.6, 1.9), "espada_grimmjow": (0.6, 1.9), "espada_grimmjow_released": (0.6, 1.9),
    "espada_nnoitra": (0.7, 2.35), "espada_nnoitra_released": (0.7, 2.35), "espada_ulquiorra": (0.6, 1.8),
    "espada_ulquiorra_released": (0.6, 1.8), "espada_ulquiorra_segunda": (0.6, 1.8), "espada_starrk": (0.6, 1.9),
    "espada_starrk_released": (0.6, 1.9), "urahara": (0.6, 1.95),
})
NPC_CAPTAINS = {"captain_soi_fon", "captain_byakuya", "captain_hitsugaya", "captain_kenpachi", "captain_yamamoto"}
NPC_FLIERS = {"captain_hitsugaya", "espada_ulquiorra_released", "espada_ulquiorra_segunda"}


def npc_anims(mid):
    if mid == "urahara":
        return ["misc.idle", "move.walk", "misc.hurt", "misc.trade"]
    out = list(REQUIRED_V2)
    if mid in NPC_CAPTAINS:
        out += ["misc.challenge", "misc.yield", "misc.release"]
    if mid.startswith("espada_"):
        out += ["misc.release", "misc.roar"]
    if mid in NPC_FLIERS:
        out.append("move.fly")
    if mid == "jidanbo":
        out.append("attack.slam")
    return out


# ---------------------------------------------------------------------------- batch 2 (expansion NPCs and mount)
# Player-shaped NPCs built by tools/models/npcs (npc_<id>.py), shown on _npc_batch2_contact_sheet.png.
NPC_BATCH2 = [
    "privaron_dordoni", "privaron_dordoni_released", "privaron_cirucci", "privaron_cirucci_released",
    "privaron_gantenbainne", "privaron_gantenbainne_released",
    "exile_chispa", "exile_caparazon", "exile_pinto", "expedition_survivor", "rukongai_merchant",
    "mod_soul", "mod_soul_kon",
]
# Hitbox (width, height) from entity/NpcKind.java, ExileEntity.Role, SurvivorEntity, MerchantEntity, ModSoulEntity
HITBOX.update({
    "privaron_dordoni": (0.6, 1.9), "privaron_dordoni_released": (0.6, 1.9),
    "privaron_cirucci": (0.6, 1.8), "privaron_cirucci_released": (0.6, 1.8),
    "privaron_gantenbainne": (0.7, 2.0), "privaron_gantenbainne_released": (0.7, 2.0),
    "exile_chispa": (0.5, 1.3), "exile_caparazon": (0.6, 2.0), "exile_pinto": (1.2, 3.2),
    "expedition_survivor": (0.6, 1.9), "rukongai_merchant": (0.6, 1.8),
    "mod_soul": (0.6, 1.8), "mod_soul_kon": (0.6, 1.8),
    "bawabawa": (1.8, 1.5),
})
NPC_FLIERS2 = {"privaron_cirucci", "privaron_cirucci_released"}
TRADERS2 = {"exile_chispa", "exile_caparazon", "exile_pinto", "expedition_survivor", "rukongai_merchant"}
# Mounts and companions built by tools/models/mob_<id>.py: exactly the names their entity class plays.
MOUNTS = {"bawabawa": ["misc.idle", "move.walk", "misc.sit", "misc.hurt", "misc.die"]}


def npc2_anims(mid):
    if mid in TRADERS2:
        return ["misc.idle", "move.walk"]
    if mid.startswith("mod_soul"):
        return ["misc.idle", "move.walk", "attack.strike", "misc.hurt", "misc.die"]
    out = list(REQUIRED_V2) + ["misc.release", "misc.roar"]
    if mid in NPC_FLIERS2:
        out.append("move.fly")
    return out


# ---------------------------------------------------------------------------- the Royal Guard (Squad Zero)
# The five peaceful NPCs of the Royal Palace, built by tools/models/npcs (npc_<id>.py on zero_kit.py), shown on
# _squad_zero_sheet.png. They do not fight: the peaceful set (idle, walk, hurt, die).
NPC_ROYAL = ["ichibe_hyosube", "tenjiro_kirinji", "kirio_hikifune", "oetsu_nimaiya", "senjumaru_shutara"]
ROYAL_ANIMS = ["misc.idle", "move.walk", "misc.hurt", "misc.die"]
# Hitbox (width, height): our own estimate from their heights (Bleach Wiki), until the entity class sets them
HITBOX.update({
    "ichibe_hyosube": (1.0, 2.1), "tenjiro_kirinji": (0.7, 2.2), "kirio_hikifune": (0.8, 1.9),
    "oetsu_nimaiya": (0.6, 1.85), "senjumaru_shutara": (0.6, 1.75),
})


# ---------------------------------------------------------------------------- batch 3: the structures' NPCs
# Player-shaped NPCs who live in the generated structures (Visored, Xcution, a wandering Quincy, the proving pit's
# master, Kukaku Shiba, the clinic's doctor), built by tools/models/npcs (npc_<id>.py on struct_kit.py), shown on
# _npc_batch_structures_contact_sheet.png. Every one has the full fighting set (the entity decides what it plays;
# a missing name falls back, entity/Anim.java), plus the extras below. visored_shinji_released is Shinji with his
# Hollow mask on (the entity must return it as the model key once he puts the mask on, as Espada do).
NPC_STRUCT = ["visored_shinji", "visored_shinji_released", "xcution_ginjo", "quincy_wanderer", "pit_master",
              "kukaku_shiba", "clinic_doctor"]
NPC_STRUCT_EXTRA = {"visored_shinji": ["misc.release"], "visored_shinji_released": ["misc.release", "misc.roar"],
                    "xcution_ginjo": ["misc.release"], "pit_master": ["misc.roar"]}
# Hitbox (width, height): our own estimate until entity/NpcKind.java sets them
HITBOX.update({
    "visored_shinji": (0.6, 1.9), "visored_shinji_released": (0.6, 1.9), "xcution_ginjo": (0.6, 1.95),
    "quincy_wanderer": (0.6, 1.9), "pit_master": (0.8, 2.3), "kukaku_shiba": (0.6, 1.8), "clinic_doctor": (0.6, 1.9),
})


def npc3_anims(mid):
    return list(REQUIRED_V2) + NPC_STRUCT_EXTRA.get(mid, [])


# ---------------------------------------------------------------------------- passive creatures (Soul Society wildlife)
# Design/HollowRoster.md "Passive creatures". Built by tools/models/mob_<id>.py on tools/models/passive_kit.py.
# No bone is named `head` (the renderer would turn it toward the look direction).
PASSIVES = {
    "hell_butterfly": ["misc.idle", "move.fly", "misc.die"],
    "spirit_koi": ["move.swim", "misc.idle", "misc.flop", "misc.die"],
    "rukon_ayu": ["move.swim", "misc.idle", "misc.flop", "misc.die"],
}
HITBOX.update({"hell_butterfly": (0.3, 0.3), "spirit_koi": (0.7, 0.4), "rukon_ayu": (0.4, 0.25)})
# Extra textures on the same model and UV layout: textures/entity/<id>_<suffix>.png
TEX_VARIANTS = {"spirit_koi": ["gold", "kuchiki"]}
