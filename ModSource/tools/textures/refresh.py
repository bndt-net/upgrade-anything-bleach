"""Shared helpers for the texture refresh. Read STYLE.md first; this module is its toolbox.

Everything here is deterministic. Surfaces get soft, vanilla-like value steps (a smooth field
quantised onto 4-6 close shades); edges, shapes and outlines stay pixel-crisp. No blur, no
anti-aliasing, no per-pixel random noise. Light comes from the top-left.

    import refresh as R            # after `from pixlib import *` (or art3)

Colour
    soft_ramp(base, n=6)           the default: n close, hue-shifted shades, dark..light
    shade_ramp(base, n)            the same with wide steps (for small parts that need contrast)
    ink(c)                         outline colour for a sprite part: its own darkest, cooler shade
    step(ramp, c, k)               move a colour k shades along the ramp it belongs to
    dark_first(ramp)               flip a light-first ramp (art3 / batch scripts) to dark-first
Soft surfaces
    field(seed) / quantise(...)    smooth seamless value field painted onto chosen ramp shades
    soft_tile(ramp, seed)          a whole tile of soft blotches (stone, dirt, plaster base)
    soft_shade(s, pts, ramp, lo, hi)  one part shaded across its surface from the top-left
    dots(t, ramp, seed, count)     the occasional single-pixel step, kept apart
Block tiles (16x16, every helper wraps so the tile is seamless)
    Tile                           a Sprite whose put/get wrap around the edges
    flat(ramp, i) / bevel_rect     a flat fill / a raised panel with a lit top-left edge
    planks(wood, seed, joints)     streaked boards, dark seams, butt joints with nails
    bark_plates(bark, seed)        plate bark between deep wandering fissures, softly shaded
    rings(wood, bark)              log top: clean growth rings, off-centre pith, a drying check
    leaf_clumps(leaf, seed, layers)  leaves with depth: dark clumps behind, lit clumps in front
    ripples(sand, seed)            soft wind ripples for sand
    stone_cells(...)               distinct stones (cobble, rubble) from a wrapped Voronoi
    ore_chunks(t, pieces, ramp, socket)  chunky readable ore pieces (CHUNKS) set in a dark socket
    cylinder_bands(w)              shade offset per column for round things (cups, jars, hafts)
Item sprites (16x16 or 32x32 on a transparent canvas)
    finish_item(s, *ramps)         one-pixel outline: ink() of the darkest shade of the touching part's ramp
    rim_light(s, shape, ramp)      the single highlight edge on one part
    shade_edge(s, shape, ramp)     the matching shadow edge (bottom-right) on one part
Checks
    audit(path_or_image)           numbers STYLE.md asks for: shades, speckle, seams, pure black
"""
import colorsys
import math
import random

from pixlib import Sprite, C, line_pts, ellipse_set, N4, N8  # noqa: F401

# ---------------------------------------------------------------------------
# colour
WARM_HUE = 50 / 360.0     # highlights lean toward this (sunlit yellow)
COOL_HUE = 235 / 360.0    # shadows lean toward this (sky blue / violet)


def _rgb(c):
    if isinstance(c, str):
        c = C(c)
    return c


def _to_hls(c):
    r, g, b = (v / 255.0 for v in c[:3])
    return colorsys.rgb_to_hls(r, g, b)


def _from_hls(h, l, s, a=255):
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)), a)


def _toward(h, target, amount):
    """Rotate hue h toward target along the short way by at most `amount` (fraction of a turn)."""
    d = (target - h + 0.5) % 1.0 - 0.5
    if abs(d) <= amount:
        return target
    return h + math.copysign(amount, d)


