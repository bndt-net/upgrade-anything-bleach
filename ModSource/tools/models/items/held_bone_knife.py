"""bone_knife: a knife ground from Hollow bone - a curved bone blade with a pale edge, a bone grip bound with
leather and a red band at the guard (0.32 m). Palette from the sprite (items.bone_knife)."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from heldkit import Mat

ID = "bone_knife"
CX, CZ = 8.0, 8.0
GRIP = (CX, -3.6, CZ)


def build():
    m = hk.HeldModel(ID, 64)
    back = Mat("back", pl.BONE, tone=4.0, noise=0.25, hl=1.2, rim=0.8)
    flat = Mat("flat", pl.BONE, tone=2.6, noise=0.25, streak=0.3, hl=1.1, rim=0.8)
    edge = Mat("edge", pl.BONE, tone=1.0, noise=0.15, hl=1.0, rim=0.6)
    grip = Mat("grip", pl.BONE, tone=3.6, noise=0.25, hl=1.0, rim=0.7)
    band = Mat("band", pl.LEATHER, tone=2.6, noise=0.2, hl=0.9, rim=0.6)
    red = Mat("red", pl.MASK_RED, tone=4.0, noise=0.2, hl=1.0, rim=0.6)
    strips = [(0.3, 1.0, back), (0.7, 0.75, flat), (1.0, 0.3, edge)]
    sp.blade(m, hk.Frame(t=(CX, 0.0, CZ)), 10.0, 2.2, 0.7, strips, segs=4, curve=0.9, kissaki=(0.3, 4, 1.3),
             width_tip=1.9, thick_tip=0.6)
    base = hk.Frame(t=(CX, 0, CZ))
    m.octagon(base, -0.9, 0.2, 0.95, red, "band_red")
    m.octagon(base, -6.0, -0.8, 0.7, grip, "grip")
    for y in (-5.2, -3.8, -2.4):
        m.octagon(base, y - 0.3, y + 0.3, 0.82, band, "binding")
    m.octagon(base, -6.8, -5.9, 0.9, grip, "pommel")
    hk.sword_display(m, GRIP)
    return m
