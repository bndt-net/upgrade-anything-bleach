"""benihime_sealed: Urahara's cane - a straight dark wooden shaft (0.95 m) with a crook handle, the sword hidden
inside. Held just below the crook, the shaft forward; the crook curls toward the edge side (down when held)."""
import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "benihime_sealed"
CX, CZ = 8.0, 8.0
GRIP = (CX, -7.0, CZ)


def build():
    m = hk.HeldModel(ID, 128)
    wood = Mat("wood", pl.WOOD, tone=4.0, noise=0.2, streak=0.5, hl=1.1, rim=0.7)
    wood_dk = Mat("wood_dk", pl.WOOD, tone=5.2, noise=0.2, streak=0.4, hl=1.0, rim=0.7)
    tip = Mat("tip", pl.SILVER, tone=3.0, noise=0.1, hl=1.3, rim=0.8)
    base = hk.Frame(t=(CX, 0, CZ))
    # shaft
    m.octagon(base, -9.0, 24.6, 0.9, wood, "shaft")
    m.octagon(base, -5.2, -4.6, 1.02, wood_dk, "mouth")          # where the blade is drawn out
    m.octagon(base, 24.5, 25.6, 0.8, tip, "ferrule")
    # crook: curved handle in segments, starting at the top of the shaft and turning over toward +X
    fr = base @ F((0, -9.0, 0))
    for i in range(7):
        fr = fr @ F(rz=-26)
        m.octagon(fr, -1.55, 0.05, 0.92, wood_dk if i in (0, 6) else wood, "crook")
        fr = fr @ F((0, -1.5, 0))
    m.octagon(fr, -0.5, 0.2, 1.0, wood_dk, "crook_end")
    hk.sword_display(m, GRIP, span=(-12.0, 25.6))
    return m
