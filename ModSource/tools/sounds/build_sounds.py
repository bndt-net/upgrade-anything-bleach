"""Writes the mod's creature sound events: assets/bleachmod/sounds.json and the subtitle fragment tools/lang/sounds.json.

Run from anywhere:  python ModSource/tools/sounds/build_sounds.py   (then python ModSource/tools/build_lang.py)

Every event here is built ONLY from sound files that ship with vanilla Minecraft (referenced as "minecraft:<path>",
re-pitched and re-weighted). Nothing is downloaded, recorded or ripped; no .ogg is added to the mod. The ids must match
com.bleachmod.entity.CreatureSoundEvents; which creature or move plays which event lives in CreatureSounds.

If the NeoForm asset index is found in the Gradle cache, every vanilla path is checked against it.
"""
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
OUT = TOOLS.parent / "src" / "main" / "resources" / "assets" / "bleachmod" / "sounds.json"
LANG = TOOLS / "lang" / "sounds.json"


def files(stem: str, n: int, pitch: float = 1.0, volume: float = 1.0, start: int = 1, sep: str = "") -> list:
    """stem1..stemN (or stem_1.. with sep='_') at one pitch and volume."""
    return [snd(f"{stem}{sep}{i}", pitch, volume) for i in range(start, start + n)]


PITCH_FLOOR = 0.5  # the client clamps (play pitch x file pitch) to 0.5..2.0 (SoundEngine.calculatePitch)


def snd(path: str, pitch: float = 1.0, volume: float = 1.0, weight: int = 1) -> dict:
    pitch = max(PITCH_FLOOR, pitch)
    s = {"name": "minecraft:" + path}
    if pitch != 1.0:
        s["pitch"] = pitch
    if volume != 1.0:
        s["volume"] = volume
    if weight != 1:
        s["weight"] = weight
    return s


