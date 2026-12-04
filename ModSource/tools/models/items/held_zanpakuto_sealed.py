"""zanpakuto_sealed: Zangetsu sealed - an oversized plain katana with a long two-handed hilt and a
simple oval bronze guard. Palette from the sprite (weapons.zanpakuto_sealed): steel blade, bronze
guard / collar / pommel, red cord wrap with cream diamonds."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import F, Mat

ID = "zanpakuto_sealed"
CX, CZ = 8.0, 8.0

# lengths along Y (model units)
POMMEL = -15.9
HILT0, HILT1 = -15.0, -5.5
GUARD0, GUARD1 = -5.5, -4.8
BLADE0 = -4.75
BLADE_LEN = 26.0
GRIP = (CX, -7.6, CZ)          # where the right hand closes (next to the guard)


def build():
    m = hk.HeldModel(ID, 128)
    spine = Mat("spine", pl.STEEL, tone=3.3, streak=0.35, hl=1.3, rim=0.6)
    flat = Mat("flat", pl.STEEL, tone=2.4, streak=0.3, hl=1.2)
    ha = Mat("ha", pl.STEEL, tone=2.0, streak=0.25, hl=1.0, pattern=pl.hamon(), alts=[pl.EDGE])
    edge = Mat("edge", pl.EDGE, tone=1.2, noise=0.1, hl=1.0)
    bronze = Mat("bronze", pl.BRONZE, tone=2.2, noise=0.25, hl=1.4, rim=0.9)
    bronze_dk = Mat("bronze_dk", pl.BRONZE, tone=3.6, noise=0.2, hl=1.0)
    ya, yb, rings = HILT0 + 0.5, HILT1 - 0.6, 6
    pitch = (yb - ya) / rings
    core = Mat("core", pl.RED_CORD, tone=3.0, noise=0.15, hl=0.6,
               pattern=pl.wrap_core(pitch, ya + pitch / 2, ya, yb, 0.8), alts=[pl.CREAM])
    cord = Mat("cord", pl.RED_CORD, tone=2.0, noise=0.15, hl=1.0, pattern=pl.cord_twist())

    # ---- blade: curved katana, four thickness steps from spine to edge
    strips = [(0.27, 1.0, spine), (0.52, 0.82, flat), (0.80, 0.5, ha), (1.0, 0.2, edge)]
    sp.blade(m, hk.Frame(t=(CX, BLADE0, CZ)), BLADE_LEN, 2.7, 0.78, strips, segs=11, curve=1.25,
             kissaki=(0.12, 4, 1.8), width_tip=2.1, thick_tip=0.6)

    # ---- habaki (blade collar): two stacked steps, gold-bronze
    base = hk.Frame(t=(CX, 0, CZ))
    m.box((-1.55, BLADE0, -0.58), (1.6, BLADE0 + 1.3, 0.58), bronze, base, "habaki")
    m.box((-1.4, BLADE0 + 1.3, -0.5), (1.45, BLADE0 + 1.65, 0.5), bronze, base, "habaki")
    # ---- seppa washers and the oval tsuba
    m.ellipse_disc(base, GUARD1, GUARD1 + 0.12, 1.75, 1.15, bronze_dk, steps=2, name="seppa")
    m.ellipse_disc(base, GUARD0 - 0.12, GUARD0, 1.6, 1.15, bronze_dk, steps=2, name="seppa")
    m.ellipse_disc(base, GUARD0, GUARD1, 2.9, 2.15, bronze, steps=4, name="tsuba")
    # ---- hilt: long two-handed tsuka, octagonal, raised cord rings
    m.octagon(base, HILT1 - 0.75, HILT1, 1.08, bronze, "fuchi")
    sp.oct_hilt(m, base, ya, yb, 0.92, core, cord, rings=rings,
                ring_len=0.48, raise_=0.14)
    m.octagon(base, HILT0 - 0.4, HILT0 + 0.55, 1.08, bronze, "kashira")
    m.octagon(base, POMMEL, HILT0 - 0.35, 0.72, bronze_dk, "kashira_cap")

    # ---- display
    hk.anchored(m, "thirdperson_righthand", (0, -90, 10), 0.6, GRIP)
    hk.anchored(m, "thirdperson_lefthand", (0, -90, 10), 0.6, GRIP)
    hk.anchored(m, "firstperson_righthand", (0, -90, -20), 0.45, GRIP)
    hk.anchored(m, "firstperson_lefthand", (0, -90, -20), 0.45, GRIP)
    return m
