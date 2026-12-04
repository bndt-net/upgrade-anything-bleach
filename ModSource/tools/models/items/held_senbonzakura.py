"""senbonzakura: Byakuya's Shikai "Scatter" - the hilt with its square four-window tsuba and lilac wrap, the
blade breaking up a third of the way along into cherry-blossom petals (a thousand tiny blades). Near the break the
petals still lie along the blade's line, nearly flat to it, like flakes of steel peeling off; further out they turn
and drift apart in a loose spiral that widens toward where the tip would be. 1.0 m incl. the petals.

Animated (texture frames, <id>_fx.png + .mcmeta via soulblade_parts.animate): every petal shimmers - a glint sweeps
across it at its own moment, and its pink steps pale / deep in a wave that runs out along the spiral.

Also the shared petal builder (sakura_petal / petal_mats / petal_spiral, used by the Bankai) and the single-petal
close-up preview:  python held_senbonzakura.py  ->  tools/preview/held/senbonzakura_petal.png"""
import json
import math
import os

import numpy as np

import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from heldkit import F, Frame, Mat

ID = "senbonzakura"
BLADE_LEN = 26.0
STUB = 8.5


# ----------------------------------------------------------------------------- the petal
def petal_mats(emit=0, glow=False):
    """(base, centre, tip, edge): deep pink at the stem, pale centre, pink lobes, bright glint along the rim."""
    k = 0.6 if glow else 1.0
    return (Mat("petal_base", pl.PINK, tone=3.2 * k + 0.4, noise=0.08, hl=0.8, rim=0.3, light=0.3, ao=0.1, emit=emit),
            Mat("petal_mid", pl.PETAL, tone=0.5, noise=0.08, hl=0.4, rim=0.3, light=0.3, ao=0.1, emit=emit),
            Mat("petal_tip", pl.PETAL, tone=2.2 * k + 0.3, noise=0.08, hl=0.8, rim=0.3, light=0.3, ao=0.1, emit=emit),
            Mat("petal_rim", pl.PETAL, tone=0.0, noise=0.0, hl=0.0, rim=0.0, light=0.1, ao=0.0, emit=emit))


def sakura_petal(m, fr, length, width, mats, thick=0.1, curl=9.0, cup=16.0, name="petal"):
    """One cherry-blossom petal in the local XY plane of fr: stem at the origin, the wide notched end at +Y.

    A rounded teardrop: a narrow stem, widening rows, two rounded lobes at the top with the notch between them.
    The rows bend about X (the petal curls along its length) and the lobes turn about Y (cupped across), so the
    outline and the surface both curve. mats = petal_mats(): base row deep pink, centre pale, lobes pink; a thin
    bright strip on one rim is the glint of the tiny blade it really is."""
    n0 = len(m.els)
    _petal_body(m, fr, length, width, mats, thick, curl, cup, name)
    for k, el in enumerate(m.els[n0:]):       # tag the parts for the animation (PETAL_PARTS order)
        el.petal, el.part = name, k


# element order inside one petal, as _petal_body builds it
PETAL_PARTS = ("stem", "lower", "centre", "wing_l", "wing_r", "glint", "top", "lobe_l", "lobe_r")


def _petal_body(m, fr, length, width, mats, thick, curl, cup, name):
    base, mid, tip, edge = mats
    L, W, t = length, width, thick

    def row(f, y0, y1, hw, mat, x0=None):
        a, b = (-hw * W, hw * W) if x0 is None else (x0 * W, hw * W)
        m.box((a, y0 * L, -t / 2), (b, y1 * L, t / 2), mat, f, name)

    # stem and the narrow lower petal (deep pink fading to pale)
    row(fr, 0.00, 0.15, 0.12, base)
    row(fr, 0.13, 0.33, 0.22, base)
    # the pale centre, bent once (curl)
    f2 = fr @ F((0, 0.31 * L, 0), rx=curl)
    row(f2, 0.00, 0.50, 0.27, mid)
    # the sides of the broad part: pink wings turned up about their inner edge (cupped), the outer rim glints
    for s in (-1, 1):
        wf = f2 @ F((s * 0.25 * W, 0, 0), ry=-s * cup)
        if s > 0:
            m.box((0, 0.03 * L, -t / 2), (0.19 * W, 0.46 * L, t / 2), tip, wf, name)
            m.box((0.15 * W, 0.12 * L, -t / 2 - 0.02), (0.195 * W, 0.40 * L, t / 2 + 0.02), edge, wf, name)
        else:
            m.box((-0.19 * W, 0.03 * L, -t / 2), (0, 0.46 * L, t / 2), tip, wf, name)
    # the rounded top, bent again, and the two lobes with the notch between them
    f3 = f2 @ F((0, 0.48 * L, 0), rx=curl)
    row(f3, 0.00, 0.11, 0.38, tip)
    for s in (-1, 1):
        a, b = (0.045, 0.29) if s > 0 else (-0.29, -0.045)
        m.box((a * W, 0.10 * L, -t / 2), (b * W, 0.21 * L, t / 2), tip, f3, name)


