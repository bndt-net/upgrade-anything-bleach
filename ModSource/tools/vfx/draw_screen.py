"""Draws the edge-of-screen treatment textures of the Bleach VFX lane (VfxScreen).

    python ModSource/tools/vfx/draw_screen.py

Output
  src/main/resources/assets/bleachmod/textures/particle/screen/<name>.png   frames stacked top to bottom, 256 x 144 each
  tools/preview/vfx/screen/<name>.png                                       the frames side by side on a dark ground

The rule these textures exist to keep: the middle of the view stays readable. Every texture is fully transparent inside
the central 60 % of the frame (|x| < 0.6 and |y| < 0.6 in half-screen units); finish() cuts that box out and then
asserts it, so a texture that touches the middle cannot be written. The art is pixel art at vanilla overlay
resolution (256 wide, stretched to the window with nearest filtering): hard edges, alpha in a few steps, ordered
dithering instead of blur. Tintable textures are drawn in greys (the effect's colour multiplies them); "ink" carries
its own black and crimson.

The names and frame counts are read from VfxScreen.java (the look(...) table), so the two cannot disagree.
"""
import math
import os
import random
import re

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
JAVA = os.path.join(ROOT, "src", "main", "java", "com", "bleachmod", "client", "vfx", "VfxScreen.java")
OUT = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod", "textures", "particle", "screen")
PREVIEW = os.path.join(ROOT, "tools", "preview", "vfx", "screen")

W, H = 256, 144
PROTECT = 0.6            # half-extent of the protected box, in half-screen units

YY, XX = np.mgrid[0:H, 0:W]
NX = (XX + 0.5) / W * 2 - 1          # -1 left .. 1 right
NY = (YY + 0.5) / H * 2 - 1          # -1 top .. 1 bottom
BOX = np.maximum(np.abs(NX), np.abs(NY))                 # 0 centre .. 1 border
OUTSIDE = BOX >= PROTECT
# 0 at the edge of the protected box .. 1 at the border
EDGE = np.clip((BOX - PROTECT) / (1 - PROTECT), 0, 1)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0
DITHER = BAYER[YY % 4, XX % 4]


def frames_wanted():
    src = open(JAVA, encoding="utf-8").read()
    return {m.group(1): int(m.group(2)) for m in re.finditer(r'look\("(\w+)", (\d+),', src)}


def steps(a, levels):
    """Alpha in `levels` hard steps, ordered-dithered between them (crisp, never blurred)."""
    return np.clip(np.floor(a * levels + DITHER), 0, levels) / levels


def vnoise(seed, cell, w=W, h=H):
    rnd = np.random.RandomState(seed)
    gw, gh = w // cell + 2, h // cell + 2
    g = rnd.rand(gh, gw).astype(np.float32)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) / cell
    y0, x0 = ys.astype(int), xs.astype(int)
    ty, tx = ys - y0, xs - x0
    ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
    top = g[y0, x0] * (1 - tx) + g[y0, x0 + 1] * tx
    bot = g[y0 + 1, x0] * (1 - tx) + g[y0 + 1, x0 + 1] * tx
    return top * (1 - ty) + bot * ty


def fbm(seed, cells=(32, 16, 8), weights=(0.5, 0.3, 0.2)):
    return sum(wt * vnoise(seed + i * 31, c) for i, (c, wt) in enumerate(zip(cells, weights)))


def rgba(value, alpha):
    """Grey value (0..1) and alpha (0..1) arrays to an RGBA uint8 frame."""
    v = (np.clip(value, 0, 1) * 255).astype(np.uint8)
    a = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return np.dstack([v, v, v, a])


def canvas():
    return Image.new("L", (W, H), 0)


def arr(img):
    return np.asarray(img, np.float32) / 255.0


