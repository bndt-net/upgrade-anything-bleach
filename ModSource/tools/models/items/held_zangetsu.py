"""zangetsu: Ichigo's original Shikai - a cleaver about as tall as he is (1.78 m, heldkit.LENGTHS), ~0.3 m wide.
Black body with a raised back, a hard grind line where the black meets the broad pale ground edge band (which runs
the whole length and sweeps round the angled tip), a bright cutting edge, a slight curve, no guard. The tang sits in
line with the back and is wrapped in white cloth in spiral turns with hard seams; a long strip of the wrap trails
from the end, twisting as it falls, its hems drawn in grey. Palette from the sprite (weapons.zangetsu).
Nothing glows."""
import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from heldkit import F, Mat

ID = "zangetsu"
CX, CZ = 8.0, 8.0

POMMEL = -10.4
TANG0, TANG1 = -9.6, -1.0
BLADE0 = -1.0
BLADE_LEN = 32.95                # to y = 31.95: blade ~1.4 m, tang ~0.35 m at true scale
WIDTH, WIDTH_TIP = 7.9, 7.1
THICK, THICK_TIP = 1.55, 1.1
TANG_X = CX - 1.2                # the tang runs in line with the back
TANG_R = 1.25
GRIP = (TANG_X, -3.6, CZ)
CLOSE_VIEW = (35.0, -20.0, -48.0)


def build():
    m = hk.HeldModel(ID, 128)
    back = Mat("back", pl.BLACKS, tone=1.0, noise=0.05, streak=0.2, hl=1.8, rim=0.4, light=0.5)
    body = Mat("body", pl.BLACKS, tone=3.0, noise=0.05, streak=0.25, hl=1.0, rim=0.4, light=0.5)
    body_dk = Mat("body_dk", pl.BLACKS, tone=5.2, noise=0.04, hl=0.4, rim=0.3, light=0.3)
    grind = Mat("grind", pl.SILVER, tone=0.6, noise=0.0, hl=0.6, rim=0.8, light=0.3)
    ground = Mat("ground", pl.SILVER, tone=3.0, noise=0.05, streak=0.35, hl=1.6, rim=1.0)
    edge = Mat("edge", pl.EDGE, tone=0.6, noise=0.04, hl=0.8, rim=0.8)
    cloth = Mat("cloth", pl.CLOTH, tone=2.4, noise=0.05, hl=0.9, rim=1.1,
                pattern=sb.diag_wrap(1.05, 0.2, 2.0, 0.8, TANG_X, CZ))
    band = Mat("band", pl.CLOTH, tone=1.2, noise=0.04, hl=1.3, rim=1.2, pattern=pl.cord_twist(TANG_X, CZ, 1.6))
    tail = Mat("tail", pl.CLOTH, tone=1.4, noise=0.04, hl=1.0, rim=1.2, light=0.7,
               pattern=sb.combine(pl.bands_along_y(2.4, 0.08, 1.2), sb.hem(0.2, 1)), alts=[pl.CLOTH[4:]])

    # ---- blade: raised back -> black body -> shadow line -> bright grind line -> broad pale ground band -> edge
    strips = [(0.08, 1.0, back), (0.53, 0.92, body), (0.6, 0.8, body_dk), (0.635, 0.72, grind),
              (0.9, 0.5, ground), (1.0, 0.2, edge)]
    # root centre sits so that the back of the blade lines up with the back of the tang
    root_x = TANG_X - TANG_R + WIDTH / 2 + 0.1
    root = hk.Frame(t=(root_x, BLADE0, CZ))
    sp.blade(m, root, BLADE_LEN, WIDTH, THICK, strips, segs=5, curve=-0.9,
             kissaki=(0.2, 9, 1.0), width_tip=WIDTH_TIP, thick_tip=THICK_TIP,
             point="edge", tip_bevel=(1.25, 0.6, ground), name="blade")
    # heel of the blade: square on the back, the edge corner rounded off in two steps
    base = hk.Frame(t=(root_x, BLADE0, CZ))
    m.box((-WIDTH / 2, -0.55, -THICK * 0.45), (WIDTH / 2 - 1.3, 0.05, THICK * 0.45), body_dk, base, "heel")
    m.box((WIDTH / 2 - 1.3, -0.3, -THICK * 0.3), (WIDTH / 2 - 0.5, 0.05, THICK * 0.3), ground, base, "heel")

    # ---- tang: octagonal, cloth wrapped with hard spiral seams, raised spiral turns
    tb = hk.Frame(t=(TANG_X, 0, CZ))
    m.octagon(tb, TANG0, TANG1 + 0.3, TANG_R, cloth, "tang")
    turns = 6
    pitch = (TANG1 - 0.7 - (TANG0 + 0.6)) / (turns - 1)
    for i in range(turns):
        y = TANG0 + 0.6 + pitch * i
        m.octagon(tb @ F((0, y, 0), rz=16, rx=6), -0.3, 0.3, TANG_R + 0.2, band, "wrap")
    m.octagon(tb, TANG1 - 0.6, TANG1 + 0.1, TANG_R + 0.32, band, "collar")
    m.octagon(tb, POMMEL, TANG0 + 0.2, TANG_R + 0.28, band, "knot")

    # ---- the trailing strip of wrap: leaves the end toward the edge side (down when held edge down), twisting
    fr = tb @ F((0.6, POMMEL + 0.6, 0.0), rz=80, rx=-5)
    sb.flowing_ribbon(m, fr, [1.7, 1.7, 1.6, 1.6, 1.5, 1.4, 1.3, 1.2, 1.1, 1.0], 1.6, 1.0, 0.22, tail,
                      bends=[(-6, -2), (-8, -3), (-4, -3), (6, -2), (10, -3), (6, -2), (-4, -2), (-8, -3),
                             (-4, -2), (0, 0)],
                      twists=[0, 14, 20, 12, -6, -18, -20, -8, 10, 0], name="tail")

    # ---- display: third person true scale, first person its own size
    hk.sword_display(m, GRIP, tp_rot=(0, 90, -12), fp_rot=(0, 120, 15), span=(POMMEL, BLADE0 + BLADE_LEN),
                     fp_nudge=(-1, 0, 0))
    return m
