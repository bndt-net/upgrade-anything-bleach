"""Preview sheet of VFX pass 7 (vfx_pass7.py): the weather some Bankai bring.

    python ModSource/tools/vfx/preview_pass7.py

Writes Design/sheets/vfx_bankai_auras.png. One row per Bankai that has a field: side views over time (fading in from the
release, steady, thinning out after the form drops at tick DROP), two top-down views (1-block grid, every 4th line
brighter; the wielder is the white cross, the field's lagging anchor the yellow x) at two moments, and the wielder's own
first-person view (the space at the eye is kept clear). The last row is Senbonzakura with the wielder sprinting along +x
from tick RUN0: the field trails and re-forms instead of sliding along.

Uses the offline previewer's simulation (preview_vfx.Sim), which reads the same definitions as the game and implements
the field emitter and the shared wind (VfxField) with the same formulas. The fade (VfxAmbient) is modelled as the density
ramp it is in game: 0 to 1 over AMBIENT_FADE_IN ticks from tick 0 (the release delay is left out), down over
AMBIENT_FADE_OUT ticks from DROP. Secondary layers on, third person, full particle setting.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_vfx  # noqa: E402
import preview_vfx as pv  # noqa: E402

TILE = 300
HALF = 8.0                       # top view: +-8 blocks
DROP = 180                       # the form drops here
END = 215
SIDE = [10, 40, 100, 170, 188, 205]
TOPS = [100, 170]
WIND_T0 = 900                    # a moment of the shared wind with a clear heading
RUN0, RUN_SPEED = 60, 0.28       # sprinting: 0.28 blocks a tick (5.6 a second)

ROWS = [
    ("AMBIENT_KAGEYOSHI", "Senbonzakura Kageyoshi", {}),
    ("AMBIENT_DAIGUREN", "Daiguren Hyorinmaru", {}),
    ("AMBIENT_HAKKA", "Hakka no Togame (Sode no Shirayuki)", {}),
    ("AMBIENT_ZANKA", "Zanka no Tachi (Ryujin Jakka)", {}),
    ("AMBIENT_TENSA", "Tensa Zangetsu (tighter; daylight backdrop for the black)", dict(light=True, cam=8.0)),
    ("AMBIENT_KAGEYOSHI", "Senbonzakura Kageyoshi, wielder sprinting along +x from t=%d" % RUN0, dict(run=True)),
]


class TopCam:
    """Orthographic camera looking straight down (screen right = +x, screen down = +z); duck-types preview_vfx.Camera."""

    def __init__(self, cx, cz):
        n = pv.W * pv.SS
        self.k = n / (2 * HALF)
        self.cx, self.cz = cx, cz
        self.pos = np.array([cx, 100.0, cz])
        self.fwd = np.array([0.0, -1.0, 0.0])
        self.right = np.array([1.0, 0.0, 0.0])
        self.up = np.array([0.0, 0.0, -1.0])

    def project(self, p):
        n = pv.W * pv.SS
        return (n / 2 + (p[0] - self.cx) * self.k, n / 2 + (p[2] - self.cz) * self.k, 100.0 - p[1])

    def ppb(self, z):
        return self.k


def grid_image(cam, light):
    n = pv.W * pv.SS
    base = (0.30, 0.33, 0.30) if light else (0.11, 0.12, 0.14)
    img = np.empty((n, n, 3), np.float32)
    img[:] = base
    lo_x, lo_z = math.floor(cam.cx - HALF), math.floor(cam.cz - HALF)
    for i in range(int(2 * HALF) + 2):
        for axis, start, c in ((0, lo_x, cam.cx), (1, lo_z, cam.cz)):
            v = start + i
            pix = int(round(n / 2 + (v - c) * cam.k))
            if 0 <= pix < n:
                strong = v % 4 == 0
                col = np.array((0.45, 0.5, 0.55) if strong else (0.24, 0.26, 0.3), np.float32)
                if light:
                    col = col * 0.6
                if axis == 0:
                    img[:, max(0, pix - 1):pix + 1] = col
                else:
                    img[max(0, pix - 1):pix + 1, :] = col
    return img


def mark(im, cam, x, z, color, cross=True, r=7):
    d = ImageDraw.Draw(im)
    s = im.size[0] / (pv.W * pv.SS)
    u = (pv.W * pv.SS / 2 + (x - cam.cx) * cam.k) * s
    v = (pv.W * pv.SS / 2 + (z - cam.cz) * cam.k) * s
    if cross:
        d.line([(u - r, v), (u + r, v)], fill=color, width=2)
        d.line([(u, v - r), (u, v + r)], fill=color, width=2)
        d.ellipse([u - 3, v - 3, u + 3, v + 3], outline=(0, 0, 0))
    else:
        d.line([(u - r * 0.6, v - r * 0.6), (u + r * 0.6, v + r * 0.6)], fill=color, width=2)
        d.line([(u - r * 0.6, v + r * 0.6), (u + r * 0.6, v - r * 0.6)], fill=color, width=2)


def draw_parts(cv, cam, sim):
    order = sorted(sim.parts, key=lambda p: -(cam.project(p.pos) or (0, 0, 0))[2])
    for p in order:
        pv.draw_particle(cv, cam, p)


def run(eff, palette, frames, opts, first_person=False):
    """Steps a field through the timeline; returns {tick: (side image, top image or None)}."""
    setup = dict(wind_t0=WIND_T0, first_person=first_person)
    sim = pv.Sim(eff, palette, frames, setup, seed=sum(map(ord, eff["kind"])) + (7 if opts.get("run") else 0))
    fin, fout = palette["AMBIENT_FADE_IN"], palette["AMBIENT_FADE_OUT"]
    level = 0.0
    out = {}
    pv.Canvas.light = bool(opts.get("light"))
    length = eff["length"]
    try:
        for tick in range(END + 1):
            level = min(1.0, level + 1.0 / fin) if tick < DROP else max(0.0, level - 1.0 / fout)
            sim.density = level
            if opts.get("run") and tick >= RUN0:
                sim.origin = sim.origin + pv.vec(RUN_SPEED, 0, 0)
            age = tick % length
            if age == 0:
                sim.spawned = 0
                sim.cycle = tick // length
            if level > 0:
                sim.step(age)
            if first_person and tick == TOPS[0]:
                eye = sim.origin + pv.vec(0, 1.62, 0)
                cam = pv.Camera(eye + pv.vec(0.0, -0.05, 1.0), 1.0, yaw=0.0, pitch=0.0, fov=70.0)
                cv = pv.Canvas()
                draw_parts(cv, cam, sim)
                im = cv.final()
                c = pv.W // 2
                ImageDraw.Draw(im).line([(c - 5, c), (c + 5, c)], fill=(255, 255, 255))
                ImageDraw.Draw(im).line([(c, c - 5), (c, c + 5)], fill=(255, 255, 255))
                out[tick] = (im, None, len(sim.parts))
            if not first_person and (tick in SIDE or tick in TOPS):
                o = sim.origin
                side = None
                if tick in SIDE:
                    cam = pv.Camera(o + pv.vec(0, 1.3, 0), opts.get("cam", 14.0), yaw=-38.0, pitch=20.0)
                    cv = pv.Canvas()
                    pv.ground_grid(cv, cam, 8)
                    draw_parts(cv, cam, sim)
                    side = cv.final()
                top = None
                if tick in TOPS:
                    tc = TopCam(o[0] - (2.5 if opts.get("run") else 0.0), o[2])
                    cv = pv.Canvas()
                    cv.img = grid_image(tc, opts.get("light"))
                    draw_parts(cv, tc, sim)
                    top = cv.final()
                    mark(top, tc, o[0], o[2], (255, 255, 255))
                    if hasattr(sim, "anchor"):
                        mark(top, tc, sim.anchor[0], sim.anchor[1], (255, 220, 60), cross=False)
                out[tick] = (side, top, len(sim.parts))
            sim.tick(False)
    finally:
        pv.Canvas.light = False
    return out, sim


def main():
    pv.W = pv.H = TILE         # render at the tile size: petals are a few pixels wide at the previewer's usual 256
    effects, palette, frames, _ = gen_vfx.load()
    by = {e["kind"]: e for e in effects}
    head = 16
    cols = len(SIDE) + len(TOPS) + 1
    sheet = Image.new("RGB", (cols * TILE + 8, 40 + len(ROWS) * (TILE + head)), (12, 12, 16))
    pv.label(sheet, "Pass 7: the weather a Bankai brings (ambient field, on top of the body aura). Side views: fade in from "
                    "the release, steady, the form drops at t=%d and the field thins." % DROP, (4, 4), (255, 220, 140))
    pv.label(sheet, "Top-down: 1-block grid (every 4th brighter), white cross = the wielder, yellow x = the field's lagging "
                    "anchor. Last tile: the wielder's own first-person view at t=%d." % TOPS[0], (4, 20), (255, 220, 140))
    for r, (kind, caption, opts) in enumerate(ROWS):
        if kind not in by:
            continue
        eff = by[kind]
        y0 = 40 + r * (TILE + head)
        shots, sim = run(eff, palette, frames, opts)
        pv.label(sheet, "%s  -  %s   (budget %d/s, peak %d particles)" % (kind, caption, sim.budget, sim.peak_parts),
                 (4, y0 + 2), (230, 230, 230))
        x = 0
        for t in SIDE:
            im = shots[t][0]
            sheet.paste(im.resize((TILE, TILE), Image.LANCZOS), (x, y0 + head))
            pv.label(sheet, "t=%d  %d parts%s" % (t, shots[t][2], "  (dropped)" if t >= DROP else ""), (x + 3, y0 + head + 2))
            x += TILE
        for t in TOPS:
            im = shots[t][1]
            sheet.paste(im.resize((TILE, TILE), Image.LANCZOS), (x, y0 + head))
            pv.label(sheet, "top, t=%d" % t, (x + 3, y0 + head + 2), (150, 220, 255))
            x += TILE
        if not opts.get("run"):
            fp, _ = run(eff, palette, frames, opts, first_person=True)
            sheet.paste(fp[TOPS[0]][0].resize((TILE, TILE), Image.LANCZOS), (x, y0 + head))
            pv.label(sheet, "first person, t=%d" % TOPS[0], (x + 3, y0 + head + 2), (150, 220, 255))
    os.makedirs(pv.SHEETS, exist_ok=True)
    path = os.path.join(pv.SHEETS, "vfx_bankai_auras.png")
    sheet.save(path)
    print("wrote", os.path.relpath(path, gen_vfx.ROOT))


if __name__ == "__main__":
    main()