def border_points(rnd, n, corners=0.5):
    """n points on the frame's border with their inward normals; `corners` of them cluster at the four corners."""
    pts = []
    for i in range(n):
        if rnd.random() < corners:
            cx, cy = rnd.choice(((0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)))
            if rnd.random() < 0.5:
                x, y = abs(cx - rnd.uniform(0, W * 0.16)), cy
            else:
                x, y = cx, abs(cy - rnd.uniform(0, H * 0.22))
        else:
            side = rnd.randrange(4)
            if side == 0:
                x, y = rnd.uniform(0, W - 1), 0
            elif side == 1:
                x, y = rnd.uniform(0, W - 1), H - 1
            elif side == 2:
                x, y = 0, rnd.uniform(0, H - 1)
            else:
                x, y = W - 1, rnd.uniform(0, H - 1)
        pts.append((x, y))
    return pts


def toward_centre(x, y):
    dx, dy = (W / 2 - x) / (W / 2), (H / 2 - y) / (H / 2)
    ln = math.hypot(dx, dy) or 1.0
    return math.atan2(dy / ln * H / W, dx / ln)          # in pixel space


# ------------------------------------------------------------------------------------------------ the treatments


def iris(frames):
    # a glow that lives in the four corners: nothing at all until well outside the protected box (whose corners are at
    # radius 0.85), a tenth at the middle of each edge, full only in the corner itself. No frame, no lip: an outline
    # round the middle of the view reads as a HUD box, not as light.
    d = np.sqrt(NX * NX + NY * NY)                      # 0 centre .. 1.41 corner
    body = np.clip((d - 0.9) / (1.41 - 0.9), 0, 1)
    a = steps(body ** 1.3 * 0.85, 6)
    return [rgba(np.full_like(a, 0.92), a)]


def frost(frames):
    rnd = random.Random(31)
    needles = []
    for (x, y) in border_points(rnd, 46, corners=0.62):
        ang = toward_centre(x, y) + rnd.uniform(-0.5, 0.5)
        ln = rnd.uniform(14, 44)
        needles.append((x, y, ang, ln, rnd.random()))
    haze = fbm(33) * (EDGE ** 1.6)
    out = []
    for f in range(frames):
        grow = (f + 1) / frames
        core, soft = canvas(), canvas()
        dc, ds = ImageDraw.Draw(core), ImageDraw.Draw(soft)
        for (x, y, ang, ln, r) in needles:
            l = ln * min(1.0, grow * (0.75 + 0.5 * r))
            ex, ey = x + math.cos(ang) * l, y + math.sin(ang) * l
            ds.line([(x, y), (ex, ey)], fill=255, width=3)
            dc.line([(x, y), (ex, ey)], fill=255, width=1)
            # side branches at sixty degrees, shorter toward the tip: the feather of a frost crystal
            k = int(l / 5)
            for j in range(1, k + 1):
                t = j / (k + 1)
                bx, by = x + math.cos(ang) * l * t, y + math.sin(ang) * l * t
                bl = (1 - t) * l * 0.38
                for sgn in (-1, 1):
                    a2 = ang + sgn * math.radians(60)
                    dc.line([(bx, by), (bx + math.cos(a2) * bl, by + math.sin(a2) * bl)], fill=255, width=1)
        c, s = arr(core), arr(soft)
        fog = steps(np.clip(haze * 2.2 * grow, 0, 1) * 0.5, 3)
        a = np.maximum(np.maximum(c, s * 0.45), fog)
        v = np.where(c > 0.5, 1.0, 0.82)
        out.append(rgba(v, a))
    return out


def crackle(rnd, n, reach, branch=0.35):
    """Jagged polylines from the border inward, with forks: [(points, depth)]. `reach` in pixels."""
    lines = []
    for (x, y) in border_points(rnd, n, corners=0.55):
        ang = toward_centre(x, y) + rnd.uniform(-0.45, 0.45)
        todo = [(x, y, ang, rnd.uniform(0.55, 1.0) * reach, 0)]
        while todo:
            px, py, a, left, depth = todo.pop()
            pts = [(px, py)]
            while left > 0:
                step = rnd.uniform(3, 7)
                a += rnd.uniform(-0.7, 0.7)
                px, py = px + math.cos(a) * step, py + math.sin(a) * step
                pts.append((px, py))
                left -= step
                if depth < 2 and rnd.random() < branch * 0.3:
                    todo.append((px, py, a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1), left * 0.6, depth + 1))
            lines.append((pts, depth))
    return lines


