"""Rukongai Sweetfish (ayu): the small, slim schooling food fish of Rukongai's streams.

A slender torpedo body (stepped octagon sections), pointed snout, olive-silver back shading to bright silver
sides and a pale belly, the ayu's yellow spot behind the gill cover, a darker dorsal fin with a small adipose fin
behind it, small pectoral, pelvic and anal fins with yellowish edges, and a deeply forked tail fin.
About 7 px long and 3 px tall (dorsal fin to 4 px).

Hitbox 0.4 x 0.25 blocks (6.4 x 4 px); snout and tail overhang a little.
Bones: root, body, body_rear, tail_1, tail_2, fin_dorsal, fin_left/right, fin_pelvic_left/right.
Animations: move.swim, misc.idle, misc.flop, misc.die (quicker and tighter than the koi).

    python ModSource/tools/models/generate.py rukon_ayu
"""
import numpy as np

from geo import Model
from registry import mob
from fish_kit import build_fish, fish_anims
from passive_kit import C, fill, blend, smooth, hashn

Y = 2.05

SPEC = dict(
    Y=Y, z_body=-1.4, z_rear=-0.4, z_t1=2.0, z_t2=2.75,
    front=[(-3.5, -3.1, 0.33, 0.42, 1.95), (-3.1, -2.4, 0.58, 0.82, 2.0), (-2.4, -1.4, 0.78, 1.18, 2.05),
           (-1.4, -0.4, 0.86, 1.4, 2.06)],
    rear=[(-0.4, 0.6, 0.8, 1.32, 2.06), (0.6, 1.4, 0.6, 1.06, 2.06), (1.4, 2.0, 0.41, 0.78, 2.06)],
    stalk=[(2.0, 2.5, 0.27, 0.54, 2.06), (2.5, 2.85, 0.19, 0.42, 2.06)],
    caudal=[(0.38, 2.7), (0.9, 3.0), (1.4, 3.45), (1.7, 3.8), (1.4, 3.9), (0.75, 3.5), (0.15, 3.2), (-0.15, 3.2),
            (-0.75, 3.5), (-1.4, 3.9), (-1.7, 3.8), (-1.4, 3.45), (-0.9, 3.0), (-0.38, 2.7)],
    dorsal_pivot=(0, 3.3, -0.8), dorsal_y=3.2,
    dorsal=[(0.0, -1.35), (0.7, -1.05), (0.82, -0.65), (0.55, -0.15), (0.15, 0.2), (-0.25, 0.3), (-0.2, -1.35)],
    adipose_y=2.75, adipose=[(0.0, 1.25), (0.38, 1.45), (0.35, 1.8), (-0.1, 1.95), (-0.15, 1.25)],
    anal_y=1.05, anal=[(0.1, 0.85), (0.1, 1.8), (-0.45, 1.95), (-0.6, 1.55), (-0.3, 1.0)],
    pec_pivot=(0.72, 1.35, -2.15), pec_droop=18, pec_sweep=-8,
    pec=[(0.0, -0.2), (0.6, 0.0), (1.05, 0.5), (0.85, 0.95), (0.3, 0.75), (0.0, 0.3)],
    pel_pivot=(0.45, 0.85, 0.0), pel_droop=25,
    pel=[(0.0, 0.0), (0.4, 0.25), (0.45, 0.65), (0.1, 0.5)],
    eye=((0.62, 2.35, -2.75), (0.22, 0.46, 0.46)), eye_dens=2.0,
    mouth=((0, 1.82, -3.55), (0.45, 0.2, 0.18)), mouth_col="#4a4434",
    barbels=None, fin_thick=0.16, fin_step=0.3,
)

BACK = C("#5f6b40")
OLIVE = C("#9aa27c")
SILVER = C("#cdd1cb")
BELLY = C("#eef0e6")
SPOT = C("#f0c437")
SHEEN = C("#f4f8ee")


def body_col(x, y, z, face):
    sh = np.shape(x)
    u = y - Y
    col = fill(sh, SILVER)
    col = blend(col, OLIVE, smooth(-0.1, 0.7, u))
    col = blend(col, BACK, smooth(0.6, 1.25, u))
    col = blend(col, BELLY, smooth(-0.5, -1.1, u))
    col = col * (1.0 + 0.04 * hashn(z * 3.0, u * 3.0, 2.0))[..., None]
    # yellow spot behind the gill cover, on both flanks
    sp = ((z + 1.5) / 0.5) ** 2 + ((u - 0.35) / 0.36) ** 2
    col = blend(col, SPOT, 1.0 * (sp < 1.0) * (np.abs(x) > 0.45))
    # gill line
    zz = -2.2 + 0.18 * (u / 1.0) ** 2
    col = blend(col, col * 0.62, 1.0 * ((np.abs(z - zz) < 0.1) & (np.abs(x) > 0.5) & (np.abs(u) < 1.1)))
    # faint pale sheen along the back
    s = smooth(0.55, 0.1, np.abs(x)) * smooth(0.7, 1.35, u)
    col = blend(col, SHEEN, 0.3 * s)
    return col


def fin_col(k):
    base = {"dorsal": C("#6b6f4e"), "caudal": C("#a3a588"), "anal": C("#c9c8ad"), "pec": C("#cfcdb2"),
            "pel": C("#cfcdb2")}[k]
    edge = C("#e6c75a")

    def fn(x, y, z, face):
        col = fill(np.shape(x), base)
        if k == "caudal":
            tip = smooth(3.1, 3.8, z)
            ray = np.abs(np.sin((y - Y) * 6.0)) < 0.3
        elif k in ("dorsal", "anal"):
            tip = smooth(0.2, 0.7, np.abs(y - Y) - 1.0)
            ray = np.abs(np.sin(z * 6.0)) < 0.3
        else:
            tip = smooth(0.3, 0.9, np.abs(x) - 0.6)
            ray = np.abs(np.sin(z * 7.0)) < 0.3
        col = blend(col, col * 0.82, 1.0 * ray)
        col = blend(col, edge, 0.55 * tip)
        flat = ("up", "down") if k in ("pec", "pel") else ("east", "west")
        if face not in flat:
            col = col * 0.9
        return col
    return fn


ANIM = dict(Y=Y, hw=0.86, swim=0.6, swim_amp=[4, 8, 12, 16], idle=1.6, idle_amp=[1.5, 3, 5, 7], fin=20, bob=0.08,
            flop=0.7, flop_amp=[-10, 22, 24, 20], hop=1.4, die=0.9)


@mob("rukon_ayu")
def rukon_ayu():
    m = Model("rukon_ayu", density=4.0, tex_max=256, rig="fish")
    build_fish(m, SPEC, body_col, fin_col, eye_col=("#101010", "#b8b8a0"))
    m.params.update(anims=lambda mm: fish_anims(mm, ANIM))
    return m
