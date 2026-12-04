"""benihime: Urahara's Shikai "Awaken" - a straight sword with a dark back, the crimson petal guard, a black hilt
that bends at the end like his cane, and a crimson tassel. 1.0 m (heldkit.LENGTHS). Shape in benihime_parts.py."""
import heldkit as hk
import palettes as pl
import benihime_parts as bp
from heldkit import Mat

ID = "benihime"


def build():
    m = hk.HeldModel(ID, 128)
    bm = {"spine": Mat("spine", pl.BLACK_STEEL, tone=2.6, streak=0.35, hl=1.3, rim=0.5),
          "flat": Mat("flat", pl.STEEL, tone=3.0, streak=0.3, hl=1.2),
          "ha": Mat("ha", pl.STEEL, tone=2.0, streak=0.25, hl=1.0, pattern=pl.hamon(0.1, 0.8, 0.5), alts=[pl.EDGE]),
          "edge": Mat("edge", pl.EDGE, tone=1.2, noise=0.1, hl=1.0)}
    grip, span = bp.build(m, bm)
    hk.sword_display(m, grip, span=span)
    return m
