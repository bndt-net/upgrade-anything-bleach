"""seele_schneider: the Quincy "soul cutter" - a slim silver hilt with a small four-finned guard and a long, thin
blade of blue reishi with a white-hot core (0.95 m). The blade glows (light_emission)."""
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
    silver = Mat("silver", pl.SILVER, tone=2.4, noise=0.12, streak=0.4, hl=1.4, rim=0.8)
    silver_dk = Mat("silver_dk", pl.SILVER, tone=4.6, noise=0.12, hl=1.1, rim=0.8)
    grip = Mat("grip", pl.SILVER, tone=4.0, noise=0.12, hl=0.8, rim=0.6, pattern=pl.bands_along_y(0.8, 0.3, 1.4))
    glow = Mat("glow", pl.REISHI, tone=3.4, noise=0.1, streak=0.3, hl=0.5, rim=0.3, light=0.25, ao=0.1, emit=15)
    core = Mat("core", pl.REISHI, tone=0.6, noise=0.05, hl=0.2, rim=0.1, light=0.15, ao=0.0, emit=15)
    base = hk.Frame(t=(CX, 0, CZ))
    m.octagon(base, HILT0 - 0.8, HILT0, 0.75, silver_dk, "cap")
    m.octagon(base, HILT0, HILT1, 0.85, grip, "hilt")
    m.octagon(base, HILT1 - 0.2, BLADE0 + 0.4, 1.05, silver, "collar")
    for a in (0, 90, 180, 270):
        f = base @ F(ry=a + 45)
        m.box((0.7, HILT1 - 0.1, -0.22), (2.3, HILT1 + 0.5, 0.22), silver, f, "fin")
        m.box((1.6, HILT1 + 0.4, -0.18), (2.1, HILT1 + 1.6, 0.18), silver, f, "fin")
    m.octagon(base, BLADE0 + 0.3, BLADE0 + 1.2, 0.6, silver_dk, "emitter")
    # blade: thin glowing body, a white core, stepped point
    L = TIP - 2.0
    m.box((-0.72, BLADE0 + 1.0, -0.32), (0.72, L, 0.32), glow, base, "blade")
    m.box((-0.36, BLADE0 + 1.2, -0.4), (0.36, L - 0.4, 0.4), core, base, "core")
    m.box((-0.5, L - 0.02, -0.25), (0.5, L + 1.0, 0.25), glow, base, "tip")
    m.box((-0.25, L + 0.98, -0.16), (0.25, TIP, 0.16), glow, base, "tip")
    hk.sword_display(m, GRIP)
    return m
