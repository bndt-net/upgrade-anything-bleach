"""shinso: Gin's Shikai "Shoot to kill" - a short, clean wakizashi (0.6 m): a light-blue wrapped hilt, a plain
silver tsuba made of two slim swirls of metal that loop round the blade into an open S-shaped oval, and a short
steel blade whose edge carries a thin line of white light (the blade glows white as it shoots out).

Also the shared build for the sealed form and the Bankai (shinso_sword).
Glows (light_emission 13): the white edge line."""
import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb
from heldkit import Mat

ID = "shinso"
BLADE_LEN = 17.0
CLOSE_VIEW = (40.0, -42.0, -45.0)


def s_guard(metal, metal_dk):
    """Two slim swirls of metal, each starting at the hub and curling out round one side of the blade; together an
    open oval shaped like an S seen down the blade."""
    def g(m, base, y0, y1):
        m.octagon(base, y0 - 0.06, y1 + 0.06, 1.0, metal_dk, "tsuba_hub")
        for rot in (0.0, 180.0):
            sb.arc_bar(m, base, 1.05, 2.55, 85 + rot, -140 + rot, 9, 0.46, y0 - 0.05, y1 + 0.05, metal, name="swirl")
            # the swirl's end curls back in, a rounded tip
            sb.arc_bar(m, base, 2.55, 1.95, -140 + rot, -190 + rot, 3, 0.4, y0, y1, metal, name="swirl")
    return g


def shinso_sword(m, strips, wrap=pl.SHINSO_BLUE, metal_ramp=pl.SILVER, width=2.2, width_tip=1.8, curve=0.45):
    mats = sp.katana_mats(wrap, pl.CLOTH[2:], fitting=metal_ramp, fit_tone=4.0)
    mats["wrap"] = wrap[3:]
    mats["cord"] = wrap[2:]
    sb.crisp(mats)
    metal = Mat("swirl", metal_ramp, tone=3.6, noise=0.04, hl=2.0, rim=1.2)
    metal_dk = Mat("hub", metal_ramp, tone=5.2, noise=0.04, hl=1.4, rim=1.0)
    L = sp.katana(m, mats, blade_len=BLADE_LEN, width=width, width_tip=width_tip, thick=0.62, thick_tip=0.5,
                  curve=curve, segs=6, hilt_len=6.6, rings=4, kissaki=(0.15, 4, 1.7), strips=strips,
                  guard=s_guard(metal, metal_dk))
    return L, mats


def steel_strips(edge_mat=None):
    spine = Mat("spine", pl.STEEL, tone=5.4, noise=0.04, streak=0.25, hl=1.6, rim=0.7)
    flat = Mat("flat", pl.STEEL, tone=3.6, noise=0.04, streak=0.25, hl=1.4, rim=0.6)
    ha = Mat("ha", pl.STEEL, tone=2.6, noise=0.04, streak=0.2, hl=1.0, pattern=pl.hamon(0.12, 1.6, 0.45),
             alts=[pl.EDGE])
    edge = edge_mat or Mat("edge", pl.EDGE, tone=1.0, noise=0.03, hl=1.0)
    return [(0.26, 1.0, spine), (0.58, 0.82, flat), (0.84, 0.5, ha), (1.0, 0.22, edge)]


def build():
    m = hk.HeldModel(ID, 128)
    glow = Mat("edge_light", pl.WHITE_BLADE, tone=0.2, noise=0.0, hl=0.3, rim=0.2, light=0.1, emit=13)
    L, _ = shinso_sword(m, steel_strips(glow))
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