def grown(pts, grow):
    """The first `grow` (0..1) of a polyline by point count (at least two points)."""
    return pts[:max(2, int(math.ceil(len(pts) * grow)))]


def ink(frames):
    # black ink crackle with a burning red edge (Tensa Zangetsu, Cero Oscuras): own colours
    rnd = random.Random(47)
    lines = crackle(rnd, 34, 46)
    blot = fbm(49, cells=(24, 12, 6)) * (EDGE ** 2.4)        # pools hug the border; only the cracks reach inward
    out = []
    for f in range(frames):
        grow = (f + 1) / frames
        black, red = canvas(), canvas()
        db, dr = ImageDraw.Draw(black), ImageDraw.Draw(red)
        for pts, depth in lines:
            p = grown(pts, grow)
            dr.line(p, fill=255, width=5 - depth)
            db.line(p, fill=255, width=3 - min(depth, 2))
        b, r = arr(black), arr(red)
        pool = (blot * (0.6 + 0.7 * grow) > 0.36).astype(np.float32)
        rim = (blot * (0.6 + 0.7 * grow) > 0.31).astype(np.float32)
        body = np.maximum(b, pool)
        edge = np.maximum(r, rim) * (1 - body)
        frame = np.zeros((H, W, 4), np.uint8)
        frame[..., 0] = np.where(body > 0.5, 10, 224)
        frame[..., 1] = np.where(body > 0.5, 6, 18)
        frame[..., 2] = np.where(body > 0.5, 10, 48)
        frame[..., 3] = (np.clip(np.maximum(body, edge * 0.9), 0, 1) * 255).astype(np.uint8)
        out.append(frame)
    return out


def heat(frames):
    # tongues of flame along the bottom edge, smaller ones hanging from the top corners
    out = []
    base = vnoise(61, 10, W, H * 3)
    fine = vnoise(63, 5, W, H * 3)
    for f in range(frames):
        shift = f * 9
        rows = (YY + shift) % (H * 3)
        n = base[rows, XX] * 0.65 + fine[(YY + shift * 2) % (H * 3), XX] * 0.35
        up = np.clip((NY - (1 - 0.4)) / 0.4, 0, 1)            # 0 at the box edge .. 1 at the bottom border
        side = np.clip((np.abs(NX) - 0.6) / 0.4, 0, 1) * np.clip((NY + 0.2) / 1.2, 0, 1)
        fuel = np.maximum(up, side * 0.9)
        flame = np.clip(fuel * 1.5 - (1 - n) * 0.95, 0, 1)
        a = np.where(flame > 0.42, 1.0, np.where(flame > 0.2, 0.8, np.where(flame > 0.04, 0.5, 0.0)))
        v = np.where(flame > 0.42, 1.0, np.where(flame > 0.2, 0.85, 0.62))
        out.append(rgba(v, a))
    return out


def shimmer(frames):
    # heat with no flame (Zanka no Tachi): thin wavering lines of hot air along the top and bottom, sparks of light
    out = []
    rnd = random.Random(71)
    lines = [(rnd.uniform(0.66, 0.97), rnd.uniform(0.05, 0.11), rnd.uniform(0, 6.28), rnd.choice((-1, 1)),
              rnd.uniform(0.25, 0.7)) for _ in range(11)]
    for f in range(frames):
        a = np.zeros((H, W), np.float32)
        v = np.full((H, W), 0.8, np.float32)
        for (depth, freq, phase, sgn, gap) in lines:
            y = (sgn * depth + 0.035 * np.sin(XX * freq + phase + f * 1.57) * (1.2 - depth)) * (H / 2) + H / 2
            on = (np.abs(YY - y) < 0.8) & (np.sin(XX * 0.11 + phase * 3 + f * 0.9) > gap - 0.6)
            a = np.where(on, np.clip(0.35 + 0.65 * (depth - 0.6) / 0.4, 0, 1), a)
            v = np.where(on & (depth > 0.86), 1.0, v)
        # a glowing seam right at the top and bottom border
        seam = (np.abs(NY) > 0.975)
        a = np.where(seam, 0.9, a)
        v = np.where(seam, 1.0, v)
        out.append(rgba(v, steps(a, 4)))
    return out