# id (under bleachmod:) -> (subtitle, [sounds])
EVENTS = {
    # ---------------------------------------------------------------- ordinary Hollows: hollow, echoing, inhuman
    "entity.hollow.wail": ("Hollow wails",
        files("mob/ghast/moan", 7, 0.7) + files("mob/phantom/idle", 5, 0.55, 0.8)),
    "entity.hollow.hurt": ("Hollow shrieks",
        files("mob/ghast/scream", 5, 0.75, 0.8) + files("mob/vex/hurt", 2, 0.6)),
    "entity.hollow.death": ("Hollow dissolves",
        files("mob/vex/death", 2, 0.45) + [snd("mob/ghast/death", 0.6, 0.6), snd("mob/allay/death1", 0.4, 0.6)]),
    "entity.hollow.roar": ("Hollow roars",
        files("mob/ravager/roar", 4, 0.85)),
    "entity.hexapodus.chitter": ("Hexapodus chitters",
        files("mob/silverfish/say", 4, 0.7) + files("mob/spider/say", 4, 1.3, 0.6)),
    "entity.acidwire.hiss": ("Acidwire hisses",
        files("mob/spider/say", 4, 0.7) + [snd("random/fizz", 0.6, 0.6, 2)]),
    "entity.shrieker.shriek": ("Shrieker shrieks",
        files("block/sculk_shrieker/shriek", 5, 1.2, 0.7) + files("mob/vex/charge", 3, 0.8)),
    "entity.grand_fisher.lure": ("Something calls softly",
        files("mob/allay/idle_without_item", 4, 0.6, 0.5) + files("mob/vex/idle", 4, 0.45, 0.5)),
    # ---------------------------------------------------------------- Menos Grande: slow, enormous, low, carries far
    "entity.menos.moan": ("Menos moans",
        files("mob/ghast/moan", 7, 0.4) + files("mob/guardian/elder_idle", 4, 0.45)),
    "entity.menos.hurt": ("Menos bellows",
        files("mob/warden/hurt_", 4, 0.6, sep="") + files("mob/ghast/scream", 5, 0.4, 0.8)),
    "entity.menos.death": ("Menos dissolves",
        [snd("mob/guardian/elder_death", 0.5), snd("mob/ghast/death", 0.35)]),
    "entity.menos.step": ("Ground shakes",
        files("mob/warden/step_", 4, 0.6, sep="") + files("mob/ravager/step", 5, 0.5)),
    "entity.menos.roar": ("Menos roars",
        files("mob/ravager/roar", 4, 0.5) + files("mob/enderdragon/growl", 4, 0.45)),
    "entity.sand.rumble": ("Sand rumbles",
        files("block/sand/sand", 9, 0.5, 3.0) + [snd("mob/warden/dig", 0.6, 0.7, 2)]),
    # ---------------------------------------------------------------- Adjuchas and Vasto Lorde
    "entity.adjuchas.growl": ("Adjuchas growls",
        files("mob/polarbear/warning", 3, 0.75) + files("mob/ghast/moan", 4, 0.9, 0.6)),
    "entity.vasto.breath": ("Cold reiatsu stirs",
        files("mob/breeze/idle", 4, 0.55, 0.6) + files("enchant/soulspeed/soulspeed", 4, 0.5, 0.8)),
    "entity.vasto.hurt": ("Vasto Lorde winces",
        files("damage/hit", 3, 0.85)),
    "entity.vasto.death": ("Vasto Lorde fades",
        [snd("block/beacon/deactivate", 0.6), snd("mob/vex/death1", 0.4), snd("mob/vex/death2", 0.4)]),
    "entity.reiatsu.pressure": ("Spiritual pressure surges",
        files("block/respawn_anchor/charge", 3, 0.5) + [snd("mob/guardian/curse", 0.5, 0.5)]),
    # ---------------------------------------------------------------- Cero and Bala
    "entity.cero.charge": ("Cero charges",
        [snd("block/beacon/activate", 1.4)]),
    "entity.cero.fire": ("Cero fires",
        files("mob/warden/sonic_boom", 4, 0.85)),
    "entity.bala.fire": ("Bala fires",
        [snd("mob/breeze/shoot", 1.3), snd("mob/breeze/shoot", 1.45)]),
    # ---------------------------------------------------------------- people: Soul Reapers, captains, Arrancar, traders
    "entity.npc.hurt": ("Fighter grunts",
        files("damage/hit", 3)),
    "entity.npc.death": ("Fighter collapses",
        files("damage/hit", 3, 0.7, 0.8) + [snd("damage/fallbig", 0.8, 0.8)]),
    "entity.npc.blade": ("Blade swings",
        files("entity/player/attack/sweep", 7, 1.1, 0.7)),
    "entity.npc.blade_ring": ("Steel rings",
        [snd("random/anvil_land", 1.9, 0.2), snd("random/anvil_land", 2.0, 0.2)] + files("block/chain/break", 4, 1.6, 0.6)),
    "entity.npc.flash_step": ("Flash step",
        files("entity/player/attack/sweep", 4, 1.9, 0.6) + files("mob/phantom/swoop", 4, 1.6, 0.5)),
    "entity.trader.trade": ("Coins clink",
        files("block/chain/step", 6, 1.8, 0.5)),
    # ---------------------------------------------------------------- releases: Shikai, Bankai, Resurreccion
    "entity.release.senbonzakura": ("Petals scatter",
        files("block/amethyst_cluster/break", 4, 1.4, 0.8) + files("random/glass", 3, 1.6, 0.4)),
    "entity.release.hyorinmaru": ("Ice cracks",
        files("random/glass", 3, 0.6) + files("block/powder_snow/break", 4, 0.6)),
    "entity.release.ryujin_jakka": ("Flames roar",
        [snd("mob/ghast/fireball4", 0.5, 1.0, 2)] + files("mob/blaze/breathe", 4, 0.5)),
    "entity.release.suzumebachi": ("Suzumebachi stings",
        [snd("mob/bee/sting", 1.6), snd("mob/bee/sting", 1.8)]),
    "entity.release.kenpachi": ("Reiatsu clangs",
        [snd("block/bell/bell_use01", 0.55, 0.8), snd("block/bell/bell_use02", 0.55, 0.8)]),
    "entity.release.resurreccion": ("Resurrección bursts",
        files("random/explode", 4, 0.5) + files("item/trident/thunder", 2, 0.55)),
    # ---------------------------------------------------------------- others
    "entity.kototsu.rumble": ("Kototsu rushes",
        [snd("minecart/base", 0.45)]),
    "entity.kototsu.roar": ("Kototsu roars",
        files("mob/ravager/roar", 4, 0.45) + files("mob/enderdragon/growl", 4, 0.4)),
    "entity.bawabawa.hurt": ("Bawabawa groans",
        files("mob/sniffer/hurt", 3, 0.6)),
    "entity.bawabawa.death": ("Bawabawa dies",
        files("mob/sniffer/death", 2, 0.5)),
    "entity.jidanbo.step": ("Heavy footfalls",
        files("mob/irongolem/walk", 4, 0.6)),
    "entity.plus.ambient": ("Chain of Fate clinks",
        files("block/chain/step", 6, 1.3, 0.35) + files("mob/allay/idle_without_item", 4, 0.65, 0.3)),
    "entity.plus.hurt": ("Lost soul whimpers",
        [snd("mob/allay/hurt1", 0.9, 0.6), snd("mob/allay/hurt2", 0.9, 0.6)]),
    "entity.mod_soul.chirp": ("Mod soul chirps",
        files("mob/allay/idle_without_item", 4, 1.2, 0.3)),
    "entity.mod_soul.hurt": ("Mod soul yelps",
        files("damage/hit", 3, 1.5)),
    "entity.mod_soul.death": ("Mod soul pops out",
        [snd("random/pop", 0.7)] + files("enchant/soulspeed/soulspeed", 3, 1.3, 0.8)),
}


def vanilla_index() -> set | None:
    """Sound paths in the newest NeoForm asset index in the Gradle cache, or None if there is none."""
    root = Path.home() / ".gradle" / "caches" / "neoformruntime" / "assets" / "indexes"
    indexes = sorted(root.glob("*.json"), key=lambda p: p.stat().st_mtime) if root.is_dir() else []
    if not indexes:
        return None
    objects = json.loads(indexes[-1].read_text(encoding="utf-8"))["objects"]
    return {k[len("minecraft/sounds/"):-len(".ogg")] for k in objects if k.startswith("minecraft/sounds/") and k.endswith(".ogg")}


def main() -> int:
    known = vanilla_index()
    missing = []
    sounds_json, lang = {}, {}
    for event, (subtitle, entries) in EVENTS.items():
        key = "subtitles.bleachmod." + event
        sounds_json[event] = {"subtitle": key, "sounds": entries}
        lang[key] = subtitle
        if known is not None:
            missing += [f"{event}: {e['name']}" for e in entries if e["name"][len("minecraft:"):] not in known]
    if missing:
        print("Not in the vanilla asset index:\n  " + "\n  ".join(missing))
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(sounds_json, indent=2) + "\n", encoding="utf-8")
    LANG.write_text(json.dumps(lang, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    checked = "checked against the vanilla asset index" if known is not None else "NOT checked (no asset index found)"
    print(f"Wrote {len(sounds_json)} events to {OUT} and {len(lang)} subtitles to {LANG}; files {checked}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
