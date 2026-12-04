"""Spirit Koi: a fat pond koi of Soul Society's gardens.

A deep, rounded body (stepped octagon sections, thickest just behind the gills) with a blunt snout, a small
mouth with two pairs of barbels, gold-ringed eyes and a gill line; a long low dorsal fin, broad paddle-shaped
pectoral fins, small pelvic and anal fins, and a narrow tail stalk ending in a broad, gently forked tail fin
split over two bones so it can whip. About 12 px long and 5 px tall (dorsal fin to 6.6 px).

One model, one animation file, three textures with the identical UV layout:
  spirit_koi.png          kohaku: white with red patches on the head, shoulders and back
  spirit_koi_gold.png     ogon: metallic gold-yellow with a fine scale net
  spirit_koi_kuchiki.png  "Kuchiki": all pearl-white with a faint pale-blue sheen
All three carry a faint pale sheen along the back.

Hitbox 0.7 x 0.4 blocks (11.2 x 6.4 px); snout and tail overhang a little.
Bones: root, body, body_rear, tail_1, tail_2, tail_3, fin_dorsal, fin_left/right, fin_pelvic_left/right.
Animations: move.swim, misc.idle, misc.flop, misc.die.

    python ModSource/tools/models/generate.py spirit_koi
"""
import numpy as np

from geo import Model
from registry import mob
from fish_kit import build_fish, fish_anims
from passive_kit import C, fill, blend, smooth, hashn

Y = 3.2

SPEC = dict(
    Y=Y, z_body=-2.0, z_rear=-0.2, z_t1=2.9, z_t2=4.0, z_t3=5.0,
    front=[(-6.0, -5.5, 0.85, 0.9, 2.95), (-5.5, -4.8, 1.45, 1.55, 3.05), (-4.8, -3.9, 1.95, 2.1, 3.15),
           (-3.9, -2.8, 2.25, 2.42, 3.2), (-2.8, -1.5, 2.35, 2.5, 3.22), (-1.5, -0.2, 2.3, 2.45, 3.2)],
    rear=[(-0.2, 1.0, 2.05, 2.22, 3.2), (1.0, 2.0, 1.6, 1.82, 3.22), (2.0, 2.9, 1.1, 1.32, 3.26)],
    stalk=[(2.9, 3.6, 0.7, 0.88, 3.3), (3.6, 4.15, 0.45, 0.68, 3.3)],
    caudal=[(0.5, 3.95), (1.3, 4.4), (2.0, 4.95), (2.45, 5.5), (2.6, 5.95), (2.2, 6.1), (1.4, 5.8), (0.6, 5.5),
            (0.0, 5.35), (-0.6, 5.5), (-1.4, 5.8), (-2.2, 6.1), (-2.6, 5.95), (-2.45, 5.5), (-2.0, 4.95),
            (-1.3, 4.4), (-0.5, 3.95)],
    dorsal_pivot=(0, 5.4, -1.6), dorsal_y=5.25,
    dorsal=[(0.0, -2.7), (0.9, -2.35), (1.3, -1.7), (1.25, -0.7), (1.05, 0.3), (0.75, 1.2), (0.35, 1.85),
            (-0.35, 2.05), (-0.45, 1.3), (-0.2, 0.2), (-0.1, -1.5)],
    anal_y=1.45, anal=[(0.2, 1.4), (0.2, 2.7), (-0.4, 3.0), (-1.05, 2.75), (-1.1, 2.1), (-0.6, 1.55)],
    pec_pivot=(1.75, 1.55, -3.3), pec_droop=32, pec_sweep=-6,
    pec=[(0.0, -0.4), (0.9, -0.3), (1.8, 0.3), (2.25, 1.1), (2.05, 1.85), (1.35, 2.05), (0.5, 1.4), (0.0, 0.6)],
    pel_pivot=(1.1, 1.2, 0.3), pel_droop=30,
    pel=[(0.0, -0.2), (0.55, 0.1), (0.85, 0.75), (0.6, 1.25), (0.15, 0.95)],
    eye=((1.82, 3.6, -4.55), (0.3, 0.7, 0.7)), eye_dens=2.0,
    mouth=((0, 2.8, -6.05), (1.0, 0.4, 0.25)), mouth_col="#5a2e30",
    barbels=[((0.6, 2.6, -5.85), (1.05, 2.15, -6.45), 0.18), ((0.45, 3.0, -5.95), (0.75, 2.8, -6.35), 0.14)],
    fin_thick=0.22, fin_step=0.4,
)

WHITE = C("#f3f0e8")
CREAM = C("#f6efdd")
RED = C("#cf3b23")
RED_DK = C("#a92a18")
GOLD = C("#efbd34")
GOLD_HI = C("#fff6c4")
GOLD_BELLY = C("#f3d77e")
PEARL = C("#f2f3f6")
BLUE = C("#c9dcf0")
SHEEN = C("#ffffff")

