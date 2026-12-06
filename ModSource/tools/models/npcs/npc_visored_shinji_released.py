"""Shinji Hirako with his Hollow mask on (the model his entity draws once he has put it on): the same man, his eyes
turned black with yellow irises, and over his face the long, pharaoh-like white mask: a face plate with deep black
eye holes and a wide grin of teeth, the top drawn up into a tall rounded crown, broad flat flaps down both sides
like a nemes headdress, banded in red, and red lines over the brow and under the eyes. The mask is its own bone
(`mask`, under `head`)."""
from humanoid import npc, NpcModel, Mat, box, d_rows
from npc_visored_shinji import shinji

BONE = Mat("#f2efe6", light="#ffffff", dark="#d2ccbe", edge="#968e7e", style="bone")
RED = "#b42828"
RED_D = "#7c1616"


def d_mask_face(fc):
    """The face plate (drawn at 2x): eye holes, red marks, the grin."""
    w, h = fc.w, fc.h
    cx = w // 2
    # red line down the middle of the brow from the crown to between the eyes
    for y in range(0, 6):
        fc.px(cx - 1, y, RED)
        fc.px(cx, y, RED)
    # eye holes: black, slanting down to the outside, a yellow iris low in each
    for sg in (-1, 1):
        for y in range(6, 9):
            for k in range(4):
                x = cx + sg * (2 + k) - (1 if sg < 0 else 0)
                if y == 8 and k == 3:
                    continue
                fc.px(x, y + (1 if k == 3 else 0), "#0a080c")
        fc.px(cx + sg * 3 - (1 if sg < 0 else 0), 7, "#f0c820", glow=True)
        # red tear lines under each eye
        for y in range(10, 12):
            fc.px(cx + sg * 4 - (1 if sg < 0 else 0), y, RED)
    # the grin: a long dark mouth line, two rows of square teeth
    y0 = h - 7
    gap = "#3a2824"
    for x in range(1, w - 1):
        fc.px(x, y0, "#2a1e1c")
        for y in (y0 + 1, y0 + 2):                       # upper teeth, square, a dark gap every third texel
            fc.px(x, y, gap if x % 3 == 0 else ("#fbf8f0" if y == y0 + 1 else "#e2dccf"))
        fc.px(x, y0 + 3, "#2a1e1c")
        fc.px(x, y0 + 4, gap if (x + 1) % 3 == 0 else "#d8d0c0")    # lower teeth, offset
        fc.px(x, y0 + 5, "#2a1e1c" if 2 <= x < w - 2 else BONE.dark)
    fc.px(0, y0 - 1, "#2a1e1c")
    fc.px(w - 1, y0 - 1, "#2a1e1c")


def d_bands(col, dark, period=3):
    """Decal: horizontal red bands across a flap (the nemes stripes)."""
    def fn(fc):
        for y in range(fc.h):
            if y % period == period - 1:
                for x in range(fc.w):
                    if fc.get(x, y)[3]:
                        fc.px(x, y, col if x % 4 else dark)
    return fn


def mask(m):
    mk = m.bone("mask", "head", (0, 28.0, -5.0))
    plate = box(mk, (-4.45, 23.2, -5.85), (4.45, 32.0, -5.2), BONE, dens=2.0)
    plate.decal("north", d_mask_face)
    plate.decal(("east", "west", "down"), d_rows(BONE.edge, [-1]))
    # the tall rounded crown drawn up over the head
    box(mk, (-4.1, 32.0, -5.7), (4.1, 35.0, -0.6), BONE).decal("north", lambda fc: [fc.px(x, y, RED) for y in range(
        fc.h) for x in (fc.w // 2 - 1, fc.w // 2)])
    box(mk, (-3.7, 32.6, -0.8), (3.7, 34.6, 3.6), BONE)
    box(mk, (-3.2, 35.0, -5.3), (3.2, 36.4, 0.4), BONE)
    box(mk, (-2.2, 36.4, -4.6), (2.2, 37.0, -0.6), BONE)
    # nemes flaps: broad and flat down both sides, past the jaw onto the shoulders, banded in red
    for sg in (-1, 1):
        a, c = sorted((sg * 4.45, sg * 5.25))
        fl = box(mk, (a, 21.6, -5.7), (c, 33.0, 0.8), BONE)
        fl.decal(("east", "west", "north"), d_bands(RED, RED_D, 3))
        a, c = sorted((sg * 3.2, sg * 5.25))
        lp = box(mk, (a, 19.8, -5.6), (c, 21.6, -3.4), BONE)                  # lappet over the collarbone
        lp.decal(("north", "east", "west"), d_rows(RED, [0]))
        a, c = sorted((sg * 4.1, sg * 4.45))
        box(mk, (a, 32.0, -5.7), (c, 33.4, 0.4), BONE)                       # where flap meets crown
    # chin piece under the grin
    box(mk, (-3.2, 22.6, -5.75), (3.2, 23.2, -4.2), BONE)


@npc("visored_shinji_released")
def build():
    m = NpcModel("visored_shinji_released", scale=0.95).build_rig()
    shinji(m, masked=True)
    mask(m)
    m.params["pose"] = {"*": {"body": (6, 0, 0), "head": (4, 0, 0)}}
    return m
