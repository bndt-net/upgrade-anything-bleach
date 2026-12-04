"""bokken: the Academy's wooden practice sword - one piece of pale oak (1.0 m) carved to a katana's curve: a
rounded back, a blunt "edge", a stepped point, a plain oval grip with a rounded butt, all with hard-edged grain
lines running the length; a black ring tsuba pushed on over the wood. Palette from the sprite (items.bokken).
No glow."""
import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
from heldkit import Mat

ID = "bokken"
CX, CZ = 8.0, 8.0
BLADE_LEN = 26.0
HILT0, HILT1 = -14.6, -4.6


def build():
    m = hk.HeldModel(ID, 128)
    g = sb.grain(period=1.0, wave=0.25, freq=0.5, dark=1.6, knots=0.04, seed=7.0)

    def w(n, t):
        return Mat(n, pl.WOOD_PALE, tone=t, noise=0.03, hl=1.2, rim=0.8, pattern=g)
    ring = Mat("tsuba", pl.BLACKS, tone=2.0, noise=0.03, hl=1.4, rim=0.5)
    ring_dk = Mat("tsuba_dk", pl.BLACKS, tone=3.4, noise=0.03, hl=1.0, rim=0.5)
    base = hk.Frame(t=(CX, 0, CZ))
    strips = [(0.3, 1.0, w("back", 3.4)), (0.7, 0.95, w("flat", 2.4)), (1.0, 0.62, w("edge", 1.6))]
    sp.blade(m, hk.Frame(t=(CX, -3.6, CZ)), BLADE_LEN, 2.6, 1.15, strips, segs=8, curve=1.1, kissaki=(0.1, 4, 1.5),
             width_tip=2.2, thick_tip=0.95)
    # grip: one piece with the blade, slightly oval, rounded butt
    m.octagon(base, HILT0, -3.5, 0.98, w("grip", 2.8), "grip")
    m.octagon(base, HILT0 - 0.5, HILT0 + 0.05, 0.8, w("butt", 3.6), "butt")
    m.octagon(base, HILT0 - 0.8, HILT0 - 0.45, 0.5, w("butt", 3.6), "butt")
    # the black ring tsuba and its collar
    sp.guard_ring(1.9, 0.85, 8, 1.15)(m, base, HILT1, HILT1 + 0.7, ring, ring_dk)
    m.octagon(base, HILT1 - 0.35, HILT1, 1.15, ring_dk, "seppa")
    hk.sword_display(m, (CX, HILT1 - 2.3, CZ), span=(HILT0 - 0.8, -3.6 + BLADE_LEN))
    return m
