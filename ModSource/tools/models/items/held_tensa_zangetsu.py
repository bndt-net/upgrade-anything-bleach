"""tensa_zangetsu: Ichigo's Bankai - a slim all-black daito. Read from across a room by three things:
  * the guard: a left-facing four-armed manji lying in the blade's plane, turned 45 degrees (as the sprite draws it),
    each arm a gunmetal frame with a black inlay so its outline shows against the black blade and hilt;
  * the blade: a real profile - a raised black back, a grey shinogi ridge line running the length, a black flat, a
    bevel and a thin red-black cutting edge that glows faintly (Getsuga reiatsu), clear sori, a sharp kissaki;
  * the short broken chain from the pommel ring (hangs toward the edge side, down when held edge down).
Black cord wrap with red diamonds. 1.35 m. Glows: the red edge line (light_emission 6)."""
import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from heldkit import F, Mat

ID = "tensa_zangetsu"
CX, CZ = 8.0, 8.0

POMMEL = -12.6
HILT0, HILT1 = -11.9, -4.2
GUARD_Y = -3.35             # centre of the manji
BLADE0 = -3.6
BLADE_LEN = 29.5
GRIP = (CX, -6.4, CZ)

# left-facing manji on a 7 x 7 grid (row 0 at the top), as weapons.MANJI
BARS = [  # (c0, r0, c1, r1) inclusive cells
    (0, 3, 6, 3),   # horizontal bar
    (3, 0, 3, 6),   # vertical bar
    (0, 0, 2, 0),   # top hook, running left
    (6, 0, 6, 2),   # right hook, running up
    (4, 6, 6, 6),   # bottom hook, running right
    (0, 4, 0, 6),   # left hook, running down
]


def build():
    m = hk.HeldModel(ID, 128)
    back = Mat("back", pl.BLACK_STEEL, tone=3.6, noise=0.08, streak=0.2, hl=1.8, rim=0.3, light=0.5)
    ridge = Mat("ridge", sb.TZ_SILVER, tone=2.4, noise=0.06, streak=0.2, hl=1.6, rim=0.6, light=0.5)
    flat = Mat("flat", pl.BLACKS, tone=3.6, noise=0.06, streak=0.25, hl=1.2, rim=0.2, light=0.6)
    bevel = Mat("bevel", pl.BLACK_STEEL, tone=2.6, noise=0.06, streak=0.2, hl=1.6, rim=0.3, light=0.6)
    edge = Mat("edge", sb.RED_EDGE, tone=2.4, noise=0.05, hl=1.0, rim=0.4, light=0.3, emit=6)
    frame = Mat("frame", sb.TZ_SILVER, tone=2.0, noise=0.0, hl=1.6, rim=1.6, light=0.35)
    inlay = Mat("inlay", pl.BLACKS, tone=4.4, noise=0.05, hl=0.6, rim=0.2, light=0.3)
    guard = Mat("guard", pl.BLACKS, tone=2.6, noise=0.08, hl=1.5, rim=0.4, light=0.6)
    steel = Mat("steel", pl.STEEL, tone=4.6, noise=0.1, hl=1.6, rim=1.0)
    ya, yb, rings = HILT0 + 0.4, HILT1 - 0.5, 5
    pitch = (yb - ya) / rings
    core = Mat("core", pl.TZ_CORD, tone=2.6, noise=0.08, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8), alts=[pl.TZ_RED])
    cord = Mat("cord", pl.TZ_CORD, tone=1.4, noise=0.08, hl=1.3, pattern=pl.cord_twist())

    # ---- blade: back -> grey shinogi ridge -> black flat -> bevel -> glowing red-black edge
    strips = [(0.16, 0.86, back), (0.27, 1.0, ridge), (0.62, 0.84, flat), (0.84, 0.48, bevel), (1.0, 0.24, edge)]
    sp.blade(m, hk.Frame(t=(CX, BLADE0, CZ)), BLADE_LEN, 2.55, 0.8, strips, segs=11, curve=1.35,
             kissaki=(0.11, 5, 1.6), width_tip=1.95, thick_tip=0.6, tip_bevel=(0.5, 0.7, ridge))

    base = hk.Frame(t=(CX, 0, CZ))
    # ---- habaki: a short black collar with a grey lip
    m.box((-1.45, BLADE0 - 0.2, -0.56), (1.5, BLADE0 + 0.95, 0.56), guard, base, "habaki")
    m.box((-1.35, BLADE0 + 0.95, -0.48), (1.4, BLADE0 + 1.2, 0.48), frame, base, "habaki_lip")

    # ---- manji guard in the blade plane, turned 45 degrees: gunmetal frame bars, black raised inlay on both faces
    cell = 1.02
    g = base @ F((0, GUARD_Y, 0), rz=45)
    for (c0, r0, c1, r1) in BARS:
        x0, x1 = (c0 - 3.5) * cell, (c1 - 2.5) * cell
        y0, y1 = (3 - r1 - 0.5) * cell, (3 - r0 + 0.5) * cell
        m.box((x0, y0, -0.42), (x1, y1, 0.42), frame, g, "manji")
        ix = 0.24
        m.box((x0 + ix, y0 + ix, -0.56), (x1 - ix, y1 - ix, 0.56), inlay, g, "manji_inlay")
    # a square boss where the arms cross, the blade passes through it
    m.box((-0.95, -0.95, -0.66), (0.95, 0.95, 0.66), frame, g, "manji_boss")

    # ---- hilt: octagonal, black cord with red diamonds
    m.octagon(base, HILT1 - 0.45, BLADE0 - 0.15, 1.02, guard, "fuchi")
    sp.oct_hilt(m, base, ya, yb, 0.86, core, cord, rings=rings, ring_len=0.46, raise_=0.13)
    m.octagon(base, HILT0 - 0.35, HILT0 + 0.45, 1.0, frame, "kashira")
    m.octagon(base, POMMEL, HILT0 - 0.3, 0.62, frame, "kashira_cap")

    # ---- pommel ring and a short chain hanging toward the edge side, the last link broken open
    ring = base @ F((0, POMMEL - 0.15, 0), ry=90)
    sp.link(m, ring @ F((0, -1.2, 0)), 1.35, 1.2, 0.32, steel, name="ring")
    pts = [(CX + 0.1, POMMEL - 1.05, CZ), (CX + 1.5, POMMEL - 2.5, CZ + 0.2),
           (CX + 3.5, POMMEL - 2.9, CZ + 0.4), (CX + 5.5, POMMEL - 2.4, CZ + 0.5)]
    sp.chain(m, pts, 1.8, 1.1, 0.32, steel, broken_last=True, name="chain")

    # ---- display
    hk.sword_display(m, GRIP, tp_rot=(0, 90, -10), fp_rot=(0, 105, 18), span=(POMMEL, BLADE0 + BLADE_LEN),
                     fp_nudge=(0, 1.5, 0))
    return m
