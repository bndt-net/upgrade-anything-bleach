"""Writes the mod's sound events: assets/bleachmod/sounds.json and the subtitle fragment tools/lang/sounds.json.

Run from anywhere:  python ModSource/tools/sounds/synth_sounds.py   (only when the audio itself changes)
                    python ModSource/tools/sounds/build_sounds.py
                    python ModSource/tools/build_lang.py

Two kinds of sound go into an event:
  own(...)  the mod's own synthesized files, assets/bleachmod/sounds/<group>/<name><n>.ogg, made by synth_sounds.py
            from maths alone (nothing downloaded, recorded or ripped);
  files / snd(...)  plain vanilla files ("minecraft:<path>"), re-pitched, kept only for utility sounds (sand, chain,
            glass, sweep, hits) and never for the creature voices: those all sound like the mod now, not a ghast.
The ids must match com.bleachmod.entity.CreatureSoundEvents (creature events) and TechniqueSoundEvents (technique.*);
which creature or move plays which event lives in CreatureSounds.

Other lanes' events: put them in tools/sounds/fragments/<lane>.json (same shape as sounds.json); they are merged in.
An entry found in the existing sounds.json that neither this table nor a fragment defines is kept too, with a warning.

If the NeoForm asset index is found in the Gradle cache, every vanilla path is checked against it; every own file is
checked on disk.
"""
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
ASSETS = TOOLS.parent / "src" / "main" / "resources" / "assets" / "bleachmod"
OUT = ASSETS / "sounds.json"
LANG = TOOLS / "lang" / "sounds.json"
FRAGMENTS = Path(__file__).resolve().parent / "fragments"


def files(stem: str, n: int, pitch: float = 1.0, volume: float = 1.0, start: int = 1, sep: str = "") -> list:
    """Vanilla stem1..stemN (or stem_1.. with sep='_') at one pitch and volume."""
    return [snd(f"{stem}{sep}{i}", pitch, volume) for i in range(start, start + n)]


PITCH_FLOOR = 0.5  # the client clamps (play pitch x file pitch) to 0.5..2.0 (SoundEngine.calculatePitch)


def entry(name: str, pitch: float, volume: float, weight: int) -> dict:
    pitch = max(PITCH_FLOOR, pitch)
    s = {"name": name}
    if pitch != 1.0:
        s["pitch"] = pitch
    if volume != 1.0:
        s["volume"] = volume
    if weight != 1:
        s["weight"] = weight
    return s


def snd(path: str, pitch: float = 1.0, volume: float = 1.0, weight: int = 1) -> dict:
    """One vanilla file."""
    return entry("minecraft:" + path, pitch, volume, weight)


def own(stem: str, n: int, pitch: float = 1.0, volume: float = 1.0, weight: int = 1) -> list:
    """The mod's own files sounds/<stem>1..N.ogg."""
    return [entry(f"bleachmod:{stem}{i}", pitch, volume, weight) for i in range(1, n + 1)]


