"""The 34 worn charm designs (see generate_worn.py for output, wornkit.py for the helpers).

Each builder takes icon=False/True. icon=True gives the same object without the parts that only make
sense on a body (the cord round the neck, the head strap ...) so tools/textures/charms.py can render
the inventory icon from the very same geometry: icon and worn model always agree.

Viewer coordinates throughout (u right as you face the wearer, v up, w away from you; front faces
have the smallest w). (0, 0, 0) is the anchor point from CharmAnchors.java.
"""
import math
import os

import numpy as np
from PIL import Image

import heldkit as hk
import palettes as pl
import wornkit as wk
from heldkit import Mat, ramp
from wornkit import (vbox, cube, slab, rod, cord, bez, chain, link, circle, ellipse, rect, poly, ngon,
                     stroke, union, inter, diff, offset, xform2, mirror_u, ink, tone, glow, grain, stripes,
                     combine, along_el, vf, VF)

WORN_TEX_DIR = os.path.join(hk.ASSETS, "textures", "item", "worn")


# ----------------------------------------------------------------------------- model
class WornModel(hk.HeldModel):
    """A HeldModel written as <id>_worn.json with its texture under item/worn/ and no item definition."""

    def __init__(self, item_id, tex_size=128):
        super().__init__(item_id, tex_size)
        # baked light from above and in front of the wearer, a little from the viewer's left
        self.light_dir = hk.vnorm((0.35, 0.8, -0.5))

    def build(self):
        D = self.layout()
        img = self.paint()
        js = self.to_json()
        js["textures"] = {"tex": "bleachmod:item/worn/" + self.id, "particle": "bleachmod:item/" + self.id}
        js["display"] = {}
        return js, img, D

    def write(self):
        js, img, D = self.build()
        os.makedirs(WORN_TEX_DIR, exist_ok=True)
        Image.fromarray(img, "RGBA").save(os.path.join(WORN_TEX_DIR, self.id + ".png"))
        with open(os.path.join(hk.MODEL_DIR, self.id + "_worn.json"), "w", newline="\n") as f:
            f.write(hk.compact_json(js))
        return D


# ----------------------------------------------------------------------------- palettes (light -> dark, hue-shifted)
WOOD = ramp("f8e0a8", "ecc888", "dcae6a", "c89252", "ae783e", "8e5c2e", "6c4220", "4a2a14")
LACQUER = ramp("8a5a3a", "6a3e26", "52301c", "3e2214", "2c160c", "1c0c06", "100604")
RED_CORD = ramp("ff9a7a", "ec6a50", "d0483a", "b0322c", "8c2224", "68161c", "440c12")
CLOTH = ramp("ffffff", "f6f4ee", "e8e6de", "d6d4ca", "bcbab2", "9e9c96", "7c7a76")
PLANK = ramp("fff2d6", "f2deb4", "e2c692", "cca874", "b08a5a", "8c6a42", "684c2e")
INK = ramp("4a4450", "2c2834", "1a1620", "0e0c12")
CAMELLIA = ramp("ffd0d8", "ff8c9c", "ec5a70", "cc3a54", "a42a42", "781c30")
BLACK = ramp("6c6a7c", "4c4a5a", "363444", "262432", "1a1824", "100e18", "08060c")
DKGOLD = ramp("ffe9a0", "e8c260", "c89a3a", "a07628", "7a561a", "543a10", "36240a")
GOLD = ramp("fff8c8", "ffe680", "f4c84c", "dca434", "b88024", "8c5e18", "62400e")
SILVER = ramp("ffffff", "eef4fa", "d4e0ec", "b6c6d6", "96a8bc", "788aa0", "5a6a80", "3e4a5e")
QB = ramp("ffffff", "d8f6ff", "9ee4ff", "5cc4ff", "2c98f0", "1a6ac4", "104490")
BONE = ramp("ffffff", "fbf8f0", "f0eadc", "e0d8c6", "ccc2ac", "b0a48c", "8c806a", "64584a")
VOID = ramp("3a2a30", "241820", "160e14", "0c060a", "050204")
GREEN = ramp("f0ffe0", "b6ffa0", "6cf070", "34cc4c", "1c9a38", "106a28", "084018")
HOGY = ramp("fff4ff", "f0d4ff", "d4a6ff", "b07cf4", "8a54dc", "6634b8", "441c8c", "2a0e5c")
HOGY_CORE = ramp("ffffff", "fff8ff", "f8e6ff", "ecceff")
STEEL = ramp("ffffff", "e6ecf0", "c8d2da", "a8b4c0", "8894a2", "6a7684", "4e5866", "343c48")
RUST = ramp("e0b08c", "c08060", "9a5c40", "74402c", "502a1c")
PAPER = ramp("fffcf0", "f8f0dc", "ece0c2", "dccca6", "c4b088", "a08c66", "7c6a4c")
WAX = ramp("ff8a7a", "e84a44", "c42c30", "9c1c24", "74121a", "4c0a10")
BROCADE = ramp("ff7a70", "ee4a4a", "d02c38", "aa1e2e", "841624", "5c0e18", "3c0810")
BROC_GOLD = ramp("fff0a8", "f8d060", "e0a83a", "b88028", "8a5a18")
SEKKI = ramp("ffffff", "f2f6f6", "dfe8ea", "c8d4d8", "acbcc2", "8ea0a8", "70828c", "52626c")
COPPER = ramp("ffd8b0", "f0a874", "d47e4c", "b05c34", "884024", "5e2a16")
ENAMEL = ramp("7a8aa8", "56668a", "3e4c6e", "2c3854", "1e263c", "141a2a")
CRIMSON = ramp("ff9ab0", "ff5a80", "e02c5c", "b41a44", "861232", "5a0a20")
VIOLET = ramp("e8c0ff", "c48cff", "9c5cec", "7438c8", "50229a", "321270")
PINK = ramp("ffe0ea", "ffb8cc", "f490ac", "d86a8c", "b04c6c")
FANG = ramp("fffef4", "fbf4e0", "efe2c2", "dcc8a0", "c2a87c", "9c845c", "746044")
LEATHER = ramp("c48a5a", "a46c40", "84522c", "663c1e", "4a2812", "2e180a")
HAIR = ramp("6a7080", "4a5060", "343a48", "242a36", "181c26", "0e1018")
SIGIL = {   # aspect colours: 6 Grimmjow blue, 5 Nnoitra violet-black, 4 Ulquiorra green, 1 Starrk steel blue
    "6": ramp("e0f6ff", "a6e2ff", "64c4ff", "2e9cf0", "1a72cc", "0e4c98", "082c66"),
    "5": ramp("f0dcff", "c8a2f4", "9e6ee0", "7646c0", "542a98", "36186c", "200c44"),
    "4": ramp("e6ffe8", "a8f4b4", "62dc84", "2eb460", "1a8a46", "0e5e2e", "063a1c"),
    "1": ramp("eef0ff", "c4ccf4", "98a4e0", "6e7cc4", "4c58a0", "323a78", "1e2250"),
}


# ----------------------------------------------------------------------------- shared bits
def bitmap_sdf(rows, u0, vtop, px):
    """Shape from a character grid ('#' or any non '.' char = inside), cell size px, top-left (u0, vtop)."""
    g = np.array([[ch not in ". " for ch in r] for r in rows])
    nr, nc = g.shape

    def f(U, V):
        c = np.floor((U - u0) / px).astype(int)
        r = np.floor((vtop - V) / px).astype(int)
        ok = (c >= 0) & (c < nc) & (r >= 0) & (r < nr)
        out = np.ones(np.shape(U))
        out[ok] = np.where(g[r[ok], c[ok]], -1.0, 1.0)
        return out
    return f


def tassel(m, top, length, mat, n=4, spread=0.35, t=0.16, f=None):
    """Knot bead and a fringe of n strands below it."""
    top = np.asarray(top, float)
    cube(m, top + (0, -0.15, 0), (0.22, 0.2, 0.22), mat, f, "tassel_knot")
    cube(m, top + (0, -0.45, 0), (0.28, 0.12, 0.28), mat, f, "tassel_cap")
    for k in range(n):
        a = (k + 0.5) / n * 2 * math.pi
        du, dw = math.cos(a) * spread * 0.5, math.sin(a) * spread * 0.5
        rod(m, top + (du * 0.4, -0.5, dw * 0.4), top + (du, -0.5 - length, dw), t, mat, f, "fringe")


def hang_cord(m, a, b, mat, t=0.2, sag=0.0, n=1, f=None):
    pts = bez(a, (np.asarray(a) + np.asarray(b)) / 2 + (0, -sag, 0), b, n) if n > 1 else [a, b]
    cord(m, pts, t, mat, f)


# ============================================================================= Shinigami
def substitute_badge(icon=False):
    """Daiko badge: thick wooden pentagon, raised rim, carved skull over crossed bones with a flame
    above; hangs from the sash on a red cord, red tassel under the point."""
    m = WornModel("substitute_badge")
    wood = Mat("wood", WOOD, tone=2.5, noise=0.1, hl=1.1, rim=1.0, pattern=grain(2.0, 1.1))
    rimw = Mat("rim", WOOD, tone=1.6, noise=0.0, hl=1.6, rim=1.6, pattern=grain(3.4, 0.5))
    lac = Mat("lacquer", LACQUER, tone=2.2, noise=0.12, hl=1.6, rim=0.6, ao=0.6)
    cordm = Mat("cord", RED_CORD, tone=2.4, noise=0.15, hl=0.8, pattern=along_el(0.3, 0.4, 0.9))
    pent = poly([(-1.9, 1.9), (1.9, 1.9), (1.9, -0.5), (0, -2.6), (-1.9, -0.5)])
    B = (-2.0, -2.7, 2.0, 2.0)
    slab(m, pent, B, 0.2, -0.25, 0.3, wood, name="plaque")
    slab(m, diff(pent, offset(pent, -0.4)), B, 0.2, -0.45, -0.25, rimw, name="rim")
    # emblem: crossed bones behind, skull, three-tongue flame
    bones = union(stroke([(-1.3, -1.75), (1.3, 0.2)], 0.3), stroke([(1.3, -1.75), (-1.3, 0.2)], 0.3),
                  circle(-1.42, -1.62, 0.22), circle(-1.22, -1.86, 0.22), circle(1.42, -1.62, 0.22), circle(1.22, -1.86, 0.22),
                  circle(-1.42, 0.08, 0.22), circle(-1.22, 0.32, 0.22), circle(1.42, 0.08, 0.22), circle(1.22, 0.32, 0.22))
    skull_out = union(ellipse(0, -0.2, 0.86, 0.76), rect(-0.5, -1.3, 0.5, -0.7))
    holes = union(poly([(-0.66, -0.12), (-0.12, -0.3), (-0.18, -0.66), (-0.56, -0.6)]),
                  poly([(0.66, -0.12), (0.12, -0.3), (0.18, -0.66), (0.56, -0.6)]),
                  poly([(0, -0.72), (-0.13, -0.92), (0.13, -0.92)]),
                  rect(-0.32, -1.18, -0.22, -1.02), rect(-0.05, -1.18, 0.05, -1.02), rect(0.22, -1.18, 0.32, -1.02))
    skull = diff(skull_out, holes)
    flame = poly([(-0.72, 0.42), (-0.92, 1.02), (-0.5, 0.78), (-0.34, 1.3), (-0.12, 0.86), (0, 1.5), (0.12, 0.86),
                  (0.34, 1.3), (0.5, 0.78), (0.92, 1.02), (0.72, 0.42)])
    E = (-1.7, -2.1, 1.7, 1.55)
    bones = inter(bones, offset(pent, -0.42))
    slab(m, diff(bones, offset(skull_out, 0.1)), E, 0.1, -0.42, -0.25, lac.variant("bones", tone=2.6), name="bones")
    slab(m, skull, E, 0.1, -0.62, -0.25, lac.variant("skull", tone=2.0), name="skull")
    slab(m, diff(flame, offset(skull_out, 0.06)), E, 0.1, -0.5, -0.25, lac.variant("flame", tone=2.4), name="flame")
    # eyelet on the top edge, cord up to the sash knot, tassel below the point
    vbox(m, (-0.35, 1.9, -0.1), (0.35, 2.15, 0.15), lac, name="eyelet")
    if not icon:
        cord(m, [(0, 2.1, 0.02), (-0.2, 2.45, 0.12), (0, 2.75, 0.2)], 0.2, cordm)
        cube(m, (0, 2.8, 0.2), (0.3, 0.22, 0.14), cordm, name="sash_knot")
    rod(m, (0, -2.55, 0.0), (0, -2.95, 0.0), 0.18, cordm)
    tassel(m, (0, -2.95, 0.0), 0.9 if not icon else 0.35, cordm, n=4, spread=0.42, t=0.15)
    return m


