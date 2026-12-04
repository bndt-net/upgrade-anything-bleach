"""benihime_sealed: Urahara's sword-cane (shikomizue), 0.95 m: a slim straight cane of dark lacquered wood with
hard grain lines, a crook handle that curls toward the edge side (down when held), and the tell of a hidden sword:
a hairline parting below the handle with a silver collar and a sliver of bright steel showing in the gap. The foot
has a silver base with a small round crest (the Gokon Tekko emblem). No glow."""
import heldkit as hk
import palettes as pl
import setb_parts as sb
from heldkit import F, Mat

ID = "benihime_sealed"
CX, CZ = 8.0, 8.0
GRIP = (CX, -7.0, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    g = sb.grain(period=1.0, wave=0.2, freq=0.6, dark=1.0, knots=0.0)
    wood = Mat("wood", sb.OAK, tone=4.4, noise=0.03, hl=1.2, rim=0.8, pattern=g)
    handle = Mat("handle", sb.OAK, tone=5.4, noise=0.03, hl=1.3, rim=0.8, pattern=g)
    silver = Mat("silver", pl.SILVER, tone=3.0, noise=0.03, hl=1.6, rim=0.9)
    silver_dk = Mat("silver_dk", pl.SILVER, tone=5.0, noise=0.03, hl=1.2, rim=0.9)
    steel = Mat("steel", pl.EDGE, tone=1.0, noise=0.0, hl=0.8, rim=0.5)
    gap = Mat("gap", sb.CHARCOAL, tone=4.0, noise=0.0, hl=0.0, rim=0.0)
    base = hk.Frame(t=(CX, 0, CZ))
    # handle part (the sword's hilt): from the crook down to the parting
    m.octagon(base, -9.0, -3.6, 0.92, handle, "handle")
    m.octagon(base, -3.65, -3.1, 1.02, silver, "collar")
    # the parting: a dark hairline with a sliver of steel in it
    m.octagon(base, -3.12, -2.86, 0.86, gap, "gap")
    m.box((-0.55, -3.14, -0.16), (0.7, -2.84, 0.16), steel, base, "steel")
    # the scabbard part: the long cane
    m.octagon(base, -2.9, -2.4, 0.98, silver_dk, "koiguchi")
    m.octagon(base, -2.45, 23.6, 0.86, wood, "shaft")
    # silver foot with the round crest
    m.octagon(base, 23.5, 25.0, 0.95, silver, "foot")
    m.octagon(base, 24.9, 25.6, 0.72, silver_dk, "foot_tip")
    for zs in (-1, 1):
        m.box((-0.42, 23.85, zs * 0.95 - 0.06), (0.42, 24.65, zs * 0.95 + 0.06), silver_dk, base, "crest")
        m.box((-0.18, 24.05, zs * 1.02 - 0.03), (0.18, 24.45, zs * 1.02 + 0.03), silver, base, "crest")
    # crook: curved handle in segments, turning over toward +X, ending in a little knob
    fr = base @ F((0, -9.0, 0))
    for i in range(7):
        fr = fr @ F(rz=-26)
        m.octagon(fr, -1.55, 0.05, 0.92, handle, "crook")
        fr = fr @ F((0, -1.5, 0))
    m.octagon(fr, -0.45, 0.2, 1.0, silver_dk, "crook_cap")
    m.octagon(fr, -0.7, -0.4, 0.7, silver, "crook_cap")
    hk.sword_display(m, GRIP, span=(-12.0, 25.6))
    return m
