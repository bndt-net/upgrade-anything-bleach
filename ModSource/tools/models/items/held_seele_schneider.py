"""seele_schneider: the Quincy "soul cutter" (0.95 m) - a slim silver hilt with banded grip, a pommel cap and a
small four-pronged guard; out of the collar run two short silver spurs (the split rail), and from them the blade
of blue reishi: double-edged, white-hot down the middle, its edges a fine saw of flickering teeth (the reishi runs along it like a chainsaw), ending in a long thin point.

Glows (light_emission 15): the reishi blade, its core, the teeth and the point."""
import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "seele_schneider"
CX, CZ = 8.0, 8.0
HILT0, HILT1 = -9.0, -0.6
BLADE0, TIP = 0.0, 27.0
GRIP = (CX, -3.2, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    silver = Mat("silver", pl.SILVER, tone=3.0, noise=0.03, hl=1.6, rim=0.9)
    silver_dk = Mat("silver_dk", pl.SILVER, tone=5.2, noise=0.03, hl=1.2, rim=0.9)
    grip = Mat("grip", pl.SILVER, tone=4.4, noise=0.03, hl=0.9, rim=0.6, pattern=pl.bands_along_y(0.9, 0.35, 1.6))
    glow = Mat("reishi", pl.REISHI, tone=3.6, noise=0.0, hl=0.6, rim=0.3, light=0.2, ao=0.0, emit=15)
    teeth = Mat("teeth", pl.REISHI, tone=2.6, noise=0.0, hl=0.6, rim=0.3, light=0.2, ao=0.0, emit=15)
    core = Mat("core", pl.REISHI, tone=0.4, noise=0.0, hl=0.2, rim=0.1, light=0.1, ao=0.0, emit=15)
    base = hk.Frame(t=(CX, 0, CZ))
    # hilt
    m.octagon(base, HILT0 - 0.9, HILT0, 0.72, silver_dk, "cap")
    m.octagon(base, HILT0 - 1.3, HILT0 - 0.85, 0.42, silver, "cap")
    m.octagon(base, HILT0, HILT1, 0.82, grip, "hilt")
    m.octagon(base, HILT1 - 0.2, BLADE0 + 0.5, 1.0, silver, "collar")
    for a in (0, 90, 180, 270):
        f = base @ F(ry=a + 45)
        m.box((0.7, HILT1 - 0.1, -0.2), (2.0, HILT1 + 0.45, 0.2), silver, f, "prong")
        m.box((1.55, HILT1 + 0.35, -0.16), (2.0, HILT1 + 1.7, 0.16), silver, f, "prong")
    # the reishi blade round the rail: body, white core, saw teeth on both edges, long point
    L = TIP - 3.0
    m.box((-0.78, BLADE0 + 0.5, -0.26), (0.78, L, 0.26), glow, base, "blade")
    m.box((-0.3, BLADE0 + 0.7, -0.34), (0.3, L - 0.3, 0.34), core, base, "core")
    # the silver rail: a short spur out of the collar that the reishi grows from
    for sx in (-1, 1):
        m.box((sx * 0.3 - 0.11, BLADE0 + 0.4, -0.4), (sx * 0.3 + 0.11, BLADE0 + 3.2, 0.4), silver, base, "rail")
    n = 11
    for i in range(n):
        y = BLADE0 + 1.4 + i * (L - 2.4 - BLADE0) / (n - 1)
        for sx in (-1, 1):
            f = base @ F((sx * 0.74, y, 0), rz=sx * -35)
            m.box((-0.18, 0.0, -0.13), (0.18, 0.9, 0.13), teeth, f, "tooth")
    m.box((-0.58, L - 0.02, -0.22), (0.58, L + 1.2, 0.22), glow, base, "point")
    m.box((-0.36, L + 1.18, -0.18), (0.36, L + 2.2, 0.18), glow, base, "point")
    m.box((-0.15, L + 2.18, -0.12), (0.15, TIP, 0.12), core, base, "point")
    hk.sword_display(m, GRIP, span=(HILT0 - 1.3, TIP))
    return m
