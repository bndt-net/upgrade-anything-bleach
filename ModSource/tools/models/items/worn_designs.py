"""The 22 worn charm designs (see generate_worn.py for output, wornkit.py for the helpers).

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
    wood = Mat("wood", WOOD, tone=2.4, noise=0.2, hl=1.1, rim=1.0, pattern=grain(2.2, 0.8))
    rimw = Mat("rim", WOOD, tone=1.9, noise=0.2, hl=1.3, rim=1.1, pattern=grain(2.2, 0.6))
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
        U, V, W = wk.vp(P)
        a_, b_ = ((U + V) * 1.7) % 1.0, ((U - V) * 1.7) % 1.0
        dots = (np.abs(a_ - 0.5) < 0.17) & (np.abs(b_ - 0.5) < 0.17)
        return np.where((a_ < 0.08) | (b_ < 0.08), 0.6, 0.0), dots.astype(int)
    brocade = Mat("brocade", BROCADE, tone=2.6, noise=0.1, hl=1.2, rim=1.0, pattern=lattice, alts=[BROC_GOLD])
    kanji = union(stroke([(0, 0.56), (0, 0.44)], 0.09), stroke([(-0.32, 0.26), (-0.32, 0.38), (0.32, 0.38), (0.32, 0.26)], 0.08),
                  stroke([(-0.3, 0.1), (0.3, 0.1)], 0.08), stroke([(0.12, 0.26), (0.12, -0.6), (-0.02, -0.5)], 0.08),
                  stroke([(-0.17, -0.1), (-0.05, -0.24)], 0.09))
    panel = Mat("panel", BROC_GOLD, tone=1.6, noise=0.1, hl=1.4, rim=0.9, pattern=ink(kanji, 1), alts=[BROCADE[3:]])
    gold = Mat("gold", GOLD, tone=2.2, noise=0.1, hl=1.4, rim=0.9, pattern=along_el(0.22, 0.35, 0.9))
    B = (-1.0, -1.5, 1.0, 1.2)
    slab(m, pouch, B, 0.1, -0.22, 0.3, brocade, name="pouch")
    slab(m, offset(pouch, -0.16), B, 0.1, -0.38, -0.22, brocade.variant("pad", tone=2.3), name="pad")
    slab(m, rect(-0.46, -0.82, 0.46, 0.62), B, 0.1, -0.46, -0.38, panel, name="panel")
    vbox(m, (-0.5, 1.0, -0.1), (0.5, 1.22, 0.15), brocade.variant("gather", tone=3.2), name="gather")
    cube(m, (0, 1.42, -0.06), (0.2, 0.2, 0.18), gold, name="knot")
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
}