def petal_spiral(m, mats, axis_x, y0, y1, n, turns, r0, r1, size, seed, strands=1, size_jit=0.22,
                 tilt=35.0, lean=0.0, wobble=0.3, curve=None):
    """n petals on a drifting helix around the blade axis (x = axis_x(y), z = 8) from y0 to y1.

    Each petal flies along the helix (its stem trailing), tilted about its long axis by a varying amount; sizes vary.
    strands > 1 splits them over evenly spaced helices. lean tips the petals in toward / out from the axis."""
    rng = np.random.default_rng(seed)
    L0, W0 = size
    for i in range(n):
        st = i % strands
        f = (i // strands + 0.5) / max(1, n // strands)
        a = 2 * math.pi * (turns * f + st / strands) + rng.uniform(-0.25, 0.25)
        r = r0 + (r1 - r0) * f + rng.uniform(-wobble, wobble)
        y = y0 + (y1 - y0) * f + rng.uniform(-0.4, 0.4)
        cx = axis_x(y)
        p = np.array([cx + r * math.cos(a), y, 8.0 + r * math.sin(a)])
        # tangent of the helix (direction of flight) and the outward radial
        dy = (y1 - y0) / (2 * math.pi * turns) if turns else 1.0
        tng = hk.vnorm((-r * math.sin(a), dy, r * math.cos(a)))
        rad = np.array([math.cos(a), 0.0, math.sin(a)])
        yv = tng
        zv = hk.vnorm(rad - np.dot(rad, yv) * yv)       # petal face looks outward
        xv = np.cross(yv, zv)
        B = Frame(np.stack([xv, yv, zv], 1), p)
        k = 1.0 + rng.uniform(-size_jit, size_jit)
        B = B @ F(ry=rng.uniform(-tilt, tilt), rx=lean + rng.uniform(-12, 12))
        # centre the petal on p
        B = B @ F((0, -L0 * k / 2, 0))
        sakura_petal(m, B, L0 * k, W0 * k, mats, name="petal_%d" % i)


# ----------------------------------------------------------------------------- animation
# Texture frames through soulblade_parts.animate (a second, animated texture #fx on the petals' faces; the model and
# the static texture stay as they are). Hard steps only: interpolate off, each element is either unchanged or tinted
# by a fixed amount in a frame.
#   glint   a bright flash sweeps across a petal in four steps (left wing -> centre -> top -> right wing and rim),
#           once per cycle, at a different moment for each petal
#   shade   the petal's pink steps pale -> as painted -> deep -> as painted, four frames each
FRAMES, FRAMETIME = 16, 3                      # 16 x 0.15 s = a 2.4 s cycle
GLINT_STEPS = (("wing_l",), ("lower", "centre", "lobe_l"), ("stem", "top", "lobe_r"), ("wing_r", "glint"))
GLINT = ((255, 255, 255), 0.62)
SHADES = (((255, 244, 250), 0.42), None, ((206, 64, 132), 0.34), None)


def petal_effect(glint_phase, shade_phase):
    """effect(frame, el) for soulblade_parts.animate. glint_phase / shade_phase: petal name -> frame offset."""
    def eff(f, el):
        name = getattr(el, "petal", None)
        if name is None:
            return None
        part = PETAL_PARTS[el.part]
        g = (f + glint_phase[name]) % FRAMES
        if g < len(GLINT_STEPS) and part in GLINT_STEPS[g]:
            return ("tint",) + GLINT
        s = SHADES[((f + shade_phase[name]) % FRAMES) // 4]
        return None if s is None else ("tint",) + s
    return eff


def petal_names(m):
    seen = []
    for el in m.els:
        n = getattr(el, "petal", None)
        if n is not None and n not in seen:
            seen.append(n)
    return seen


# ----------------------------------------------------------------------------- the Shikai
def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.LILAC, pl.CLOTH, fitting=pl.BRONZE)
    L = sp.katana(m, mats, blade_len=BLADE_LEN, stub=STUB, curve=0.9, hilt_len=9.4,
                  guard=lambda m_, b, y0, y1: sp.guard_windows(2.5, 0.55)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    pm = petal_mats(emit=6)
    yb = L.BLADE0 + STUB
    rng = np.random.default_rng(4)

    def sori(y):
        return 8.0 - 0.9 * ((y - L.BLADE0) / BLADE_LEN) ** 2

    # 1) at the break: petals still in the blade's plane, overlapping like scales, just lifting off
    for i in range(3):
        y = yb + 0.4 + i * 1.9
        x = sori(y) + rng.uniform(-0.4, 0.4)
        fr = F((x, y, 8.0 + rng.uniform(-0.15, 0.15)), rz=rng.uniform(-14, 14), rx=rng.uniform(-10, 10) + 8 * i)
        fr = fr @ F((0, -0.8, 0))
        sakura_petal(m, fr, 1.9 - 0.05 * i, 1.35, pm, name="petal_s%d" % i)
    # 2) beyond: a widening drifting spiral toward where the tip would be
    petal_spiral(m, pm, sori, yb + 5.6, L.BLADE0 + BLADE_LEN + 2.5, 17, 2.1, 1.2, 4.4, (1.9, 1.35), seed=11,
                 tilt=40.0, wobble=0.7)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.BLADE0 + BLADE_LEN))
    # animation: random glint moments; the pink shade runs as a wave from the break out along the spiral (each petal
    # one frame behind the one before it), which gives the cloud its sense of drift without extra elements
    names = petal_names(m)
    glint = {n: int(rng.integers(0, FRAMES)) for n in names}
    order = ["petal_s%d" % i for i in range(3)] + ["petal_%d" % i for i in range(17)]
    shade = {n: -order.index(n) for n in names}
    sb.animate(m, FRAMES, FRAMETIME, petal_effect(glint, shade))
    return m