# kohaku patches: (centre z, centre y, centre x, radius z, radius y, radius x)
PATCHES = [(-4.9, Y + 1.9, 0.2, 1.05, 1.5, 1.9), (-2.0, Y + 1.5, 0.8, 1.25, 2.2, 2.2), (0.9, Y + 1.3, -0.6, 1.2, 2.0, 2.0),
           (3.0, Y + 1.0, 0.5, 0.55, 1.1, 1.2)]


def _gill(x, y, z):
    """Dark arc of the gill cover on the sides of the head."""
    zz = -3.85 + 0.22 * ((y - Y) / 1.6) ** 2
    return (np.abs(z - zz) < 0.13) & (np.abs(x) > 1.2) & (np.abs(y - Y) < 1.9)


def _back_sheen(col, x, y, z, face, amt=0.3):
    s = smooth(1.6, 0.0, np.abs(x)) * smooth(Y + 1.2, Y + 2.4, y)
    s = s * (0.75 + 0.25 * np.sin(z * 1.3))
    return blend(col, SHEEN, amt * s)


def body_col(variant):
    def fn(x, y, z, face):
        sh = np.shape(x)
        belly = smooth(Y - 0.6, Y - 2.2, y)
        if variant == "kohaku":
            col = blend(fill(sh, WHITE), CREAM, 0.6 * belly)
            p = np.full(sh, -1.0)
            for cz, cy, cx, rz, ry, rx in PATCHES:
                p = np.maximum(p, 1 - ((z - cz) / rz) ** 2 - ((y - cy) / ry) ** 2 - ((x - cx) / rx) ** 2)
            p = p + 0.18 * hashn(z * 2.0, y * 2.0 + x, 3.0)
            col = blend(col, RED, (p > 0.0) * 1.0)
            col = blend(col, RED_DK, (p > 0.0) * (p < 0.12) * 0.35)
        elif variant == "gold":
            col = blend(fill(sh, GOLD), GOLD_BELLY, 0.8 * belly)
            net = ((np.mod(z * 2.3 + y * 1.15 + np.abs(x) * 0.6, 1.0) < 0.2) |
                   (np.mod(z * 2.3 - y * 1.15 - np.abs(x) * 0.6, 1.0) < 0.2))
            col = blend(col, GOLD_HI, 0.38 * net)
            col = blend(col, GOLD_HI, 0.35 * (0.5 + 0.5 * np.sin(z * 0.9 + y * 0.7)) ** 2)
        else:   # kuchiki
            col = fill(sh, PEARL)
            irid = 0.5 + 0.5 * np.sin(z * 0.8 + 0.6)
            col = blend(col, BLUE, (0.25 + 0.3 * irid) * smooth(Y - 0.5, Y + 2.2, y))
        col = _back_sheen(col, x, y, z, face, 0.22 if variant != "kuchiki" else 0.3)
        col = blend(col, col * 0.62, 1.0 * _gill(x, y, z))
        return col
    return fn


def fin_col(variant):
    base = {"kohaku": C("#ece8e2"), "gold": C("#efd07a"), "kuchiki": C("#e6eef8")}[variant]
    edge = {"kohaku": C("#ffffff"), "gold": C("#fff3c0"), "kuchiki": C("#ffffff")}[variant]

    def kind(k):
        def fn(x, y, z, face):
            sh = np.shape(x)
            col = fill(sh, base)
            # rays: along the fin, faint darker lines
            if k == "caudal":
                ray = np.abs(np.sin((y - Y) * 4.2)) < 0.28
                tip = smooth(4.4, 6.0, z)
            elif k in ("dorsal", "anal"):
                ray = np.abs(np.sin(z * 4.0)) < 0.28
                tip = smooth(0.0, 1.0, np.abs(y - Y) - 1.6)
            else:
                ray = np.abs(np.sin(z * 5.0)) < 0.3
                tip = smooth(0.8, 2.2, np.abs(x) - 1.2)
            col = blend(col, col * 0.84, 1.0 * ray)
            col = blend(col, edge, 0.45 * tip)
            if variant == "kohaku" and k == "caudal":
                col = blend(col, RED, 0.55 * smooth(4.6, 4.0, z))
            flat = ("up", "down") if k in ("pec", "pel") else ("east", "west")
            if face not in flat:
                col = col * 0.9          # fin edges seen end-on
            return col
        return fn
    return kind


def build(variant):
    m = Model("spirit_koi", density=3.0, tex_max=256, rig="fish")
    build_fish(m, SPEC, body_col(variant), fin_col(variant),
               eye_col=("#121212", {"kohaku": "#7d6a42", "gold": "#9a7b34", "kuchiki": "#7d8ea0"}[variant]))
    return m


ANIM = dict(Y=Y, hw=2.35, swim=1.6, swim_amp=[4, 8, 12, 15, 15], idle=3.2, idle_amp=[1.2, 2.5, 4.5, 6, 6], fin=16,
            bob=0.15, flop=1.1, flop_amp=[-8, 18, 20, 18, 14], hop=2.0, die=1.0)


@mob("spirit_koi")
def spirit_koi():
    m = build("kohaku")
    m.params.update(anims=lambda mm: fish_anims(mm, ANIM),
                    tex_variants={"gold": lambda: build("gold"), "kuchiki": lambda: build("kuchiki")})
    return m