def speed(frames):
    out = []
    for f in range(frames):
        rnd = random.Random(83 + f)
        core, soft = canvas(), canvas()
        dc, ds = ImageDraw.Draw(core), ImageDraw.Draw(soft)
        for _ in range(64):
            ang = rnd.uniform(0, math.tau)
            c, s = math.cos(ang), math.sin(ang)
            far = 1.0 / max(abs(c), abs(s))                   # where this ray leaves the frame, in half-screen units
            near = far * rnd.uniform(0.66, 0.9)
            p0 = (W / 2 + c * far * W / 2, H / 2 + s * far * H / 2)
            p1 = (W / 2 + c * near * W / 2, H / 2 + s * near * H / 2)
            if rnd.random() < 0.3:
                ds.line([p0, p1], fill=255, width=3)
            dc.line([p0, p1], fill=255, width=1)
        c, s = arr(core), arr(soft)
        out.append(rgba(np.where(c > 0.5, 1.0, 0.8), np.maximum(c, s * 0.5)))
    return out


def mist(frames):
    n = fbm(91, cells=(40, 20, 10)) * 0.75 + fbm(93, cells=(12, 6, 3)) * 0.25
    out = []
    for f in range(frames):
        grow = (f + 1) / frames
        # it pools in the corners and along the bottom, and thins to nothing a third of the way in: banks of mist
        # with gaps, never a frame round the middle of the view
        low = 0.55 + 0.45 * np.clip(NY * 0.5 + 0.5, 0, 1)
        corner = np.clip((np.sqrt(NX * NX + NY * NY) - 0.8) / 0.6, 0, 1)
        reach = np.maximum(EDGE ** 2.2 * low, corner ** 1.2)
        m = np.clip(n * reach * (1.1 + 1.2 * grow), 0, 1)
        a = np.where(m > 0.62, 0.8, np.where(m > 0.44, 0.52, np.where(m > 0.3, 0.26, 0.0)))
        v = np.where(m > 0.62, 0.78, np.where(m > 0.44, 0.9, 1.0))
        out.append(rgba(v, a))
    return out


def crack(frames):
    rnd = random.Random(101)
    lines = crackle(rnd, 30, 50, branch=0.5)
    out = []
    for f in range(frames):
        grow = (f + 1) / frames
        core, soft = canvas(), canvas()
        dc, ds = ImageDraw.Draw(core), ImageDraw.Draw(soft)
        for pts, depth in lines:
            p = grown(pts, grow)
            ds.line(p, fill=255, width=3 - min(depth, 2))
            dc.line(p, fill=255, width=1)
        c, s = arr(core), arr(soft)
        out.append(rgba(np.where(c > 0.5, 1.0, 0.7), np.maximum(c, s * 0.55)))
    return out


def rays(frames):
    out = []
    for f in range(frames):
        rnd = random.Random(113 + f)
        img = canvas()
        d = ImageDraw.Draw(img)
        for i in range(22):
            ang = (i + rnd.uniform(-0.3, 0.3)) / 22 * math.tau
            c, s = math.cos(ang), math.sin(ang)
            far = 1.05 / max(abs(c), abs(s))
            near = far * rnd.uniform(0.58, 0.8)
            wide = rnd.uniform(0.02, 0.055)
            pts = [(W / 2 + math.cos(ang - wide) * far * W / 2, H / 2 + math.sin(ang - wide) * far * H / 2),
                   (W / 2 + math.cos(ang + wide) * far * W / 2, H / 2 + math.sin(ang + wide) * far * H / 2),
                   (W / 2 + c * near * W / 2, H / 2 + s * near * H / 2)]
            d.polygon(pts, fill=255 if i % 3 else 170)
        r = arr(img)
        out.append(rgba(np.where(r > 0.8, 1.0, 0.84), np.where(r > 0.8, 0.9, np.where(r > 0.3, 0.55, 0.0)) * (0.45 + 0.55 * EDGE)))
    return out


