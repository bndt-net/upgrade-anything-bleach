"""bone_knife: a knife ground from Hollow bone (0.32 m) - a curved, pale bone blade with a ground edge and pores
in the bone, a red band at the guard, a bone grip bound with three dark leather cords, and the
pommel left as the bone's own knuckle (two rounded lobes). Palette from the sprite (items.bone_knife). No glow."""
import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
from heldkit import F, Mat

ID = "bone_knife"
CX, CZ = 8.0, 8.0
GRIP = (CX, -3.6, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    pores = pl.speckle(0.05, 9.3, 3.0, alt=0, dark=1.2)
    back = Mat("back", sb.BONE_WARM, tone=3.4, noise=0.03, hl=1.3, rim=0.8, pattern=pores)
    flat = Mat("flat", sb.BONE_WARM, tone=2.2, noise=0.03, hl=1.2, rim=0.8, pattern=pores)
    edge = Mat("edge", sb.BONE_WARM, tone=0.8, noise=0.0, hl=1.0, rim=0.6)
    grip = Mat("grip", sb.BONE_WARM, tone=3.0, noise=0.03, hl=1.1, rim=0.7, pattern=pores)
    knuckle = Mat("knuckle", sb.BONE_WARM, tone=2.4, noise=0.03, hl=1.3, rim=0.8)
    band = Mat("cord", pl.LEATHER, tone=3.0, noise=0.03, hl=0.9, rim=0.6, pattern=pl.cord_twist(CX, CZ, 2.4))
    red = Mat("red", pl.MASK_RED, tone=4.0, noise=0.03, hl=1.1, rim=0.6)
    strips = [(0.3, 1.0, back), (0.72, 0.78, flat), (1.0, 0.32, edge)]
    sp.blade(m, hk.Frame(t=(CX, 0.0, CZ)), 10.5, 2.2, 0.72, strips, segs=5, curve=1.0, kissaki=(0.28, 4, 1.3),
             width_tip=1.9, thick_tip=0.6)
    base = hk.Frame(t=(CX, 0, CZ))
    m.octagon(base, -0.9, 0.25, 0.98, red, "band_red")
    m.octagon(base, -6.2, -0.8, 0.72, grip, "grip")
    for y in (-5.3, -3.9, -2.5):
        m.octagon(base @ F((0, y, 0), rz=8), -0.28, 0.28, 0.84, band, "binding")
    # knuckle pommel: two rounded lobes of bone
    for sx in (-1, 1):
        m.octagon(base @ F((sx * 0.45, -6.6, 0)), -0.7, 0.5, 0.62, knuckle, "knuckle")
    m.octagon(base, -6.9, -6.4, 0.5, knuckle, "knuckle")
    hk.sword_display(m, GRIP, span=(-7.3, 10.5))
    return m
