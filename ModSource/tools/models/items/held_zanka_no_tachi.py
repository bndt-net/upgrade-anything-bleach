"""zanka_no_tachi: Yamamoto's Bankai "Longsword of the Remnant Flame" - every flame of Ryujin Jakka drawn into the
blade. No fire at all: an ancient, scorched katana, charcoal-black and pitted, with faint glowing heat cracks running
in from the edge, a dark-red then orange band of heat and a hair-thin white-hot edge that wraps the point. The edge
is chipped in three places (the old blade). Soot-black round iron tsuba with a raised rim, a burnt purple wrap.
Restraint is the point: from across a room it is a black blade outlined by one line of light. 1.0 m.

Glows (light_emission): the white-hot edge and the orange heat band 15, the dark-red band 11, the cracked flats 5."""
import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
from heldkit import F, Mat

ID = "zanka_no_tachi"
BLADE_LEN = 26.0
CURVE = 0.9


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.PURPLE_WRAP[3:] + sb.CHARCOAL[3:], sb.CHARCOAL, fitting=sb.CHARCOAL, fit_tone=1.6)
    sb.crisp(mats)
    spine = Mat("spine", sb.CHARCOAL, tone=2.8, noise=0.04, streak=0.3, hl=1.5, rim=0.5)
    flat = Mat("flat", sb.CHARCOAL, tone=2.2, noise=0.04, streak=0.25, hl=1.2, rim=0.5)
    red = Mat("heat_red", sb.HEAT, tone=4.1, noise=0.0, hl=0.6, rim=0.3, light=0.15, emit=11)
    orange = Mat("heat_orange", sb.HEAT, tone=1.2, noise=0.0, hl=0.5, rim=0.2, light=0.15, emit=15)
    edge = Mat("edge", sb.WHITE_HOT, tone=0.5, noise=0.0, hl=0.3, rim=0.1, light=0.1, emit=15)
    strips = [(0.26, 1.0, spine), (0.7, 0.86, flat), (0.8, 0.6, red), (0.89, 0.46, orange), (1.0, 0.3, edge)]
    L = sp.katana(m, mats, blade_len=BLADE_LEN, width=2.4, width_tip=1.9, thick=0.68, thick_tip=0.5, curve=CURVE,
                  segs=8, kissaki=(0.12, 4, 1.8), hilt_len=9.4, rings=5, strips=strips,
                  guard=lambda m_, b, y0, y1: sp.guard_oval(2.15, 2.15, 4)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    # the raised rim of the iron tsuba
    sp.ring_xz(m, L.base, L.GUARD0 - 0.08, L.GUARD1 + 0.08, 2.0, 0.32, mats["fit_dk"], 10, "tsuba_rim")
    # chips in the old edge: charcoal notches that break the line of light
    char = Mat("chip", sb.CHARCOAL, tone=3.0, noise=0.04, hl=1.0, rim=0.5)
    body_len = BLADE_LEN * 0.88
    for s_frac, ln in ((0.31, 0.55), (0.58, 0.4), (0.74, 0.7)):
        k = int(s_frac * 8)
        segf, hw = L.pieces[k]
        y = (s_frac * 8 - k) * body_len / 8
        m.box((hw - 0.42, y, -0.16), (hw + 0.02, y + ln, 0.16), char, segf, "chip")
    # faint heat cracks: hair-thin glowing lines that run in from the heat band across the black flat and fork
    crack = Mat("crack", sb.HEAT, tone=2.6, noise=0.0, hl=0.2, rim=0.1, light=0.1, ao=0.0, emit=9)
    for k, (a1, l1, a2, l2) in zip((1, 2, 3, 4, 5, 6), ((28, 0.8, -20, 0.6), (40, 0.7, 10, 0.5), (22, 0.9, -30, 0.5),
                                                         (35, 0.6, 15, 0.6), (25, 0.8, -12, 0.5), (38, 0.5, 18, 0.4))):
        segf, hw = L.pieces[k]
        th = 0.62 * (1 - 0.25 * k / 8) + 0.04
        f1 = segf @ F((hw * 0.55, 0.9 + 0.5 * (k % 2), 0), rz=90 - a1)
        m.box((-0.07, 0, -th / 2), (0.07, l1, th / 2), crack, f1, "crack")
        f2 = f1 @ F((0, l1, 0), rz=a2 - a1 * 0.3)
        m.box((-0.06, -0.05, -th / 2 * 0.95), (0.06, l2, th / 2 * 0.95), crack, f2, "crack")
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
