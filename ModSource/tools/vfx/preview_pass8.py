"""Preview sheets of VFX pass 8 (vfx_pass8.py): the mob and boss attacks, and one Cero in every mob's colour.

    python ModSource/tools/vfx/preview_pass8.py            # every sheet
    python ModSource/tools/vfx/preview_pass8.py mobs       # or: vasto, espada, cero

Writes Design/sheets/vfx_mob_attacks_1.png (regular mobs), vfx_mob_attacks_2.png (Vasto Lordes and captains),
vfx_mob_attacks_3.png (Espada and Privaron) and vfx_mob_cero.png (the Hollow player's red Cero beside the same Cero in
the mobs' colours: charge, flight, impact). One row per kind, set up the way the Creature lane plays it (Design/VFX.md
"Pass 8"), in the kind's own colour. Uses the offline previewer's simulation (preview_vfx.Sim), travel included.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402
import preview_vfx as pv  # noqa: E402

TILE = 170
COLS = 7
Z = (0, 0, 1)

MOBS = [
    ("MOB_CLEAVER_SHOCK", "slam point, dir = flat (4)", dict(dir=(0, 0, 4), cam=7), [0, 1, 2, 3, 5, 8, 14]),
    ("MOB_LEG_STAB_RING", "landing point", dict(cam=5.5), [0, 1, 2, 3, 4, 7, 13]),
    ("MOB_ACID_SPLASH", "where it lands (4 s)", dict(cam=4.5), [0, 1, 3, 12, 35, 60, 79]),
    ("MOB_SCREECH_RING", "the mouth", dict(at=(0, 1.6, 0), cam=10), [0, 1, 3, 5, 8, 12, 17]),
    ("MOB_HAIR_TENDRIL", "head, dir = to the target (10)", dict(at=(0, 2.4, 0), dir=(0, -1.2, 10), cam=10),
     [0, 1, 3, 5, 8, 12, 16]),
    ("MOB_STOMP_QUAKE", "the foot, scale = radius / 6", dict(cam=13), [0, 1, 3, 5, 8, 14, 24]),
    ("MOB_TONGUE_SPEAR", "mouth, dir = to the target (8)", dict(at=(0, 1.8, 0), dir=(0, -0.6, 8), cam=7),
     [0, 1, 2, 3, 5, 8, 12]),
    ("MOB_ABYSS_BREATH", "eye, dir = the cone (14)", dict(at=(0, 2.0, 0), dir=(0, -0.4, 14), cam=13),
     [0, 3, 6, 10, 16, 22, 28]),
    ("MOB_SAND_HAND", "target's feet, dir = to the body", dict(dir=(0, 0, -1), cam=5), [0, 1, 3, 6, 12, 20, 30]),
    ("MOB_PANTHER_STREAK", "start (body middle), dir = the spring (7)", dict(at=(0, 0.7, 0), dir=(0, 0, 7), cam=8),
     [0, 1, 2, 3, 5, 7, 11]),
    ("MOB_LONG_RAKE", "shoulder, dir = facing", dict(at=(0, 1.4, 0), dir=Z, cam=10), [0, 1, 2, 3, 5, 8, 12]),
    ("MOB_CHARGE_DUST", "feet, dir = the run (every 2 ticks)", dict(dir=Z, cam=3), [0, 1, 2, 4, 6, 9, 11]),
    ("MOB_HORN_IMPACT", "the hit, dir = the run", dict(at=(0, 1.0, 0), dir=Z, cam=3.5), [0, 1, 2, 3, 5, 8, 11]),
    ("MOB_KICK_BURST", "the hit, dir = the kick", dict(at=(0, 1.0, 0), dir=Z, cam=4.5), [0, 1, 2, 3, 5, 8, 11]),
    ("MOB_COIL_BIND", "target middle (2 s)", dict(at=(0, 1.0, 0), cam=4.2), [0, 2, 5, 10, 11, 25, 39]),
    ("MOB_AXE_SLAM", "where the axes land", dict(cam=10), [0, 1, 2, 4, 7, 12, 22]),
]

VASTO = [
    ("BOSS_OLA_AZUL", "start, dir = flat (18)", dict(at=(0, 0.2, 0), dir=(0, 0, 18), cam=15), [0, 2, 4, 6, 8, 10, 14]),
    ("BOSS_CASCADA", "target spot (tell, hit at 24)", dict(cam=12), [0, 8, 16, 22, 24, 26, 34]),
    ("BOSS_RESPIRA", "mouth, dir = the cone (10)", dict(at=(0, 1.8, 0), dir=(0, -0.3, 10), cam=11),
     [0, 4, 10, 18, 26, 32, 38]),
    ("BOSS_SENESCENCIA", "centre, scale = radius / 8 (5 s)", dict(cam=19), [0, 5, 15, 30, 50, 75, 98]),
    ("BOSS_WING_DIVE", "start, dir = the dive", dict(at=(0, 6, 0), dir=(0, -5, 8), cam=11), [0, 1, 2, 3, 4, 5, 8]),
    ("BOSS_BLADE_RUSH", "start (body middle), dir = the dash (12)", dict(at=(0, 1.0, 0), dir=(0, 0, 12), cam=12),
     [0, 1, 2, 3, 4, 6, 10]),
    ("BOSS_BLADE_SWEEP", "chest", dict(at=(0, 1.2, 0), cam=10), [0, 1, 2, 3, 4, 6, 10]),
    ("BOSS_SONIDO_CUT", "target chest, dir = the cut", dict(at=(0, 1.2, 0), dir=Z, cam=4.5), [0, 1, 2, 3, 5, 8, 11]),
    ("BOSS_BLADE_THROW", "hand, dir = the throw (14)", dict(at=(0, 1.4, 0), dir=(0, 0, 14), cam=13),
     [0, 2, 4, 7, 9, 12, 15]),
]

CAPTAINS = [
    ("BOSS_BYAKURAI", "fingertip, dir = to the end (20)", dict(at=(0, 1.5, 0), dir=(0, 0, 20), cam=14),
     [0, 1, 2, 3, 5, 8, 11]),
    ("BOSS_SENNEN_HYORO", "target spot (tell, hit at 24)", dict(cam=13), [0, 4, 8, 16, 23, 24, 32]),
    ("BOSS_KENDO_CLEAVE", "blade on the ground, dir = flat (10)", dict(dir=(0, 0, 10), cam=12), [0, 1, 2, 4, 6, 12, 20]),
    ("BOSS_REIATSU_FLARE", "feet, scale 1 = 7 blocks", dict(cam=15), [0, 1, 3, 6, 10, 18, 30]),
    ("BOSS_FLAME_PILLAR", "a circle's centre (tell, hit at 24)", dict(cam=10), [0, 6, 14, 22, 24, 27, 38]),
]

ESPADA = [
    ("BOSS_DESGARRON", "claws, dir = the swipe (16)", dict(at=(0, 1.3, 0), dir=(0, 0, 16), cam=14),
     [0, 1, 2, 3, 5, 8, 12]),
    ("BOSS_CHAIN_AXE", "hand, dir = the throw (10)", dict(at=(0, 1.4, 0), dir=(0, 0, 10), cam=10),
     [0, 2, 4, 6, 8, 10, 13]),
    ("BOSS_LANZA", "where it lands", dict(cam=18), [0, 2, 3, 4, 6, 12, 30]),
    ("BOSS_WOLF", "the wolf, dir = its run (every 4 ticks)", dict(at=(0, 0.2, 0), dir=Z, cam=3), [0, 1, 2, 3, 4, 5]),
    ("BOSS_WOLF_BURST", "the wolf", dict(at=(0, 0.2, 0), cam=6), [0, 1, 2, 4, 7, 12, 19]),
    ("BOSS_CYCLONE", "the cyclone's foot (every 20 ticks)", dict(cam=10), [0, 2, 4, 8, 12, 16, 21]),
    ("BOSS_SPIN_KICK", "start (body middle), dir = through (8)", dict(at=(0, 1.0, 0), dir=(0, 0, 8), cam=9),
     [0, 1, 2, 3, 5, 8, 12]),
    ("BOSS_DISC", "the disc, dir = its flight (every 2 ticks)", dict(at=(0, 1.2, 0), dir=Z, cam=2.6), [0, 1, 2, 3]),
    ("BOSS_FEATHER_FAN", "chest, dir = the throw", dict(at=(0, 1.3, 0), dir=Z, cam=10), [0, 2, 4, 6, 9, 12, 16]),
    ("BOSS_PUNCH_FLURRY", "target chest, dir = the punches", dict(at=(0, 1.2, 0), dir=Z, cam=4.5),
     [0, 3, 6, 10, 15, 17, 20]),
    ("BOSS_DRAGON_FIST", "fist, dir = the punch (14)", dict(at=(0, 1.2, 0), dir=(0, 0, 14), cam=13),
     [0, 1, 2, 4, 6, 9, 14]),
]

# the Cero in each colour of Design/MobAttacks.md section 2 (the player's red first): charge, flight, impact
CERO_COLOURS = [
    ("the Hollow player's Cero (red, untinted)", None),
    ("Harribel, yellow 0xF2D23A", 0xF2D23A),
    ("Ulquiorra, green 0x3CFF6A", 0x3CFF6A),
    ("Grimmjow, blue 0x3FA9FF", 0x3FA9FF),
    ("Nnoitra, gold 0xE8C547", 0xE8C547),
    ("Horned Hollow, black-red 0x14080F", 0x14080F),
    ("Cero Oscuras, black-green 0x0E3A1E", 0x0E3A1E),
]
HAND = (0, 1.42, 0.9)


def frames(eff, palette, sprite_frames, setup, ticks):
    """The strip of one effect at the given ticks (preview_hollow.frames, with pass 8's travel and flat)."""
    sim = pv.Sim(eff, palette, sprite_frames, setup, seed=11)
    ext = pv.extent_of(eff, setup)
    target = sim.origin + pv.vec(0, 0.6, 0) + (sim.F * min(ext, sim.beam_len()) * 0.4 if setup.get("dir") else 0)
    dist = setup.get("cam") or min(ext, 8) * 1.15 + 1.5
    cam = pv.Camera(target, dist)
    loop, length = eff["loop"], eff["length"]
    out = {}
    for tick in range(max(ticks) + 1):
        age = tick % length if loop else tick
        if tick > 0 and eff["moving"] and sim.has_dir():
            step = sim.F * min(max(sim.dirlen, 0.4), 3) * sim.scale
            sim.origin = sim.origin + step
            if setup.get("ride"):
                cam = pv.Camera(cam.t + step, dist)   # the camera rides along with a shot
        if loop or tick < length:
            sim.travel_to(age)
            sim.step(age)
            sim.feed()
        if tick in ticks:
            cv = pv.Canvas()
            pv.ground_grid(cv, cam, ext)
            for m in sorted(sim.meshes, key=lambda m: m["kind"] != "decal"):
                pv.draw_mesh(cv, cam, m, sim.clock)
            if sim.ribbon is not None:
                pv.draw_ribbon(cv, cam, sim.ribbon, sim.clock)
            for p in sorted(sim.parts, key=lambda p: -(cam.project(p.pos) or (0, 0, 0))[2]):
                pv.draw_particle(cv, cam, p)
            for f in sim.flash:
                cv.screen(f["c"] if f["c"] is not None else 0xFFFFFF, f["a"] * (1 - f["age"] / f["life"]) * 0.85)
            im = pv.overlay_screens(cv.final(), sim.screens, tick)
            out[tick] = (im.resize((TILE, TILE), Image.LANCZOS), len(sim.parts))
        sim.tick(eff["moving"])
    return out, sim


def sheet(name, title, rows):
    effects, palette, sprite_frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    head = 16
    out = Image.new("RGB", (COLS * TILE + 8, 22 + len(rows) * (TILE + head)), (12, 12, 16))
    pv.label(out, title, (4, 4), (255, 220, 140))
    for r, (kind, caption, setup, ticks) in enumerate(rows):
        eff = by[kind]
        y0 = 22 + r * (TILE + head)
        imgs, sim = frames(eff, palette, sprite_frames, setup, ticks)
        pv.label(out, "%s  (%d t, %s)  -  %s   spawned %d/%d, peak %d" % (kind, eff["length"], eff["budget"], caption,
                                                                         sim.spawned, sim.budget, sim.peak_parts),
                 (4, y0 + 2), (230, 230, 230))
        for i, t in enumerate(ticks):
            im, _ = imgs[t]
            x = i * TILE
            out.paste(im, (x, y0 + head))
            pv.label(out, "t=%d" % t, (x + 3, y0 + head + 2))
    path = os.path.join(pv.SHEETS, name + ".png")
    os.makedirs(pv.SHEETS, exist_ok=True)
    out.save(path)
    print("wrote", os.path.relpath(path, gen_vfx.ROOT))


def cero_sheet():
    effects, palette, sprite_frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    plan = [("CERO_CHARGE", dict(at=HAND, dir=Z, cam=3.2), [10, 19, 20], "charge"),
            ("CERO_TRAIL", dict(at=(0, 1.1, 0), dir=(0, 0, 2.0), cam=9, ride=True), [6, 10], "flight"),
            ("CERO_IMPACT", dict(at=(0, 1.2, 0), dir=Z, cam=8), [1, 4], "impact")]
    head = 16
    out = Image.new("RGB", (COLS * TILE + 8, 22 + len(CERO_COLOURS) * (TILE + head)), (12, 12, 16))
    pv.label(out, "One Cero for every mob (pass 8): the same charge, flight and impact as the Hollow player's, only "
                  "the colour differs (Projectiles.ceroCharge / shootCero).", (4, 4), (255, 220, 140))
    for r, (caption, rgb) in enumerate(CERO_COLOURS):
        y0 = 22 + r * (TILE + head)
        pv.label(out, caption, (4, y0 + 2), (230, 230, 230))
        x = 0
        for kind, setup, ticks, what in plan:
            st = dict(setup)
            if rgb is not None:
                st["color"] = rgb
            imgs, _ = frames(by[kind], palette, sprite_frames, st, ticks)
            for t in ticks:
                out.paste(imgs[t][0], (x, y0 + head))
                pv.label(out, "%s t=%d" % (what, t), (x + 3, y0 + head + 2))
                x += TILE
    path = os.path.join(pv.SHEETS, "vfx_mob_cero.png")
    out.save(path)
    print("wrote", os.path.relpath(path, gen_vfx.ROOT))


def main(which):
    if not which or "mobs" in which:
        sheet("vfx_mob_attacks_1", "Mob attacks (pass 8), regular hostile mobs: one unique attack each, in its own "
                                   "colour, set up as the Creature lane plays it.", MOBS)
    if not which or "vasto" in which:
        sheet("vfx_mob_attacks_2", "Boss attacks (pass 8): Vasto Lordes and captains. The tells (Cascada, Sennen "
                                   "Hyoro, Ennetsu Jigoku) strike on tick 24.", VASTO + CAPTAINS)
    if not which or "espada" in which:
        sheet("vfx_mob_attacks_3", "Boss attacks (pass 8): Espada and Privaron Espada.", ESPADA)
    if not which or "cero" in which:
        cero_sheet()


if __name__ == "__main__":
    main(set(sys.argv[1:]))