# id (under bleachmod:) -> (subtitle, [sounds])
EVENTS = {
    # ---------------------------------------------------------------- ordinary Hollows: a masked, echoing howl
    "entity.hollow.wail": ("Hollow wails", own("hollow/wail", 4)),
    "entity.hollow.hurt": ("Hollow shrieks", own("hollow/hurt", 4)),
    "entity.hollow.death": ("Hollow dissolves", own("hollow/death", 3)),
    "entity.hollow.roar": ("Hollow roars", own("hollow/roar", 3)),
    "entity.hollow.bite": ("Hollow jaws snap", own("hollow/bite", 3)),
    "entity.hexapodus.chitter": ("Hexapodus chitters",
        files("mob/silverfish/say", 4, 0.7) + files("mob/spider/say", 4, 1.3, 0.6)),
    "entity.acidwire.hiss": ("Acidwire hisses",
        files("mob/spider/say", 4, 0.7) + [snd("random/fizz", 0.6, 0.6, 2)]),
    "entity.shrieker.shriek": ("Shrieker shrieks", own("hollow/shriek", 3)),
    "entity.grand_fisher.lure": ("Something calls softly",
        files("mob/allay/idle_without_item", 4, 0.6, 0.5) + files("mob/vex/idle", 4, 0.45, 0.5)),
    # ---------------------------------------------------------------- Menos Grande: an enormous slow fog-horn drone
    "entity.menos.moan": ("Menos moans", own("menos/moan", 4)),
    "entity.menos.hurt": ("Menos bellows", own("menos/hurt", 3)),
    "entity.menos.death": ("Menos dissolves", own("menos/death", 3)),
    "entity.menos.step": ("Ground shakes", own("menos/step", 3)),
    "entity.menos.roar": ("Menos roars", own("menos/roar", 3)),
    "entity.sand.rumble": ("Sand rumbles",
        files("block/sand/sand", 9, 0.5, 3.0) + own("menos/sand", 3, weight=3)),
    # ---------------------------------------------------------------- Adjuchas (animal) and Vasto Lorde (cold, human)
    "entity.adjuchas.growl": ("Adjuchas growls", own("adjuchas/growl", 4)),
    "entity.vasto.breath": ("Cold reiatsu stirs", own("vasto/breath", 3)),
    "entity.vasto.hurt": ("Vasto Lorde winces", own("vasto/hurt", 3)),
    "entity.vasto.death": ("Vasto Lorde fades", own("vasto/death", 2)),
    "entity.vasto.roar": ("Vasto Lorde shouts", own("vasto/roar", 2)),
    "entity.reiatsu.pressure": ("Spiritual pressure surges",
        own("technique/pressure_drone", 2, weight=2) + files("block/respawn_anchor/charge", 2, 0.5, 0.6)),
    # ---------------------------------------------------------------- Cero and Bala
    "entity.cero.charge": ("Cero charges", own("technique/cero_charge", 2)),
    "entity.cero.fire": ("Cero fires", own("technique/cero_fire", 3)),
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
    "entity.npc.flash_step": ("Flash step", own("technique/shunpo", 4)),
    "entity.trader.trade": ("Coins clink",
        files("block/chain/step", 6, 1.8, 0.5)),
    # ---------------------------------------------------------------- releases: Shikai, Bankai, Resurreccion
    "entity.release.senbonzakura": ("Petals scatter",
        own("technique/petal_swarm", 2, weight=2) + files("block/amethyst_cluster/break", 4, 1.4, 0.5)),
    "entity.release.hyorinmaru": ("Ice cracks",
        own("technique/ice_crack", 3, weight=2) + files("random/glass", 3, 0.6, 0.7)),
    "entity.release.ryujin_jakka": ("Flames roar",
        own("technique/flame_roar", 2, weight=2) + files("mob/blaze/breathe", 4, 0.5, 0.6)),
    "entity.release.suzumebachi": ("Suzumebachi stings",
        own("technique/sting_hit", 3, weight=2) + [snd("mob/bee/sting", 1.6), snd("mob/bee/sting", 1.8)]),
    "entity.release.kenpachi": ("Reiatsu clangs",
        [snd("block/bell/bell_use01", 0.55, 0.8), snd("block/bell/bell_use02", 0.55, 0.8)]),
    "entity.release.resurreccion": ("Resurrección bursts",
        files("random/explode", 4, 0.5) + files("item/trident/thunder", 2, 0.55)),
    # ---------------------------------------------------------------- others
    "entity.kototsu.rumble": ("Kototsu rushes",
        [snd("minecart/base", 0.45)]),
    "entity.kototsu.roar": ("Kototsu roars", own("menos/kototsu_roar", 2)),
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
    # ---------------------------------------------------------------- technique one-shots for the VFX and combat lanes
    "technique.slash": ("Blade cuts the air", own("technique/slash", 3)),
    "technique.getsuga_launch": ("Getsuga surges", own("technique/getsuga_launch", 2)),
    "technique.getsuga_impact": ("Getsuga strikes", own("technique/getsuga_impact", 2)),
    "technique.ice_crack": ("Ice cracks", own("technique/ice_crack", 3)),
    "technique.ice_freeze": ("Ice spreads", own("technique/ice_freeze", 2)),
    "technique.ice_shatter": ("Ice shatters", own("technique/ice_shatter", 3)),
    "technique.flame_roar": ("Flames roar", own("technique/flame_roar", 2)),
    "technique.flame_whoosh": ("Flames whoosh", own("technique/flame_whoosh", 3)),
    "technique.petal_swarm": ("Blade petals swarm", own("technique/petal_swarm", 2)),
    "technique.chain_lash": ("Chain lashes", own("technique/chain_lash", 3)),
    "technique.lance_extend": ("Blade extends", own("technique/lance_extend", 2)),
    "technique.sting_hit": ("Sting strikes", own("technique/sting_hit", 3)),
    "technique.homonka_toll": ("Death mark tolls", own("technique/homonka_toll", 2)),
    "technique.missile_launch": ("Missile launches", own("technique/missile_launch", 2)),
    "technique.missile_blast": ("Missile explodes", own("technique/missile_blast", 2)),
    "technique.cero_charge": ("Cero charges", own("technique/cero_charge", 2)),
    "technique.cero_fire": ("Cero fires", own("technique/cero_fire", 3)),
    "technique.cero_impact": ("Cero explodes", own("technique/cero_impact", 2)),
    "technique.shunpo": ("Flash step", own("technique/shunpo", 4)),
    "technique.pressure_heartbeat": ("Spiritual pressure throbs", own("technique/pressure_heartbeat", 2)),
    "technique.pressure_drone": ("Spiritual pressure hums", own("technique/pressure_drone", 2)),
    "technique.shikai": ("Zanpakuto released", own("technique/shikai", 2)),
    "technique.bankai": ("Bankai erupts", own("technique/bankai", 2)),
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
    own_files = vanilla_refs = 0
    for event, (subtitle, entries) in EVENTS.items():
        key = "subtitles.bleachmod." + event
        sounds_json[event] = {"subtitle": key, "sounds": entries}
        lang[key] = subtitle
        for e in entries:
            ns, p = e["name"].split(":", 1)
            if ns == "bleachmod":
                own_files += 1
                if not (ASSETS / "sounds" / (p + ".ogg")).is_file():
                    missing.append(f"{event}: {e['name']} (run synth_sounds.py)")
            else:
                vanilla_refs += 1
                if known is not None and p not in known:
                    missing.append(f"{event}: {e['name']} not in the vanilla asset index")
    # other lanes' fragments
    for frag in sorted(FRAGMENTS.glob("*.json")) if FRAGMENTS.is_dir() else []:
        for event, body in json.loads(frag.read_text(encoding="utf-8")).items():
            if event in sounds_json:
                print(f"fragment {frag.name}: {event} already defined here; fragment ignored")
                continue
            sounds_json[event] = body
            print(f"merged {event} from fragment {frag.name}")
    # entries someone added straight to sounds.json: keep them
    if OUT.is_file():
        for event, body in json.loads(OUT.read_text(encoding="utf-8")).items():
            if event not in sounds_json:
                sounds_json[event] = body
                print(f"WARNING kept {event}: not in build_sounds.py or a fragment; move it to tools/sounds/fragments/")
    if missing:
        print("Missing sound files:\n  " + "\n  ".join(missing))
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(sounds_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    LANG.write_text(json.dumps(lang, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    checked = "checked against the vanilla asset index" if known is not None else "NOT checked (no asset index found)"
    print(f"Wrote {len(sounds_json)} events ({own_files} own files, {vanilla_refs} vanilla references, {checked}) "
          f"to {OUT} and {len(lang)} subtitles to {LANG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
