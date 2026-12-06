"""Item textures (32x32) for the Hollow (Arrancar) path (Design/Paths.md, "Hollow (Arrancar)"):

    broken_chain          the Broken Chain: links of a Chain of Fate, the last one snapped and corroding
    bound_mask            the Bound Mask, stages 1-2: the player's own whole mask, bound round with dark cord
    bound_mask_remnant    the same item at stages 3-4 ("Mask Remnant"): the jaw fragment left when the mask broke
    arrancar_zanpakuto    the Sealed Blade: an Arrancar's sealed katana in bone white, black and Cero red

    python ModSource/tools/textures/hollow_path.py      (also writes tools/preview/hollow_path_items.png)

The mask is our own design, not a named character's: angry slanted eye holes, a crest notch, a long row of
interlocking fangs, a red stripe through the left eye and a red fang mark on the right cheek. Crisp pixels,
light from the top left, 1-px dark outline, like the rest of the item sprites.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pixlib import *  # noqa: E402,F401,F403
from projectiles import ab, ab_xy, opaque  # noqa: E402
import refresh as RF  # noqa: E402

# Refresh (STYLE.md): soft ramps (close, even, hue-shifted steps), light-first as the drawing code reads them
BONE = list(reversed(RF.soft_ramp(C("dcd4c2"), 5, 0.30, at=3)))     # hi, mid, shade, deep, crease
SBONE = RF.soft_ramp(C("dcd4c2"), 6, 0.28, at=3)                    # dark-first, for soft_shade
RED = ramp("ff5a46", "e0262a", "a81618", "6a0c0e")                  # Cero red
CORD = ramp("6a5048", "3e2c28", "24181a")                           # dark cord: twist hi, body, shadow
GAP = C("0c0a0c")                                                   # holes in the mask
TOOTH_GAP = C("2a1c1c")
IRON = list(reversed(RF.soft_ramp(C("8a929e"), 5, 0.50)))          # cold grey iron
RUST = list(reversed(RF.soft_ramp(C("86482a"), 3, 0.35)))
SPIRIT = ramp("ffffff", "e6fbff", "b8ecff")                         # pale spirit matter at the break


# ============================================================================= Broken Chain
def broken_chain():
    """Three whole links and a fourth snapped open at the far end. Rust pits the iron more and more toward
    the break; the two torn ends glow faintly with pale spirit matter."""
    s = Sprite(32)
    rng = random.Random(11)
    # links along the diagonal: a = hilt-to-tip axis (bottom-left -> top-right), b = across (negative = lit)
    links = [("ring", -12.5), ("bar", -6.0), ("ring", 0.5), ("bar", 7.0), ("broken", 13.0)]
    iron_px, ends = {}, set()
    for y in range(32):
        for x in range(32):
            a, b = ab(x, y)
            for kind, a0 in links:
                da = a - a0
                if kind == "bar":                        # edge-on link: a flat bar with a lit top edge
                    if abs(da) <= 4.0 and abs(b) <= 1.0:
                        l = 0.6 if b < -0.3 else (-0.2 if b < 0.4 else -0.7)
                        iron_px[(x, y)] = (l, a)
                    continue
                r = math.hypot(da / 4.4, b / 3.3)
                if not 0.52 < r <= 1.0:
                    continue
                ang = math.degrees(math.atan2(b / 3.3, da / 4.4))   # 0 = toward the tip
                if kind == "broken" and abs(ang) < 38:   # the far side of the last link is gone
                    if abs(ang) > 26:
                        ends.add((x, y))                 # torn end
                    else:
                        continue
                l = -b / 3.3 - da / 9.0
                iron_px[(x, y)] = (l, a)
    for (x, y), (l, a) in iron_px.items():
        shade = 0 if l > 0.5 else 1 if l > 0.0 else 2 if l > -0.5 else 3
        # corrosion: rust spreads toward the break, deep pits on the last link
        t = (a + 8.0) / 22.0
        roll = RF.field(11, 32, ((1.0, 8), (0.5, 4)))[(x, y)] * 0.9 + 0.05   # rust grows in soft patches
        if roll < t * 0.55 + (0.12 if l < -0.2 else 0.0):
            c = RUST[min(2, max(0, shade - 1))]
            if roll < t * 0.18:
                c = IRON[4]                              # pit
        else:
            c = IRON[shade]
        s.put(x, y, c)
    # jagged torn ends: one pixel bitten back, one spur out
    for (x, y) in ends:
        s.put(x, y, RUST[2] if (x + y) % 3 else IRON[4])
    RF.finish_item(s, IRON, RUST)
    # spirit matter at the break: bright cores on the torn ends, a soft pale halo, motes drifting off
    tips = [ab_xy(13.0 + 4.4 * math.cos(math.radians(a)), 3.3 * math.sin(math.radians(a))) for a in (-34, 34)]
    for (x, y) in tips:
        s.put(x, y, SPIRIT[0])
        for dx, dy in N4:
            p = (x + dx, y + dy)
            if not s.has(*p) or s.get(*p) not in IRON + RUST:
                s.put(*p, SPIRIT[2])
    for (x, y, c) in [(29, 1, SPIRIT[1]), (30, 4, SPIRIT[2]), (31, 3, SPIRIT[2])]:
        if not s.has(x, y):
            s.put(x, y, c)                                     # opaque motes drifting off
    return s


# ============================================================================= Bound Mask
def mask_hw(y):
    """Half width of the whole mask at row y (2..29): a domed brow, broad cheeks, a pointed chin."""
    table = {2: 5, 3: 7.5, 4: 9, 5: 10, 6: 10.5, 7: 11, 8: 11, 9: 11, 10: 11, 11: 11, 12: 11, 13: 11, 14: 10.5,
             15: 10.5, 16: 10, 17: 10, 18: 9.5, 19: 9, 20: 8.5, 21: 8, 22: 7.5, 23: 7, 24: 6.5, 25: 6, 26: 5,
             27: 4, 28: 3, 29: 2}
    return table.get(y, 0)


def bone_shade(x, y, cx, cy, rx, ry, shape):
    dx, dy = (x - cx) / rx, (y - cy) / ry
    d = -0.62 * dx - 0.55 * dy + 0.35 * max(0.0, 1 - dx * dx - dy * dy) ** 0.5
    lv = 0 if d > 0.42 else 1 if d > -0.12 else 2 if d > -0.55 else 3
    if (x + 1, y) not in shape or (x, y + 1) not in shape:
        lv = max(lv, 2)
    elif ((x - 1, y) not in shape or (x, y - 1) not in shape) and lv < 3:
        lv = min(lv, 1)
    return lv


def bound_mask():
    s = Sprite(32)
    cx = 15.5
    shape = set()
    for y in range(2, 30):
        hw = mask_hw(y)
        for x in range(32):
            if abs(x + 0.5 - (cx + 0.5)) <= hw:
                shape.add((x, y))
    RF.soft_shade(s, shape, SBONE, 1, 5, curve=0.4)
    RF.shade_edge(s, shape, SBONE)
    # a raised crest running down the brow: lit left edge, shaded right
    for y in range(2, 7):
        s.put(15, y, BONE[0])
        s.put(16, y, BONE[3])

    def mirror(pts):
        return pts | {(31 - x, y) for (x, y) in pts}

    # marking 1: a bold Cero-red stripe from the brow through the left eye down to a point on the cheek
    stripe = set()
    for y in range(5, 22):
        w = 2 if y < 18 else 1 if y < 21 else 0
        x0 = 9 - (1 if y >= 15 else 0)
        for x in range(x0, x0 + w + 1):
            stripe.add((x, y))
    # marking 2: a red fang mark curling under the right eye
    fang = {(21, 16), (22, 16), (23, 16), (24, 16), (22, 17), (23, 17), (24, 17), (23, 18), (24, 18), (24, 19)}
    for (x, y) in stripe | fang:
        if (x, y) in shape:
            lv = bone_shade(x, y, cx, 13, 11, 15, shape)
            s.put(x, y, RED[min(3, lv)])
    # brow ridges: a hard shadow line over each eye, slanting down toward the nose (an angry brow)
    for (x, y) in [(6, 9), (7, 9), (8, 10), (9, 10), (10, 11), (11, 11), (12, 12), (13, 12)]:
        s.put(x, y, RED[3] if (x, y) in stripe else BONE[3])
        s.put(31 - x, y, BONE[3])
    # eye holes: slanted, empty and black, lower at the inner corner
    eye = poly_set([(6, 10), (13, 13), (12, 15), (8, 14), (6, 12)])
    for (x, y) in mirror(eye):
        s.put(x, y, GAP)
    # a lit rim under each eye
    for (x, y) in [(8, 15), (9, 15), (10, 15), (11, 16)]:
        s.put(x, y, RED[0] if (x, y) in stripe else BONE[0])
        s.put(31 - x, y, BONE[1])
    # nose: two small slanted slits
    for (x, y) in [(14, 18), (14, 19), (17, 18), (17, 19)]:
        s.put(x, y, BONE[4])
    # mouth: a long row of interlocking fangs between a black upper and lower lip line
    top, bot = 21, 26
    for x in range(8, 24):
        if (x, top) in shape:
            s.put(x, top, TOOTH_GAP)
    for x in range(10, 22):
        if (x, bot) in shape:
            s.put(x, bot, TOOTH_GAP)
    for x in range(9, 23):
        k = (x - 9) % 3
        for y in range(top + 1, bot):
            if (x, y) not in shape:
                continue
            upper = y <= top + (3 if k == 1 else 2)            # upper fangs hang down, centre pixel longest
            lower = y >= bot - (3 if k == 0 else 1)             # lower fangs rise between them
            if k == 2 and y in (top + 1, bot - 1):
                upper = lower = False
            if upper and y <= top + 2:
                s.put(x, y, BONE[0] if y == top + 1 else BONE[1])
            elif upper:
                s.put(x, y, BONE[2])
            elif lower:
                s.put(x, y, BONE[1] if y < bot - 1 else BONE[2])
            else:
                s.put(x, y, TOOTH_GAP)
    # the cord: a wrap round the brow and one round the jaw, knotted at the right side with two loose tails
    brow = [(x, 7 if x < 25 else 8) for x in range(4, 28)]
    for (x, y) in brow:
        s.put(x, y, CORD[0] if x % 2 == 0 else CORD[1])
        s.put(x, y + 1, CORD[1] if x % 2 == 0 else CORD[2])
    jaw = [(x, 27 - (0 if x < 18 else 1)) for x in range(10, 23)]
    for (x, y) in jaw:
        s.put(x, y, CORD[0] if x % 2 else CORD[1])
    # a cord running up the right side, tying the two wraps together, and the knot
    for y in range(9, 27):
        x = 27 if y < 14 else 26 if y < 19 else 25 if y < 22 else 24 if y < 25 else 23
        s.put(x, y, CORD[0] if y % 2 else CORD[1])
    knot = [(26, 13), (27, 13), (28, 13), (26, 14), (27, 14), (28, 14), (27, 12)]
    for (x, y) in knot:
        s.put(x, y, CORD[0] if (x, y) in ((26, 13), (27, 12)) else CORD[1])
    s.put(28, 14, CORD[2])
    # loose tails falling from the knot
    for (x, y) in [(28, 15), (29, 16), (29, 17), (29, 18), (30, 19), (30, 20)]:
        s.put(x, y, CORD[1] if y % 2 else CORD[0])
    for (x, y) in [(27, 15), (27, 16), (28, 17), (28, 18), (28, 19)]:
        s.put(x, y, CORD[1] if y % 2 else CORD[2])
    s.put(30, 21, RED[1])                                      # a frayed red end on the longer tail
    RF.finish_item(s, BONE, SBONE, RED, CORD)
    return s


def bound_mask_remnant():
    """Stages 3-4: the mask broke when the Hollow became an Arrancar; what is left is the lower jaw, the fang
    row and the end of the red fang mark, still bound with the same cord."""
    s = Sprite(32)
    rng = random.Random(7)
    # jaw piece, drawn larger than on the whole mask: a jagged break along the top, cheek points either side
    outline_pts = [(2, 9), (6, 7), (8, 10), (11, 8), (14, 11), (17, 8), (20, 10), (23, 7), (26, 9), (29, 8),
                   (29, 14), (27, 19), (24, 24), (19, 28), (12, 28), (7, 24), (4, 19), (2, 14)]
    shape = poly_set(outline_pts)
    RF.soft_shade(s, shape, SBONE, 1, 5, curve=0.4)
    RF.shade_edge(s, shape, SBONE)
    # the broken top edge: a fresh, lighter fracture face one pixel deep with dark cracks running down
    for x in range(2, 30):
        ys = [y for (xx, y) in shape if xx == x]
        if ys:
            s.put(x, min(ys), BONE[0] if x < 20 else BONE[1])
    for (x0, y0, n) in [(8, 11, 3), (17, 9, 4), (23, 8, 3)]:
        x, y = x0, y0
        for _ in range(n):
            s.put(x, y, BONE[4])
            x += rng.choice((-1, 0, 1))
            y += 1
    # fang row: big interlocking teeth (4 px wide here)
    top, bot = 14, 22
    for x in range(5, 27):
        s.put(x, top, TOOTH_GAP)
    for x in range(7, 25):
        s.put(x, bot, TOOTH_GAP)
    for x in range(6, 26):
        k = (x - 6) % 4
        for y in range(top + 1, bot):
            if (x, y) not in shape:
                continue
            if k == 3:
                s.put(x, y, TOOTH_GAP if y > top + 1 and y < bot - 1 else BONE[3])
                continue
            mid = top + 4 + (1 if k == 1 else 0)           # upper fang tip, lower fang root
            if y < mid:
                s.put(x, y, BONE[0] if (k == 0 and y < mid - 1) else BONE[1] if k == 1 else BONE[2])
            elif y == mid:
                s.put(x, y, TOOTH_GAP)
            else:
                s.put(x, y, BONE[1] if k == 0 else BONE[2])
    # the red fang mark, now on the right of the jaw
    for (x, y) in [(23, 23), (24, 23), (25, 22), (25, 21), (26, 20), (26, 19), (24, 22), (25, 20), (27, 17),
                   (27, 18), (26, 18)]:
        if (x, y) in shape:
            s.put(x, y, RED[1] if y < 21 else RED[2])
    # cord round the chin and the end of the wrap knotted on the left cheek
    for x in range(7, 26):
        y = 25 if 9 <= x <= 22 else 24
        s.put(x, y, CORD[0] if x % 2 else CORD[1])
        s.put(x, y + 1, CORD[2] if x % 2 else CORD[1])
    for (x, y) in [(4, 22), (5, 22), (5, 23), (4, 23), (6, 24), (3, 21)]:
        s.put(x, y, CORD[0] if (x + y) % 2 else CORD[1])
    for (x, y) in [(3, 24), (2, 25), (2, 26), (1, 27), (4, 25), (4, 26), (3, 27), (3, 28)]:
        s.put(x, y, CORD[1] if y % 2 else CORD[0])
    s.put(1, 28, RED[1])
    RF.finish_item(s, BONE, SBONE, RED, CORD)
    return s


# ============================================================================= Sealed Blade
def arrancar_zanpakuto():
    """A katana with a black spine, a bone-white guard of two horns sweeping toward the tip around a red
    stone, a red habaki, a white-wrapped hilt with black diamonds, a fang pommel and a red tassel. Different
    at a glance from the Asauchi (navy wrap, gold oval tsuba) and the sealed Zanpakuto (red wrap, bronze)."""
    s = Sprite(32)
    steel = ramp("f4f7fa", "c8d0d8", "98a2ae", "6c7682")
    black = ramp("4a4a56", "26262e", "121216")

    def f(u, v):
        # blade: v -2 is the black back (spine), v -1 the bright flat, 0 and 1 the edge
        end = {-2: 56, -1: 59, 0: 59, 1: 57}.get(v, -1)
        if 27 <= u <= end:
            if v == -2:
                return black[0] if u % 8 == 4 else black[1]
            if v == -1:
                return C("ffffff") if u >= 46 and u % 6 == 2 else steel[0]
            return steel[1] if v == 0 else steel[2]
        # red habaki
        if 25 <= u <= 26 and -2 <= v <= 1:
            return RED[0] if v <= -2 else RED[1] if v < 1 else RED[2]
        # bone guard: two horns curving forward from a thick centre
        if abs(v) <= 7:
            u0 = 21.5 + 0.11 * v * v
            if u0 <= u <= u0 + (2.6 if abs(v) <= 2 else 2.0 if abs(v) <= 5 else 1.2):
                if abs(v) <= 1 and 22 <= u <= 23:
                    return RED[0] if v < 0 else RED[2]        # the red stone in the centre
                if v < 0:
                    return BONE[0] if u <= u0 + 0.6 else BONE[1]
                return BONE[2] if u <= u0 + 1.2 else BONE[3]
        # hilt: bone-white wrap, black diamonds showing through
        if 9 <= u <= 20 and abs(v) <= 1:
            if v == 0 and u % 4 == 1:
                return black[1]
            if v != 0 and u % 4 == 3:
                return black[2]
            return BONE[0] if v < 0 else BONE[1] if v == 0 else BONE[3]
        # fang pommel: black cap, a short bone point
        if 6 <= u <= 8 and abs(v) <= 1:
            return black[0] if v < 0 else black[1]
        if 4 <= u <= 5 and v == 0 or u == 5 and v == -1:
            return BONE[1]
        return None

    paint_uv(s, f)
    # red tassel cord falling from the pommel
    for (x, y, c) in [(4, 27, 1), (4, 28, 2), (3, 28, 1), (3, 29, 2), (4, 29, 1), (2, 30, 1), (4, 30, 2),
                      (3, 30, 1), (2, 31, 2), (4, 31, 1)]:
        if not s.has(x, y):
            s.put(x, y, RED[c])
    RF.finish_item(s, BONE, RED, steel, black)
    return s


ALL = {
    "broken_chain": broken_chain,
    "bound_mask": bound_mask,
    "bound_mask_remnant": bound_mask_remnant,
    "arrancar_zanpakuto": arrancar_zanpakuto,
}
COMPARE = ["asauchi", "hollow_mask", "quincy_cross"]


def preview(out=None):
    """8x labelled sheet: the four new sprites, then the Asauchi, the Hollow Mask and the Quincy Cross."""
    from PIL import Image, ImageDraw
    names = list(ALL) + COMPARE
    scale, cell, lab, pad = 8, 256, 16, 8
    W = len(names) * (cell + pad) + pad
    H = cell + lab + pad * 2 + 32 + pad
    im = Image.new("RGBA", (W, H), (139, 139, 139, 255))
    d = ImageDraw.Draw(im)
    for k, n in enumerate(names):
        x = pad + k * (cell + pad)
        d.text((x, pad), n, fill=(0, 0, 0, 255))
        spr = Image.open(os.path.join(ITEM_DIR, n + ".png")).convert("RGBA")
        im.alpha_composite(spr.resize((spr.width * scale, spr.height * scale), Image.NEAREST), (x, pad + lab))
        im.alpha_composite(spr, (x, pad * 2 + lab + cell))                # actual inventory size under each
        im.alpha_composite(spr.resize((spr.width // 2, spr.height // 2), Image.NEAREST), (x + 40, pad * 2 + lab + cell))
    out = out or os.path.join(PREVIEW_DIR, "hollow_path_items.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out)
    return out


def main():
    for name, fn in ALL.items():
        fn().save(os.path.join(ITEM_DIR, name + ".png"))
    preview()


if __name__ == "__main__":
    main()
