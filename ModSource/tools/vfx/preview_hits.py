"""Close-up preview of the empowered hits (vfx_hits.py): one row per role, seen from the side (third person) and from
the attacker's eye (first person), at the ticks that matter, plus the hitmark sprites enlarged.

    python ModSource/tools/vfx/preview_hits.py

Writes ModSource/tools/preview/empowered_hit.png. Uses the offline previewer's simulation (preview_vfx.Sim), so it
reads exactly the definitions the game is generated from; only the cameras are closer than preview_vfx's.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402
import preview_vfx as pv  # noqa: E402

OUT = os.path.join(gen_vfx.ROOT, "tools", "preview", "empowered_hit.png")
SCALE = 0.7          # a mid-level strike: STRIKE_VFX_BASE 0.45 + bonus 0.7 * STRIKE_VFX_PER_BONUS 0.35
ROWS = [("EMPOWERED_HIT", "Soul Reaper (spirit colour; Zangetsu blue here)", 0x9FE6FF, False),
        ("EMPOWERED_HIT", "Soul Reaper, Senbonzakura pink", 0xFFA6C9, False),
        ("EMPOWERED_HIT_MASKED", "Soul Reaper, Hollow mask on", 0xFF2A2A, True),
        ("EMPOWERED_HIT_QUINCY", "Quincy (Blut Arterie)", 0xBFE8FF, False),
        ("EMPOWERED_HIT_BRINGER", "Fullbringer (Bringer strike)", 0x4CFF7A, False)]
TICKS = [0, 1, 2, 4, 6]
TILE = 168
# the hit lands on the near side of a target standing at the origin, its chest at 1.1
SETUP = dict(at=(0, 1.1, -0.32), dir=(0, 0, 1), scale=SCALE)


def frames(eff, palette, sprite_frames, color, cam, light):
    setup = dict(SETUP, color=color)
    pv.Canvas.light = light
    try:
        sim = pv.Sim(eff, palette, sprite_frames, setup, seed=7)
        out = {}
        for tick in range(max(TICKS) + 1):
            if tick < eff["length"]:
                sim.step(tick)
                sim.feed()
            if tick in TICKS:
                cv = pv.Canvas()
                pv.ground_grid(cv, cam, 1.5)
                for m in sim.meshes:
                    pv.draw_mesh(cv, cam, m, sim.clock)
                for p in sorted(sim.parts, key=lambda p: -(cam.project(p.pos) or (0, 0, 0))[2]):
                    pv.draw_particle(cv, cam, p)
                out[tick] = cv.final().resize((TILE, TILE), Image.LANCZOS)
            sim.tick(False)
        return out
    finally:
        pv.Canvas.light = False


def main():
    effects, palette, sprite_frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    side = pv.Camera(pv.vec(0, 1.1, -0.3), 1.2, yaw=-62.0, pitch=10.0)
    # first person: the attacker's eye 2.6 blocks back along the hit, a little above the contact (narrow lens: the
    # middle of a 70 degree view, enlarged)
    eye = pv.Camera(pv.vec(0, 1.1, -0.3), 2.6, yaw=0.0, pitch=9.0, fov=30.0)
    head = 16
    cols = 2 * len(TICKS)
    width = cols * TILE + 12
    sheet = Image.new("RGB", (width, len(ROWS) * (TILE + head) + 40 + 150), (12, 12, 16))
    pv.label(sheet, "Empowered hits at strike scale %.2f. Left: from the side, ticks %s. Right: the attacker's own "
                    "view (first person), same ticks." % (SCALE, ", ".join(map(str, TICKS))), (4, 4), (255, 220, 140))
    for r, (kind, title, color, light) in enumerate(ROWS):
        y0 = 22 + r * (TILE + head)
        pv.label(sheet, "%s  -  %s" % (kind, title), (4, y0 + 2), (230, 230, 230))
        for v, cam in enumerate((side, eye)):
            imgs = frames(by[kind], palette, sprite_frames, color, cam, light)
            for i, t in enumerate(TICKS):
                x = v * (len(TICKS) * TILE + 12) + i * TILE
                sheet.paste(imgs[t], (x, y0 + head))
                pv.label(sheet, "t=%d" % t, (x + 3, y0 + head + 2))
    # the sprites, 4x on dark
    y0 = 22 + len(ROWS) * (TILE + head) + 6
    pv.label(sheet, "hitmark sprites (32 px, tintable): nick, five-point cross, hexagon, Reishi shard", (4, y0),
             (255, 220, 140))
    for i in range(4):
        spr = pv.sprite("hitmark", i).resize((128, 128), Image.NEAREST)
        back = Image.new("RGBA", spr.size, (22, 24, 32, 255))
        back.alpha_composite(spr)
        sheet.paste(back.convert("RGB"), (4 + i * 136, y0 + 14))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    print("wrote", os.path.relpath(OUT, gen_vfx.ROOT))


if __name__ == "__main__":
    main()