def shade_ramp(base, n=5, dark=0.55, light=0.55, hue=0.035, sat=0.12, at=None):
    """n shades, dark..light, around `base` (hex or RGBA).

    base sits at index `at` (default: the middle). Going darker, lightness drops to
    (1 - dark) of the base at the darkest shade, the hue turns toward blue by up to `hue`
    (fraction of a turn) and saturation rises by `sat`. Going lighter, lightness climbs
    `light` of the way to white, the hue turns toward yellow and saturation falls by sat/2.
    This is the hue shift of STYLE.md section 3; use it instead of plain darken()/mix().
    """
    c = _rgb(base)
    h, l, s = _to_hls(c)
    at = (n - 1) // 2 if at is None else at
    out = []
    for i in range(n):
        if i < at:
            t = (at - i) / float(at)
            ll = l * (1 - dark * t)
            hh = _toward(h, COOL_HUE, hue * t) if s > 0.04 else h
            ss = s + sat * t if s > 0.04 else s + sat * t * 0.5
            if s <= 0.04:          # a true grey: give its shadow a faint cool tint
                hh = COOL_HUE
        elif i > at:
            t = (i - at) / float(n - 1 - at)
            # climb toward white, but never by much more than the dark side drops, so a dark
            # material does not jump straight to near-white
            ll = l + min((1 - l) * light, l * dark * 1.15) * t
            hh = _toward(h, WARM_HUE, hue * t) if s > 0.04 else h
            ss = s - sat * 0.5 * t
        else:
            hh, ll, ss = h, l, s
        out.append(_from_hls(hh, ll, ss, c[3]))
    return out


def soft_ramp(base, n=6, spread=0.30, hue=0.03, sat=0.08, at=None):
    """The default ramp of the revised style (STYLE.md section 3): n close shades, dark..light, in the
    manner of modern vanilla (1.14+) textures. Neighbouring shades differ by a small, even step, so a
    surface quantised onto it reads as a gentle value transition while every pixel stays a hard pixel.
    spread is how far the darkest and lightest shades sit from the base (fraction of its lightness);
    0.25..0.35 for stone, wood and cloth, 0.4..0.5 for metal and glazes that need a bright glint.
    The hue shift of shade_ramp is kept (cooler shadows, warmer lights)."""
    return shade_ramp(base, n, dark=spread, light=spread * 1.1, hue=hue, sat=sat, at=at)


def dark_first(r):
    """art3-style scripts keep ramps light..dark (index 0 = lightest); every helper here wants
    dark..light. dark_first(LIGHT_FIRST_RAMP) flips one without retyping it."""
    return list(reversed(r))


def ink(c, keep=0.38):
    """Outline colour for a part whose shades include c: much darker, cooler, a little more saturated.
    Never pure black. Pass the part's darkest shade (or any of its shades)."""
    c = _rgb(c)
    h, l, s = _to_hls(c)
    hh = _toward(h, COOL_HUE, 0.04) if s > 0.04 else COOL_HUE
    ss = min(0.55, s + 0.15) if s > 0.04 else 0.12
    ll = max(0.06, min(l * keep, 0.20))     # always dark, even next to a white highlight
    return _from_hls(hh, ll, ss, 255)


def step(ramp_, c, k):
    """The shade k steps lighter (k>0) or darker (k<0) than c within ramp_ (clamped).
    c must be in the ramp; otherwise the nearest shade is used."""
    i = _nearest(ramp_, c)
    return ramp_[max(0, min(len(ramp_) - 1, i + k))]


def _nearest(ramp_, c):
    c = _rgb(c)
    return min(range(len(ramp_)), key=lambda i: sum((ramp_[i][j] - c[j]) ** 2 for j in range(3)))


# ---------------------------------------------------------------------------
# block tiles
class Tile(Sprite):
    """A Sprite that wraps: put/get at x=16 land on x=0, so every shape drawn on it tiles."""

    def put(self, x, y, c):
        x, y = int(x) % self.w, int(y) % self.h
        if c is None:
            self.px.pop((x, y), None)
        else:
            self.px[(x, y)] = c

    def get(self, x, y):
        return self.px.get((int(x) % self.w, int(y) % self.h))

    def has(self, x, y):
        return (int(x) % self.w, int(y) % self.h) in self.px


def flat(ramp_, i, n=16):
    t = Tile(n)
    t.rect(0, 0, n - 1, n - 1, ramp_[i])
    return t


