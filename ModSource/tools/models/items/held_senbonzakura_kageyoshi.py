"""senbonzakura_kageyoshi: Byakuya's Bankai as he holds it in Senkei - the thousand blades condensed into one slender
sword of white light with a pink glow along its edges, on Senbonzakura's hilt (lilac wrap, the square bronze tsuba
with four windows, now filled with glowing pink panes). Cherry-blossom petals (sakura_petal, from held_senbonzakura)
drift round it in a slow double spiral. 1.0 m. The blade, panes and petals glow (light_emission).

Animated (texture frames, <id>_fx.png + .mcmeta, see held_senbonzakura's animation section): the petals shimmer out
of step (a glint sweeps across each one, the pink steps pale / deep), and a bright pulse runs up the pink spine and
edge strips of the blade once per cycle, tip-ward; the white core stays steady.

CANDIDATE picks a design (kept for comparison; see the module docstring of build()):
  "spiral"   blade of light + petals in a double spiral                                      (kept)
  "blossom"  + five miniature pink blades fanned out at the guard like the five petals of a blossom
  "rows"     + a row of miniature pink blades hovering beside the blade (the rows of swords of Senkei)
"""
import math
import os

import numpy as np

import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from heldkit import F, Mat
from held_senbonzakura import FRAMES, FRAMETIME, petal_effect, petal_mats, petal_names, petal_spiral

PULSE = ((255, 246, 252), 0.8)      # the bright band running up the pink strips
PULSE_HALF = 0.11                  # its half-length, as a fraction of the blade

ID = "senbonzakura_kageyoshi"
CANDIDATE = os.environ.get("KAGEYOSHI", "spiral")
BLADE_LEN = 26.0
CURVE = 0.5


def light_mats():
    core = Mat("light_core", pl.WHITE_BLADE, tone=0.2, noise=0.05, streak=0.1, hl=0.3, rim=0.2, light=0.15, ao=0.1,
               emit=15)
    core2 = Mat("light_flat", pl.WHITE_BLADE, tone=0.9, noise=0.06, streak=0.15, hl=0.4, rim=0.3, light=0.2, ao=0.1,
                emit=15)
    glow = Mat("light_glow", pl.PINK_GLOW, tone=3.4, noise=0.1, hl=1.0, rim=0.4, light=0.2, ao=0.1, emit=15)
    edge = Mat("light_edge", pl.PINK_GLOW, tone=2.2, noise=0.08, hl=1.0, rim=0.3, light=0.2, ao=0.0, emit=15)
    return core, core2, glow, edge


def mini_blade(m, fr, length, width, glow, core, name="mini"):
    """A miniature glowing katana blade (no hilt) on local +Y of fr: pink spine and edge, white core."""
    st = [(0.25, 0.8, glow), (0.7, 1.0, core), (1.0, 0.5, glow)]
    sp.blade(m, fr, length, width, 0.32, st, segs=2, curve=0.25, kissaki=(0.28, 2, 1.6), width_tip=width * 0.85,
             name=name)
    m.box((-width * 0.75, -0.35, -0.3), (width * 0.75, 0.0, 0.3), glow, fr, name + "_guard")


def build():
    m = hk.HeldModel(ID, 128)
    core, core2, glow, edge = light_mats()
    mats = sp.katana_mats(pl.LILAC, pl.CLOTH, fitting=pl.BRONZE)
    pane = Mat("pane", pl.PINK_GLOW, tone=3.0, noise=0.1, hl=0.4, light=0.2, emit=13)
    strips = [(0.16, 0.7, glow), (0.46, 1.0, core), (0.80, 0.82, core2), (1.0, 0.3, edge)]
    L = sp.katana(m, mats, blade_len=BLADE_LEN, width=2.25, width_tip=1.75, thick=0.62, thick_tip=0.46, curve=CURVE,
                  kissaki=(0.13, 4, 1.8), hilt_len=9.4, strips=strips,
                  guard=lambda m_, b, y0, y1: sp.guard_windows(2.5, 0.55, pane)(m_, b, y0, y1, mats["fit"],
                                                                                 mats["fit_dk"]))

    def axis_x(y):
        return 8.0 - CURVE * ((y - L.BLADE0) / BLADE_LEN) ** 2

    pm = petal_mats(emit=12, glow=True)
    if CANDIDATE == "spiral":
        petal_spiral(m, pm, axis_x, L.BLADE0 + 2.5, L.TIP + 1.0, 16, 1.5, 2.2, 3.0, (1.9, 1.35), seed=5,
                     strands=2, tilt=35.0, wobble=0.35)
    elif CANDIDATE == "blossom":
        y = L.GUARD1 + 0.6
        for i in range(5):
            a = 90 + 72 * i
            fr = F((8.0, y, 8.0), ry=a) @ F(rz=-62) @ F((0, 2.3, 0))
            mini_blade(m, fr, 4.8, 0.9, glow, core, "mini_%d" % i)
        petal_spiral(m, pm, axis_x, L.BLADE0 + 6.0, L.TIP + 1.0, 9, 1.0, 2.2, 2.8, (1.9, 1.35), seed=5,
                     tilt=35.0, wobble=0.35)
    elif CANDIDATE == "rows":
        for i in range(4):
            x = 8.0 - 3.2 - 1.5 * i
            y = L.GUARD1 + 1.0 + 2.2 * i
            fr = F((x, y, 8.0 + (0.8 if i % 2 else -0.8)), rz=4.0 + 2 * i)
            mini_blade(m, fr, 9.0 - 1.2 * i, 0.95, glow, core, "mini_%d" % i)
        petal_spiral(m, pm, axis_x, L.BLADE0 + 9.0, L.TIP + 1.0, 9, 1.0, 2.2, 2.8, (1.9, 1.35), seed=5,
                     tilt=35.0, wobble=0.35)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))

    # animation
    rng = np.random.default_rng(23)
    names = petal_names(m)
    glint = {n: int(rng.integers(0, FRAMES)) for n in names}
    shade = {n: int(rng.integers(0, FRAMES)) for n in names}
    petals = petal_effect(glint, shade)

    def effect(f, el):
        if el.mat is glow or el.mat is edge:
            y = el.to_model((el.lo + el.hi) / 2)[1]
            s = (y - L.BLADE0) / BLADE_LEN                       # 0 at the guard, 1 at the tip
            p = -PULSE_HALF + (1 + 2 * PULSE_HALF) * f / (FRAMES - 1)
            return ("tint",) + PULSE if abs(s - p) <= PULSE_HALF else ("tint", (0, 0, 0), 0.0)
        return petals(f, el)

    sb.animate(m, FRAMES, FRAMETIME, effect)
    return m
