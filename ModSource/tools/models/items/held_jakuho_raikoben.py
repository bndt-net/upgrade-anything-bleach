"""jakuho_raikoben: Soi Fon's Bankai - a huge gold missile launcher that swallows her arm: a black flared exhaust
behind the fist, a long gold barrel with black bands, a fat gold warhead and a black nose, ~2.1 m. Modelled in
the arm frame (heldkit.arm_display): one unit = one pixel of the player's arm, the forearm goes into the
barrel from above. Palette from the sprite (weapons.jakuho_raikoben)."""
import heldkit as hk
import palettes as pl
from heldkit import F, Mat

ID = "jakuho_raikoben"
AX = hk.Frame(t=(8.0, 0.0, 8.5))        # launcher axis along +Y through the fist


def build():
    m = hk.HeldModel(ID, 128)
    gold = Mat("gold", pl.GOLD_WRAP, tone=2.2, noise=0.15, streak=0.3, hl=1.4, rim=0.8)
    gold_dk = Mat("gold_dk", pl.GOLD_WRAP, tone=3.4, noise=0.15, hl=1.2, rim=0.8)
    black = Mat("black", pl.BLACKS, tone=2.4, noise=0.15, hl=1.3, rim=0.5)
    black_hi = Mat("black_hi", pl.BLACK_STEEL, tone=2.0, noise=0.12, hl=1.4, rim=0.6)
    o = m.octagon
    # exhaust: flared black skirt and fins
    o(AX, -7.6, -6.2, 4.9, black, "exhaust")
    o(AX, -6.3, -4.6, 4.3, black_hi, "exhaust")
    o(AX, -4.7, -3.6, 3.9, gold_dk, "collar")
    for a in (0, 90, 180, 270):
        f = AX @ F(ry=a + 45)
        m.box((3.2, -7.4, -0.35), (5.8, -3.6, 0.35), black, f, "fin")
    # barrel
    o(AX, -3.7, 15.0, 3.8, gold, "barrel")
    for y in (-1.5, 3.0, 7.5, 12.0):
        o(AX, y, y + 1.2, 4.1, black, "band")
    o(AX, 14.9, 16.4, 4.4, gold_dk, "shoulder")
    # warhead
    for (y0, y1, r, mat) in ((16.3, 18.6, 5.0, gold), (18.5, 21.4, 5.2, gold), (21.3, 22.4, 5.35, black),
                             (22.3, 24.6, 4.9, gold), (24.5, 26.2, 4.0, gold), (26.1, 27.5, 2.9, black),
                             (27.4, 28.7, 1.8, black_hi), (28.6, 29.6, 0.8, black)):
        o(AX, y0, y1, r, mat, "warhead")
    # the grip block the fist closes on inside the rear (shows where the arm goes in) and a top sight
    m.box((6.0, -2.0, 11.9), (10.0, 4.0, 12.6), black, None, "cuff")
    m.box((7.4, 6.0, 12.2), (8.6, 12.5, 12.9), black_hi, None, "sight")
    hk.arm_display(m, (-62, -8, 0), 0.5, fp_nudge=(1, 4, -2))
    m.true_length = (29.6 + 7.6) / 16.0 * hk.M_PER_BLOCK
    return m
