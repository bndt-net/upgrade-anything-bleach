"""kamishini_no_yari: Gin's Bankai "God-killing spear" - it keeps Shinso's shape (the enemy thinks he never
released): the same short wakizashi, S-swirl tsuba and light-blue hilt, but the blade has a silver-white sheen with a
bright edge, and past the point hang a few detached slivers of light, each shorter and thinner than the last - the
blade caught in the instant it stretches out (and turns to dust). 0.6 m held; the slivers are extra.

Glows (light_emission): blade flats and edge 12-15, the slivers 15."""
import heldkit as hk
import palettes as pl
import setb_parts as sb
from heldkit import Mat
from held_shinso import shinso_sword, BLADE_LEN

ID = "kamishini_no_yari"
CLOSE_VIEW = (40.0, -42.0, -45.0)


def build():
    m = hk.HeldModel(ID, 128)
    spine = Mat("spine", pl.SILVER, tone=5.0, noise=0.03, streak=0.2, hl=1.8, rim=0.6, emit=12)
    flat = Mat("flat", sb.SILVER_BLUE, tone=2.6, noise=0.03, streak=0.25, hl=1.2, rim=0.5, light=0.3, emit=12)
    ha = Mat("ha", pl.WHITE_BLADE, tone=1.6, noise=0.03, hl=0.8, rim=0.3, light=0.25, emit=14)
    edge = Mat("edge", pl.WHITE_BLADE, tone=0.0, noise=0.0, hl=0.2, rim=0.1, light=0.1, emit=15)
    strips = [(0.26, 1.0, spine), (0.58, 0.82, flat), (0.84, 0.5, ha), (1.0, 0.22, edge)]
    L, _ = shinso_sword(m, strips, curve=0.35)
    # detached slivers of the blade beyond the point, along its line
    light = Mat("sliver", pl.WHITE_BLADE, tone=0.4, noise=0.0, hl=0.4, rim=0.3, light=0.1, ao=0.0, emit=15)
    halo = Mat("sliver_rim", pl.SHINSO_BLUE, tone=3.2, noise=0.0, hl=0.6, rim=0.3, light=0.1, ao=0.0, emit=15)
    tip = L.tip_frame
    y = 0.9
    for ln, w in ((2.6, 0.95), (1.9, 0.7), (1.3, 0.48), (0.8, 0.3)):
        m.box((-w / 2, y, -0.13), (w / 2, y + ln, 0.13), light, tip, "sliver")
        m.box((-w / 2 - 0.18, y + 0.2, -0.08), (w / 2 + 0.18, y + ln - 0.2, 0.08), halo, tip, "sliver_rim")
        y += ln + 0.75
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
