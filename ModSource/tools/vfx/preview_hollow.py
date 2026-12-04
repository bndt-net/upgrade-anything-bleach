"""Preview sheet of the Hollow path's effects (vfx_hollow.py): one row per kind or variant at the ticks that matter,
set up the way Combat plays them, plus the hollowmark sprites enlarged.

    python ModSource/tools/vfx/preview_hollow.py

Writes ModSource/tools/preview/hollow_path_vfx.png. Uses the offline previewer's simulation (preview_vfx.Sim), so it
reads exactly the definitions the game is generated from.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402
import preview_vfx as pv  # noqa: E402

OUT = os.path.join(gen_vfx.ROOT, "tools", "preview", "hollow_path_vfx.png")
TILE = 150
COLS = 7
CHEST = 1.26   # Combat plays body effects at 0.7 of the player's height
# (graph name, caption, setup, ticks or None for evenly spaced)
ROWS = [
    ("HOLLOW_LUNGE", "feet, dir = offset to the landing (6 blocks)", dict(dir=(0, 0, 6)), None),
    ("SONIDO", "feet, dir = offset to the landing (8 blocks)", dict(dir=(0, 0, 8)), None),
    ("REND", "chest, dir = look", dict(at=(0, CHEST, 0), dir=(0, 0, 1), cam=4.5), [0, 1, 2, 3, 5, 8, 12]),
    ("BALA_TRAIL", "rides the Bala shot", dict(at=(0, CHEST, 0), dir=(0, 0, 1.6)), None),
    ("BALA_IMPACT", "burst point", dict(at=(0, CHEST, 0), dir=(0, 0, 1), cam=2), [0, 1, 2, 3, 4, 5, 6]),
    ("HIERRO_ON", "feet", dict(cam=3.5), None),
    ("HIERRO_BLOCK", "body centre, dir = attacker to victim", dict(at=(0, 0.9, 0), dir=(0, 0, -1), cam=2.5),
     [0, 1, 2, 3, 4, 5, 6]),
    ("DEVOUR", "the eaten body, dir = to the eater's chest", dict(at=(0, 0.4, 0), dir=(0, 0.9, -3), cam=4.5), None),
    ("ENCROACHMENT", "chest, progress 0 (dir up x progress)", dict(at=(0, CHEST, 0), dir=(0, 0.1, 0), cam=3), None),
    ("ENCROACHMENT_MID", "progress 0.5", dict(at=(0, CHEST, 0), dir=(0, 0.5, 0), cam=3), None),
    ("ENCROACHMENT_LATE", "progress 0.9", dict(at=(0, CHEST, 0), dir=(0, 0.9, 0), cam=3), None),
    ("ENCROACHMENT_FAIL", "dir up x ENCROACHMENT_FAILED (2)", dict(at=(0, CHEST, 0), dir=(0, 2, 0), cam=3), None),
    ("GRAN_REY_CERO_CHARGE", "eye + look, dir = look", dict(at=(0, 1.62, 1), dir=(0, 0, 1), cam=4), None),
    ("GRAN_REY_CERO_TRAIL", "rides the shot", dict(at=(0, CHEST, 0), dir=(0, 0, 1.4), cam=10), None),
    ("GRAN_REY_CERO_IMPACT", "impact point, scale 1 = radius 5", dict(at=(0, 0.5, 0), cam=15), [0, 2, 3, 5, 8, 14, 40]),
    ("REL_RESURRECCION", "feet, follows the player", dict(), None),
    ("RESURRECCION_FORM", "feet, loops while released", dict(cam=3.5), None),
    ("EMPOWERED_HIT_HOLLOW", "EMPOWERED_HIT role 5 (HIT_HOLLOW), strike scale 0.7",
     dict(at=(0, 1.1, -0.32), dir=(0, 0, 1), scale=0.7, cam=1.8), [0, 1, 2, 3, 4, 6, 8]),
]


def ticks_for(eff, setup):
    if eff["loop"]:
        return [eff["length"] + int(i * (eff["length"] - 1) / (COLS - 1)) for i in range(COLS)]
    beats = pv.beat_snaps(eff)
    if beats and len(beats) >= COLS:
        return beats[:COLS - 1] + [beats[-1]]
    end = eff["length"] + min(12, eff["length"] // 3)
    return sorted(set(int(i * (end - 1) / (COLS - 1)) for i in range(COLS)))


def frames(eff, palette, sprite_frames, setup, ticks):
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
            cam = pv.Camera(cam.t + step, dist)   # the camera rides along with a shot
        if loop or tick < length:
            if loop and age == 0:
                sim.spawned = 0
                sim.cycle = tick // length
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


def main(only=None):
    effects, palette, sprite_frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    rows = [r for r in ROWS if not only or r[0] in only]
    head = 16
    spr_h = 2 * (96 + 8) + 20
    sheet = Image.new("RGB", (COLS * TILE + 8, 22 + len(rows) * (TILE + head) + spr_h), (12, 12, 16))
    pv.label(sheet, "Hollow path effects (default colours). Each row: the kind, where Combat plays it, ticks on "
                    "each frame.", (4, 4), (255, 220, 140))
    for r, (kind, caption, setup, ticks) in enumerate(rows):
        eff = by[kind]
        ticks = ticks or ticks_for(eff, setup)
        y0 = 22 + r * (TILE + head)
        imgs, sim = frames(eff, palette, sprite_frames, setup, ticks)
        pv.label(sheet, "%s  (%d t, %s%s)  -  %s   peak %d parts" % (
            kind, eff["length"], eff["budget"], ", loop" if eff["loop"] else "", caption, sim.peak_parts),
            (4, y0 + 2), (230, 230, 230))
        for i, t in enumerate(ticks):
            im, n = imgs[t]
            x = i * TILE
            sheet.paste(im, (x, y0 + head))
            pv.label(sheet, "t=%d" % t, (x + 3, y0 + head + 2))
    y0 = 22 + len(rows) * (TILE + head) + 4
    pv.label(sheet, "hollowmark sprites: 0 claw rake, 1 star, 2 shoulder plate, 3 forearm blade, 4 half-helm, "
                    "5 chain link, 6 spine, 7-10 figure slices", (4, y0), (255, 220, 140))
    for i in range(11):
        spr = pv.sprite("hollowmark", i).resize((96, 96), Image.NEAREST)
        back = Image.new("RGBA", spr.size, (22, 24, 32, 255))
        back.alpha_composite(spr)
        x = 4 + (i % 9) * 104
        sheet.paste(back.convert("RGB"), (x, y0 + 16 + (i // 9) * 104))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out = OUT if not only else OUT.replace(".png", "_part.png")
    sheet.save(out)
    print("wrote", os.path.relpath(out, gen_vfx.ROOT))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
