"""benihime_aratame: Urahara's Bankai "Kannonbiraki Benihime Aratame" - Benihime remade: the blade glows crimson
along a dark back marked with the stitches of the restructuring, the tassel grows long. 1.0 m. Shape in
benihime_parts.py; blade glows (light_emission)."""
import heldkit as hk
import palettes as pl
import benihime_parts as bp
from heldkit import Mat

ID = "benihime_aratame"


def build():
    m = hk.HeldModel(ID, 128)
    bm = {"spine": Mat("spine", pl.BLACKS, tone=2.2, streak=0.35, hl=1.3, rim=0.5),
          "flat": Mat("flat", pl.CRIMSON, tone=3.4, streak=0.3, hl=1.0, light=0.3, emit=9),
          "ha": Mat("ha", pl.CRIMSON, tone=1.6, streak=0.25, hl=0.8, light=0.3, emit=12),
          "edge": Mat("edge", pl.PINK_GLOW, tone=2.0, noise=0.1, hl=0.6, light=0.3, emit=15)}
    stitch = Mat("stitch", pl.CRIMSON, tone=0.8, noise=0.1, hl=0.6, rim=0.5, emit=12)
    grip, span = bp.build(m, bm, tassel_len=1.6, stitches=stitch)
    hk.sword_display(m, grip, span=span)
    return m
