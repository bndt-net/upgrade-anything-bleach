"""Build and check the STAGE LOOK pieces (client/look/LookLayer.java): solid pieces drawn on a player's body from
their synced path, stage and release.

Usage (from anywhere):  python ModSource/tools/looks/gen_looks.py [piece_id ...]
Writes, per piece:
  src/main/resources/assets/bleachmod/models/item/look/<id>.json
  src/main/resources/assets/bleachmod/textures/item/look/<id>.png
then runs preview_looks.py (tools/preview/looks/hollow_stage_looks.png).

Conventions (must match LookLayer.submit and LookPieces.java):
  * one model unit = one player pixel; the model's centre (8, 8, 8) lands on the piece's anchor, which is the
    CENTRE of its body part (head centre, body centre, arm centre, leg centre)
  * builders work in viewer coordinates (wornkit): u = the wearer's LEFT (part +X), v = up (part -Y),
    w = toward the wearer's BACK (part +Z); the face of the head is the plane w = -4, the chest w = -2.
    Outer skin layers (hat 0.5, jacket / sleeves / trousers 0.25) are cleared: head pieces sit at w <= -4.55,
    body / limb pieces 0.3 or more off the part.
  * the models carry no display transforms; the layer places them directly
Uses the Modeler's heldkit / wornkit (tools/models/items) read-only: geometry, atlas packing, painting (the
refreshed soft-ramp painter: heldkit.REFRESH_MODELS lists LookModel).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(os.path.dirname(HERE), "models", "items")
sys.path.insert(0, ITEMS)

import heldkit as hk  # noqa: E402
import wornkit as wk  # noqa: E402
from heldkit import Mat, ramp  # noqa: E402
from wornkit import (vbox, cube, slab, rod, bez, link, circle, ellipse, rect, poly, stroke, union, diff,  # noqa: E402
                     offset, ink, combine, vf, VF)

MODEL_DIR = os.path.join(hk.ASSETS, "models", "item", "look")
TEX_DIR = os.path.join(hk.ASSETS, "textures", "item", "look")

# ----------------------------------------------------------------------------- palettes (light -> dark)
# mask bone 0xEDE6D6 is index 2; Hollow red 0xB0181E is index 2
BONE = ramp("ffffff", "f7f3ea", "ede6d6", "ddd5c3", "c9bfaa", "ada38e", "8b8170", "645b4e")
RED = ramp("e4464a", "cc2a30", "b0181e", "8e1218", "6c0c12", "4a070c")
VOID = ramp("3a2a30", "241820", "160e14", "0c060a", "050204")
HORN = ramp("bdb4a2", "9c927f", "7c7262", "5c5446", "3e382e", "26221c")
STEEL = ramp("ffffff", "e6ecf0", "c8d2da", "a8b4c0", "8894a2", "6a7684", "4e5866", "343c48")
RUST = ramp("e0a07a", "c07a52", "9a5838", "743e26", "502818")
LACQ = ramp("6a6878", "4a4856", "34323e", "24222c", "18161e", "0e0c12")
PX = 0.2      # slab raster: edges step in fifths of a player pixel (crisp, and few elements)
GREEN = ramp("5aa868", "3c8a4c", "2a6c3a", "1d522b", "123c1e", "0a2812")


def bands(period, duty, alt, axis=1):
    """Alt ramp in bands along an element's own local axis (hilt wrap, horn rings)."""
    def f(P, n, el, d):
        q = el.to_local(P)[:, axis]
        return None, (((q / period) % 1.0) < duty).astype(int) * alt
    return f


def near_tip(el_names, alt):
    """Alt ramp on elements whose name is in el_names (darkened horn / claw tips)."""
    def f(P, n, el, d):
        return None, np.full(len(P), alt if el.name in el_names else 0, int)
    return f


# ----------------------------------------------------------------------------- model
class LookModel(hk.HeldModel):
    """A HeldModel written as models/item/look/<id>.json with its texture at textures/item/look/<id>.png."""

    def __init__(self, piece_id, tex_size=128):
        super().__init__(piece_id, tex_size)
        # baked light from above and in front of the wearer, a little from the viewer's left
        self.light_dir = hk.vnorm((0.35, 0.8, -0.5))

    def write(self):
        D = self.layout()
        if D < 4.0 and self.T < 256:
            self.T = 256
            D = self.layout()
        img = self.paint()
        js = self.to_json()
        ref = "bleachmod:item/look/" + self.id
        js["textures"] = {"tex": ref, "particle": ref}
        js["display"] = {}
        os.makedirs(TEX_DIR, exist_ok=True)
        os.makedirs(MODEL_DIR, exist_ok=True)
        Image.fromarray(img, "RGBA").save(os.path.join(TEX_DIR, self.id + ".png"))
        with open(os.path.join(MODEL_DIR, self.id + ".json"), "w", newline="\n") as f:
            f.write(hk.compact_json(js))
        return D


