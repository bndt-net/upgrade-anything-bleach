"""zangetsu: Ichigo's original Shikai - a cleaver as long as its wielder is tall. Black body, broad
silver edge band, slanted tip with the point on the edge side, no guard; the tang is wrapped in white
cloth and a strip of the wrap trails from the end. Palette from the sprite (weapons.zangetsu)."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "zangetsu"
CX, CZ = 8.0, 8.0

POMMEL = -8.4
TANG0, TANG1 = -7.8, 0.0
BLADE0 = 0.0
BLADE_LEN = 31.5
WIDTH, WIDTH_TIP = 8.0, 7.0
THICK, THICK_TIP = 1.5, 1.05
TANG_X = CX - 1.0                # the tang sits toward the spine
GRIP = (TANG_X, -2.7, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    spine = Mat("spine", pl.BLACKS, tone=1.4, noise=0.2, streak=0.3, hl=1.4, rim=0.4, light=0.5)
    body = Mat("body", pl.BLACKS, tone=2.6, noise=0.1, streak=0.35, hl=0.9, rim=0.4, light=0.5)
    body_dk = Mat("body_dk", pl.BLACKS, tone=3.8, noise=0.15, hl=0.5, rim=0.3, light=0.4)
    silver = Mat("silver", pl.SILVER, tone=2.0, noise=0.12, streak=0.3, hl=1.6, rim=0.8)
    edge = Mat("edge", pl.EDGE, tone=1.0, noise=0.08, hl=1.0, rim=0.6)
    cloth = Mat("cloth", pl.CLOTH, tone=2.6, noise=0.25, hl=0.8, rim=0.9,
                pattern=pl.bands_along_y(0.9, 0.18, 0.7))
    band = Mat("band", pl.CLOTH, tone=1.6, noise=0.2, hl=1.2, rim=0.9, pattern=pl.cord_twist(TANG_X, CZ, 1.6))
    ribbon = Mat("ribbon", pl.CLOTH, tone=1.8, noise=0.2, hl=1.0, rim=0.8,
                 pattern=pl.bands_along_y(2.2, 0.12, 0.8))

    # ---- blade: spine -> body -> shadow line -> broad silver bevel -> thin edge
    strips = [(0.09, 1.0, spine), (0.60, 0.94, body), (0.69, 0.8, body_dk),
              (0.90, 0.5, silver), (1.0, 0.2, edge)]
    # centre of the blade root lies 1.6 units to the edge side of the tang
    root = hk.Frame(t=(TANG_X + 1.6, BLADE0, CZ))
    sp.blade(m, root, BLADE_LEN, WIDTH, THICK, strips, segs=3, curve=0.0,
             kissaki=(0.21, 9, 1.0), width_tip=WIDTH_TIP, thick_tip=THICK_TIP,
             point="edge", tip_bevel=(1.0, 0.62, silver), name="blade")
    # the root end of the blade: a lip of black along the spine corner (slightly rounded heel)
    base = hk.Frame(t=(TANG_X + 1.6, BLADE0, CZ))
    m.box((-WIDTH / 2 + 0.35, -0.45, -THICK * 0.42), (WIDTH / 2 - 0.9, 0.02, THICK * 0.42), body_dk, base, "heel")

    # ---- tang: octagonal, cloth wrapped, raised bandage turns tilted like a spiral
    tb = hk.Frame(t=(TANG_X, 0, CZ))
    m.octagon(tb, TANG0, TANG1 + 0.2, 1.12, cloth, "tang")
    turns = 7
    pitch = (TANG1 - 0.6 - (TANG0 + 0.6)) / (turns - 1)
    for i in range(turns):
        y = TANG0 + 0.6 + pitch * i
        m.octagon(tb @ F((0, y, 0), rz=13, rx=6), -0.32, 0.32, 1.30, band, "wrap")
    # collar of wrap at the blade root and the knot at the end
    m.octagon(tb, TANG1 - 0.55, TANG1 + 0.05, 1.42, band, "collar")
    m.octagon(tb, POMMEL, TANG0 + 0.15, 1.38, band, "knot")

    # ---- the trailing strip of wrap: flat cloth curling toward the spine side (down when held)
    fr = tb @ F((-0.3, POMMEL + 0.2, 0.0), rz=-28, rx=-6)
    seg_len = [1.6, 1.6, 1.5, 1.4, 1.3, 1.2, 1.1]
    for i, L in enumerate(seg_len):
        w = 1.25 - 0.05 * i
        m.box((-w / 2, -L - 0.05, -0.12), (w / 2, 0.0, 0.12), ribbon, fr, "ribbon")
        fr = fr @ F((0, -L, 0), rz=-6 - 3 * (i % 2), rx=-7 if i < 4 else 9, ry=6)

    # ---- display
    hk.anchored(m, "thirdperson_righthand", (0, -90, 12), 0.72, GRIP)
    hk.anchored(m, "thirdperson_lefthand", (0, -90, 12), 0.72, GRIP)
    # first person: turned so the flat faces the camera, rising from the lower right corner
    hk.anchored(m, "firstperson_righthand", (0, -60, -15), 0.44, GRIP, nudge=(-1, 0, 0))
    hk.anchored(m, "firstperson_lefthand", (0, -60, -15), 0.44, GRIP, nudge=(-1, 0, 0))
    return m