def bone_charm(icon=False):
    """A small Hollow mask: domed brow, slanted eye holes into a dark core, jaw hanging a little
    open with teeth; leather cord with two red beads each side, round the neck."""
    m = WornModel("bone_charm")
    cy = -4.3 if not icon else 0.0
    f = vf((0, cy, 0))
    eyes = union(poly([(-0.82, 0.1), (-0.14, -0.12), (-0.2, -0.52), (-0.72, -0.4)]),
                 poly([(0.82, 0.1), (0.14, -0.12), (0.2, -0.52), (0.72, -0.4)]))
    nose = poly([(-0.1, -0.56), (0.1, -0.56), (0.0, -0.78)])
    mouth = rect(-0.6, -1.15, 0.6, -0.95)
    crack = stroke([(0.3, 1.05), (0.42, 0.7), (0.3, 0.5), (0.4, 0.3)], 0.07)
    core = Mat("core", BONE, tone=3.2, noise=0.15, hl=0.6, rim=0.6,
               pattern=ink(xform2(union(offset(eyes, 0.05), offset(nose, 0.05), mouth), 0, cy), 1), alts=[VOID])
    bone = Mat("bone", BONE, tone=2.3, noise=0.18, hl=1.3, rim=1.2, ao=0.8,
               pattern=ink(xform2(crack, 0, cy), 1), alts=[ramp("a89c86", "8c806a", "6c604e")])
    leather = Mat("leather", LEATHER, tone=2.2, noise=0.15, hl=0.8, pattern=along_el(0.35, 0.3, 0.8))
    bead = Mat("bead", WAX, tone=2.0, noise=0.1, hl=1.6, rim=0.8)
    head = union(ellipse(0, 0.15, 1.05, 0.95), poly([(-1.0, 0.0), (1.0, 0.0), (0.7, -1.0), (-0.7, -1.0)]))
    B = (-1.15, -1.2, 1.15, 1.15)
    slab(m, head, B, 0.1, -0.3, 0.35, core, f, "core")
    slab(m, diff(head, offset(eyes, 0.03), nose, mouth), B, 0.1, -0.55, -0.3, bone, f, "shell")
    slab(m, diff(offset(head, -0.22), offset(eyes, 0.14), offset(nose, 0.1), rect(-0.9, -1.2, 0.9, -0.82)), B, 0.1,
         -0.7, -0.55, bone.variant("brow", tone=2.0), f, "dome")
    # upper teeth hanging into the mouth gap, jaw with lower teeth
    for k in range(5):
        u = -0.48 + k * 0.24
        vbox(m, (u - 0.07, -1.02, -0.5), (u + 0.07, -0.9, -0.36), bone, f, "tooth")
    jaw = poly([(-0.72, -1.2), (0.72, -1.2), (0.52, -1.72), (-0.52, -1.72)])
    slab(m, jaw, (-0.8, -1.8, 0.8, -1.15), 0.1, -0.48, 0.2, bone, f, "jaw")
    for k in range(4):
        u = -0.36 + k * 0.24
        vbox(m, (u - 0.07, -1.2, -0.44), (u + 0.07, -1.08, -0.3), bone, f, "tooth")
    # cord
    if not icon:
        for s in (-1, 1):
            p0 = (s * 0.55, cy + 0.95, -0.05)
            p1 = (s * 1.4, cy + 2.6, -0.1)
            p2 = (s * 2.4, -0.05, -0.12)
            cord(m, [p0, p1, p2], 0.2, leather)
            for t in (0.35, 0.7):
                c = np.asarray(p0) + (np.asarray(p1) - np.asarray(p0)) * t
                cube(m, c, 0.2, bead if t < 0.5 else bone, name="bead")
            # over the shoulders behind the neck (mostly under the head) and a dip at the back
            cord(m, [p2, (s * 2.4, -0.05, 4.12), (s * 1.0, -0.5, 4.14), (0, -0.6, 4.14)], 0.2, leather)
    else:
        for s in (-1, 1):
            p0, p1, p2 = (s * 0.55, 0.95, 0), (s * 1.3, 2.4, 0), (s * 0.6, 3.4, 0)
            cord(m, [p0, p1, p2], 0.2, leather)
            for t in (0.35, 0.7):
                c = np.asarray(p0) + (np.asarray(p1) - np.asarray(p0)) * t
                cube(m, c, 0.2, bead if t < 0.5 else bone, name="bead")
        rod(m, (-0.6, 3.4, 0), (0.6, 3.4, 0), 0.2, leather)
    return m




def lieutenants_badge(icon=False):
    """Fukutaicho armband: white cloth band right round the upper arm, tied in a knot at the front
    of the arm with two hanging tails; on the outer side a wooden hexagonal plate with a raised rim,
    the kanji for ten and a raised red camellia (division flower)."""
    m = WornModel("lieutenants_badge")
    band = Mat("band", CLOTH, tone=2.2, noise=0.1, hl=0.9, rim=0.9, pattern=stripes(0.55, 0.18, 0.7, "v", 0.1))
    plank = Mat("plank", PLANK, tone=2.2, noise=0.15, hl=1.1, rim=1.1, pattern=combine(
        ink(union(stroke([(-0.42, 0.78), (0.42, 0.78)], 0.15), stroke([(0, 1.1), (0, 0.38)], 0.15)), 1), grain(3.0, 0.5)),
        alts=[INK])
    rimm = Mat("rim", PLANK, tone=1.8, noise=0.15, hl=1.4, rim=1.2)
    flower = Mat("flower", CAMELLIA, tone=2.2, noise=0.1, hl=1.5, rim=0.9,
                 pattern=ink(circle(0, -0.42, 0.16), 1), alts=[GOLD])
    a, b = 2.3, 2.02
    if not icon:
        vbox(m, (-a, -0.75, -a), (a, 0.75, -b), band, name="band")
        vbox(m, (-a, -0.75, b), (a, 0.75, a), band, name="band")
        vbox(m, (-a, -0.75, -b), (-b, 0.75, b), band, name="band")
        vbox(m, (b, -0.75, -b), (a, 0.75, b), band, name="band")
        # knot on the front of the arm, two tails
        cube(m, (-a - 0.15, 0.0, 0.0), (0.2, 0.42, 0.42), band, name="knot")
        for s in (-1, 1):
            rod(m, (-a - 0.18, -0.25, s * 0.22), (-a - 0.3, -1.9, s * 0.62), 0.12, band, side=(1, 0, 0), tz=0.5)
    else:
        vbox(m, (-2.4, -0.7, -2.4), (2.4, 0.7, -2.2), band, name="band")
    hexa = poly([(-1.05, 1.15), (0, 1.6), (1.05, 1.15), (1.05, -1.15), (0, -1.6), (-1.05, -1.15)])
    B = (-1.1, -1.65, 1.1, 1.65)
    w0 = -a - 0.02
    slab(m, hexa, B, 0.1, w0 - 0.4, w0, plank, name="plate")
    slab(m, diff(hexa, offset(hexa, -0.22)), B, 0.1, w0 - 0.55, w0 - 0.4, rimm, name="rim")
    petals = union(*[circle(0.4 * math.cos(math.radians(90 + 72 * k)), -0.42 + 0.4 * math.sin(math.radians(90 + 72 * k)), 0.27)
                     for k in range(5)])
    slab(m, petals, (-0.75, -1.15, 0.75, 0.3), 0.1, w0 - 0.62, w0 - 0.4, flower, name="flower")
    slab(m, circle(0, -0.42, 0.2), (-0.3, -0.72, 0.3, -0.12), 0.1, w0 - 0.7, w0 - 0.6, flower, name="flower_c")
    return m


def kenpachi_eyepatch(icon=False):
    """Zaraki's Reiatsu-eating eyepatch over the right eye: a thick domed black patch in a dark-gold
    rim, stitched round, with a toothed mouth across it; a black strap tilted round the head."""
    m = WornModel("kenpachi_eyepatch")
    cu, cv = -2.35, -0.4
    shape = ellipse(cu, cv, 1.5, 1.2)
    mouth_band = rect(cu - 1.0, cv - 0.5, cu + 1.0, cv - 0.22)
    teeth = union(*[poly([(cu - 0.95 + k * 0.32, cv - 0.22), (cu - 0.79 + k * 0.32, cv - 0.22), (cu - 0.87 + k * 0.32, cv - 0.4)])
                    for k in range(7)],
                  *[poly([(cu - 0.8 + k * 0.32, cv - 0.5), (cu - 0.64 + k * 0.32, cv - 0.5), (cu - 0.72 + k * 0.32, cv - 0.34)])
                    for k in range(6)])
    stitch = inter(diff(offset(shape, -0.28), offset(shape, -0.36)),
                   lambda U, V: np.sin(np.arctan2(V - cv, U - cu) * 10) - 0.2)
    patch = Mat("patch", BLACK, tone=3.0, noise=0.12, hl=1.3, rim=0.5,
                pattern=combine(ink(teeth, 2), ink(mouth_band, 1), ink(stitch, 3)),
                alts=[ramp("400c10", "2a060a", "180306"), BONE, ramp("a8a4b4", "8c889a", "6c687c")])
    gold = Mat("gold", DKGOLD, tone=2.8, noise=0.15, hl=1.6, rim=0.9)
    strap = Mat("strap", BLACK, tone=3.4, noise=0.15, hl=0.9, rim=0.5, pattern=along_el(0.6, 0.12, 0.8))
    z = -4.0 if not icon else 0.0
    B = (cu - 1.6, cv - 1.3, cu + 1.6, cv + 1.3)
    slab(m, diff(shape, offset(shape, -0.2)), B, 0.1, z - 0.3, z, gold, name="rim")
    slab(m, offset(shape, -0.2), B, 0.1, z - 0.36, z, patch, name="patch")
    slab(m, offset(shape, -0.45), B, 0.1, z - 0.5, z - 0.36, patch, name="dome")
    slab(m, offset(shape, -0.8), B, 0.1, z - 0.58, z - 0.5, patch, name="dome2")
    # gold rings where the strap meets the patch
    for u, v in ((cu + 1.5, cv + 0.25), (cu - 1.5, cv)):
        cube(m, (u, v, z - 0.15), (0.18, 0.24, 0.16), gold, name="ring")
    if not icon:
        p = [(cu + 1.62, cv + 0.25, -4.08), (4.08, 1.6, -4.08), (4.08, 1.9, 4.08), (-4.08, -0.4, 4.08),
             (-4.08, cv, -4.08), (cu - 1.62, cv, -4.08)]
        for a_, b_ in zip(p[:-1], p[1:]):
            rod(m, a_, b_, 0.45, strap, side=(0, 1, 0), tz=0.14, ext=0.07)
    else:
        rod(m, (cu + 1.62, cv + 0.25, 0.05), (cu + 3.6, cv + 1.7, 0.05), 0.45, strap, side=(0, 1, 0), tz=0.14)
        rod(m, (cu - 1.62, cv, 0.05), (cu - 2.6, cv + 1.6, 0.05), 0.45, strap, side=(0, 1, 0), tz=0.14)
    return m


def wrist_chain(m, mat, half=2.25, v=0.0, L=1.0, W=0.5, t=0.16):
    h = half
    pts = [(-h, v, -h), (h, v, -h), (h, v, h), (-h, v, h), (-h, v, -h)]
    return chain(m, pts, L, W, t, mat, start_side=(0, 1, 0), bars=True)