def taper(m, pts, widths, mat, name, side=(0, 0, 1), tip=None, tipname=None):
    """A tapering horn / claw / spike along pts: one rod per segment, the last segment(s) in the tip material."""
    pts = [np.asarray(p, float) for p in pts]
    n = len(pts) - 1
    for k in range(n):
        w = widths[min(k, len(widths) - 1)]
        is_tip = tip is not None and k >= n - max(1, n // 3)
        rod(m, pts[k], pts[k + 1], w, tip if is_tip else mat, side=side, ext=w * 0.3,
            name=(tipname or name + "_tip") if is_tip else name)
    return pts


def S(s, p):
    """Mirror a viewer point to the other side (s = +1 the wearer's left, -1 the right)."""
    return (s * p[0], p[1], p[2])


def mirror_shape(f, s):
    return f if s > 0 else (lambda U, V: f(-U, V))


def mirror_bounds(b, s):
    u0, v0, u1, v1 = b
    return b if s > 0 else (-u1, v0, -u0, v1)


# ============================================================================= HEAD (origin = head centre)
# head cube u, v, w in -4..4, face at w = -4, hat layer to 4.5. A default skin's eyes sit on v -1..0 at |u| 1..3.
STRIPE = rect(1.85, -12.0, 2.65, 12.0)          # the red stripe falls through the LEFT eye (u > 0)


def mask_plate():
    return union(ellipse(0, 0.6, 4.6, 4.1), poly([(-4.6, 0.6), (4.6, 0.6), (4.35, -2.9), (3.3, -4.6), (-3.3, -4.6),
                                                  (-4.35, -2.9)]))


def mask_eyes():
    left = poly([(0.85, 0.05), (3.55, 0.95), (3.45, 0.35), (1.0, -0.5)])
    right = poly([(-0.85, 0.05), (-3.55, 0.95), (-3.45, 0.35), (-1.0, -0.5)])
    return union(left, right)


def mask_full():
    """Stage 1: the whole bone-white mask. A rounded skull plate over the face that wraps the brow, both cheeks and
    the chin, two narrow eye slits slanting down to the nose, a recessed mouth with a row of teeth, brow and nose
    ridges standing forward, one dark-red stripe through the left eye."""
    m = LookModel("mask_full")
    plate = mask_plate()
    eyes = mask_eyes()
    mouth = rect(-2.9, -3.45, 2.9, -2.25)
    crack = stroke([(-2.6, 4.2), (-2.2, 3.1), (-2.7, 2.2), (-2.3, 1.4)], 0.14)
    sockets = diff(offset(eyes, 0.34), offset(eyes, 0.04))
    hollows = union(ellipse(2.75, -2.0, 1.25, 0.38), ellipse(-2.75, -2.0, 1.25, 0.38))
    brow_lit = union(poly([(0.3, 1.45), (4.1, 2.45), (4.1, 2.05), (0.4, 1.05)]),
                     poly([(-0.3, 1.45), (-4.1, 2.45), (-4.1, 2.05), (-0.4, 1.05)]))

    def skull_shade(U, V, W, n):
        """Painted skull modelling on the face (the Hollow mask item's language): a shaded ring round each eye
        slit, hollow shadows under the cheekbones, a lit band over the brow; front faces only."""
        if n[2] > -0.5:
            return np.zeros(len(U))
        return (np.where(sockets(U, V) < 0, 1.7, 0.0) + np.where(hollows(U, V) < 0, 1.5, 0.0)
                - np.where(brow_lit(U, V) < 0, 0.9, 0.0))
    bone = Mat("bone", BONE, tone=1.9, noise=0.16, hl=1.2, rim=1.2, ao=0.8,
               pattern=combine(ink(STRIPE, 1, only_front=False), ink(crack, 2), wk.tone(skull_shade)),
               alts=[RED, ramp("9a907c", "7c7262", "5c5446")])
    void = Mat("void", VOID, tone=2.2, noise=0.1, hl=0.2, rim=0.2, ao=0.0)
    B = (-4.7, -4.7, 4.7, 4.75)
    # a solid shell from the face (w -4.05, clear of the skin) out to -5.25: no gap shows at its edges with or
    # without a hat layer; the eye slits and the mouth are recessed into dark sockets
    slab(m, diff(plate, offset(eyes, 0.04), mouth), B, PX, -5.25, -4.05, bone, name="shell")
    slab(m, union(offset(eyes, 0.1), offset(mouth, 0.05)), B, PX, -4.6, -4.05, void, name="socket")
    # brow ridges: two arcs standing forward over the eyes, a notch between them
    brow = diff(union(poly([(0.3, 1.05), (4.1, 2.0), (4.1, 1.15), (0.6, 0.25)]),
                      poly([(-0.3, 1.05), (-4.1, 2.0), (-4.1, 1.15), (-0.6, 0.25)])), offset(eyes, 0.12))
    slab(m, brow, B, PX, -5.55, -5.25, bone.variant("brow", tone=1.4), name="brow")
    slab(m, rect(-0.5, -1.9, 0.5, 0.6), B, PX, -5.5, -5.25, bone.variant("nose", tone=1.5), name="nose")
    for s in (-1, 1):
        slab(m, ellipse(s * 2.9, -1.35, 0.95, 0.45), B, PX, -5.45, -5.25, bone.variant("cheek", tone=1.6), name="cheek")
    # teeth: an upper and a lower row inside the mouth, staggered; each tooth darkens toward its gum
    gum_top = wk.tone(lambda U, V, W, n: np.where(V > -2.45, 1.3, 0.0))
    gum_bottom = wk.tone(lambda U, V, W, n: np.where(V < -3.25, 1.3, 0.0))
    for k in range(7):
        u = -2.4 + k * 0.8
        vbox(m, (u - 0.27, -2.95, -5.15), (u + 0.27, -2.25, -4.8), bone.variant("tooth", tone=1.2, pattern=gum_top),
             name="tooth")
    for k in range(6):
        u = -2.0 + k * 0.8
        vbox(m, (u - 0.27, -3.45, -5.15), (u + 0.27, -2.8, -4.8), bone.variant("tooth", tone=1.5, pattern=gum_bottom),
             name="tooth")
    # wraps: over the brow onto the top of the head, round both cheeks, under the chin
    side = bone.variant("wrap", tone=2.3)
    # (flush on the skin, 4.02 .. 4.6: through a hat layer by a tenth of a pixel, no gap without one)
    vbox(m, (-4.2, 4.02, -5.25), (4.2, 4.6, -1.6), side, name="wrap_top")
    for s in (-1, 1):
        vbox(m, S(s, (4.02, -3.2, -5.25)), S(s, (4.6, 3.9, -1.4)), side, name="wrap_side")
    vbox(m, (-3.3, -4.6, -5.25), (3.3, -4.02, -2.6), side, name="wrap_chin")
    return m


def beast_horns():
    """Stage 2: two swept-back horns grown from the temples of the mask, ringed bone darkening to the tips,
    each from a thick boss plate on the side of the mask."""
    m = LookModel("beast_horns")
    bone = Mat("horn", BONE, tone=2.0, noise=0.16, hl=1.3, rim=1.1, ao=0.6,
               pattern=bands(1.1, 0.22, 1), alts=[ramp("c9bfaa", "ada38e", "8b8170", "645b4e")])
    tip = Mat("tip", HORN, tone=1.6, noise=0.12, hl=1.3, rim=0.9)
    for s in (-1, 1):
        vbox(m, S(s, (4.5, 1.2, -4.9)), S(s, (5.2, 4.3, -2.0)), bone.variant("boss", pattern=None, tone=1.8),
             name="boss")
        pts = bez(S(s, (4.6, 3.0, -3.6)), S(s, (7.6, 5.2, -1.6)), S(s, (6.9, 9.4, 5.2)), 7)
        taper(m, pts, (1.9, 1.7, 1.45, 1.2, 0.95, 0.7, 0.45), bone, "horn", tip=tip)
        d = hk.vnorm(pts[-1] - pts[-2])
        rod(m, pts[-1], pts[-1] + d * 0.6, 0.25, tip, name="horn_tip")
    return m


def beast_jaw():
    """Stage 2: the heavier beast jaw slung under the mask: a deep bone mandible running back along both sides of
    the head, four tusks standing up in front of the mask's mouth and a row of lower fangs."""
    m = LookModel("beast_jaw")
    bone = Mat("jaw", BONE, tone=2.0, noise=0.16, hl=1.2, rim=1.2, ao=0.8,
               pattern=ink(rect(1.85, -12.0, 2.65, -4.2), 1), alts=[RED])
    fang = Mat("fang", BONE, tone=1.1, noise=0.12, hl=1.4, rim=0.9)
    void = Mat("void", VOID, tone=2.2, noise=0.1, hl=0.2, rim=0.2, ao=0.0)
    front = poly([(-4.7, -4.3), (4.7, -4.3), (4.9, -5.2), (3.9, -6.6), (1.6, -7.3), (-1.6, -7.3), (-3.9, -6.6),
                  (-4.9, -5.2)])
    B = (-5.0, -7.4, 5.0, -4.2)
    slab(m, front, B, PX, -5.9, -5.2, bone, name="chin")
    slab(m, rect(-3.6, -5.6, 3.6, -4.3), B, PX, -5.2, -4.6, void, name="gullet")
    # mandible bars back along both sides, and the underside
    for s in (-1, 1):
        vbox(m, S(s, (4.6, -6.4, -5.6)), S(s, (5.4, -4.3, -0.8)), bone.variant("side", tone=2.3), name="mandible")
        vbox(m, S(s, (4.7, -4.4, -2.2)), S(s, (5.3, -2.6, -0.9)), bone.variant("side", tone=2.3), name="hinge")
    vbox(m, (-4.0, -7.0, -5.6), (4.0, -6.3, -2.4), bone.variant("under", tone=2.6), name="under")
    # tusks up in front of the mask's mouth, lower fangs along the lip
    for u, h in ((-3.3, 2.2), (-1.4, 1.5), (1.4, 1.5), (3.3, 2.2)):
        taper(m, [(u, -4.5, -5.75), (u * 1.03, -4.5 + h * 0.6, -5.8), (u * 1.05, -4.5 + h, -5.6)], (0.75, 0.5), fang,
              "tusk")
    for k in range(5):
        u = -2.0 + k * 1.0
        vbox(m, (u - 0.25, -4.75, -5.45), (u + 0.25, -4.15, -5.15), fang, name="fang")
    return m


def jaw_remnant():
    """Stages 3, 4 and the release: what is left of the mask, a jaw piece along the LEFT cheek. A broken bone shell
    from the chin up the jawline to a jagged spur on the cheekbone, three teeth standing on its gum line, wrapping
    round onto the side of the head and under the chin; the red stripe still runs across it."""
    m = LookModel("jaw_remnant")
    bone = Mat("bone", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.3, ao=0.7,
               pattern=combine(ink(STRIPE, 1, only_front=False),
                               ink(stroke([(3.3, -0.9), (3.6, -1.9), (3.2, -2.7)], 0.13), 2)),
               alts=[RED, ramp("9a907c", "7c7262", "5c5446")])
    tooth = Mat("tooth", BONE, tone=1.1, noise=0.12, hl=1.4, rim=0.9)
    shape = poly([(0.2, -4.75), (4.75, -4.75), (4.75, -0.3), (4.15, -0.7), (3.95, -1.5), (3.35, -2.1), (2.9, -2.75),
                  (2.2, -2.95), (1.4, -2.9), (0.75, -3.15), (0.45, -3.7), (0.0, -3.9)])
    B = (-0.1, -4.8, 4.8, -0.2)
    slab(m, shape, B, PX, -5.05, -4.05, bone, name="shell")
    slab(m, offset(shape, -0.35), B, PX, -5.25, -5.05, bone.variant("ridge", tone=1.5), name="ridge")
    for u in (1.0, 1.7, 2.4):
        taper(m, [(u, -3.05, -5.0), (u, -2.35, -5.05), (u + 0.05, -1.75, -4.95)], (0.62, 0.42), tooth, "tooth")
    side = bone.variant("side", tone=2.3, pattern=None)
    sf = vf((4.02, 0, 0), ry=-90)       # local u = world w, local w = -(world u - 4.02): thickness outward
    side_shape = poly([(-5.05, -4.75), (-1.6, -4.75), (-2.1, -3.6), (-1.5, -2.7), (-2.6, -1.6), (-3.3, -0.4),
                       (-5.05, -0.3)])
    slab(m, side_shape, (-5.1, -4.8, -1.4, -0.2), PX, -0.58, 0.0, side, sf, "side")
    vbox(m, (0.3, -4.6, -5.05), (4.6, -4.02, -2.8), side, name="under")
    return m


def half_helm():
    """Stage 4: a larger remnant. A half-helm fragment over the LEFT side of the head (forehead to above the left eye,
    over the crown and down the left side) with a broken edge, one horn rising from it, and a thin dark-green tear
    line under the left eye."""
    m = LookModel("half_helm")
    bone = Mat("helm", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.3, ao=0.7,
               pattern=combine(ink(STRIPE, 1, only_front=False),
                               ink(stroke([(1.2, 4.5), (1.6, 3.4), (1.2, 2.6)], 0.13), 2)),
               alts=[RED, ramp("9a907c", "7c7262", "5c5446")])
    tip = Mat("tip", HORN, tone=1.6, noise=0.12, hl=1.3, rim=0.9)
    horn = Mat("horn", BONE, tone=2.0, noise=0.16, hl=1.3, rim=1.1, pattern=bands(1.0, 0.22, 1),
               alts=[ramp("c9bfaa", "ada38e", "8b8170", "645b4e")])
    tear = Mat("tear", GREEN, tone=1.4, noise=0.1, hl=0.4, rim=0.4, ao=0.0)
    front = poly([(0.0, 4.75), (4.75, 4.75), (4.75, 0.55), (3.9, 1.05), (3.2, 0.75), (2.4, 1.35), (1.6, 1.15),
                  (1.05, 2.1), (0.45, 2.3), (0.7, 3.2), (0.15, 3.7)])
    B = (-0.1, 0.4, 4.8, 4.8)
    slab(m, front, B, PX, -5.05, -4.05, bone, name="front")
    slab(m, offset(front, -0.4), B, PX, -5.3, -5.05, bone.variant("ridge", tone=1.5), name="ridge")
    # over the crown: local (u, v) = (world u, world w), thickness up
    top = poly([(0.0, -5.05), (4.95, -5.05), (4.95, 3.6), (3.7, 3.0), (3.1, 3.8), (2.2, 2.4), (1.4, 2.0),
                (0.9, 0.3), (0.3, -0.6), (0.5, -2.6)])
    tf = vf((0, 0, 0), rx=90)           # local (u, v, w) -> world (u, -w, v)
    slab(m, top, (-0.1, -5.1, 5.0, 3.9), PX, -4.6, -4.02, bone.variant("top", tone=1.7), tf, "top")
    # down the left side: local (u, v) = (world w, world v)
    sf = vf((4.02, 0, 0), ry=-90)
    side = poly([(-5.05, 4.95), (3.6, 4.95), (3.0, 3.6), (1.8, 3.2), (0.9, 1.6), (-0.6, 1.9), (-1.6, 0.4),
                 (-3.0, 0.9), (-5.05, 0.55)])
    slab(m, side, (-5.1, 0.3, 3.7, 5.0), PX, -0.58, 0.0, bone.variant("side", tone=2.2, pattern=None), sf, "side")
    # the horn: from the top-left of the helm, up and curving back
    vbox(m, (2.2, 4.5, -3.4), (4.4, 5.2, -1.0), bone.variant("boss", tone=1.7, pattern=None), name="boss")
    pts = bez((3.3, 4.8, -2.3), (4.9, 8.2, -3.4), (3.9, 10.8, 0.6), 6)
    taper(m, pts, (1.7, 1.45, 1.15, 0.85, 0.6, 0.4), horn, "horn", tip=tip)
    # the tear line falling from under the left eye to the jaw remnant, flush on the face (through a hat layer
    # by 0.15, so it reads with or without one)
    vbox(m, (2.8, -1.05, -4.65), (3.25, -1.9, -4.02), tear, name="tear")
    vbox(m, (2.9, -1.9, -4.65), (3.35, -2.6, -4.02), tear, name="tear")
    return m


def res_helm():
    """Resurreccion: the horned half-helm. A bone crown over the whole top and back of the head with a jagged brow
    band across the forehead, the left side plated down to the jaw, a crest of three fins along the top, one great
    horn sweeping up from the left temple and a snapped stub on the right; red markings on the brow."""
    m = LookModel("res_helm")
    marks = union(STRIPE, stroke([(-3.9, 3.9), (-1.0, 3.3)], 0.32))
    bone = Mat("helm", BONE, tone=1.8, noise=0.16, hl=1.3, rim=1.3, ao=0.7,
               pattern=ink(marks, 1, only_front=False), alts=[RED])
    plain = bone.variant("plate", pattern=None, tone=2.1)
    tip = Mat("tip", HORN, tone=1.5, noise=0.12, hl=1.3, rim=0.9)
    horn = Mat("horn", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.1, pattern=bands(1.2, 0.2, 1),
               alts=[ramp("c9bfaa", "ada38e", "8b8170", "645b4e")])
    brow = poly([(-4.95, 4.95), (4.95, 4.95), (4.95, 0.35), (3.7, 0.95), (2.6, 0.55), (1.3, 1.45), (0.0, 0.7),
                 (-1.3, 1.6), (-2.6, 1.35), (-3.7, 2.2), (-4.95, 1.75)])
    B = (-5.0, 0.2, 5.0, 5.0)
    slab(m, brow, B, PX, -5.15, -4.05, bone, name="brow")
    slab(m, offset(brow, -0.45), B, PX, -5.45, -5.15, bone.variant("ridge", tone=1.4), name="ridge")
    vbox(m, (-4.6, 4.02, -5.15), (4.6, 4.6, 4.6), plain, name="crown")
    vbox(m, (-4.6, 0.6, 4.02), (4.6, 4.02, 4.6), plain, name="back")
    # left side plate down to the jaw (jagged), right side short
    sf = vf((4.02, 0, 0), ry=-90)
    side = poly([(-5.15, 4.6), (4.6, 4.6), (5.05, 0.6), (3.2, -0.4), (2.0, 0.6), (0.6, -1.4), (-1.0, -1.0),
                 (-2.2, -2.8), (-3.6, -2.2), (-5.15, -3.2)])
    slab(m, side, (-5.2, -3.3, 5.1, 5.0), PX, -0.58, 0.0, plain, sf, "side")
    sf2 = vf((-4.02, 0, 0), ry=90)      # local (u, v, w) -> world (w, v, -u): thickness toward -u
    side2 = poly([(5.15, 4.6), (-4.6, 4.6), (-5.05, 1.4), (-2.6, 2.4), (-0.4, 1.6), (1.8, 2.6), (5.15, 1.8)])
    slab(m, side2, (-5.1, 1.3, 5.2, 5.0), PX, -0.58, 0.0, plain, sf2, "side")
    # crest: three fins along the top, rising toward the back
    for k, (w0, h) in enumerate(((-3.6, 1.0), (-1.2, 1.7), (1.4, 2.3))):
        vbox(m, (-0.35, 4.6, w0), (0.35, 4.6 + h, w0 + 2.0), bone.variant("crest", tone=1.5, pattern=None), name="crest")
        vbox(m, (-0.35, 4.6 + h, w0 + 1.0), (0.35, 4.6 + h + 0.6, w0 + 2.0), bone.variant("crest", tone=1.5,
                                                                                            pattern=None), name="crest")
    # the great horn on the left, a snapped stub on the right
    vbox(m, (3.0, 3.2, -5.2), (5.4, 5.5, -2.4), plain.variant("boss", tone=1.7), name="boss")
    pts = bez((4.6, 4.4, -3.8), (8.6, 7.0, -5.2), (7.2, 12.8, -1.2), 8)
    taper(m, pts, (2.3, 2.05, 1.8, 1.5, 1.2, 0.9, 0.65, 0.42), horn, "horn", tip=tip)
    d = hk.vnorm(pts[-1] - pts[-2])
    rod(m, pts[-1], pts[-1] + d * 0.7, 0.25, tip, name="horn_tip")
    vbox(m, (-5.4, 3.4, -5.0), (-3.2, 5.3, -2.6), plain.variant("boss", tone=1.7), name="boss")
    taper(m, [(-4.6, 4.4, -3.8), (-6.4, 5.8, -4.3), (-6.9, 7.0, -3.9)], (1.9, 1.6), horn, "stub")
    vbox(m, (-7.55, 6.6, -4.7), (-6.25, 7.2, -3.1), plain.variant("break", tone=3.6), name="break")
    return m


# ============================================================================= BODY (origin = body centre)
# body u -4..4, v -6..6 (v +6 = the neck), w -2..2; jacket 0.25 more. Hips (the sash) at v about -4.


def chain_of_fate():
    """Stage 1: the broken Chain of Fate, a riveted plate in the middle of the chest and four rusted links hanging
    from it, the last one snapped open."""
    m = LookModel("chain_of_fate")
    steel = Mat("steel", STEEL, tone=3.6, noise=0.2, hl=1.4, rim=1.1, pattern=wk.spots(1.4, 0.45, 1), alts=[RUST])
    rivets = union(*[circle(0.62 * math.cos(a), 1.5 + 0.62 * math.sin(a), 0.11) for a in
                     np.linspace(0, 2 * math.pi, 7)[:-1]])
    plate_m = Mat("plate", STEEL, tone=3.8, noise=0.2, hl=1.3, rim=1.1,
                  pattern=combine(ink(rivets, 1), wk.spots(1.1, 0.6, 2)), alts=[ramp("ffffff", "d6dde4", "aab4be"), RUST])
    slab(m, wk.ngon(0, 1.5, 1.4, 6, rot=0), (-1.5, 0.0, 1.5, 3.0), PX, -2.7, -2.3, plate_m, name="plate")
    slab(m, circle(0, 1.5, 0.6), (-0.7, 0.8, 0.7, 2.2), PX, -2.95, -2.7, plate_m, name="boss")
    L, W, t = 2.0, 1.2, 0.34
    link(m, (0, 0.2, -3.0), (0, -1, 0), (0, 0, 1), L, W, t, steel)
    link(m, (0, -1.15, -3.1), (0, -1, -0.05), (1, 0, 0), L, W, t, steel)
    link(m, (0, -2.5, -3.15), (0, -1, 0.0), (0, 0, 1), L, W, t, steel)
    # the snapped last link: three sides and two bent ends
    F0 = VF(wk._basis((0, -1, 0), (1, 0, 0)), (0, -3.85, -3.2))
    hl, hw = L / 2, W / 2
    k = t * 0.55
    vbox(m, (-hw, -hl + k, -t / 2), (-hw + t, hl - k, t / 2), steel, F0, "link")
    vbox(m, (-hw + k, hl - t, -t / 2), (hw - k, hl, t / 2), steel, F0, "link")
    vbox(m, (-hw + k, -hl, -t / 2), (hw - k, -hl + t, t / 2), steel, F0, "link")
    rod(m, (hw - 0.15, -3.85 + hl - 0.15, -3.2), (hw + 0.3, -3.85 + 0.15, -3.4), t, steel)
    rod(m, (hw - 0.15, -3.85 - hl + 0.15, -3.2), (hw + 0.35, -3.85 - 0.5, -2.95), t, steel)
    return m


def spine_row(m, mat, vs, lengths, base_w, w0=2.4, lean=0.6):
    for v, L in zip(vs, lengths):
        taper(m, [(0, v - 0.2, w0), (0, v + L * lean * 0.5, w0 + L * 0.55), (0, v + L * lean, w0 + L)],
              (base_w, base_w * 0.55), mat, "spine")


def back_spines():
    """Stage 2: a short ridge of bone spines down the back, on a narrow strip of vertebra plates."""
    m = LookModel("back_spines")
    bone = Mat("bone", BONE, tone=2.0, noise=0.16, hl=1.3, rim=1.1, ao=0.7)
    for k in range(5):
        v = 4.6 - k * 2.0
        vbox(m, (-0.85, v - 0.8, 2.3), (0.85, v + 0.8, 2.75), bone.variant("plate", tone=2.4), name="plate")
    spine_row(m, bone, (4.6, 2.6, 0.6, -1.4, -3.4), (2.0, 2.9, 3.2, 2.6, 1.8), 0.95, w0=2.6)
    return m


def tail(m, ctrl, n, widths, bone, joint, spur_every=2, spurs=0.0, fin=0.0, tip_len=1.2, blade=False):
    """A segmented bone tail along a quadratic curve: a vertebra block per segment with a darker joint between,
    a dorsal spike on each vertebra, optional paired side spurs, and a spike (or flat blade) at the end."""
    pts = bez(*ctrl, n)
    for k in range(n):
        a, b = pts[k], pts[k + 1]
        d = hk.vnorm(b - a)
        w = widths[k]
        L = float(np.linalg.norm(b - a))
        # vertebra (most of the segment) and the joint (a thinner, darker core reaching across the gap)
        rod(m, a + d * L * 0.12, b - d * L * 0.12, w, bone, side=(1, 0, 0), name="vertebra")
        rod(m, a - d * L * 0.05, a + d * L * 0.2, w * 0.7, joint, side=(1, 0, 0), name="joint")
        mid = (a + b) / 2
        up = hk.vnorm(np.cross(d, (1, 0, 0)))          # dorsal side (up and back of the curve)
        if up[1] < 0:
            up = -up
        if fin > 0:
            h = fin * w
            rod(m, mid - d * L * 0.2 + up * w * 0.4, mid + d * L * 0.05 + up * (w * 0.4 + h), w * 0.35, bone,
                side=(1, 0, 0), name="dorsal")
        if spurs and k % spur_every == 0 and k < n - 2:
            for s in (-1, 1):
                rod(m, mid + np.array((s * w * 0.4, 0, 0)), mid + np.array((s * (w * 0.5 + spurs), 0, 0)) + d * spurs * 0.7,
                    w * 0.3, bone, name="spur")
    end = pts[-1]
    d = hk.vnorm(pts[-1] - pts[-2])
    if blade:
        up = hk.vnorm(np.cross(d, (1, 0, 0)))
        if up[1] < 0:
            up = -up
        shape = poly([(-0.2, -0.3), (1.0, 0.4), (0.6, tip_len * 0.6), (0.0, tip_len), (-0.6, tip_len * 0.6),
                      (-1.0, 0.4), (0.2, -0.3)])
        # the blade lies in the plane of the curve: local u along `up`, v along d
        Rb = np.stack([up, d, np.cross(up, d)], 1)
        slab(m, shape, (-1.1, -0.4, 1.1, tip_len + 0.1), PX, -0.22, 0.22, bone.variant("blade", tone=1.4),
             VF(Rb, end), "blade")
    else:
        taper(m, [end, end + d * tip_len * 0.6, end + d * tip_len], (widths[-1] * 0.8, widths[-1] * 0.45), bone,
              "tail_tip")
    return pts


def beast_tail():
    """Stage 2: a segmented bone tail from the base of the spine, curving down, back and up: chunky vertebrae
    with dark joints between, a dorsal spike on each and side spurs on the thick end."""
    m = LookModel("beast_tail")
    bone = Mat("bone", BONE, tone=2.0, noise=0.16, hl=1.3, rim=1.2, ao=0.6)
    joint = Mat("joint", BONE, tone=5.0, noise=0.12, hl=0.4, rim=0.6, ao=0.3)
    vbox(m, (-1.3, -5.9, 2.2), (1.3, -3.9, 2.85), bone.variant("root", tone=2.4), name="root")
    tail(m, ((0, -5.0, 2.8), (0, -10.0, 8.0), (0, -6.4, 14.2)), 7, (2.0, 1.85, 1.65, 1.45, 1.25, 1.0, 0.8), bone, joint,
         spurs=1.1, fin=0.75, tip_len=1.6)
    return m


def sheath_axis():
    P0 = np.array((4.5, -2.2, -3.4))           # the mouth of the scabbard, just in front of the left hip
    P1 = np.array((4.5, -6.8, 8.6))            # the tip, behind and lower
    d = hk.vnorm(P1 - P0)
    n = hk.vnorm(np.cross((1.0, 0, 0), d))     # the edge side (up, in the plane of the blade)
    if n[1] < 0:
        n = -n
    return P0, P1, d, n


def sheath():
    """Stages 3 and 4: the Sealed Blade's scabbard at the LEFT hip, thrust through the sash edge-up: black lacquer,
    a bone collar at the mouth, two red cord wraps and a red end cap. Drawn alone while the blade is in the hand."""
    m = LookModel("sheath")
    P0, P1, d, n = sheath_axis()
    lacq = Mat("lacq", LACQ, tone=2.2, noise=0.12, hl=1.5, rim=0.8, ao=0.6, streak=0.3)
    red = Mat("red", RED, tone=2.0, noise=0.12, hl=1.2, rim=0.8)
    bone = Mat("bone", BONE, tone=1.9, noise=0.14, hl=1.3, rim=1.0)
    rod(m, P0, P1 - d * 0.8, 0.9, lacq, side=(1, 0, 0), tz=1.3, name="saya")
    rod(m, P1 - d * 0.85, P1, 1.0, red, side=(1, 0, 0), tz=1.4, name="kojiri")
    rod(m, P0 - d * 0.02, P0 + d * 0.65, 1.1, bone, side=(1, 0, 0), tz=1.5, name="koiguchi")
    for t in (2.0, 2.9):
        rod(m, P0 + d * t, P0 + d * (t + 0.4), 1.05, red, side=(1, 0, 0), tz=1.45, name="cord")
    return m


def sheath_hilt():
    """Stages 3 and 4, while the blade is NOT in the hand: the hilt standing out of the scabbard, forward and up.
    The Sealed Blade's own look: a bone guard of two horns curling toward the tip round a red stone, a white-wrapped
    grip with black diamonds, a black fang pommel and a red tassel."""
    m = LookModel("sheath_hilt")
    P0, P1, d, n = sheath_axis()
    bone = Mat("bone", BONE, tone=1.8, noise=0.14, hl=1.3, rim=1.0)
    grip = Mat("grip", BONE, tone=1.6, noise=0.12, hl=1.0, rim=0.8, pattern=bands(0.75, 0.4, 1),
               alts=[ramp("4a4a56", "26262e", "121216")])
    black = Mat("black", LACQ, tone=2.0, noise=0.12, hl=1.3, rim=0.7)
    red = Mat("red", RED, tone=1.8, noise=0.1, hl=1.4, rim=0.8)
    g = P0 - d * 0.05
    rod(m, g, g - d * 0.45, 1.05, bone, side=(1, 0, 0), tz=2.7, name="guard")
    for s in (-1, 1):
        a = g + n * s * 1.15 - d * 0.2
        taper(m, [a, a + n * s * 0.5 + d * 0.5, a + n * s * 0.35 + d * 1.2], (0.55, 0.35), bone, "guard_horn")
        cube(m, g - d * 0.22 + np.array((s * 0.6, 0, 0)), (0.12, 0.32, 0.32), red, name="stone")
    rod(m, g - d * 0.45, g - d * 4.3, 0.85, grip, side=(1, 0, 0), tz=1.05, name="grip")
    rod(m, g - d * 4.3, g - d * 4.85, 1.0, black, side=(1, 0, 0), tz=1.2, name="pommel")
    rod(m, g - d * 4.85, g - d * 5.4, 0.42, bone, side=(1, 0, 0), name="fang")
    knot = g - d * 4.6 - n * 0.7
    cube(m, knot, 0.22, red, name="tassel")
    rod(m, knot, knot + np.array((0.05, -1.5, 0.25)), 0.26, red, name="tassel")
    rod(m, knot + np.array((0.05, -1.5, 0.25)), knot + np.array((0.0, -2.0, 0.45)), 0.38, red, name="tassel")
    return m


def res_ribs():
    """Resurreccion: bone plates over the chest: a sternum bar from the collar down, four pairs of ribs curving
    out from it and a collar plate under the neck."""
    m = LookModel("res_ribs")
    bone = Mat("rib", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.2, ao=0.8)
    vbox(m, (-0.55, -3.6, -2.85), (0.55, 4.8, -2.3), bone.variant("sternum", tone=1.6), name="sternum")
    vbox(m, (-3.2, 4.6, -2.75), (3.2, 5.6, -2.3), bone.variant("collar", tone=1.8), name="collar")
    for k, v in enumerate((3.4, 1.9, 0.4, -1.1)):
        span = 3.9 - k * 0.25
        for s in (-1, 1):
            p0, p1, p2 = (s * 0.5, v, -2.6), (s * span * 0.55, v - 0.55, -2.65), (s * span, v - 1.4, -2.55)
            rod(m, p0, p1, 0.62, bone, side=(0, 1, 0), tz=0.42, ext=0.15, name="rib")
            rod(m, p1, p2, 0.55, bone, side=(0, 1, 0), tz=0.42, ext=0.12, name="rib")
    return m


def res_spine():
    """Resurreccion: the spine ridge, a broad plated strip down the whole back with six swept blade fins, red at
    their roots."""
    m = LookModel("res_spine")
    bone = Mat("bone", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.2, ao=0.7)
    plate = Mat("plate", BONE, tone=2.3, noise=0.16, hl=1.1, rim=1.1, ao=0.7,
                pattern=ink(rect(-0.3, -12, 0.3, 12), 1), alts=[RED])
    for k in range(6):
        v = 5.0 - k * 2.0
        vbox(m, (-1.15, v - 0.85, 2.3), (1.15, v + 0.85, 2.85), plate, name="plate")
    ff = vf((0, 0, 0), ry=-90)          # local (u, v) = (world w, world v), thickness along world u
    for v, L in zip((5.0, 3.0, 1.0, -1.0, -3.0, -5.0), (2.4, 3.8, 4.6, 4.4, 3.5, 2.4)):
        fin = poly([(2.8, v - 0.9), (2.8, v + 0.8), (2.8 + L * 0.6, v + L * 0.75), (2.8 + L, v + L * 0.85),
                    (2.8 + L * 0.7, v + L * 0.35)])
        slab(m, fin, (2.7, v - 1.0, 2.8 + L + 0.1, v + L * 0.9), PX, -0.3, 0.3, bone, ff, "fin")
    return m


def res_tail():
    """Resurreccion: the long bone tail, thicker and twice the reach of the Adjuchas's, a bladed dorsal crest on
    every vertebra, side spurs all along and a flat bone blade at the end."""
    m = LookModel("res_tail")
    bone = Mat("bone", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.2, ao=0.6)
    joint = Mat("joint", RED, tone=3.4, noise=0.12, hl=0.4, rim=0.6, ao=0.3)
    vbox(m, (-1.6, -6.0, 2.2), (1.6, -3.6, 3.0), bone.variant("root", tone=2.3), name="root")
    tail(m, ((0, -5.0, 2.9), (0, -15.0, 9.5), (0, -8.5, 19.0)), 10,
         (2.3, 2.2, 2.05, 1.9, 1.75, 1.55, 1.35, 1.15, 0.95, 0.8), bone, joint, spur_every=2, spurs=1.3, fin=1.0,
         tip_len=2.8, blade=True)
    return m


# ============================================================================= ARMS (origin = arm centre)
# arm u -2..2, v -6..6 (v +6 = the shoulder, -6 = the hand), w -2..2; sleeve 0.25 more. s = +1: the LEFT arm,
# whose outer side is +u; s = -1 the right arm.


def spikes(s):
    """Stage 2: a bone cap over the shoulder and down the outside of the upper arm, three spikes thrust up and
    out from its outer edge."""
    m = LookModel("spikes_" + ("l" if s > 0 else "r"))
    bone = Mat("bone", BONE, tone=2.0, noise=0.16, hl=1.3, rim=1.2, ao=0.7)
    tip = Mat("tip", HORN, tone=1.8, noise=0.12, hl=1.2, rim=0.9)
    vbox(m, S(s, (-2.45, 6.3, -2.45)), S(s, (2.45, 6.8, 2.45)), bone.variant("cap", tone=2.2), name="cap")
    vbox(m, S(s, (2.3, 2.6, -2.45)), S(s, (2.8, 6.8, 2.45)), bone.variant("cap", tone=2.4), name="flank")
    vbox(m, S(s, (-1.0, 3.6, -2.8)), S(s, (2.8, 6.8, -2.3)), bone.variant("cap", tone=2.3), name="front")
    vbox(m, S(s, (-1.0, 3.6, 2.3)), S(s, (2.8, 6.8, 2.8)), bone.variant("cap", tone=2.5), name="back")
    for w, L in ((-1.35, 2.8), (0.0, 3.8), (1.35, 2.8)):
        a = np.array(S(s, (2.0, 6.5, w)))
        taper(m, [a, a + np.array(S(s, (L * 0.45, L * 0.55, w * 0.15))), a + np.array(S(s, (L * 0.7, L, w * 0.3)))],
              (1.0, 0.6), bone, "spike", tip=tip)
    return m


def gauntlet(s):
    """Stage 2: a bone gauntlet over the forearm and hand, ridged at the cuff, a spur at the elbow and three claws
    curving down and forward from the hand."""
    m = LookModel("gauntlet_" + ("l" if s > 0 else "r"))
    # overlapping bone segments: a dark groove every 1.35 pixels down the forearm
    bone = Mat("bone", BONE, tone=2.0, noise=0.16, hl=1.3, rim=1.2, ao=0.7, pattern=wk.stripes(1.35, 0.17, 2.6, "v", 0.3))
    claw = Mat("claw", BONE, tone=1.3, noise=0.12, hl=1.4, rim=0.9)
    tip = Mat("tip", HORN, tone=1.5, noise=0.12, hl=1.2, rim=0.9)
    v0, v1 = -6.3, -0.6
    vbox(m, S(s, (-2.3, v0, -2.75)), S(s, (2.3, v1, -2.3)), bone, name="front")
    vbox(m, S(s, (-2.3, v0, 2.3)), S(s, (2.3, v1, 2.75)), bone.variant("back", tone=2.3), name="back")
    vbox(m, S(s, (2.3, v0, -2.75)), S(s, (2.75, v1, 2.75)), bone.variant("outer", tone=2.2), name="outer")
    vbox(m, S(s, (-2.45, v0, -2.75)), S(s, (-2.3, v1, 2.75)), bone.variant("inner", tone=2.6), name="inner")
    # cuff ridge and a mid ridge
    for va, vb_ in ((-1.2, -0.4), (-3.9, -3.4)):
        vbox(m, S(s, (-2.5, va, -3.0)), S(s, (2.95, vb_, 3.0)), bone.variant("ridge", tone=1.6, pattern=None), name="ridge")
    # knuckle plate under the hand
    vbox(m, S(s, (-2.3, -6.75, -2.75)), S(s, (2.3, -6.3, 2.0)), bone.variant("knuckle", tone=2.4), name="knuckle")
    for u in (-1.3, 0.0, 1.3):
        taper(m, [S(s, (u, -6.5, -2.0)), S(s, (u, -8.6, -2.9)), S(s, (u, -9.9, -2.3)), S(s, (u, -10.5, -1.4))],
              (0.8, 0.6, 0.38), claw, "claw", tip=tip)
    taper(m, [S(s, (1.6, -0.9, 2.5)), S(s, (2.0, 0.6, 3.6)), S(s, (2.0, 1.6, 4.4))], (0.8, 0.45), bone, "spur")
    return m


def res_pauldron(s):
    """Resurreccion: layered bone shoulder plates over the cap of the shoulder and down the upper arm, a flared
    lower edge and one great hooked horn at the back, with a red line along the plate."""
    m = LookModel("res_pauldron_" + ("l" if s > 0 else "r"))
    bone = Mat("bone", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.2, ao=0.7,
               pattern=ink(mirror_shape(rect(-3, 4.6, 3, 5.0), s), 1, only_front=False), alts=[RED])
    tip = Mat("tip", HORN, tone=1.6, noise=0.12, hl=1.2, rim=0.9)
    vbox(m, S(s, (-2.6, 6.3, -2.75)), S(s, (3.1, 7.1, 2.75)), bone, name="cap")
    vbox(m, S(s, (2.3, 1.8, -2.75)), S(s, (3.1, 7.1, 2.75)), bone, name="flank")
    vbox(m, S(s, (2.9, 0.9, -3.1)), S(s, (3.7, 3.4, 3.1)), bone.variant("flare", tone=1.7), name="flare")
    vbox(m, S(s, (-1.4, 3.0, -3.1)), S(s, (3.1, 7.1, -2.3)), bone.variant("front", tone=2.1), name="front")
    vbox(m, S(s, (-1.4, 3.0, 2.3)), S(s, (3.1, 7.1, 3.1)), bone.variant("rear", tone=2.4), name="rear")
    vbox(m, S(s, (-0.6, 7.0, -2.2)), S(s, (2.6, 7.6, 2.2)), bone.variant("ridge", tone=1.5), name="ridge")
    pts = [S(s, (2.4, 7.2, 1.2)), S(s, (3.6, 9.4, 2.2)), S(s, (3.8, 11.0, 3.6)), S(s, (3.0, 11.8, 5.0))]
    taper(m, pts, (1.4, 1.0, 0.6), bone, "hook", tip=tip)
    taper(m, [S(s, (3.4, 5.0, -1.0)), S(s, (5.0, 6.6, -1.6)), S(s, (5.6, 7.6, -1.2))], (0.8, 0.45), bone, "spike",
          tip=tip)
    return m


def res_blade(s):
    """Resurreccion: bone plates on the forearm and a long curved blade fin along its outer edge, reaching from the
    wrist past the elbow, its edge marked red."""
    m = LookModel("res_blade_" + ("l" if s > 0 else "r"))
    bone = Mat("bone", BONE, tone=2.0, noise=0.16, hl=1.3, rim=1.2, ao=0.7,
               pattern=combine(wk.stripes(1.9, 0.14, 2.6, "v", 0.5), ink(rect(-0.2, -6.2, 0.2, -0.3), 1)), alts=[RED])
    v0, v1 = -6.1, -0.4
    vbox(m, S(s, (-2.3, v0, -2.75)), S(s, (2.3, v1, -2.3)), bone, name="front")
    vbox(m, S(s, (-2.3, v0, 2.3)), S(s, (2.3, v1, 2.75)), bone.variant("back", tone=2.3), name="back")
    vbox(m, S(s, (2.3, v0, -2.75)), S(s, (2.8, v1, 2.75)), bone.variant("outer", tone=2.2), name="outer")
    vbox(m, S(s, (-2.45, v0, -2.75)), S(s, (-2.3, v1, 2.75)), bone.variant("inner", tone=2.6), name="inner")
    vbox(m, S(s, (-2.5, -1.2, -3.0)), S(s, (2.9, -0.3, 3.0)), bone.variant("ridge", tone=1.6, pattern=None), name="ridge")
    edge = stroke([(-1.4, -6.0), (1.6, -4.4), (3.0, -0.6), (3.6, 3.6), (2.4, 5.4)], 0.32)
    fin_m = Mat("fin", BONE, tone=1.5, noise=0.14, hl=1.4, rim=1.1, pattern=None, alts=[RED])
    fin = poly([(-1.8, -6.2), (0.4, -6.0), (1.8, -4.6), (3.1, -0.6), (3.7, 3.4), (2.5, 5.6), (1.6, 1.6),
                (0.4, -1.8), (-1.6, -4.4)])
    if s > 0:
        ff = vf((0, 0, 0), ry=-90)      # local (u, v, w) -> world (-w, v, u): thickness at -w
        wr = (-3.3, -2.8)
    else:
        ff = vf((0, 0, 0), ry=-90)
        wr = (2.8, 3.3)
    fin_m.pattern = wk.local_ink(edge, ff, 1)
    slab(m, fin, (-1.9, -6.3, 3.8, 5.7), PX, wr[0], wr[1], fin_m, ff, "fin")
    return m


# ============================================================================= LEGS (origin = leg centre)
# leg u -2..2, v -6..6 (v +6 = the hip, -6 = the foot), w -2..2; trousers 0.25 more.


def res_shin(s):
    """Resurreccion: a bone greave over the front of the shin with a knee cap and a forward knee spike, a flared
    plate down the outside and a band round the ankle; a red groove down the middle."""
    m = LookModel("res_shin_" + ("l" if s > 0 else "r"))
    bone = Mat("bone", BONE, tone=1.9, noise=0.16, hl=1.3, rim=1.2, ao=0.7,
               pattern=ink(rect(-0.18, -5.2, 0.18, -0.2), 1), alts=[RED])
    tip = Mat("tip", HORN, tone=1.6, noise=0.12, hl=1.2, rim=0.9)
    shin = poly([(-2.1, -5.3), (2.1, -5.3), (2.4, -1.2), (1.7, 0.4), (0.0, 0.9), (-1.7, 0.4), (-2.4, -1.2)])
    slab(m, shin, (-2.5, -5.4, 2.5, 1.0), PX, -2.85, -2.3, bone, name="greave")
    slab(m, ellipse(0, 0.9, 1.7, 1.25), (-1.8, -0.4, 1.8, 2.2), PX, -3.25, -2.85, bone.variant("knee", tone=1.5,
                                                                                                 pattern=None), name="knee")
    taper(m, [(0, 1.3, -3.1), (0, 2.5, -4.4), (0, 3.1, -4.9)], (0.75, 0.45), bone.variant("k", pattern=None), "spike",
          tip=tip)
    plain = bone.variant("plain", pattern=None, tone=2.2)
    vbox(m, S(s, (2.3, -5.4, -2.85)), S(s, (2.85, -0.6, 1.2)), plain, name="flare")
    taper(m, [S(s, (2.6, -1.2, 0.4)), S(s, (3.8, 0.2, 1.4)), S(s, (4.2, 1.0, 2.0))], (0.7, 0.4), plain, "fin", tip=tip)
    # ankle band all round
    vbox(m, (-2.4, -6.0, -2.85), (2.4, -5.3, -2.3), plain, name="band")
    vbox(m, (-2.4, -6.0, 2.3), (2.4, -5.3, 2.7), plain, name="band")
    vbox(m, (2.3, -6.0, -2.85), (2.75, -5.3, 2.7), plain, name="band")
    vbox(m, (-2.75, -6.0, -2.85), (-2.3, -5.3, 2.7), plain, name="band")
    return m


BUILDERS = {
    "mask_full": mask_full,
    "beast_horns": beast_horns,
    "beast_jaw": beast_jaw,
    "jaw_remnant": jaw_remnant,
    "half_helm": half_helm,
    "res_helm": res_helm,
    "chain_of_fate": chain_of_fate,
    "back_spines": back_spines,
    "beast_tail": beast_tail,
    "sheath": sheath,
    "sheath_hilt": sheath_hilt,
    "res_ribs": res_ribs,
    "res_spine": res_spine,
    "res_tail": res_tail,
    "spikes_l": lambda: spikes(1),
    "spikes_r": lambda: spikes(-1),
    "gauntlet_l": lambda: gauntlet(1),
    "gauntlet_r": lambda: gauntlet(-1),
    "res_pauldron_l": lambda: res_pauldron(1),
    "res_pauldron_r": lambda: res_pauldron(-1),
    "res_blade_l": lambda: res_blade(1),
    "res_blade_r": lambda: res_blade(-1),
    "res_shin_l": lambda: res_shin(1),
    "res_shin_r": lambda: res_shin(-1),
}


# ----------------------------------------------------------------------------- validation
def validate(piece_id):
    errs = []
    with open(os.path.join(MODEL_DIR, piece_id + ".json")) as f:
        m = json.load(f)
    tex = np.asarray(Image.open(os.path.join(TEX_DIR, piece_id + ".png")).convert("RGBA"))
    Sx = tex.shape[0] / 16.0
    for i, e in enumerate(m["elements"]):
        for key in ("from", "to"):
            if any(v < hk.MIN_EXTENT or v > hk.MAX_EXTENT for v in e[key]):
                errs.append("element %d %s out of range %s" % (i, key, e[key]))
        if any(a > b for a, b in zip(e["from"], e["to"])):
            errs.append("element %d from > to" % i)
        if not e["faces"]:
            errs.append("element %d has no faces" % i)
        for d, fc in e["faces"].items():
            u0, v0, u1, v1 = fc["uv"]
            if not all(0 <= x <= 16 for x in (u0, v0, u1, v1)):
                errs.append("uv out of range in element %d" % i)
            a = tex[int(round(v0 * Sx)):int(round(v1 * Sx)), int(round(u0 * Sx)):int(round(u1 * Sx)), 3]
            if a.size == 0 or a.min() < 255:
                errs.append("face %s of element %d samples transparent texels" % (d, i))
    return errs, len(m["elements"])


def main(ids):
    ok = True
    for pid in ids:
        mdl = BUILDERS[pid]()
        D = mdl.write()
        errs, n = validate(pid)
        print("%-16s %3d elements  %.2f texels/unit  %s" % (pid, n, D, "OK" if not errs else "ERRORS"))
        for e in errs:
            print("   ", e)
            ok = False
    import preview_looks
    print("preview:", preview_looks.main())
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:] or list(BUILDERS)) else 1)
