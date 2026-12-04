"""suzumebachi: Soi Fon's Shikai "Sting all enemies to death" - not a blade at all: a gold and black gauntlet worn
over the fist with a long gold stinger riding the middle finger. Modelled in the arm frame (heldkit.arm_display):
one unit = one pixel of the player's arm, so it fits over the fist at true size (~0.45 m fist to point).
Palette from the sprite (weapons.suzumebachi): gold, black bands."""
import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "suzumebachi"


def build():
    m = hk.HeldModel(ID, 64)
    gold = Mat("gold", pl.GOLD_WRAP, tone=2.0, noise=0.15, hl=1.4, rim=0.9, pattern=pl.bands_along(2, 1.6, 0.3, 0.0, alt=1),
               alts=[pl.BLACKS])
    gold_pl = Mat("gold_plain", pl.GOLD_WRAP, tone=1.8, noise=0.15, hl=1.4, rim=0.9)
    black = Mat("black", pl.BLACKS, tone=2.2, noise=0.15, hl=1.2, rim=0.5)
    sting = Mat("sting", pl.GOLD, tone=1.6, noise=0.1, streak=0.3, hl=1.4, rim=0.8)
    # ---- the gauntlet over the fist (the arm box is x 6..10, y 6..10, z >= 6.5)
    m.box((5.55, 5.55, 5.1), (10.45, 10.45, 10.6), gold, None, "tekko")
    m.box((5.85, 5.85, 4.55), (10.15, 10.15, 5.15), gold_pl, None, "knuckles")
    m.box((5.75, 5.75, 10.55), (10.25, 10.25, 13.2), black, None, "bracer")
    m.box((5.6, 5.6, 13.1), (10.4, 10.4, 13.7), gold_pl, None, "bracer_rim")
    # ridge along the back of the middle finger up to the stinger's root
    m.box((7.4, 10.35, 4.8), (8.6, 10.85, 9.6), gold_pl, None, "ridge")
    # ---- stinger: rises from the front of the fist, forward and out like a blade
    fr = F((8.0, 9.4, 5.4), rx=8)
    m.octagon(fr, -0.2, 1.1, 0.95, black, "sting_root")
    m.octagon(fr, 1.0, 4.0, 0.6, sting, "sting")
    m.octagon(fr, 3.9, 6.6, 0.4, sting, "sting")
    m.octagon(fr, 6.5, 8.2, 0.24, sting, "sting", sides=4)
    m.octagon(fr, 8.1, 9.0, 0.12, sting, "sting_tip", sides=4)
    hk.arm_display(m, (-20, 0, 0), 0.62, fp_nudge=(0, 1, 0))
    m.true_length = 0.45
    return m