def bevel_rect(t, x0, y0, x1, y1, ramp_, face=2, hi=1, lo=1, corner=True):
    """Raised panel from (x0,y0) to (x1,y1) inclusive: face shade, top and left edge `hi` steps
    lighter, bottom and right edge `lo` steps darker. Wraps on a Tile."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t.put(x, y, ramp_[face])
    f = ramp_[min(len(ramp_) - 1, face + hi)]
    d = ramp_[max(0, face - lo)]
    for x in range(x0, x1 + 1):
        t.put(x, y0, f)
        t.put(x, y1, d)
    for y in range(y0, y1 + 1):
        t.put(x0, y, f)
        t.put(x1, y, d)
    if corner:                       # the two mixed corners take the face shade
        t.put(x1, y0, ramp_[face])
        t.put(x0, y1, ramp_[face])


def field(seed, n=16, octaves=((1.0, 8), (0.5, 4)), w=None, h=None):
    """A smooth, seamless value field (dict (x, y) -> 0..1) from periodic value noise. Each octave is
    (weight, cell px); the cell must divide the size. Low frequency only: this is what turns into
    the soft blotches of vanilla stone, dirt and planks once quantised onto a soft_ramp. Values are
    stretched to fill 0..1."""
    w = w or n
    h = h or n
    rng = random.Random(seed)
    out = {(x, y): 0.0 for y in range(h) for x in range(w)}
    for (wt, cell) in octaves:
        gx, gy = max(1, w // cell), max(1, h // cell)
        lat = [[rng.random() for _ in range(gx)] for _ in range(gy)]
        for y in range(h):
            for x in range(w):
                fx, fy = x / float(cell), y / float(cell)
                i0, j0 = int(fx), int(fy)
                tx, ty = fx - i0, fy - j0
                tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
                a = lat[j0 % gy][i0 % gx] + (lat[j0 % gy][(i0 + 1) % gx] - lat[j0 % gy][i0 % gx]) * tx
                b = lat[(j0 + 1) % gy][i0 % gx] + (lat[(j0 + 1) % gy][(i0 + 1) % gx] - lat[(j0 + 1) % gy][i0 % gx]) * tx
                out[(x, y)] += wt * (a + (b - a) * ty)
    lo, hi = min(out.values()), max(out.values())
    return {p: (v - lo) / ((hi - lo) or 1) for p, v in out.items()}


def quantise(t, values, ramp_, shades, weights=None):
    """Paint t from a value dict (x, y) -> number: the lowest values get ramp_[shades[0]], the highest
    ramp_[shades[-1]]. weights (one per shade) set the share of pixels each shade covers, by rank, so
    a tile always uses its whole soft ramp in the proportions you ask for (e.g. (1, 3, 5, 3, 1)).
    Because the field is smooth, neighbouring pixels land on neighbouring shades: soft steps, no
    noise. Returns t."""
    weights = weights or [1] * len(shades)
    order = sorted(values, key=lambda p: (values[p], p[1], p[0]))
    total, acc, k = float(sum(weights)), 0.0, 0
    bounds = []
    for wgt in weights:
        acc += wgt
        bounds.append(acc / total * len(order))
    for i, p in enumerate(order):
        while k < len(bounds) - 1 and i >= bounds[k]:
            k += 1
        t.put(*p, ramp_[shades[k]])
    return t


def soft_tile(ramp_, seed, shades=(1, 2, 3, 4, 5), weights=(1, 3, 5, 3, 1), octaves=((1.0, 8), (0.55, 4)), n=16):
    """A whole tile of soft vanilla-style variation: field() quantised onto `shades` of ramp_.
    The base of stone, dirt, plaster and sand. Returns a Tile."""
    t = Tile(n)
    return quantise(t, field(seed, n, octaves), ramp_, shades, weights)


def dots(t, ramp_, seed, count, k=(-1, 1), n=16, apart=2, where=None):
    """The occasional single-pixel step of vanilla textures: `count` lone pixels, each one shade off
    (k picks lighter or darker at random) from what is under it, kept `apart` px from each other.
    where(x, y) -> bool limits them. Use sparingly: a handful per tile, never a speckle."""
    rng = random.Random(seed)
    taken = set()
    tries = 0
    while count > 0 and tries < 500:
        tries += 1
        x, y = rng.randrange(n), rng.randrange(n)
        if where and not where(x, y):
            continue
        if any(((x + dx) % n, (y + dy) % n) in taken for dx in range(-apart, apart + 1) for dy in range(-apart, apart + 1)):
            continue
        c = t.get(x, y)
        if c is None:
            continue
        t.put(x, y, step(ramp_, c, rng.choice(k)))
        taken.add((x % n, y % n))
        count -= 1
    return t


def soft_shade(s, pts, ramp_, lo, hi, light=(1.0, 1.0), curve=0.0, field_=None, amount=0.0):
    """Shade one item part across its surface in soft steps: pixels nearest the top-left (along
    `light`) get ramp_[hi], the far side ramp_[lo], every shade between used in turn, so the part
    reads as gently lit, not pillow shaded. curve > 0 bends the falloff (a rounded part keeps its
    light longer, then turns quickly). field_ (from field()) times amount adds a soft mottle.
    Returns the set of pixels shaded."""
    pts = set(pts)
    if not pts:
        return pts
    ax, ay = light
    proj = {p: p[0] * ax + p[1] * ay for p in pts}
    a, b = min(proj.values()), max(proj.values())
    span = (b - a) or 1
    for p in pts:
        f = (proj[p] - a) / span
        if curve:
            f = f ** (1 + curve)
        if field_ is not None:
            f += (field_.get((p[0] % 16, p[1] % 16), 0.5) - 0.5) * amount
        f = max(0.0, min(1.0, f))
        k = int(round(hi - f * (hi - lo)))
        s.put(*p, ramp_[max(0, min(len(ramp_) - 1, k))])
    return pts


def planks(wood, seed, joints, face=3, nails=True, n=16):
    """Boards the way modern vanilla draws them: four boards 4 px tall. Rows 0..2 of a board are
    streaked lengthwise (runs of 3..7 px in face-1, face, face+1; the top row leans light, the
    bottom row dark), row 3 is the dark seam. Each board has one butt joint (`joints`, one x per
    board): a dark end line with the next board's lit end grain beside it, and with nails=True a
    nail head two pixels either side. wood is a soft_ramp, dark..light, 6 shades. Returns a Tile."""
    rng = random.Random(seed)
    t = Tile(n)
    for b in range(n // 4):
        y0 = b * 4
        for r, bias in ((0, 1), (1, 0), (2, -1)):
            x = rng.randrange(n)
            done = 0
            while done < n:
                ln = rng.randint(3, 7)
                k = max(face - 1, min(face + 1, face + bias + rng.choice((0, 0, -1, 1))))
                for i in range(min(ln, n - done)):
                    t.put(x + done + i, y0 + r, wood[k])
                done += ln
        for x in range(n):
            t.put(x, y0 + 3, wood[0] if (x * 5 + b * 3) % 11 else wood[1])
        j = joints[b % len(joints)]
        for y in range(y0, y0 + 3):
            t.put(j, y, wood[0])
            t.put(j + 1, y, wood[face + 1] if y < y0 + 2 else wood[face])
        if nails:
            for nx in (j - 2, j + 3):
                t.put(nx, y0 + 1, wood[1])
    return t


def bark_plates(bark_, seed, fissures=(0, 5, 10), wave=1.3, n=16):
    """Plate bark (pine, cedar): deep fissures (bark_[0]) wander down the log; the plates between
    them are shaded softly across their width (lit left column, face, then two darker steps toward
    the next fissure) and each plate breaks twice, the plate below a break lit along its top.
    bark_ is a soft_ramp, dark..light, 6 shades. Returns a Tile."""
    rng = random.Random(seed)
    nf = len(fissures)
    ph = [rng.uniform(0, 2 * math.pi) for _ in range(nf)]
    brk = [sorted((a, (a + rng.randint(6, 9)) % n)) for a in [rng.randrange(n) for _ in range(nf)]]
    t = Tile(n)
    for y in range(n):
        fx = [fissures[i] + int(round(wave * math.sin(2 * math.pi * y / n + ph[i])
                                      + 0.5 * math.sin(4 * math.pi * y / n + 2 * ph[i]))) for i in range(nf)]
        for i in range(nf):
            x0, x1 = fx[i] + 1, fx[(i + 1) % nf] - 1
            if x1 < x0:
                x1 += n
            w = x1 - x0 + 1
            a, b = brk[i]
            for k, x in enumerate(range(x0, x1 + 1)):
                f = k / max(1, w - 1)
                lvl = 4 if k == 0 else 3 if f < 0.45 else 2 if f < 0.8 else 1
                if y in (a, b):
                    lvl = min(5, lvl + 1)
                if (y + 1) % n in (a, b):
                    lvl = 0 if k < w - 1 else 1
                t.put(x, y, bark_[lvl])
            t.put(fx[i], y, bark_[0])
    return t


def rings(wood, bark_, center=(7.0, 8.0), late=(2, 5, 7), heart=3, check=((9, 10), (11, 12)), n=16):
    """Log top: clean growth rings around an off-centre pith. Heartwood (ring <= heart) takes
    wood[3], sapwood wood[4]; the rings listed in `late` are one-pixel latewood lines (wood[2]); the
    pith is wood[1]. A drying check (dark line from check[0] to check[1]) runs out from the pith.
    1 px bark rim (bark_), and the wood under the rim's bottom and right edge one step dark.
    wood and bark_ are soft_ramps, dark..light. Returns a Tile."""
    t = Tile(n)
    cx, cy = center
    for y in range(1, n - 1):
        for x in range(1, n - 1):
            dx, dy = x - cx, y - cy
            r = int(round(max(abs(dx), abs(dy)) * 0.55 + math.hypot(dx, dy) * 0.45))
            lvl = 3 if r <= heart else 4
            if r in late:
                lvl = 2
            if r == 0:
                lvl = 1
            if r >= 7:
                lvl = 3
            t.put(x, y, wood[lvl])
    if check:
        for (x, y) in line_pts(*check[0], *check[1]):
            t.put(x, y, wood[0])
    for i in range(n):
        for (x, y) in ((i, 0), (0, i), (i, n - 1), (n - 1, i)):
            t.put(x, y, bark_[2] if (i * 3) % 5 else bark_[0])
    for i in range(1, n - 1):
        t.put(i, n - 2, wood[1])
        t.put(n - 2, i, wood[1])
    return t


def leaf_clumps(leaf, seed, layers, points=6, n=16):
    """Leaves with depth: clumps drawn back to front. layers = [(centres, radius, (lo, hi)), ...],
    back layer first: big dark clumps behind, small lit ones in front. Every clump is a spiky
    rosette (`points` spikes) shaded softly from leaf[hi] at its top-left to leaf[lo], with a
    shaded under edge that separates it from the clump behind and bright needle tips on its lit
    side. Pixels no clump covers stay transparent (cutout leaves). Returns a Tile."""
    rng = random.Random(seed)
    t = Tile(n)
    top = len(leaf) - 1
    for (centres, rad, (lo, hi)) in layers:
        for (cx, cy) in centres:
            ph = rng.uniform(0, 2 * math.pi)
            pts, tips = set(), set()
            for y in range(-6, 7):
                for x in range(-6, 7):
                    sp = math.cos(points * math.atan2(y, x) + ph)
                    rr = rad + 1.3 * sp
                    d = math.hypot(x, y)
                    if d <= rr:
                        pts.add((cx + x, cy + y))
                        if sp > 0.7 and d > rr - 1.0 and x + y < 0:
                            tips.add((cx + x, cy + y))
            soft_shade(t, pts, leaf, lo, hi)
            for (x, y) in pts:
                if (x + 1, y + 1) not in pts and (x, y + 1) not in pts:
                    t.put(x, y, leaf[max(0, lo - 1)])
            for p in tips:
                t.put(*p, leaf[min(top, hi + 1)])
    return t


def ripples(sand, seed, waves=3, shades=None, weights=(1, 3, 4, 4, 3, 1), warp=1.4, mottle=0.8, n=16):
    """Wind-rippled sand: `waves` soft ripples across the tile (a sine in y, bent by a sine in x),
    mixed with a soft field so crests and troughs vary, quantised onto the sand soft_ramp. Reads as
    sand at a glance, with no single-pixel speckle. Returns a Tile."""
    f = field(seed, n, ((1.0, 8), (0.5, 4)))
    vals = {}
    for y in range(n):
        for x in range(n):
            bend = warp * math.sin(2 * math.pi * x / n + 0.7) + 0.35 * warp * math.sin(4 * math.pi * x / n + 2.1)
            vals[(x, y)] = math.sin(2 * math.pi * waves * (y + bend) / n) * 0.75 + (f[(x, y)] - 0.5) * mottle
    t = Tile(n)
    return quantise(t, vals, sand, shades or tuple(range(len(sand))), weights)


def _wrapped_voronoi(sites, n):
    """-> (owner grid, second-distance-minus-first grid) with wrap-around distance."""
    own = [[0] * n for _ in range(n)]
    gap = [[0.0] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            ds = []
            for k, (sx, sy, sxs, sys_) in enumerate(sites):
                dx = min(abs(x - sx), n - abs(x - sx)) * sxs
                dy = min(abs(y - sy), n - abs(y - sy)) * sys_
                ds.append((math.hypot(dx, dy), k))
            ds.sort()
            own[y][x] = ds[0][1]
            gap[y][x] = ds[1][0] - ds[0][0]
    return own, gap


def stone_cells(ramp_, seed, sites=7, mortar=0, n=16, squash=(1.0, 1.25), face_shades=(2, 3), mortar_w=0.9):
    """Distinct stones packed together (cobble, river stone, rubble, flagstones).
    Every stone gets one face shade, a lit top-left rim and a shaded bottom-right rim;
    the gaps between stones are ramp_[mortar]. squash stretches stones sideways (x, y weights).
    Returns a Tile."""
    rng = random.Random(seed)
    pts = []
    for _ in range(sites):
        pts.append((rng.uniform(0, n), rng.uniform(0, n), squash[0], squash[1]))
    own, gap = _wrapped_voronoi(pts, n)
    t = Tile(n)
    faces = {k: ramp_[rng.choice(face_shades)] for k in range(sites)}
    for y in range(n):
        for x in range(n):
            k = own[y][x]
            if gap[y][x] < mortar_w:
                t.put(x, y, ramp_[mortar])
                continue
            c = faces[k]
            up, left = own[(y - 1) % n][x], own[y][(x - 1) % n]
            down, right = own[(y + 1) % n][x], own[y][(x + 1) % n]
            gu, gl = gap[(y - 1) % n][x], gap[y][(x - 1) % n]
            gd, gr = gap[(y + 1) % n][x], gap[y][(x + 1) % n]
            if up != k or left != k or gu < mortar_w or gl < mortar_w:
                c = step(ramp_, c, +1)
            elif down != k or right != k or gd < mortar_w or gr < mortar_w:
                c = step(ramp_, c, -1)
            t.put(x, y, c)
    return t


CHUNKS = {
    "gem": [".ss.", "sHLs", "sLMDs", ".sDXs", "..ss."],
    "shard": ["..sHs", ".sHLs", "sLMDs", "sMDs.", ".ss.."],
    "nugget": [".sss.", "sHLMs", "sLMDs", ".sDXs", "..ss."],
    "prism": [".sHs", "sHLs", "sLMs", "sMDs", "sDXs", ".ss."],
    "flake": [".sHLs", "sLMDs", ".ssss"],
    "bone": ["ss.....", "sHLs...", "sLMLs..", ".sLMMs.", "..sMMDs", "...sDXs", "....ss."],
    "bone_r": [".....ss", "...sHLs", "..sLMDs", ".sLMDs.", "sLMDs..", "sDXs...", ".ss...."],
}


def ore_chunks(t, pieces, ore_ramp, socket, n=16):
    """Ore the way the 2019 refresh drew it: a few chunky, readable pieces set into the stone, each
    shaded H/L/M/D/X from ore_ramp (dark..light, 5+ shades: X = ore_ramp[0], D = [1], M = [2],
    L = [3], H = [-1]) inside a rim of `socket` (the stone's darkest shade). pieces = [(x, y, rows)]
    with rows from CHUNKS or your own; wraps. Returns t."""
    pal = {"X": ore_ramp[0], "D": ore_ramp[1], "M": ore_ramp[2], "L": ore_ramp[3], "H": ore_ramp[-1], "s": socket}
    for (ox, oy, rows) in pieces:
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == "s":
                    if t.get(ox + i, oy + j) not in [v for k, v in pal.items() if k != "s"]:
                        t.put(ox + i, oy + j, socket)
                elif ch != ".":
                    t.put(ox + i, oy + j, pal[ch])
    return t


def cylinder_bands(width, light=0.3):
    """Shade index offsets across a cylinder `width` px wide, lit from the top-left: a one-pixel
    face edge, a 2 px highlight band at `light` of the width, face, then two shade bands toward the
    right edge. Returns a list of offsets (+1 lighter, 0 face, -1 / -2 darker), one per column.
    Hard bands; this is how cups, jars, scrolls and handles get roundness without pillow shading."""
    out = []
    for i in range(width):
        f = i / max(1, width - 1)
        if i == 0:
            out.append(0)
        elif abs(f - light) <= 1.0 / max(1, width - 1) + 0.01:
            out.append(1)
        elif f > 0.9 or i == width - 1:
            out.append(-2)
        elif f > 0.68:
            out.append(-1)
        else:
            out.append(0)
    return out


def wrap_line(t, pts, c):
    for i in range(len(pts) - 1):
        for (x, y) in line_pts(*pts[i], *pts[i + 1]):
            t.put(x, y, c)


# ---------------------------------------------------------------------------
# item sprites
def rim_light(s, shape, ramp_, k=1):
    """The one highlight edge: pixels of `shape` whose upper or left neighbour is outside the
    shape move k shades lighter within ramp_. Call once per part, before finish_item."""
    shape = set(shape)
    for (x, y) in shape:
        if (x - 1, y) not in shape or (x, y - 1) not in shape:
            c = s.get(x, y)
            if c is not None:
                s.put(x, y, step(ramp_, c, k))


def shade_edge(s, shape, ramp_, k=-1):
    """Pixels of `shape` on its lower or right edge move one shade darker (the side away from
    the light). Together with rim_light this replaces pillow shading."""
    shape = set(shape)
    for (x, y) in shape:
        if (x + 1, y) not in shape or (x, y + 1) not in shape:
            if (x - 1, y) in shape and (x, y - 1) in shape:
                c = s.get(x, y)
                if c is not None:
                    s.put(x, y, step(ramp_, c, k))


def finish_item(s, *ramps, outline_of=None, diag=False):
    """Draw the outline: every empty pixel 4-touching the sprite gets the ink of the part next to
    it. Pass the sprite's ramps (dark..light or light..dark, either works): a neighbour colour found
    in one of them is outlined with ink(that ramp's darkest shade), so one part gets one outline
    colour all the way round, its white highlight included. Colours in no ramp use ink(colour).
    outline_of(colour) overrides both. The outline follows each part's hue: a red tassel gets a dark
    red outline, a steel blade a dark blue-grey one. diag=True also fills diagonal corners (only for
    very thin 1 px shapes)."""
    lut = {}
    for r in ramps:
        dark = min(r, key=lambda c: sum(c[:3]))
        for c in r:
            lut.setdefault(tuple(c[:3]), ink(dark))

    def f(col):
        if outline_of:
            return outline_of(col)
        return lut.get(tuple(col[:3])) or ink(col)
    new = {}
    nb = N8 if diag else N4
    for (x, y), col in list(s.px.items()):
        for dx, dy in nb:
            p = (x + dx, y + dy)
            if p in s.px or not s.inb(*p):
                continue
            oc = f(col)
            if p in new and sum(new[p][:3]) <= sum(oc[:3]):
                continue
            new[p] = oc
    s.px.update(new)
    return set(new)


# ---------------------------------------------------------------------------
# checks
def audit(img):
    """Numbers STYLE.md section 8 asks for. img: a path or a PIL image.
    colours     distinct opaque colours
    speckle     share of opaque pixels that differ from all 4 neighbours; soft blocks <= ~0.15
    seam        mean colour jump across the wrap edges divided by the mean jump inside; ~1 = seamless
    black       pixels darker than #141414 (should be 0 outside deliberate holes)"""
    from PIL import Image
    im = Image.open(img).convert("RGBA") if isinstance(img, str) else img.convert("RGBA")
    w, h = im.size
    px = im.load()
    opaque = [(x, y) for y in range(h) for x in range(w) if px[x, y][3] > 0]
    cols = {px[p][:3] for p in opaque}
    lone = 0
    for (x, y) in opaque:
        c = px[x, y]
        if all(px[(x + dx) % w, (y + dy) % h] != c for dx, dy in N4):
            lone += 1

    def jump(a, b):
        return sum(abs(a[i] - b[i]) for i in range(3))

    # compare the jump across each wrap edge with the typical jump between neighbouring
    # columns (or rows) inside the tile; a ratio well above ~1.6 means a visible seam
    def ratio(edge, inner):
        im_ = (sum(inner) / len(inner)) or 1
        return (sum(edge) / len(edge)) / im_

    col_in = [sum(jump(px[x, y], px[x + 1, y]) for y in range(h)) for x in range(w - 1)]
    row_in = [sum(jump(px[x, y], px[x, y + 1]) for x in range(w)) for y in range(h - 1)]
    col_edge = [sum(jump(px[w - 1, y], px[0, y]) for y in range(h))]
    row_edge = [sum(jump(px[x, h - 1], px[x, 0]) for x in range(w))]
    seam = max(ratio(col_edge, col_in), ratio(row_edge, row_in))
    black = sum(1 for p in opaque if max(px[p][:3]) < 20)
    return {"colours": len(cols), "speckle": round(lone / max(1, len(opaque)), 3),
            "seam": round(seam, 2), "black": black}
