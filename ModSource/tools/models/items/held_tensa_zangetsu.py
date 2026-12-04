"""tensa_zangetsu: Ichigo's Bankai - a slim all-black daito with a guard shaped like a left-facing
four-armed manji (lying in the blade's plane, arms at 45 degrees to the blade, as the sprite draws
it), black cord wrap with red diamonds, a steel pommel ring and a short chain ending in a broken
link. Palette from the sprite (weapons.tensa_zangetsu)."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "tensa_zangetsu"
CX, CZ = 8.0, 8.0

POMMEL = -12.6
HILT0, HILT1 = -11.9, -4.2
GUARD_Y = -3.4              # centre of the manji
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
    spine = Mat("spine", pl.BLACK_STEEL, tone=2.2, noise=0.12, streak=0.3, hl=1.6, rim=0.3, light=0.5)
    flat = Mat("flat", pl.BLACKS, tone=3.2, noise=0.1, streak=0.3, hl=1.0, rim=0.3, light=0.5)
    bevel = Mat("bevel", pl.BLACK_STEEL, tone=2.6, noise=0.1, streak=0.25, hl=1.4, rim=0.3)
    edge = Mat("edge", pl.BLACK_STEEL, tone=0.9, noise=0.08, hl=0.8, rim=0.3)
    guard = Mat("guard", pl.BLACKS, tone=2.6, noise=0.1, hl=1.5, rim=0.4, light=0.6)
    guard_hi = Mat("guard_hi", pl.BLACK_STEEL, tone=1.9, noise=0.1, hl=1.6, rim=0.4, light=0.6)
    steel = Mat("steel", pl.STEEL, tone=3.6, noise=0.15, hl=1.4, rim=0.9)
    ya, yb, rings = HILT0 + 0.4, HILT1 - 0.5, 5
    pitch = (yb - ya) / rings
    core = Mat("core", pl.TZ_CORD, tone=2.6, noise=0.12, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8), alts=[pl.TZ_RED])
    cord = Mat("cord", pl.TZ_CORD, tone=1.6, noise=0.12, hl=1.1, pattern=pl.cord_twist())

    # ---- blade: slim, faint curve, black steel with a lighter edge line
    strips = [(0.24, 1.0, spine), (0.55, 0.84, flat), (0.84, 0.5, bevel), (1.0, 0.2, edge)]
    sp.blade(m, hk.Frame(t=(CX, BLADE0, CZ)), BLADE_LEN, 2.3, 0.74, strips, segs=10, curve=0.7,
             kissaki=(0.1, 4, 1.8), width_tip=1.85, thick_tip=0.58)

    base = hk.Frame(t=(CX, 0, CZ))
    # ---- habaki: a short black collar
    m.box((-1.35, BLADE0 - 0.2, -0.52), (1.4, BLADE0 + 0.9, 0.52), guard, base, "habaki")

    # ---- manji guard in the blade plane, turned 45 degrees; each bar = flat core + raised ridge
    cell = 0.95
    g = base @ F((0, GUARD_Y, 0), rz=45)
    for (c0, r0, c1, r1) in BARS:
        x0, x1 = (c0 - 3.5) * cell, (c1 - 2.5) * cell
        y0, y1 = (3 - r1 - 0.5) * cell, (3 - r0 + 0.5) * cell
        m.box((x0, y0, -0.36), (x1, y1, 0.36), guard, g, "manji")
        ix = 0.16 if x1 - x0 > cell * 1.5 else 0.2
        iy = 0.16 if y1 - y0 > cell * 1.5 else 0.2
        m.box((x0 + ix, y0 + iy, -0.5), (x1 - ix, y1 - iy, 0.5), guard_hi, g, "manji_ridge")

    # ---- hilt: octagonal, black cord with red diamonds
    m.octagon(base, HILT1 - 0.4, BLADE0 - 0.15, 1.0, guard, "fuchi")
    sp.oct_hilt(m, base, ya, yb, 0.86, core, cord, rings=rings, ring_len=0.46, raise_=0.13)
    m.octagon(base, HILT0 - 0.35, HILT0 + 0.45, 1.0, steel, "kashira")
    m.octagon(base, POMMEL, HILT0 - 0.3, 0.62, steel, "kashira_cap")

    # ---- pommel ring and a short chain hanging toward the spine side (down when held)
    ring = base @ F((0, POMMEL - 0.15, 0), ry=90)
    sp.link(m, ring @ F((0, -1.1, 0)), 1.25, 1.1, 0.3, steel, name="ring")
    pts = [(CX - 0.1, POMMEL - 1.0, CZ), (CX - 1.6, POMMEL - 2.6, CZ + 0.2),
           (CX - 3.8, POMMEL - 3.2, CZ + 0.4), (CX - 6.0, POMMEL - 2.6, CZ + 0.5)]
    sp.chain(m, pts, 1.7, 1.05, 0.3, steel, broken_last=True, name="chain")

    # ---- display
    hk.anchored(m, "thirdperson_righthand", (0, -90, 10), 0.62, GRIP)
    hk.anchored(m, "thirdperson_lefthand", (0, -90, 10), 0.62, GRIP)
    hk.anchored(m, "firstperson_righthand", (0, -75, -18), 0.46, GRIP, nudge=(0, 1.5, 0))
    hk.anchored(m, "firstperson_lefthand", (0, -75, -18), 0.46, GRIP, nudge=(0, 1.5, 0))
    return m