def lightfall(frames):
    # shafts of light coming down from above (the Quincy's light): the top border, a few motes at the sides
    out = []
    for f in range(frames):
        rnd = random.Random(127 + f)
        a = np.zeros((H, W), np.float32)
        v = np.full((H, W), 0.85, np.float32)
        x = 0
        while x < W:
            w = rnd.choice((2, 3, 4, 6, 9))
            depth = rnd.uniform(0.06, 0.2) * H * (1.0 if rnd.random() < 0.75 else 0.4)
            band = (XX >= x) & (XX < x + w)
            shaft = band & (YY < depth)
            fall = np.clip(1 - YY / max(1.0, depth), 0, 1)
            a = np.where(shaft, np.maximum(a, 0.35 + 0.65 * fall), a)
            v = np.where(shaft & (XX == x + w // 2), 1.0, v)
            x += w + rnd.choice((1, 2, 3, 5))
        for _ in range(26):                                   # motes drifting at the two sides
            mx = rnd.choice((rnd.randrange(0, 40), rnd.randrange(W - 40, W)))
            my = rnd.randrange(H)
            a[my, mx] = 1.0
            v[my, mx] = 1.0
        out.append(rgba(v, steps(a, 4)))
    return out


def fangs(frames):
    # a jaw closing on the view: teeth from the top and bottom borders, the big canines near the corners
    rnd = random.Random(139)
    teeth = []
    x = 4
    while x < W - 8:
        centre = abs((x / W) * 2 - 1)
        w = rnd.randint(12, 18) + (8 if centre > 0.62 else 0)
        h = (0.1 + 0.09 * centre + rnd.uniform(0, 0.02)) * H
        teeth.append((x, w, h))
        x += w + rnd.randint(1, 4)
    out = []
    for f in range(frames):
        grow = ((f + 1) / frames) ** 0.8
        lit, shade = canvas(), canvas()
        dl, dsh = ImageDraw.Draw(lit), ImageDraw.Draw(shade)
        for (tx, tw, th) in teeth:
            for top in (True, False):
                hh = th * grow * (1.0 if top else 0.82)
                y0 = 0 if top else H - 1
                tip = (tx + tw * 0.56, hh if top else H - 1 - hh)
                dl.polygon([(tx, y0), (tx + tw, y0), tip], fill=255)
                dsh.polygon([(tx + tw * 0.56, y0), (tx + tw, y0), tip], fill=255)      # the tooth's shadowed side
        l, s = arr(lit), arr(shade)
        out.append(rgba(np.where(s > 0.5, 0.66, 1.0), l))
    return out


def pixels(frames):
    # Bringer Light: the border breaks into flickering blocks
    out = []
    for f in range(frames):
        rnd = np.random.RandomState(151 + f)
        a = np.zeros((H, W), np.float32)
        v = np.full((H, W), 0.85, np.float32)
        for cell in (16, 8, 4):
            gh, gw = H // cell, W // cell
            on = rnd.rand(gh, gw)
            lum = rnd.rand(gh, gw)
            big_on = np.kron(on, np.ones((cell, cell)))[:H, :W]
            big_l = np.kron(lum, np.ones((cell, cell)))[:H, :W]
            # thick at the border, a scatter of single blocks halfway in, none near the middle
            density = EDGE ** 2.6 * (0.8 if cell == 16 else 0.65 if cell == 8 else 0.45)
            hit = big_on < density
            # larger blocks are outlines, the small ones solid
            if cell > 4:
                inner = ((XX % cell) > 0) & ((XX % cell) < cell - 1) & ((YY % cell) > 0) & ((YY % cell) < cell - 1)
                a = np.where(hit & ~inner, 0.9, np.where(hit & inner, np.maximum(a, 0.28 * big_l), a))
            else:
                a = np.where(hit, 0.55 + 0.45 * big_l, a)
            v = np.where(hit & (big_l > 0.7), 1.0, v)
        out.append(rgba(v, a))
    return out


DRAW = {"iris": iris, "frost": frost, "ink": ink, "heat": heat, "shimmer": shimmer, "speed": speed, "mist": mist,
        "crack": crack, "rays": rays, "lightfall": lightfall, "fangs": fangs, "pixels": pixels}
# what each is shown in on the preview sheet (tinted ones are greys in the file)
TINT = {"iris": (111, 200, 255), "frost": (226, 246, 255), "ink": (255, 255, 255), "heat": (255, 122, 26),
        "shimmer": (255, 176, 96), "speed": (191, 233, 255), "mist": (208, 16, 58), "crack": (241, 235, 221),
        "rays": (255, 210, 58), "lightfall": (234, 247, 255), "fangs": (241, 235, 221), "pixels": (92, 255, 138)}


def finish(name, frames):
    """Cuts the protected middle out of every frame, checks it, stacks the frames and writes the texture."""
    done = []
    for fr in frames:
        fr = fr.copy()
        fr[..., 3] = np.where(OUTSIDE, fr[..., 3], 0)
        inside = fr[..., 3][~OUTSIDE]
        assert inside.max() == 0, "%s draws into the protected middle of the screen" % name
        done.append(fr)
    sheet = np.vstack(done)
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(sheet, "RGBA").save(os.path.join(OUT, name + ".png"))
    return done


def preview(name, frames):
    """Frames side by side over a stand-in scene, tinted, with the protected box outlined."""
    tint = np.array(TINT[name], np.float32) / 255.0
    scale = 2
    out = Image.new("RGB", (len(frames) * (W * scale + 6) + 6, H * scale + 12), (14, 14, 18))
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    scene = np.broadcast_to(np.array([0.36, 0.5, 0.68]) * (1 - g) + np.array([0.3, 0.36, 0.24]) * g, (H, W, 3))
    for i, fr in enumerate(frames):
        rgb = fr[..., :3].astype(np.float32) / 255.0 * tint
        a = fr[..., 3:4].astype(np.float32) / 255.0
        comp = scene * (1 - a) + rgb * a
        im = Image.fromarray((np.clip(comp, 0, 1) * 255).astype(np.uint8), "RGB").resize((W * scale, H * scale), Image.NEAREST)
        d = ImageDraw.Draw(im)
        bx, by = W * scale * (1 - PROTECT) / 2, H * scale * (1 - PROTECT) / 2
        d.rectangle([bx, by, W * scale - bx, H * scale - by], outline=(255, 255, 255))
        out.paste(im, (6 + i * (W * scale + 6), 6))
    os.makedirs(PREVIEW, exist_ok=True)
    out.save(os.path.join(PREVIEW, name + ".png"))
    return out


def composite(name, frame_index, scene, tint=None, strength=1.0):
    """One frame of a treatment laid over an RGB float scene of any size (the previewer's screen sheet uses this)."""
    tex = np.asarray(Image.open(os.path.join(OUT, name + ".png")).convert("RGBA"), np.float32) / 255.0
    n = tex.shape[0] // H
    fr = tex[(frame_index % n) * H:(frame_index % n + 1) * H]
    h, w = scene.shape[:2]
    im = Image.fromarray((fr * 255).astype(np.uint8), "RGBA").resize((w, h), Image.NEAREST)
    fr = np.asarray(im, np.float32) / 255.0
    t = np.array(tint if tint is not None else TINT[name], np.float32) / 255.0
    a = fr[..., 3:4] * strength
    return scene * (1 - a) + fr[..., :3] * t * a


def main():
    wanted = frames_wanted()
    missing = set(wanted) - set(DRAW)
    if missing:
        raise SystemExit("VfxScreen names with no drawing here: " + ", ".join(sorted(missing)))
    sheets = []
    for name, count in wanted.items():
        frames = finish(name, DRAW[name](count))
        if len(frames) != count:
            raise SystemExit("%s: drew %d frames, VfxScreen wants %d" % (name, len(frames), count))
        sheets.append(preview(name, frames))
    width = max(s.width for s in sheets)
    allp = Image.new("RGB", (width, sum(s.height for s in sheets)), (14, 14, 18))
    y = 0
    for s in sheets:
        allp.paste(s, (0, y))
        y += s.height
    allp.save(os.path.join(PREVIEW, "all.png"))
    print("%d screen textures, centre %d%% clear in every frame" % (len(sheets), int(PROTECT * 100)))


if __name__ == "__main__":
    main()