# ----------------------------------------------------------------------------- single-petal close-up
def petal_closeup(out=None):
    """Render one petal large (front, three-quarter, edge-on) so the shape can be judged."""
    import heldrender as hr
    from PIL import Image, ImageDraw
    out = out or os.path.join(hk.PREVIEW_DIR, "senbonzakura_petal.png")
    m = hk.HeldModel("senbonzakura_petal", 64)
    sakura_petal(m, F((8.0, 4.0, 8.0)), 8.0, 5.6, petal_mats(), thick=0.45, name="petal")
    tmp = os.path.join(os.environ.get("TEMP", "."), "bleach_petal_preview")
    os.makedirs(tmp, exist_ok=True)
    md, td = hk.MODEL_DIR, hk.TEX_DIR
    m.layout()
    img = m.paint()
    Image.fromarray(img, "RGBA").save(os.path.join(tmp, m.id + ".png"))
    with open(os.path.join(tmp, m.id + "_held.json"), "w") as fh:
        json.dump(m.to_json(), fh)
    hk.MODEL_DIR, hk.TEX_DIR = tmp, tmp
    try:
        md_, tex, quads = hr.load_model(m.id)
    finally:
        hk.MODEL_DIR, hk.TEX_DIR = md, td
    views = [("front", (0.0, 0.0, 0.0)), ("three-quarter", (40.0, -25.0, -15.0)), ("side (curl)", (90.0, 0.0, 0.0))]
    W, H = 420, 460
    sheet = Image.new("RGB", (W * len(views), H + 34), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    d.text((8, 6), "senbonzakura petal (%d elements, same proportions as in the models)" % len(m.els),
           fill=(255, 255, 255), font=hr.font(20))
    for i, (lab, (yaw, pitch, roll)) in enumerate(views):
        pn = hr.panel_close(md_, tex, quads, W=W, H=H, yaw=yaw, pitch=pitch, roll=roll)
        hr.label(pn, lab)
        sheet.paste(pn, (i * W, 34))
    sheet.save(out)
    return out


if __name__ == "__main__":
    print(petal_closeup())