def quincy_cross(icon=False):
    """Ishida's Quincy cross: an openwork silver five-pointed star in a ring, Reishi-blue light in its
    heart, hanging from a silver link bracelet."""
    m = WornModel("quincy_cross")
    cv_, z = (-1.75, -2.42) if not icon else (0.0, -2.42)
    silver = Mat("silver", SILVER, tone=2.6, noise=0.12, hl=1.6, rim=1.1)
    star_m = Mat("star", QB, tone=2.0 if not icon else 2.6, noise=0.1, hl=1.8, rim=1.0, pattern=glow(0, cv_, z - 0.2, 0.9, 1.6))
    blue = Mat("blue", QB, tone=1.0, noise=0.08, hl=1.6, rim=0.4, light=0.2, pattern=glow(0, cv_, z - 0.2, 0.5, 1.5))
    R = 1.25
    ring = diff(circle(0, cv_, R), circle(0, cv_, R - (0.24 if not icon else 0.3)))
    pts = [(0.98 * R * math.cos(math.radians(90 + 144 * k)), cv_ + 0.98 * R * math.sin(math.radians(90 + 144 * k)))
           for k in range(6)]
    star = inter(stroke(pts, 0.17 if not icon else 0.27), circle(0, cv_, R - 0.05))
    inner = ngon(0, cv_, 0.39 * R * 0.98, 5, rot=-90)
    B = (-R - 0.05, cv_ - R - 0.05, R + 0.05, cv_ + R + 0.05)
    slab(m, ring, B, 0.08, z - 0.3, z, silver, name="ring")
    slab(m, star, B, 0.08, z - 0.4, z - 0.06, star_m, name="star")
    slab(m, offset(inner, -0.05), B, 0.08, z - 0.24, z - 0.1, blue, name="core")
    if icon:
        slab(m, circle(0, cv_, R - 0.2), B, 0.1, z, z + 0.1, Mat("back", ENAMEL, tone=3.0, noise=0.1, hl=0.3, rim=0.3), name="back")
    link(m, (0, cv_ + R + 0.28, z - 0.15), (0, 1, 0), (0, 0, 1), 0.62, 0.42, 0.1, silver)
    if not icon:
        wrist_chain(m, silver)
    else:
        pass
    return m


def fullbring_focus(icon=False):
    """Fullbring focus: a gold locket caged in white bone ribs with black tiger-stripe markings and
    small spurs, a green glowing stone in the middle; on a dark-gold link bracelet."""
    m = WornModel("fullbring_focus")
    gold = Mat("gold", GOLD, tone=2.6, noise=0.12, hl=1.6, rim=1.1)
    bone = Mat("bone", BONE, tone=2.2, noise=0.15, hl=1.3, rim=1.2)
    bone_s = Mat("bone_s", BONE, tone=2.2, noise=0.15, hl=1.3, rim=1.2, alts=[INK])
    bone_s.pattern = lambda P, n, el, d: (None, ((el.to_local(P)[:, 1] * 2.2) % 1.0 < 0.22).astype(int))
    gem = Mat("gem", GREEN, tone=2.4, noise=0.08, hl=1.8, rim=0.4, light=0.2)
    chainm = Mat("chain", DKGOLD, tone=2.4, noise=0.15, hl=1.4, rim=0.9)
    cv_ = -1.8 if not icon else 0.0
    z = -2.42
    oval = ellipse(0, cv_, 0.82, 1.02)
    B = (-0.9, cv_ - 1.1, 0.9, cv_ + 1.1)
    slab(m, oval, B, 0.1, z - 0.35, z, gold, name="locket")
    slab(m, diff(oval, offset(oval, -0.16)), B, 0.1, z - 0.47, z - 0.35, gold.variant("lip", tone=2.0), name="lip")
    gf = vf((0, cv_, z - 0.5))
    cube(m, (0, 0, 0), (0.3, 0.38, 0.16), gem, gf, "gem")
    cube(m, (0, 0, -0.12), (0.2, 0.26, 0.1), gem.variant("gem2", tone=1.6), gf, "gem")
    for dv in (0.62, -0.62):
        pts = bez((-0.95, cv_ + dv * 1.1, z - 0.1), (0, cv_ + dv * 0.9, z - 1.05), (0.95, cv_ + dv * 1.1, z - 0.1), 4)
        cord(m, pts, 0.2, bone_s)
    for su in (-1, 1):
        cord(m, bez((su * 0.9, cv_ + 0.95, z - 0.05), (su * 1.05, cv_, z - 0.5), (su * 0.9, cv_ - 0.95, z - 0.05), 3), 0.2, bone_s)
        rod(m, (su * 0.95, cv_ + 0.3, z - 0.3), (su * 1.5, cv_ + 0.75, z - 0.3), 0.16, bone)
        rod(m, (su * 0.95, cv_ - 0.4, z - 0.3), (su * 1.45, cv_ - 0.85, z - 0.3), 0.14, bone)
    rod(m, (0, cv_ - 1.0, z - 0.2), (0, cv_ - 1.5, z - 0.25), 0.16, bone)
    link(m, (0, cv_ + 1.3, z - 0.15), (0, 1, 0), (0, 0, 1), 0.6, 0.42, 0.1, chainm)
    if not icon:
        wrist_chain(m, chainm)
    else:
        chain(m, [(-1.3, 2.3, z - 0.15), (0, cv_ + 1.55, z - 0.15), (1.3, 2.3, z - 0.15)], 0.7, 0.44, 0.13, chainm,
              start_side=(1, 0, 0), bars=True)
    return m


# ============================================================================= Hueco Mundo
GLYPHS = {
    "6": [".###.", "##..#", "##...", "####.", "##.##", "##.##", ".###."],
    "5": ["#####", "##...", "####.", "...##", "...##", "#..##", ".###."],
    "4": ["..##.", ".###.", "#.##.", "#.##.", "#####", "..##.", ".####"],
    "1": ["..##.", ".###.", "..##.", "..##.", "..##.", "..##.", ".####"],
}


def espada_sigil(n, icon=False):
    """Espada rank sigil: a thick bone tablet shaped like a mask shard, its rank number cut right
    through into a dark recess that glows in the Espada's colour; a rim of that colour, short horns
    and a row of fangs under it; cracks in the bone."""
    m = WornModel("espada_sigil_" + n)
    asp = SIGIL[n]
    shape = poly([(0, 2.45), (1.55, 1.55), (1.75, -0.6), (0.95, -2.05), (-0.95, -2.05), (-1.75, -0.6), (-1.55, 1.55)])
    px = 0.3
    gl = bitmap_sdf(GLYPHS[n], -2.5 * px, 0.15 + 3.5 * px, px)
    crack = union(stroke([(-1.35, 1.2), (-1.0, 0.95), (-1.1, 0.6)], 0.08), stroke([(1.2, -1.2), (0.95, -1.45), (1.05, -1.75)], 0.08),
                  stroke([(0.7, 1.75), (0.95, 1.45)], 0.08))
    recess = Mat("recess", asp, tone=4.2, noise=0.1, hl=0.4, rim=0.3, light=0.2, pattern=glow(0, 0.15, -0.2, 1.4, 2.6))
    rimm = Mat("rim", asp, tone=2.6, noise=0.12, hl=1.6, rim=1.1)
    bone = Mat("bone", BONE, tone=2.2, noise=0.18, hl=1.3, rim=1.2, pattern=ink(crack, 1),
               alts=[ramp("9c907a", "7c705c", "5c5242")])
    B = (-1.8, -2.1, 1.8, 2.5)
    slab(m, offset(shape, -0.25), B, 0.15, -0.2, 0.3, recess, name="recess")
    slab(m, diff(shape, offset(shape, -0.25)), B, 0.15, -0.5, 0.3, rimm, name="rim")
    slab(m, diff(offset(shape, -0.25), gl), B, 0.15, -0.45, -0.2, bone, name="face")
    for k in range(4):
        u = -0.78 + k * 0.52
        L = 0.75 if k in (0, 3) else 0.55
        rod(m, (u, -2.0, -0.1), (u * 0.9, -2.0 - L, -0.15), 0.2, bone)
        rod(m, (u * 0.9, -2.0 - L + 0.05, -0.15), (u * 0.85, -2.0 - L - 0.25, -0.17), 0.11, bone)
    for s in (-1, 1):
        cord(m, [(s * 1.35, 1.6, -0.1), (s * 1.9, 2.2, -0.15), (s * 2.05, 2.9, -0.2)], 0.28, bone)
        rod(m, (s * 2.05, 2.85, -0.2), (s * 2.0, 3.25, -0.22), 0.16, bone)
    return m


