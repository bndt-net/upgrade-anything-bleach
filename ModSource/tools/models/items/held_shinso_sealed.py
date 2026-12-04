"""shinso_sealed: Gin's sealed sword - a plain wakizashi (0.6 m): light-blue wrap over white ray skin, the silver
S-swirl tsuba (two slim swirls looping round the blade into an open oval) and a plain steel blade with a misty hamon.
No glow. Shape shared with the Shikai (held_shinso.shinso_sword)."""
import heldkit as hk
from held_shinso import shinso_sword, steel_strips

ID = "shinso_sealed"
CLOSE_VIEW = (40.0, -42.0, -45.0)


def build():
    m = hk.HeldModel(ID, 128)
    L, _ = shinso_sword(m, steel_strips(), curve=0.55)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
