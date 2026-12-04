"""hakka_no_togame: Rukia's Bankai, absolute zero - Sode no Shirayuki frozen through and made elegant, not spiky:
  * the blade is clear ice: a slim straight sword with a deep-blue back, a white crystal ridge, faceted pale-blue
    flats and a glowing white edge, the kissaki long and fine;
  * the guard becomes a six-armed snowflake (the ring of the Shikai grown into a crystal) across the blade;
  * white hilt with ice diamonds; the long ribbon frozen into a clear ice ribbon that still curls in its S;
  * snowflakes drift round the blade in a slow spiral (as Senbonzakura's petals do), and a few motes of cold mist
    hang near the guard.
1.05 m sword (heldkit.LENGTHS). Glows: the blade (10, edge 13), the snowflake guard (10), the flakes (12), the
ribbon (6).
Animated (texture frames, <id>_fx.png + .mcmeta): the snowflakes twinkle and the mist motes drift up the blade."""
import math

import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from heldkit import F, Mat

ID = "hakka_no_togame"
BLADE_LEN = 27.0
CURVE = 0.2


def build():
    m = hk.HeldModel(ID, 128)
    back = Mat("back", sb.ICE_CLEAR, tone=5.6, noise=0.0, hl=1.6, rim=1.0, light=0.4, emit=10)
    ridge = Mat("ridge", sb.FROST, tone=0.4, noise=0.0, hl=0.5, rim=1.0, light=0.3, emit=10)
    flat = Mat("flat", sb.ICE_CLEAR, tone=2.4, noise=0.0, hl=1.0, rim=1.2, light=0.4, emit=10,
               pattern=sb.facets(2.6, 0.9, 0.7))
    bevel = Mat("bevel", sb.ICE_CLEAR, tone=3.6, noise=0.0, hl=1.2, rim=1.0, light=0.4, emit=10,
                pattern=sb.facets(2.6, 0.9, 0.6))
    edge = Mat("edge", sb.ICE_GLOW, tone=0.8, noise=0.0, hl=0.4, rim=0.8, light=0.2, emit=13)
    flake_guard = Mat("flake_guard", sb.ICE_CLEAR, tone=1.8, noise=0.0, hl=1.4, rim=1.6, light=0.4, emit=10)
    flake_core = Mat("flake_core", sb.ICE_CLEAR, tone=4.6, noise=0.0, hl=1.2, rim=1.2, light=0.4, emit=10)
    flake = Mat("flake", sb.FROST, tone=0.3, noise=0.0, hl=0.2, rim=1.2, light=0.2, ao=0.0, emit=12)
    mote = Mat("mote", sb.ICE_GLOW, tone=1.5, noise=0.0, hl=0.2, rim=0.4, light=0.0, ao=0.0, emit=9)
    mats = sp.katana_mats(pl.SNOW, sb.ICE_CLEAR, fitting=pl.WHITE_BLADE, fit_tone=1.6)
    mats["fit"].rim, mats["fit"].noise = 1.6, 0.0
    strips = [(0.18, 0.9, back), (0.27, 1.0, ridge), (0.62, 0.82, flat), (0.84, 0.5, bevel), (1.0, 0.22, edge)]

    def snow_guard(m_, b, y0, y1):
        g = b @ F((0, (y0 + y1) / 2, 0), rx=90)            # flake plane = across the blade
        sb.snowflake(m_, g, 3.4, flake_guard, t=y1 - y0 + 0.1, name="tsuba_flake")
        m_.octagon(b, y0 - 0.12, y1 + 0.12, 1.2, flake_core, "tsuba_hub")
        for a in (30, 90, 150, 210, 270, 330):              # a crystal bead at the root of each arm
            m_.box((1.4, y0 - 0.05, -0.3), (2.0, y1 + 0.05, 0.3), flake_core, b @ F(ry=a), "tsuba_bead")

    L = sp.katana(m, mats, blade_len=BLADE_LEN, width=2.35, width_tip=1.9, thick=0.72, thick_tip=0.5, curve=CURVE,
                  hilt_len=9.0, strips=strips, kissaki=(0.16, 6, 1.4), guard=snow_guard)

    def axis_x(y):
        return 8.0 - CURVE * ((y - L.BLADE0) / BLADE_LEN) ** 2

    # ---- frozen ribbon: clear ice, still curling in its S, ending in a fine point
    rib = Mat("ribbon", sb.ICE_CLEAR, tone=1.6, noise=0.0, hl=1.0, rim=1.4, light=0.6, emit=6,
              pattern=sb.hem(0.22, 1), alts=[sb.ICE_CLEAR[3:]])
    b = L.base
    m.octagon(b, L.POMMEL - 0.5, L.POMMEL + 0.55, 0.85, flake_core, "knot")
    fr = b @ F((0.5, L.POMMEL - 0.3, 0), rz=78, rx=-6)
    end = sb.flowing_ribbon(m, fr, [2.0, 1.9, 1.9, 1.8, 1.7, 1.6, 1.5, 1.4, 1.3],
                            1.7, 0.9, 0.22, rib,
                            bends=[(-14, 10), (-16, 12), (-8, 6), (10, -8), (18, -14), (14, -14), (4, -6),
                                   (-10, 8), (0, 0)],
                            twists=[0, 18, 22, 10, -10, -22, -18, 0, 0])
    sb.spike(m, end @ F(rz=180), 1.6, 0.8, 0.2, [rib], steps=3, name="ribbon_tip")

    # ---- snowflakes drifting in a slow spiral round the blade, and cold mist at the guard
    sb.flake_cloud(m, flake, axis_x, L.BLADE0 + 4.0, L.TIP + 0.5, 8, 2.5, 3.6, 1.15, seed=12, turns=1.4)
    # each mote has three positions rising along the blade and drifting outward; the animation shows one at a time
    for k, (dx, dy, dz, r) in enumerate(((2.6, 1.2, 1.4, 0.3), (-2.4, 2.2, -1.6, 0.26), (1.8, -0.6, -2.4, 0.22),
                                          (-2.0, -1.2, 2.2, 0.24), (3.0, 3.6, -0.6, 0.2), (-3.0, 4.6, 0.8, 0.2))):
        for j in range(MOTE_STEPS):
            s = 1.0 + 0.25 * j
            p = (8.0 + dx * s, L.GUARD1 + dy + 1.6 * j, 8.0 + dz * s)
            m.box((-r, -r, -r), (r, r, r), mote, F(p, ry=45 + 20 * j, rx=35), "mote_%d_%d" % (k, j))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    sb.animate(m, FRAMES, FRAMETIME, effect)
    return m


# ---- animation (see soulblade_parts.animate): the flakes twinkle out of phase, pale ice-blue to bright white;
#      each mote of mist steps up through its three positions and fades between cycles
FRAMES, FRAMETIME, MOTE_STEPS = 12, 3, 3        # 12 frames x 0.15 s = a 1.8 s cycle


def effect(f, el):
    if el.name.startswith("flake_"):
        i = int(el.name.split("_")[1])
        ph = (f / FRAMES + i * 0.37) % 1.0
        k = 0.5 + 0.5 * math.cos(2 * math.pi * ph)          # 1 = bright white, 0 = ice blue
        return ("tint", (140, 228, 252), 0.75 * (1 - k)) if k < 0.98 else ("tint", (255, 255, 255), 0.6)
    if el.name.startswith("mote_"):
        _, k, j = el.name.split("_")
        step = (f * MOTE_STEPS // FRAMES + int(k)) % (MOTE_STEPS + 1)   # MOTE_STEPS positions, then one gap
        return None if step == int(j) else ("hide",)
    return None