def hogyoku(icon=False):
    """The Hogyoku set into the chest: a faceted violet orb with a bright core, held in an open cage
    of thin dark struts (four meridians and an equator) on a cracked socket ring; no backing plate."""
    m = WornModel("hogyoku")
    r = 0.88
    wc = -1.05
    orb = Mat("orb", HOGY, tone=3.0, noise=0.1, hl=1.6, rim=1.0, ao=0.3, light=0.5,
              pattern=glow(0.12, 0.15, wc - r, 1.25, 3.2))
    core = Mat("core", HOGY_CORE, tone=1.0, noise=0.05, hl=0.5, rim=0.2, light=0.1)
    strut = Mat("strut", BLACK, tone=2.2, noise=0.1, hl=1.6, rim=0.6, ao=0.2)
    cracks = union(*[stroke([(1.0 * math.cos(a), 1.0 * math.sin(a)), (1.25 * math.cos(a + 0.15), 1.25 * math.sin(a + 0.15))], 0.08)
                     for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
    sock = Mat("socket", BLACK, tone=2.6, noise=0.15, hl=1.2, rim=0.8, pattern=ink(cracks, 1), alts=[HOGY])
    c = (0, 0, wc)
    cuts = (-1.0, -0.74, -0.34, 0.34, 0.74, 1.0)
    for i in range(5):
        y0, y1 = cuts[i] * r, cuts[i + 1] * r
        mid = (cuts[i] + cuts[i + 1]) / 2
        rr = r * math.sqrt(max(0.05, 1 - mid * mid))
        if i == 2:
            rr = r
        kk = rr * math.tan(math.radians(22.5))
        for j, ang in enumerate((0, 45, 90, 135)):
            e = 0.004 * j      # no two coplanar caps
            cube(m, (0, (y0 + y1) / 2, 0), (rr, (y1 - y0) / 2 - e, kk), orb, vf(c, ry=ang), "orb")
    cube(m, (0.12, 0.14, wc - 0.97 * r), (0.2, 0.2, 0.05), core, name="core")
    Rr = r + 0.16
    for th in (45, 135, 225, 315):
        pts = []
        for ph in (-90, -50, 0, 50, 90):
            p_, t_ = math.radians(ph), math.radians(th)
            pts.append((Rr * math.cos(p_) * math.cos(t_), Rr * math.sin(p_), wc - Rr * math.cos(p_) * math.sin(t_)))
        cord(m, pts, 0.1, strut)
    eq = [(Rr * math.cos(math.radians(a)), 0, wc - Rr * math.sin(math.radians(a))) for a in range(0, 361, 45)]
    cord(m, eq, 0.12, strut)
    for s in (-1, 1):
        cube(m, (0, s * (Rr + 0.05), wc), (0.16, 0.08, 0.16), strut, name="pole")
    ring = diff(circle(0, 0, 1.25), circle(0, 0, 0.95))
    slab(m, ring, (-1.3, -1.3, 1.3, 1.3), 0.15, -0.22, 0.02, sock, name="socket")
    for a in range(4):
        aa = math.radians(45 + 90 * a)
        rod(m, (1.1 * math.cos(aa), 1.1 * math.sin(aa), -0.2), (0.75 * math.cos(aa), 0.75 * math.sin(aa), wc + 0.35), 0.16, strut)
    return m


def soul_chain_link(icon=False):
    """Chain of Fate: a riveted plate where the chain meets the chest, heavy rounded links
    alternating edge-on and flat, the last one snapped open; worn steel with rust."""
    m = WornModel("soul_chain_link")
    steel = Mat("steel", STEEL, tone=3.0, noise=0.2, hl=1.4, rim=1.1, pattern=wk.spots(1.3, 0.72, 1), alts=[RUST])
    rivets = union(*[circle(0.55 * math.cos(a), 0.55 * math.sin(a), 0.09) for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
    plate_m = Mat("plate", STEEL, tone=3.6, noise=0.2, hl=1.3, rim=1.1,
                  pattern=combine(ink(rivets, 1), wk.spots(1.1, 0.7, 2)),
                  alts=[ramp("ffffff", "d6dde4", "aab4be"), RUST])
    plate = ngon(0, 0, 0.85 if not icon else 0.6, 6, rot=0)
    slab(m, plate, (-0.9, -0.9, 0.9, 0.9), 0.15, -0.28, 0.02, plate_m, name="plate")
    slab(m, circle(0, 0, 0.42), (-0.45, -0.45, 0.45, 0.45), 0.15, -0.45, -0.28, plate_m, name="boss")
    L, W, t = 1.3, 0.78, 0.2
    if icon:
        L, W, t = 1.5, 1.05, 0.24
        for i in range(4):
            side = (1.0, 0, 0.0) if i % 2 == 0 else (0.0, 0, 1.0)
            link(m, (0, -0.55 - i * 1.0, -0.65 - 0.02 * i), (0, -1, 0), side, L, W if i % 2 == 0 else W * 0.8, t, steel)
        F0 = VF(wk._basis((0, -1, 0), (1.0, 0, 0.0)), (0, -4.55, -0.7))
        hl, hw = L / 2, W / 2
        k = t * 0.55
        vbox(m, (-hw, -hl + k, -t / 2), (-hw + t, hl - k, t / 2), steel, F0, "link")
        vbox(m, (-hw + k, hl - t, -t / 2), (hw - k, hl, t / 2), steel, F0, "link")
        vbox(m, (-hw + k, -hl, -t / 2), (0.0, -hl + t, t / 2), steel, F0, "link")
        return m
    link(m, (0, -0.45, -0.6), (0, -1, -0.1), (0, 0, 1), L, W, t, steel)
    link(m, (0, -1.4, -0.68), (0, -1, -0.05), (1, 0, 0), L, W, t, steel)
    link(m, (0, -2.35, -0.72), (0, -1, 0.0), (0, 0, 1), L, W, t, steel)
    F0 = VF(wk._basis((0, -1, 0), (1, 0, 0)), (0, -3.3, -0.74))
    hl, hw = L / 2, W / 2
    k = t * 0.55
    vbox(m, (-hw, -hl + k, -t / 2), (-hw + t, hl - k, t / 2), steel, F0, "link")
    vbox(m, (-hw + k, hl - t, -t / 2), (hw - k, hl, t / 2), steel, F0, "link")
    vbox(m, (-hw + k, -hl, -t / 2), (hw - k, -hl + t, t / 2), steel, F0, "link")
    rod(m, (hw - 0.1, -3.3 + hl - 0.1, -0.74), (hw + 0.15, -3.3 + 0.1, -0.85), t, steel)
    rod(m, (hw - 0.1, -3.3 - hl + 0.1, -0.74), (hw + 0.2, -3.3 - 0.35, -0.6), t, steel)
    return m


def _mirror(f_):
    return lambda U, V: f_(-U, V)


def hell_butterfly(icon=False):
    """Jigokucho perched on the right shoulder: black swallowtail, fore- and hind-wings raised in a V,
    crimson spots along the edges and violet bands at the wing roots, thin body and clubbed antennae."""
    m = WornModel("hell_butterfly")
    fore = poly([(0.1, 0.2), (0.9, 1.0), (2.3, 1.4), (2.55, 0.95), (1.95, 0.2), (0.25, -0.1)])
    hind = poly([(0.1, 0.0), (1.2, -0.12), (1.62, -0.6), (1.35, -1.05), (1.45, -1.95), (1.1, -1.25), (0.7, -1.15), (0.15, -0.45)])
    fore_mk = union(circle(2.15, 1.05, 0.17), circle(2.3, 0.62, 0.14), circle(1.9, 0.32, 0.12))
    fore_vi = poly([(0.15, 0.15), (0.75, 0.75), (1.0, 0.45), (0.35, -0.02)])
    hind_mk = union(circle(1.4, -0.65, 0.16), circle(1.15, -1.0, 0.13), circle(1.36, -1.6, 0.1))
    hind_vi = poly([(0.15, -0.05), (0.8, -0.1), (0.6, -0.6), (0.2, -0.4)])
    body = Mat("body", BLACK, tone=3.4, noise=0.1, hl=1.0, rim=0.5, pattern=along_el(0.22, 0.3, 0.9))
    up = 0.42
    fa, ha = (52, 38) if not icon else (8, 2)
    R0 = np.stack([[1, 0, 0], [0, 0, -1], [0, 1, 0]], 1).astype(float)   # local x -> u, y -> forward (-w), z -> up
    for s in (1, -1):
        for shape, mk, vi, ang, nm in ((fore, fore_mk, fore_vi, fa, "fore"), (hind, hind_mk, hind_vi, ha, "hind")):
            fr = vf((s * 0.1, up, 0), rz=s * ang) @ VF(R0)
            sh, mk_, vi_ = (shape, mk, vi) if s > 0 else (_mirror(shape), _mirror(mk), _mirror(vi))
            wing = Mat(nm, BLACK, tone=3.0, noise=0.12, hl=1.2, rim=0.5, ao=0.3, light=0.3,
                       pattern=combine(wk.local_ink(mk_, fr, 1), wk.local_ink(vi_, fr, 2)), alts=[CRIMSON, VIOLET])
            slab(m, sh, (min(0, s * 2.6), -2.0, max(0, s * 2.6), 1.45), 0.13, -0.05, 0.05, wing, fr, nm)
    rod(m, (0, up, 0.85), (0, up, -0.6), 0.22, body)
    cube(m, (0, up + 0.02, -0.72), (0.14, 0.14, 0.14), body, name="head")
    for s in (-1, 1):
        rod(m, (s * 0.06, up + 0.1, -0.8), (s * 0.5, up + 0.75, -1.45), 0.06, body)
        cube(m, (s * 0.52, up + 0.78, -1.48), (0.08, 0.08, 0.08), body, name="club")
    return m


def gigai_charm(icon=False):
    """Gigai talisman: a paper hitogata (cut-paper doll) with a folded kimono collar, a column of ink
    script, a red wax seal on the chest and a red cord tied at the neck."""
    m = WornModel("gigai_charm")
    doll = union(circle(0, 1.3, 0.5), rect(-0.16, 0.6, 0.16, 0.9),
                 poly([(-1.15, 0.78), (1.15, 0.78), (1.2, 0.2), (0.55, 0.35), (0.85, -1.95), (0.1, -1.95), (0, -1.55),
                       (-0.1, -1.95), (-0.85, -1.95), (-0.55, 0.35), (-1.2, 0.2)]))
    script = union(stroke([(-0.18, -0.05), (0.18, -0.05)], 0.09), stroke([(0, 0.05), (0, -0.55)], 0.09),
                   stroke([(-0.2, -0.75), (0.2, -0.75)], 0.09), stroke([(-0.12, -0.95), (0.12, -1.25)], 0.09),
                   stroke([(0.12, -0.95), (-0.12, -1.25)], 0.09), stroke([(-0.2, -1.42), (0.2, -1.42)], 0.09),
                   stroke([(-0.2, 1.3), (0.2, 1.3)], 0.08), stroke([(0, 1.5), (0, 1.1)], 0.08))
    paper = Mat("paper", PAPER, tone=1.6, noise=0.08, hl=0.8, rim=0.9, ao=0.5, pattern=ink(script, 1), alts=[INK])
    fold = Mat("fold", PAPER, tone=1.2, noise=0.08, hl=1.0, rim=1.0)
    wax = Mat("wax", WAX, tone=2.0, noise=0.1, hl=1.7, rim=0.9, pattern=ink(ngon(0.45, -0.25, 0.12, 4), 1), alts=[WAX[3:]])
    cordm = Mat("cord", RED_CORD, tone=2.2, noise=0.12, hl=0.8, pattern=along_el(0.25, 0.4, 0.9))
    B = (-1.25, -2.0, 1.25, 1.85)
    slab(m, doll, B, 0.1, -0.06, 0.08, paper, name="doll")
    collar = union(poly([(-0.55, 0.78), (-0.25, 0.78), (0.18, -0.05), (0.02, -0.25)]),
                   poly([(0.55, 0.78), (0.25, 0.78), (-0.02, 0.15), (0.1, -0.05)]))
    slab(m, collar, B, 0.1, -0.14, -0.06, fold, name="collar")
    slab(m, circle(0.45, -0.25, 0.24), (0.15, -0.55, 0.75, 0.05), 0.08, -0.22, -0.06, wax, name="seal")
    rod(m, (-0.3, 0.75, -0.16), (0.3, 0.75, -0.16), 0.14, cordm)
    cube(m, (0.0, 0.75, -0.2), (0.14, 0.14, 0.1), cordm, name="knot")
    if not icon:
        cord(m, [(0, 0.85, 0.12), (0.15, 1.95, 0.2), (0, 2.6, 0.28)], 0.14, cordm)
        cube(m, (0, 2.65, 0.28), (0.22, 0.18, 0.14), cordm, name="sash_knot")
    return m


def reishi_ward(icon=False):
    """Ofuda: a long paper strip folded over a cord at the top, curling forward below the middle,
    brushed ink script and a blue seal ring, a raised red wax seal and a red tassel."""
    m = WornModel("reishi_ward")
    up = union(stroke([(0, 0.0), (0, -0.35)], 0.1), stroke([(-0.3, -0.15), (0.3, -0.15)], 0.1),
               stroke([(-0.35, -0.6), (0.35, -0.6)], 0.1), stroke([(0, -0.6), (0, -1.6)], 0.1),
               stroke([(-0.3, -1.0), (-0.1, -1.2)], 0.09), stroke([(0.3, -1.0), (0.1, -1.2)], 0.09))
    low = union(stroke([(-0.3, -0.25), (0.3, -0.25)], 0.1), stroke([(-0.25, -0.5), (0.0, -0.85), (0.25, -0.5)], 0.1),
                stroke([(0, -0.95), (0, -1.45)], 0.1), stroke([(-0.3, -1.25), (0.3, -1.25)], 0.1))
    seal_ring = union(diff(circle(0, 0.72, 0.42), circle(0, 0.72, 0.3)), circle(0, 0.72, 0.12))
    paper_u = Mat("paper", PAPER, tone=1.5, noise=0.08, hl=0.8, rim=0.9, ao=0.5,
                  pattern=combine(ink(seal_ring, 1), ink(up, 2)), alts=[ramp("9edcff", "5cb0f4", "3a8ad8", "2668b0"), INK])
    top = 1.7
    vbox(m, (-0.72, -0.2, -0.05), (0.72, top, 0.07), paper_u, name="strip")
    lf = vf((0, -0.2, 0.01), rx=-22)
    paper_l = Mat("paper_l", PAPER, tone=1.7, noise=0.08, hl=0.8, rim=0.9, ao=0.5,
                  pattern=wk.local_ink(low, lf, 1), alts=[INK])
    vbox(m, (-0.72, -2.0, -0.06), (0.72, 0.0, 0.06), paper_l, lf, "strip_low")
    fold = Mat("fold", PAPER, tone=1.2, noise=0.08, hl=1.0, rim=1.0)
    vbox(m, (-0.76, top - 0.35, -0.15), (0.76, top + 0.12, -0.05), fold, name="fold")
    vbox(m, (-0.76, top + 0.02, -0.15), (0.76, top + 0.12, 0.07), fold, name="fold_top")
    wax = Mat("wax", WAX, tone=2.0, noise=0.1, hl=1.7, rim=0.9)
    seal = poly([(-0.3, 0), (-0.18, 0.28), (0.15, 0.3), (0.32, 0.05), (0.2, -0.27), (-0.12, -0.3)])
    sf = lf @ vf((0.25, -1.25, -0.06))
    slab(m, seal, (-0.35, -0.35, 0.35, 0.35), 0.07, -0.12, 0.0, wax, sf, "wax")
    slab(m, circle(0, 0, 0.16), (-0.2, -0.2, 0.2, 0.2), 0.07, -0.18, -0.1, wax, sf, "wax")
    cordm = Mat("cord", RED_CORD, tone=2.2, noise=0.12, hl=0.8, pattern=along_el(0.25, 0.4, 0.9))
    rod(m, (-0.9, top - 0.12, -0.2), (0.9, top - 0.12, -0.2), 0.14, cordm)
    if not icon:
        cord(m, [(0.0, top - 0.1, -0.22), (0.1, top + 0.55, 0.05), (0, top + 0.9, 0.22)], 0.16, cordm)
        cube(m, (0, top + 0.95, 0.22), (0.24, 0.18, 0.14), cordm, name="sash_knot")
    endp = lf.p((0, -2.0, 0))
    tassel(m, endp, 0.85, cordm, n=4, spread=0.36, t=0.13)
    return m


def omamori(icon=False):
    """Omamori: a red brocade pouch with gold lattice weave, cut shoulders, a padded front with an
    embroidered gold panel, and a gold decorative knot with a hanging loop at the top."""
    m = WornModel("omamori")
    pouch = poly([(-0.95, -1.45), (0.95, -1.45), (0.95, 0.75), (0.55, 1.15), (-0.55, 1.15), (-0.95, 0.75)])

    def lattice(P, n, el, d):
        """A regular woven motif in the face's own two axes, on the pouch's own raster (its slabs are 0.1-unit
        columns, one texel each): staggered gold dots, one every other column in every other 0.3-unit band, so
        they line up as small diamonds; the bands between them a shade darker, like the weft of a brocade."""
        U, V, W = wk.vp(P)
        nv = wk.vn(n)
        x, y = (W, V) if abs(nv[0]) > 0.7 else ((U, W) if abs(nv[1]) > 0.7 else (U, V))
        cu = np.floor(x * 10 + 1e-3).astype(int)
        cv = np.floor(y / 0.3 + 1e-3).astype(int)
        dot = (cv % 2 == 0) & ((cu + cv // 2) % 2 == 0)
        weft = cv % 2 == 1
        return np.where(dot, -0.9, np.where(weft, 0.7, 0.0)), dot.astype(int)
    brocade = Mat("brocade", BROCADE, tone=2.4, noise=0.0, hl=1.2, rim=1.0, pattern=lattice, alts=[BROC_GOLD])
    kanji = union(stroke([(0, 0.56), (0, 0.44)], 0.09), stroke([(-0.32, 0.26), (-0.32, 0.38), (0.32, 0.38), (0.32, 0.26)], 0.08),
                  stroke([(-0.3, 0.1), (0.3, 0.1)], 0.08), stroke([(0.12, 0.26), (0.12, -0.6), (-0.02, -0.5)], 0.08),
                  stroke([(-0.17, -0.1), (-0.05, -0.24)], 0.09))
    panel = Mat("panel", BROC_GOLD, tone=1.6, noise=0.1, hl=1.4, rim=0.9, pattern=ink(kanji, 1), alts=[BROCADE[3:]])
    gold = Mat("gold", GOLD, tone=2.2, noise=0.0, hl=1.4, rim=0.9, pattern=along_el(0.22, 0.35, 1.2))
    B = (-1.0, -1.5, 1.0, 1.2)
    slab(m, pouch, B, 0.1, -0.22, 0.3, brocade, name="pouch")
    slab(m, offset(pouch, -0.16), B, 0.1, -0.38, -0.22, brocade.variant("pad", tone=2.3), name="pad")
    slab(m, rect(-0.46, -0.82, 0.46, 0.62), B, 0.1, -0.46, -0.38, panel, name="panel")
    vbox(m, (-0.5, 1.0, -0.1), (0.5, 1.22, 0.15), brocade.variant("gather", tone=3.2), name="gather")
    cube(m, (0, 1.42, -0.06), (0.2, 0.2, 0.18), gold.variant("knot", tone=1.6, hl=1.8, rim=1.4,
                                                              pattern=along_el(0.13, 0.5, 1.6)), name="knot")
    for s in (-1, 1):
        link(m, (s * 0.42, 1.48, -0.06), (s, 0.35, 0), (0, 0, 1), 0.62, 0.42, 0.11, gold)
        rod(m, (s * 0.12, 1.3, -0.1), (s * 0.35, 0.85, -0.42), 0.12, gold)
    link(m, (0, 1.95, -0.06), (0, 1, 0), (1, 0, 0), 0.7, 0.45, 0.11, gold)
    if not icon:
        cord(m, [(0, 2.25, -0.04), (0, 2.6, 0.22)], 0.14, gold)
        cube(m, (0, 2.65, 0.24), (0.2, 0.16, 0.14), gold, name="sash_knot")
    return m


def sekkiseki_pendant(icon=False):
    """Sekkiseki pendant: a rough pale shard of the Reiatsu-blocking stone, wrapped in copper wire
    with a bail, on a thin black cord round the neck."""
    m = WornModel("sekkiseki_pendant")
    stone = Mat("stone", SEKKI, tone=2.6, noise=0.3, hl=1.6, rim=1.3, pattern=wk.spots(2.2, 0.75, 1),
                alts=[ramp("eaf6fa", "cfe4ea", "b2ccd4", "94b2bc")])
    wire = Mat("wire", COPPER, tone=2.0, noise=0.1, hl=1.6, rim=0.8)
    cordm = Mat("cord", BLACK, tone=3.0, noise=0.12, hl=0.8, pattern=along_el(0.3, 0.3, 0.7))
    cy = -4.3 if not icon else 0.0
    w = -0.55
    f = vf((0, cy, w))
    cube(m, (0, -0.1, 0), (0.48, 0.85, 0.36), stone, f @ vf(rz=8), "shard")
    cube(m, (0.12, 0.62, 0.02), (0.36, 0.45, 0.3), stone, f @ vf(rz=-18), "shard")
    cube(m, (0, 0, 0), (0.3, 0.3, 0.24), stone, f @ vf((0.05, -0.95, 0.0), rz=45, rx=10), "tip")
    cube(m, (-0.2, 0.15, -0.1), (0.28, 0.5, 0.3), stone.variant("facet", tone=2.0), f @ vf(rz=14, ry=20), "facet")
    for vv, tilt in ((0.55, 14), (0.0, -12), (-0.5, 18)):
        g = f @ vf((0, vv, 0), rz=tilt)
        a, b = 0.56, 0.44
        cord(m, [(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b), (-a, 0, -b)], 0.09, wire, g)
    link(m, (0, cy + 1.3, w), (0, 1, 0), (0, 0, 1), 0.6, 0.4, 0.1, wire)
    rod(m, (0, cy + 0.98, w), (0, cy + 1.12, w), 0.14, wire)
    if not icon:
        for s in (-1, 1):
            cord(m, [(0, cy + 1.5, w), (s * 1.3, cy + 2.6, -0.12), (s * 2.6, -0.05, -0.1)], 0.13, cordm)
            cord(m, [(s * 2.6, -0.05, -0.1), (s * 2.6, -0.05, 4.1), (s * 1.0, -0.45, 4.12), (0, -0.5, 4.12)], 0.13, cordm)
    return m


def limiter_seal(icon=False):
    """Gentei Reiin: a stamped seal on the left breast; steel ring with tick marks, crimson enamel
    field and a raised gold five-petal flower crest with a pierced centre."""
    m = WornModel("limiter_seal")
    ticks = union(*[stroke([(1.05 * math.cos(a), 1.05 * math.sin(a)), (1.22 * math.cos(a), 1.22 * math.sin(a))], 0.07)
                    for a in np.linspace(0, 2 * math.pi, 13)[:-1]])
    ringm = Mat("ring", STEEL, tone=2.6, noise=0.12, hl=1.6, rim=1.1, pattern=ink(ticks, 1), alts=[INK])
    field = Mat("field", CRIMSON, tone=3.2, noise=0.1, hl=0.6, rim=0.5)
    gold = Mat("gold", GOLD, tone=2.2, noise=0.1, hl=1.8, rim=1.1)
    B = (-1.35, -1.35, 1.35, 1.35)
    slab(m, diff(circle(0, 0, 1.32), circle(0, 0, 0.98)), B, 0.1, -0.3, 0.02, ringm, name="ring")
    slab(m, circle(0, 0, 0.98), B, 0.1, -0.16, 0.02, field, name="field")
    petal = union(*[xform2(ellipse(0, 0, 0.22, 0.42), 0.48 * math.cos(math.radians(90 + 72 * k)),
                           0.48 * math.sin(math.radians(90 + 72 * k)), 72 * k) for k in range(5)])
    slab(m, diff(petal, circle(0, 0, 0.12)), B, 0.08, -0.32, -0.16, gold, name="petals")
    slab(m, diff(circle(0, 0, 0.26), circle(0, 0, 0.11)), B, 0.08, -0.42, -0.16, gold.variant("boss", tone=1.6), name="boss")
    for k in range(5):
        a = math.radians(90 + 72 * k + 36)
        rod(m, (0.3 * math.cos(a), 0.3 * math.sin(a), -0.2), (0.78 * math.cos(a), 0.78 * math.sin(a), -0.2), 0.08, gold)
    return m


def fang(m, top, length, lean, mat, root):
    """A curved fang hanging from `top`: a wrapped root and three tapering segments bending by lean."""
    top = np.asarray(top, float)
    cube(m, top + (0, -0.08, 0), (0.22, 0.12, 0.2), root, name="wrap")
    p = top + (0, -0.15, 0)
    ang = 0.0
    for wdt in (0.32, 0.24, 0.13):
        ang += lean
        seg = length / 3
        d = np.array([math.sin(math.radians(ang)) * seg, -math.cos(math.radians(ang)) * seg, -0.05 * seg])
        rod(m, p, p + d, wdt, mat, side=(1, 0, 0), tz=wdt * 0.8, ext=0.04)
        p = p + d


def fang_necklace(icon=False):
    """Adjuchas fang necklace: five curved fangs (longest in the middle) bound to a leather cord with
    bone and red beads between them, the cord running round the neck."""
    m = WornModel("fang_necklace")
    base_v = 1.6 if icon else 0.0
    fangm = Mat("fang", FANG, tone=1.6, noise=0.15, hl=1.4, rim=1.2,
                pattern=lambda P, n, el, d: (np.clip((wk.vp(P)[1] - base_v + 2.2) * -1.4, 0, 2.4), None))
    leather = Mat("leather", LEATHER, tone=2.4, noise=0.15, hl=0.8, pattern=along_el(0.3, 0.3, 0.8))
    bead = Mat("bead", WAX, tone=2.0, noise=0.1, hl=1.6, rim=0.8)
    bone = Mat("bone", BONE, tone=2.4, noise=0.15, hl=1.3, rim=1.0)
    span, dip, z = 2.9, 1.7, -0.16
    a, mid, b = (-span, base_v - 0.05, z), (0, base_v - dip * 2 + 0.05, z - 0.1), (span, base_v - 0.05, z)
    cord(m, bez(a, mid, b, 8), 0.18, leather)
    curve = bez(a, mid, b, 40)
    for k, tt in enumerate((0.22, 0.36, 0.5, 0.64, 0.78)):
        c = curve[int(round(tt * 40))]
        fang(m, c + (0, 0, -0.04), (1.0, 1.2, 1.4, 1.2, 1.0)[k], (-9, -5, 0, 5, 9)[k], fangm, leather)
    for tt, mat in ((0.29, bead), (0.43, bone), (0.57, bone), (0.71, bead)):
        cube(m, curve[int(round(tt * 40))] + (0, 0, -0.03), 0.17, mat, name="bead")
    if not icon:
        for s in (-1, 1):
            cord(m, [(s * span, -0.05, z), (s * span, -0.05, 4.1), (s * 1.0, -0.4, 4.12), (0, -0.45, 4.12)], 0.18, leather)
    return m


def chappy_keychain(icon=False):
    """Chappy keychain: the round white rabbit head with tall ears (pink inside), dot eyes, a small
    mouth and pink cheeks, on a short silver chain to a key ring clipped to the sash."""
    m = WornModel("chappy_keychain")
    face = union(circle(-0.38, -0.52, 0.14), circle(0.38, -0.52, 0.14),
                 stroke([(-0.12, -0.82), (0.0, -0.9), (0.12, -0.82)], 0.06), stroke([(0.0, -0.75), (0.0, -0.88)], 0.06))
    cheeks = union(circle(-0.62, -0.8, 0.14), circle(0.62, -0.8, 0.14))
    fur = Mat("fur", CLOTH, tone=1.6, noise=0.1, hl=1.0, rim=1.1, ao=0.6,
              pattern=combine(ink(face, 1), ink(cheeks, 2)), alts=[INK, PINK])
    pink = Mat("pink", PINK, tone=1.6, noise=0.08, hl=1.0, rim=0.8)
    metal = Mat("metal", SILVER, tone=2.6, noise=0.12, hl=1.6, rim=1.0)
    head = ellipse(0, -0.55, 1.05, 0.88)
    B = (-1.1, -1.5, 1.1, 0.4)
    slab(m, head, B, 0.1, -0.2, 0.3, fur, name="head")
    slab(m, offset(head, -0.14), B, 0.1, -0.36, -0.2, fur, name="head2")
    slab(m, offset(head, -0.42), B, 0.1, -0.46, -0.36, fur, name="head3")
    for s in (-1, 1):
        ear = xform2(ellipse(0, 0, 0.3, 0.88), s * 0.5, 1.0, -s * 14)
        inner = xform2(ellipse(0, -0.05, 0.14, 0.62), s * 0.5, 1.0, -s * 14)
        EB = (s * 0.5 - 0.7, 0.0, s * 0.5 + 0.7, 1.95)
        slab(m, ear, EB, 0.1, -0.12, 0.18, fur, name="ear")
        slab(m, inner, EB, 0.1, -0.2, -0.12, pink, name="ear_in")
    chain(m, [(0, 0.2, 0.05), (0, 0.9, 0.1)] if icon else [(0, 0.2, 0.05), (0, 2.1, 0.15)], 0.6, 0.38, 0.1, metal,
          start_side=(1, 0, 0))
    ry = 1.35 if icon else 2.45
    link(m, (0, ry, 0.12), (0, 1, 0), (1, 0, 0), 1.0, 0.9, 0.12, metal)
    return m


def mask_fragment_charm(icon=False):
    """A broken half Hollow mask clinging to the left side of the face: jagged bone shell with an
    angled eye hole, raised brow, carved teeth along the jaw and two red stripes; it wraps round onto
    the side of the head."""
    m = WornModel("mask_fragment_charm")
    shape = poly([(0.6, 1.7), (1.5, 2.15), (2.3, 1.75), (3.15, 2.3), (4.1, 2.0), (4.1, -3.95), (2.7, -3.95), (2.0, -3.45),
                  (1.3, -3.75), (0.7, -2.95), (0.95, -2.25), (0.45, -1.65), (0.85, -0.95), (0.3, -0.25), (0.72, 0.45), (0.25, 1.0)])
    eye = poly([(1.15, -0.1), (3.35, 0.05), (3.15, -0.85), (1.55, -0.92)])
    stripes_ = union(stroke([(2.95, 2.1), (2.7, 0.25)], 0.34), stroke([(2.75, -1.1), (2.35, -3.6)], 0.34),
                     stroke([(3.65, 2.0), (3.5, 0.2)], 0.26), stroke([(3.55, -1.0), (3.3, -3.7)], 0.26))
    teeth = union(*[rect(0.95 + k * 0.32, -3.15, 1.07 + k * 0.32, -2.45) for k in range(6)])
    jawline = rect(0.9, -2.5, 2.8, -2.42)
    bone = Mat("bone", BONE, tone=2.1, noise=0.18, hl=1.3, rim=1.3, ao=0.7,
               pattern=combine(ink(stripes_, 1), ink(union(teeth, jawline), 2)), alts=[pl.MASK_RED, VOID])
    z = -4.0 if not icon else 0.0
    B = (0.2, -4.0, 4.15, 2.4)
    slab(m, diff(shape, offset(eye, 0.05)), B, 0.12, z - 0.3, z, bone, name="shell")
    slab(m, diff(offset(shape, -0.28), offset(eye, 0.3)), B, 0.12, z - 0.45, z - 0.3, bone, name="shell2")
    brow = poly([(1.0, 0.2), (3.5, 0.4), (3.4, 0.7), (1.3, 0.48)])
    slab(m, brow, B, 0.1, z - 0.62, z - 0.45, bone.variant("brow", tone=1.7), name="brow")
    slab(m, offset(eye, 0.06), B, 0.12, z - 0.05, z, Mat("void", VOID, tone=2.5, noise=0.1, hl=0.2, rim=0.2), name="socket")
    if not icon:
        side = poly([(-4.0, 2.0), (-3.0, 2.3), (-2.4, 1.6), (-1.6, 1.4), (-1.9, 0.2), (-1.2, -0.6), (-1.7, -1.8),
                     (-1.3, -2.8), (-2.2, -3.95), (-4.0, -3.95)])
        sf = vf((4.0, 0, 0), ry=-90)
        side_m = bone.variant("side", pattern=wk.local_ink(stroke([(-3.3, 1.9), (-2.6, -3.6)], 0.3), sf, 1))
        slab(m, side, (-4.1, -4.0, -1.1, 2.4), 0.12, -0.3, 0.0, side_m, sf, "side")
    return m


def bell(m, c, mat, slit, f=None, k=1.0):
    c = np.asarray(c, float)
    g = (f or wk.ID) @ vf(c, ry=45)
    link(m, (0, 0.42 * k, 0), (0, 1, 0), (1, 0, 0), 0.34 * k, 0.26 * k, 0.07 * k, mat, g)
    cube(m, (0, 0.18 * k, 0), (0.22 * k, 0.1 * k, 0.22 * k), mat, g, "dome")
    cube(m, (0, -0.02 * k, 0), (0.32 * k, 0.14 * k, 0.32 * k), mat, g, "body")
    cube(m, (0, -0.2 * k, 0), (0.38 * k, 0.06 * k, 0.38 * k), mat, g, "lip")
    cube(m, (0, -0.06 * k, 0), (0.08 * k, 0.04 * k, 0.34 * k), slit, g, "slit")
    cube(m, (0, -0.32 * k, 0), (0.08 * k, 0.07 * k, 0.08 * k), slit, g, "clapper")


def kenpachi_bells(icon=False):
    """Zaraki's bells: three stiff black spikes standing out of the hair at the back of the head,
    each tipped with a small gold bell on a short red cord."""
    m = WornModel("kenpachi_bells")
    hair = Mat("hair", HAIR, tone=2.6, noise=0.12, hl=1.3, rim=0.8)
    gold = Mat("gold", GOLD, tone=2.0, noise=0.1, hl=1.8, rim=1.1)
    dark = Mat("slit", INK, tone=1.6, noise=0.05, hl=0.2, rim=0.2)
    cordm = Mat("cord", RED_CORD, tone=2.6, noise=0.1, hl=0.6)
    if not icon:
        bases = [((-2.6, 3.9, 2.4), (-0.7, 0.75, 0.6)), ((0.3, 4.0, 3.2), (0.1, 0.8, 0.8)), ((2.7, 3.85, 2.0), (0.75, 0.75, 0.5))]
        L = 2.3
        kb = 1.0
    else:
        bases = [((-0.5, -1.6, 0), (-0.75, 0.68, 0)), ((0, -1.6, 0), (0, 1, 0)), ((0.5, -1.6, 0), (0.75, 0.68, 0))]
        L = 2.0
        cube(m, (0, -1.75, 0), (0.75, 0.32, 0.32), hair, name="base")
    kb = 1.0 if not icon else 1.7
    for base, d in bases:
        base, d = np.asarray(base, float), hk.vnorm(d)
        tip = base + d * L
        rod(m, base - d * 0.3, base + d * L * 0.45, 0.42, hair, side=(1, 0, 0))
        rod(m, base + d * L * 0.4, base + d * L * 0.8, 0.28, hair, side=(1, 0, 0))
        rod(m, base + d * L * 0.75, tip, 0.15, hair, side=(1, 0, 0))
        rod(m, tip, tip + (0, -0.35, 0), 0.08, cordm)
        bell(m, tip + (0, -0.85 * kb, 0), gold, dark, k=kb)
    return m


# ============================================================================= later charms (goods, relics, Privaron)
SQ4_BLUE = ramp("e6f2ff", "a8d0ff", "6aa6f4", "3a7ad8", "2456b0", "163a84")
SAND = ramp("fff6dc", "f6e6bc", "e8d09c", "d6b67c", "bc9a60", "9a7a48", "765a34")
LURE = ramp("ffffe8", "fff6b0", "ffe070", "f8bc3c", "d89424", "a86c18", "784a10")
FLESH = ramp("d8a07a", "b87c58", "98603e", "784628", "5a3018", "3c1e0c")
HORN = ramp("8c889c", "626074", "46445a", "323042", "222030", "161420", "0c0a12")
LEAD = ramp("dce4ec", "b4c0cc", "8c9aa8", "6c7a8a", "525e6e", "3c4654", "2a323e")
RUNE = ramp("ffffff", "d8f8ff", "9ae6ff", "54c8ff", "2a9cf0")
WING = ramp("4a5a50", "34423a", "24302a", "18201c", "0e1410", "060a08")
EYE_Y = ramp("fffcc0", "fff070", "f0cc30", "c89a18")


def squad_four_satchel(icon=False):
    """Squad Four medical satchel: a brown leather bag with a deep front flap carrying the blue
    rindo (gentian) crest, a cream canvas front pocket, a dark-gold buckle; worn at the left hip on a
    broad strap that crosses the chest to the right shoulder and comes back down across the back."""
    m = WornModel("squad_four_satchel")
    rindo = union(*[circle(0.2 * math.cos(math.radians(90 + 72 * k)), 0.5 + 0.2 * math.sin(math.radians(90 + 72 * k)), 0.13)
                    for k in range(5)])
    leather = Mat("leather", LEATHER, tone=1.4, noise=0.15, hl=1.1, rim=1.0, pattern=grain(3.4, 0.35))
    flap = Mat("flap", LEATHER, tone=1.1, noise=0.12, hl=1.4, rim=1.1,
               pattern=combine(ink(rindo, 1), ink(stroke([(-1.5, -0.02), (1.5, -0.02)], 0.06), 2)),
               alts=[SQ4_BLUE[1:], LEATHER[4:]])
    canvas = Mat("canvas", CLOTH, tone=2.6, noise=0.1, hl=0.9, rim=0.9, pattern=stripes(0.3, 0.2, 0.5, "u"))
    buckle = Mat("buckle", DKGOLD, tone=1.6, noise=0.1, hl=1.7, rim=0.9)
    strap = Mat("strap", LEATHER, tone=2.4, noise=0.12, hl=0.9, rim=0.6, pattern=along_el(0.55, 0.12, 0.7))
    # bag body, canvas pocket, flap with a rolled top edge
    vbox(m, (-1.6, -1.4, -1.25), (1.6, 1.0, -0.05), leather, name="bag")
    vbox(m, (-1.4, -1.3, -1.38), (1.4, -0.2, -1.25), canvas, name="pocket")
    vbox(m, (-1.66, -0.12, -1.48), (1.66, 1.06, -1.25), flap, name="flap")
    vbox(m, (-1.66, 1.0, -1.48), (1.66, 1.16, -0.05), flap.variant("lid", pattern=None, tone=1.6), name="lid")
    vbox(m, (-0.22, -0.42, -1.56), (0.22, -0.02, -1.4), buckle, name="buckle")
    vbox(m, (-0.08, -0.3, -1.62), (0.08, -0.12, -1.56), buckle.variant("tongue", tone=3.0), name="tongue")
    for s in (-1, 1):
        vbox(m, (s * 1.6 - 0.12, -0.6, -0.9), (s * 1.6 + 0.12, 0.85, -0.4), buckle, name="ring")
    if not icon:
        side_f = (1, 0, 0)
        a = (-1.72, 0.7, -0.65)
        pts = [a, (-5.1, 10.2, -0.1), (-5.1, 10.38, 0.2), (-5.1, 10.38, 3.8), (-5.1, 10.2, 4.1),
               (1.3, 1.0, 4.1), (1.48, 1.0, 3.8), (1.48, 0.9, 0.2), (1.72, 0.7, -0.65)]
        sides = [side_f, (1, 0, 0), side_f, (1, 0, 0), side_f, (0, 1, 0), (0, 1, 0), (0, 1, 0)]
        for (p, q), sd in zip(zip(pts[:-1], pts[1:]), sides):
            rod(m, p, q, 0.85, strap, side=sd, tz=0.14, ext=0.08)
    else:
        cord(m, bez((-1.2, 1.1, -0.65), (0, 3.0, -0.65), (1.2, 1.1, -0.65), 6), 0.26, strap)
    return m


def grand_fisher_lure(icon=False):
    """Grand Fisher's lure: the fleshy angler stalk he dangles from his head, clipped to the sash at the
    right hip; it arcs up and outward and dangles a glowing gold bulb with a small dark figure inside."""
    m = WornModel("grand_fisher_lure")
    stalk = Mat("stalk", FLESH, tone=1.8, noise=0.15, hl=1.0, rim=0.9, pattern=along_el(0.45, 0.25, 0.7))
    clip = Mat("clip", BLACK, tone=2.4, noise=0.1, hl=1.4, rim=0.7)
    # worn: clipped at the outer edge of the right hip, the bulb hangs out past the hip in front of the arm
    oc = np.array((-1.9, -0.9, -0.9)) if not icon else np.array((1.4, -1.2, 0.0))
    figure = union(circle(oc[0], oc[1] + 0.22, 0.12), poly([(oc[0] - 0.16, oc[1] + 0.08), (oc[0] + 0.16, oc[1] + 0.08),
                                                             (oc[0] + 0.24, oc[1] - 0.34), (oc[0] - 0.24, oc[1] - 0.34)]))
    bulb = Mat("bulb", LURE, tone=1.6, noise=0.08, hl=1.6, rim=0.7, light=0.25,
               pattern=combine(ink(figure, 1, lim=-0.3), glow(oc[0] - 0.2, oc[1] + 0.2, oc[2] - 0.6, 0.9, 1.6)),
               alts=[ramp("6a3a18", "4a2610", "301808")])
    base = np.array((0, 1.0, -0.35)) if not icon else np.array((-1.6, -1.9, 0.0))
    if not icon:
        vbox(m, (-0.3, 0.7, -0.45), (0.3, 1.4, -0.05), clip, name="clip")
    path = bez(base, base + ((-0.1, 2.6, -0.3) if not icon else (0.1, 3.4, 0)), (oc[0], base[1] + 1.6, oc[2]), 6)
    for k, (p, q) in enumerate(zip(path[:-1], path[1:])):
        rod(m, p, q, 0.34 - 0.03 * k, stalk, ext=0.06)
    rod(m, path[-1], oc + (0, 0.62, 0), 0.12, stalk)
    # bulb: three crossed blocks round, a bright cap and a drip under it
    for ang in (0, 45):
        cube(m, oc, (0.52, 0.42, 0.52), bulb, vf(oc, ry=ang) @ vf(-oc), "bulb")
    cube(m, oc, (0.36, 0.6, 0.36), bulb, name="bulb")
    cube(m, oc + (0, 0.62, 0), (0.18, 0.08, 0.18), stalk, name="cap")
    cube(m, oc + (0, -0.7, 0), (0.1, 0.12, 0.1), bulb.variant("drip", pattern=None, tone=2.4), name="drip")
    return m


def runuganga_heart(icon=False):
    """Runuganga's heart: a lumpy heart of packed Hueco Mundo sand with a gold glyph burning in it and
    sand trickling from its point, bound with rough cord and hung round the neck."""
    m = WornModel("runuganga_heart")
    cy = -4.3 if not icon else 0.0
    f = vf((0, cy, -0.5))
    glyph = union(stroke([(-0.45, 0.35), (0.45, -0.45)], 0.09), stroke([(0.45, 0.35), (-0.45, -0.45)], 0.09),
                  stroke([(-0.45, 0.35), (-0.45, -0.1)], 0.08), stroke([(0.45, 0.35), (0.45, -0.1)], 0.08),
                  stroke([(-0.2, -0.75), (0.2, -0.75)], 0.08))
    sand = Mat("sand", SAND, tone=2.0, noise=0.35, hl=1.1, rim=1.2, ao=0.7,
               pattern=combine(ink(xform2(glyph, 0, cy), 1), wk.spots(3.0, 0.8, 2)), alts=[GOLD[:4], SAND[4:]])
    sand2 = sand.variant("sand2", tone=1.6)
    rope = Mat("rope", PLANK, tone=3.4, noise=0.15, hl=0.8, rim=0.7, pattern=along_el(0.22, 0.45, 0.9))
    heart = union(circle(-0.5, 0.35, 0.62), circle(0.5, 0.35, 0.62), poly([(-1.08, 0.2), (1.08, 0.2), (0.0, -1.45)]))
    B = (-1.2, -1.5, 1.2, 1.05)
    slab(m, heart, B, 0.1, -0.3, 0.3, sand, f, "heart")
    slab(m, offset(heart, -0.22), B, 0.1, -0.48, -0.3, sand2, f, "heart2")
    slab(m, offset(heart, -0.5), B, 0.1, -0.6, -0.48, sand2, f, "heart3")
    for p, r in (((0.05, -1.7, -0.1), 0.1), ((-0.05, -2.0, -0.05), 0.08), ((0.08, -2.3, -0.1), 0.06)):
        cube(m, p, r, sand.variant("grain", pattern=None, tone=3.0), f, "trickle")
    # rope binding across the top and the bail
    rod(m, (-1.0, 0.55, -0.42), (1.0, 0.55, -0.42), 0.16, rope, f)
    link(m, (0, 1.25, 0), (0, 1, 0), (0, 0, 1), 0.6, 0.4, 0.12, rope, f)
    if not icon:
        for s in (-1, 1):
            cord(m, [(0, cy + 1.45, -0.5), (s * 1.3, cy + 2.6, -0.12), (s * 2.6, -0.05, -0.1)], 0.15, rope)
            cord(m, [(s * 2.6, -0.05, -0.1), (s * 2.6, -0.05, 4.1), (s * 1.0, -0.45, 4.12), (0, -0.5, 4.12)], 0.15, rope)
    return m


def vasto_crown_shard(icon=False):
    """Baraggan's crown shard: a broken arc of his gold crown, three spikes (the right one snapped),
    a red jewel at the front, worn tilted on top of the head."""
    m = WornModel("vasto_crown_shard")
    gold = Mat("gold", GOLD, tone=2.2, noise=0.12, hl=1.8, rim=1.1)
    dk = Mat("band", DKGOLD, tone=2.2, noise=0.12, hl=1.5, rim=1.0,
             pattern=ink(union(*[circle(-1.1 + 0.55 * k, 0.22, 0.08) for k in range(5)]), 1), alts=[DKGOLD[4:]])
    gem = Mat("gem", CRIMSON, tone=2.0, noise=0.08, hl=1.9, rim=0.6, light=0.3)
    f = vf((1.0, 4.15, -1.6), rz=-10) if not icon else vf((0, -1.0, 0))
    spikes = union(poly([(-1.5, 0.7), (-0.8, 0.7), (-1.25, 1.9)]), poly([(-0.55, 0.7), (0.55, 0.7), (0.0, 2.6)]),
                   poly([(0.75, 0.7), (1.45, 0.7), (1.3, 1.25), (1.05, 1.15), (0.95, 1.5)]))
    band = poly([(-1.6, 0.0), (1.35, 0.0), (1.55, 0.35), (1.3, 0.55), (1.5, 0.78), (-1.6, 0.78)])
    B = (-1.7, -0.05, 1.7, 2.7)
    for ang, (u0, u1) in ((14, (-1.7, -0.5)), (0, (-0.5, 0.65)), (-14, (0.65, 1.7))):
        piece = inter(union(spikes, band), rect(u0, -0.1, u1, 2.8))
        g = f @ vf(((u0 + u1) / 2, 0, 0), ry=ang) @ vf((-(u0 + u1) / 2, 0, 0))
        slab(m, piece, B, 0.1, -0.15, 0.15, gold, g, "crown")
        slab(m, inter(band, rect(u0, -0.1, u1, 0.6)), B, 0.1, -0.25, -0.15, dk, g, "band")
    cube(m, (0, 1.05, -0.2), (0.22, 0.26, 0.12), gem, f, "gem")
    cube(m, (0, 1.05, -0.3), (0.12, 0.16, 0.06), gem.variant("gem2", tone=1.2), f, "gem")
    return m


def vasto_shark_tooth(icon=False):
    """Harribel's shark tooth: one big serrated white tooth with a dark root, worn as an earring from
    the left ear on a small silver ring."""
    m = WornModel("vasto_shark_tooth")
    serr = union(*[circle(s * (0.5 - 0.1 * k), 0.75 - 0.35 * k, 0.07) for k in range(5) for s in (-1, 1)])
    ivory = Mat("tooth", BONE, tone=1.8, noise=0.15, hl=1.6, rim=1.2,
                alts=[BONE[4:]])
    root = Mat("root", BLACK, tone=2.2, noise=0.15, hl=0.9, rim=0.6, pattern=along_el(0.25, 0.4, 0.8))
    silver = Mat("silver", SILVER, tone=2.4, noise=0.1, hl=1.7, rim=1.0)
    tooth = poly([(-0.6, 0.95), (0.6, 0.95), (0.42, 0.3), (0.06, -1.3), (-0.05, -1.3), (-0.48, 0.2)])
    if not icon:
        f = vf((4.45, -2.55, 0.5), ry=-90)      # clear of the hat layer (head + 0.25)
    else:
        f = vf((0, -0.3, 0))
    ivory.pattern = wk.local_ink(serr, f, 1)
    B = (-0.65, -1.35, 0.65, 1.0)
    slab(m, tooth, B, 0.08, -0.16, 0.16, ivory, f, "tooth")
    slab(m, offset(tooth, -0.18), B, 0.08, -0.24, 0.24, ivory.variant("ridge", tone=1.4), f, "ridge")
    vbox(m, (-0.62, 0.9, -0.2), (0.62, 1.2, 0.2), root, f, "root")
    link(m, (0, 1.55, 0), (0, 1, 0), (0, 0, 1), 0.7, 0.5, 0.1, silver, f)
    return m


def vasto_horn(icon=False):
    """The Horned Hollow's horn: a black curved horn with a pale band round its broken base, lashed
    across the back of the left hip under the sash with red cord, tip curling up."""
    m = WornModel("vasto_horn")
    horn = Mat("horn", HORN, tone=1.8, noise=0.15, hl=1.5, rim=0.9, pattern=along_el(0.5, 0.15, 0.6))
    base = Mat("base", BONE, tone=3.0, noise=0.2, hl=1.2, rim=1.0, pattern=wk.spots(2.5, 0.75, 1),
               alts=[ramp("a8a090", "8c8474", "6c6456")])
    cordm = Mat("cord", RED_CORD, tone=2.4, noise=0.12, hl=0.8, pattern=along_el(0.25, 0.4, 0.9))
    w = -0.6 if not icon else 0.0
    pts = bez((-1.9, -0.2, w), (0.9, -1.4, w), (1.9, 1.4, w), 7)
    widths = (0.95, 0.85, 0.74, 0.62, 0.5, 0.38, 0.26)
    for k, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        rod(m, p, q, widths[k], horn if k else base, side=(0, 0, 1), ext=0.08)
    d = hk.vnorm(pts[-1] - pts[-2])
    rod(m, pts[-1], pts[-1] + d * 0.45, 0.14, horn)
    vbox(m, (-2.0, -0.75, w - 0.55), (-1.88, 0.35, w + 0.55), base.variant("break", tone=4.0), name="break")
    # lashing: two wraps on the horn, cords up to a knot on the sash
    for k in (2, 4):
        d_ = hk.vnorm(pts[k + 1] - pts[k])
        rod(m, pts[k] - d_ * 0.08, pts[k] + d_ * 0.08, widths[k] + 0.14, cordm, side=(0, 0, 1), name="wrap")
    if not icon:
        cord(m, [pts[2] + (0, widths[2] / 2, 0), (-0.3, 1.0, -0.2)], 0.1, cordm)
        cord(m, [pts[4] + (0, widths[4] / 2, 0), (0.1, 1.0, -0.2)], 0.1, cordm)
        cube(m, (-0.1, 1.05, -0.2), (0.3, 0.16, 0.12), cordm, name="sash_knot")
    return m


def vasto_pale_mask(icon=False):
    """The White's pale mask: a smooth white Hollow mask with a single red stripe falling through its
    left eye, black eye slits with a yellow iris and a carved grin; tied on at the right side of the
    head like a festival mask, its black cord running over the crown and round the back."""
    m = WornModel("vasto_pale_mask")
    eyes = union(poly([(-1.25, 0.55), (-0.3, 0.25), (-0.35, -0.05), (-1.15, 0.15)]),
                 poly([(1.25, 0.55), (0.3, 0.25), (0.35, -0.05), (1.15, 0.15)]))
    iris = circle(-0.7, 0.25, 0.1)
    stripe = union(stroke([(-0.75, 2.05), (-0.75, 0.6)], 0.26), stroke([(-0.75, -0.15), (-0.75, -2.0)], 0.26))
    teeth = union(*[rect(-0.9 + k * 0.26, -1.35, -0.8 + k * 0.26, -1.0) for k in range(8)])
    grin = rect(-0.95, -1.2, 1.05, -1.14)
    bone = Mat("mask", BONE, tone=1.6, noise=0.12, hl=1.3, rim=1.2, ao=0.6,
               pattern=combine(ink(stripe, 1), ink(union(teeth, grin), 2)), alts=[pl.MASK_RED, VOID])
    void = Mat("void", VOID, tone=2.4, noise=0.1, hl=0.2, rim=0.2, pattern=ink(iris, 1, lim=-0.3), alts=[EYE_Y])
    strap = Mat("strap", BLACK, tone=3.2, noise=0.12, hl=0.8, rim=0.5, pattern=along_el(0.6, 0.12, 0.8))
    f = vf((-4.2, -0.2, 0.3), ry=90) if not icon else wk.ID
    face = union(ellipse(0, 0.35, 1.7, 1.75), poly([(-1.55, -0.2), (1.55, -0.2), (1.0, -1.7), (0.4, -2.05), (-0.4, -2.05),
                                                     (-1.0, -1.7)]))
    B = (-1.8, -2.1, 1.8, 2.15)
    slab(m, face, B, 0.1, -0.04, 0.1, void, f, "back")
    slab(m, diff(face, offset(eyes, 0.04)), B, 0.1, -0.3, -0.04, bone, f, "mask")
    slab(m, diff(offset(face, -0.3), offset(eyes, 0.2)), B, 0.1, -0.45, -0.3, bone, f, "mask2")
    slab(m, diff(offset(face, -0.85), offset(eyes, 0.35), rect(-2, -2.2, 2, -0.9)), B, 0.1, -0.55, -0.45,
         bone.variant("brow", tone=1.3), f, "mask3")
    if not icon:
        for a_, b_ in zip([(-4.08, 1.3, -1.2), (-4.08, 4.08, -0.8), (4.08, 4.08, -0.8), (4.08, 0.6, 1.2), (4.08, 0.6, 4.08),
                           (-4.08, 0.6, 4.08)],
                          [(-4.08, 4.08, -0.8), (4.08, 4.08, -0.8), (4.08, 0.6, 1.2), (4.08, 0.6, 4.08), (-4.08, 0.6, 4.08),
                           (-4.08, 0.6, 1.9)]):
            rod(m, a_, b_, 0.36, strap, side=(0, 1, 0) if abs(a_[1] - b_[1]) < 0.5 else (1, 0, 0), tz=0.14, ext=0.07)
    return m


def vasto_wing_bone(icon=False):
    """Ulquiorra's wing bone: the black arm-bone of his bat wing with three finger spurs and a ragged
    dark membrane between them, growing from the right shoulder blade."""
    m = WornModel("vasto_wing_bone")
    bone = Mat("bone", HORN, tone=2.4, noise=0.15, hl=1.6, rim=0.9)
    web = Mat("web", WING, tone=1.6, noise=0.15, hl=0.6, rim=0.6, ao=0.4,
              pattern=stripes(0.5, 0.12, 0.8, "u"))
    # worn on the back (the viewer stands behind the wearer): the wing reaches out to the wearer's right,
    # which is the viewer's LEFT there, so u is flipped; the icon keeps it reaching right
    s = -1.0 if not icon else 1.0
    S = np.array((s, 1.0, 1.0))
    root = np.array((0.0, 0.0, -0.5))
    elbow = np.array((1.8, 2.2, -0.7)) * S
    wrist = np.array((3.1, 3.5, -0.8)) * S
    tips = [np.array(p) * S for p in ((4.0, 0.6, -0.75), (2.7, 0.2, -0.7), (1.45, 0.7, -0.65))]
    rod(m, root, elbow, 0.5, bone, ext=0.1)
    rod(m, elbow, wrist, 0.4, bone, ext=0.08)
    cube(m, elbow, 0.33, bone.variant("joint", tone=1.8), name="joint")
    cube(m, wrist, 0.28, bone.variant("joint", tone=1.8), name="joint")
    rod(m, wrist, wrist + (0.25 * s, 0.6, 0), 0.22, bone)
    for t in tips:
        rod(m, wrist, t, 0.2, bone, ext=0.05)
    # membrane: scalloped between the spurs, a thin sheet just behind the bones
    outline = [(s * u, v) for u, v in ((0.2, 0.25), (1.8, 2.2), (3.1, 3.5), (4.0, 0.6), (3.4, 1.0), (2.7, 0.2),
                                       (2.1, 0.95), (1.45, 0.7), (0.9, 1.0))]
    slab(m, poly(outline), (min(0.0, 4.2 * s), 0.0, max(0.0, 4.2 * s), 3.7), 0.12, -0.62, -0.5, web, name="web")
    cube(m, root + (0, 0, 0.2), (0.55, 0.55, 0.3), bone.variant("socket", tone=3.2), name="socket")
    return m


def reiatsu_weights(icon=False):
    """Reiatsu training weights: a padded band round the ankle hung with four lead plates, each cut
    with a glowing blue seal line, and a silver buckle at the front. One model per leg."""
    m = WornModel("reiatsu_weights")
    band = Mat("band", BLACK, tone=2.4, noise=0.12, hl=0.9, rim=0.6, pattern=stripes(0.35, 0.18, 0.6, "v"))
    rune = union(stroke([(-0.45, 0.35), (0.45, 0.35)], 0.1), stroke([(0, 0.35), (0, -0.35)], 0.1),
                 stroke([(-0.35, -0.35), (0.35, -0.35)], 0.1))
    lead = Mat("lead", LEAD, tone=2.6, noise=0.2, hl=1.5, rim=1.1, ao=0.6,
               pattern=wk.local_ink(rune, vf((0, 0, 0)), 1), alts=[RUNE])
    buckle = Mat("buckle", SILVER, tone=2.0, noise=0.1, hl=1.8, rim=1.0)
    a, b = 2.3, 2.02
    vbox(m, (-a, -0.7, -a), (a, 0.7, -b), band, name="band")
    vbox(m, (-a, -0.7, b), (a, 0.7, a), band, name="band")
    vbox(m, (-a, -0.7, -b), (-b, 0.7, b), band, name="band")
    vbox(m, (b, -0.7, -b), (a, 0.7, b), band, name="band")
    # plates: front pair either side of the buckle, one on each side, one at the back
    plates = [vf((-1.2, 0, -a), ry=0), vf((1.2, 0, -a), ry=0), vf((-a, 0, 0), ry=90), vf((a, 0, 0), ry=-90),
              vf((0, 0, a), ry=180)]
    for pf in plates:
        lead_p = lead.variant("lead", pattern=wk.local_ink(rune, pf @ vf((0, 0, -0.42)), 1))
        vbox(m, (-0.75, -0.85, -0.42), (0.75, 0.85, 0.0), lead_p, pf, "plate")
    vbox(m, (-0.3, -0.45, -a - 0.2), (0.3, 0.45, -a), buckle, name="buckle")
    vbox(m, (-0.15, -0.3, -a - 0.28), (0.15, 0.3, -a - 0.2), buckle.variant("pin", tone=3.2), name="pin")
    return m


DIGITS = {
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": ["##.", ".#.", ".#.", ".#.", "###"],
    "3": ["###", "..#", ".##", "..#", "###"],
    "5": ["###", "#..", "###", "..#", "###"],
    "7": ["###", "..#", ".#.", ".#.", ".#."],
}


def privaron_number(n, icon=False):
    """Privaron Espada number: a rough, chipped plate of Hollow bone with its three-digit number cut
    deep into a black recess, cracks in the bone; pinned to the right breast with two black pins."""
    m = WornModel("privaron_number_" + n)
    rows = [".".join(DIGITS[c][r] for c in n) for r in range(5)]
    px = 0.2
    glyph = bitmap_sdf(rows, -5.5 * px, 2.5 * px, px)
    plate = poly([(-1.75, 0.85), (-1.2, 1.05), (-0.3, 0.95), (0.4, 1.06), (1.3, 0.92), (1.75, 1.0), (1.68, 0.2),
                  (1.78, -0.55), (1.55, -1.02), (0.6, -0.92), (-0.2, -1.05), (-1.1, -0.94), (-1.72, -1.0), (-1.62, -0.2)])
    crack = union(stroke([(-1.6, 0.8), (-1.35, 0.7)], 0.07), stroke([(1.4, -0.95), (1.2, -0.75), (1.3, -0.68)], 0.07))
    bone = Mat("bone", BONE, tone=2.4, noise=0.2, hl=1.3, rim=1.3, pattern=combine(ink(crack, 1), wk.spots(2.4, 0.8, 1)),
               alts=[ramp("a89c86", "8c806a", "6c604e")])
    recess = Mat("recess", VOID, tone=1.4, noise=0.1, hl=0.3, rim=0.2)
    pin = Mat("pin", BLACK, tone=2.0, noise=0.1, hl=1.6, rim=0.6)
    B = (-1.8, -1.1, 1.8, 1.1)
    slab(m, plate, B, 0.1, -0.1, 0.12, recess, name="core")
    slab(m, diff(plate, glyph), B, 0.1, -0.36, -0.1, bone, name="face")
    slab(m, diff(offset(plate, -0.12), offset(plate, -0.36)), B, 0.1, -0.44, -0.36,
         bone.variant("edge", tone=2.0), name="edge")
    for u in (-1.45, 1.45):
        cube(m, (u, 0.72, -0.42), (0.12, 0.12, 0.08), pin, name="pin")
    return m


BUILDERS = {
    "substitute_badge": substitute_badge,
    "lieutenants_badge": lieutenants_badge,
    "kenpachi_eyepatch": kenpachi_eyepatch,
    "quincy_cross": quincy_cross,
    "fullbring_focus": fullbring_focus,
    "espada_sigil_6": lambda icon=False: espada_sigil("6", icon),
    "espada_sigil_5": lambda icon=False: espada_sigil("5", icon),
    "espada_sigil_4": lambda icon=False: espada_sigil("4", icon),
    "espada_sigil_1": lambda icon=False: espada_sigil("1", icon),
    "hogyoku": hogyoku,
    "bone_charm": bone_charm,
    "reishi_ward": reishi_ward,
    "soul_chain_link": soul_chain_link,
    "hell_butterfly": hell_butterfly,
    "gigai_charm": gigai_charm,
    "sekkiseki_pendant": sekkiseki_pendant,
    "limiter_seal": limiter_seal,
    "fang_necklace": fang_necklace,
    "chappy_keychain": chappy_keychain,
    "mask_fragment_charm": mask_fragment_charm,
    "omamori": omamori,
    "kenpachi_bells": kenpachi_bells,
    "squad_four_satchel": squad_four_satchel,
    "grand_fisher_lure": grand_fisher_lure,
    "runuganga_heart": runuganga_heart,
    "vasto_crown_shard": vasto_crown_shard,
    "vasto_shark_tooth": vasto_shark_tooth,
    "vasto_wing_bone": vasto_wing_bone,
    "vasto_horn": vasto_horn,
    "vasto_pale_mask": vasto_pale_mask,
    "reiatsu_weights": reiatsu_weights,
    "privaron_number_103": lambda icon=False: privaron_number("103", icon),
    "privaron_number_105": lambda icon=False: privaron_number("105", icon),
    "privaron_number_107": lambda icon=False: privaron_number("107", icon),
}
