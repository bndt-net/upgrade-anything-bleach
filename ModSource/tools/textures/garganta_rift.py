"""Textures for the Garganta: a tear in the air, not a pane (World lane request, 2026-12-04).

    python tools/textures/garganta_rift.py

Writes into assets/bleachmod/textures/block/:

  garganta_tear_0.png   48x48: the crack. A thin zigzag of light where the air has split.
  garganta_tear_1.png   48x48: the teeth parting. The same zigzag, pulled a little apart onto black.
  garganta_tear_2.png   48x48: gaping. A tall jagged mouth, pointed at both ends, teeth down both sides, black inside.
  garganta_current.png (+ .mcmeta)  16x16, 16 frames: faint streaks falling away into the dark. Translucent.
  garganta_splinter.png 16x16: a sliver of the broken air that hangs beside the rim.

A tear sheet covers three blocks by three: the rift's three blocks each show one third of its height
(tools/garganta_data.py). Outside the tear the sheet is fully transparent (alpha 0 or 255 only, so it renders as a
cutout); the rim is the teal of a Hollow's Reishi over the purple of Hueco Mundo (Design/VFX.md). Drawn pixel by pixel,
no official artwork. The older garganta_portal.png (tools/textures/blocks.py) is no longer used by any model.

`void_mask(stage)` is also imported by tools/garganta_data.py, which fits the model's inner pieces to the shape.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image  # noqa: E402
from pixlib import BLOCK_DIR, C  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refresh as R  # noqa: E402

SIZE = 48                 # three blocks
CX = SIZE / 2.0
TOOTH = 8                 # one tooth every 8 px down each side, the two sides half a tooth apart
N = 16
FRAMES = 16

# (half-width at the middle, tooth length, how fast the teeth shrink toward the points) per stage
STAGES = [
    (3.3, 5.0, 1.0),      # crack: the two rows of teeth still meshed, a 1-2 px seam between them
    (6.6, 5.0, 0.75),     # parting
    (16.5, 6.0, 0.5),     # gaping
]

BLACK = C("050308")
RIM = [C("c8fff6"), C("2fd6c8")]           # the lit edge of the torn air
INNER = [C("14585c"), C("4a2390")]         # just inside it: teal on one side's teeth, purple on the other's
DEEP = C("1a0f2e")
FRINGE = C("7a3bd1")                       # frayed air just outside the tear
# Refresh (STYLE.md): the rim steps softly from the lit teal edge into the void (teal on the lit left teeth, purple
# on the shaded right teeth), then black; the fringe is a crisp line, lit on the left, shaded on the right.
TEAL = R.soft_ramp(C("2fd6c8"), 5, 0.55)
PURP = R.soft_ramp(C("5a2aa8"), 5, 0.55)


def tri(y, phase):
    """0..1 triangle wave down the tear: 1 at a tooth's tip."""
    return 1.0 - abs(((y + 0.5 + phase) % TOOTH) / (TOOTH / 2.0) - 1.0)


def edges(stage, y):
    """Left and right edge of the void on pixel row y (void where left < x + 0.5 < right)."""
    half, tooth, power = STAGES[stage]
    env = math.sin(math.pi * (y + 0.5) / SIZE) ** 0.75
    bite = tooth * env ** power
    left = CX - half * env + bite * tri(y, 0)
    right = CX + half * env - bite * tri(y, TOOTH / 2.0)
    return left, right


def void_mask(stage):
    """rows[y][x] True where the sheet shows the inside of the tear."""
    rows = []
    for y in range(SIZE):
        left, right = edges(stage, y)
        rows.append([left < x + 0.5 < right for x in range(SIZE)])
    return rows


def depth_map(mask):
    """Steps from each void pixel to the nearest pixel outside the tear (1 = on the rim)."""
    depth = [[0] * SIZE for _ in range(SIZE)]
    frontier = []
    for y in range(SIZE):
        for x in range(SIZE):
            if mask[y][x] and any(not (0 <= x + dx < SIZE and 0 <= y + dy < SIZE and mask[y + dy][x + dx])
                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                depth[y][x] = 1
                frontier.append((x, y))
    d = 1
    while frontier:
        d += 1
        nxt = []
        for x, y in frontier:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < SIZE and 0 <= ny < SIZE and mask[ny][nx] and depth[ny][nx] == 0:
                    depth[ny][nx] = d
                    nxt.append((nx, ny))
        frontier = nxt
    return depth


def tear_sheet(stage):
    mask = void_mask(stage)
    depth = depth_map(mask)
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for y in range(SIZE):
        for x in range(SIZE):
            d = depth[y][x]
            if d == 0:
                continue
            lit = x < CX
            rp = TEAL if lit else PURP
            if d == 1:
                c = RIM[0] if lit else TEAL[2]
            elif d == 2:
                c = rp[3] if lit else rp[2]
            elif d == 3:
                c = rp[1]
            elif d == 4:
                c = DEEP
            else:
                c = BLACK
            im.putpixel((x, y), c)
    # frayed air: a crisp line just outside the rim, light purple on the lit side, deep on the other
    for y in range(SIZE):
        for x in range(SIZE):
            if mask[y][x]:
                continue
            if any(0 <= x + dx < SIZE and mask[y][x + dx] for dx in (-1, 1)):
                im.putpixel((x, y), FRINGE if x < CX else PURP[1])
    return im


def current_sheet():
    """Streaks falling into the dark: each a bright head with a fading tail, one or two pixels a frame."""
    rng = random.Random(6160)
    streaks = []
    for x in rng.sample(range(N), 7):
        streaks.append((x, rng.randrange(N), rng.choice((1, 1, 2)), rng.randrange(3, 6), rng.choice(("2fd6c8", "7a3bd1", "7a3bd1"))))
    im = Image.new("RGBA", (N, N * FRAMES), (0, 0, 0, 0))
    for f in range(FRAMES):
        for x, y0, speed, length, colour in streaks:
            head = (y0 + f * speed) % N
            rp = R.soft_ramp(C(colour), 5, 0.5)
            for i in range(length):
                a = (200, 150, 110, 80, 56)[i]          # the current stays see-through; each step one shade darker
                r, g, b, _ = rp[4 - i]
                im.putpixel((x, f * N + (head - i) % N), (r, g, b, a))
    return im


def splinter():
    """A sliver of broken air: dark violet glass shaded softly from the top-left, two crisp fracture lines with a
    teal lit lip, a lit top and left edge and a shaded bottom and right edge."""
    glass = R.soft_ramp(C("1c1034"), 6, 0.55)
    t = R.Tile(N)
    vals = {(x, y): -(x + y) + 4.0 * R.field(61)[(x, y)] for y in range(N) for x in range(N)}
    R.quantise(t, vals, glass, (1, 2, 3, 4), (2, 4, 4, 2))
    for (x0, y0, x1, y1) in ((3, 15, 12, 2), (9, 15, 15, 7)):
        for (x, y) in R.line_pts(x0, y0, x1, y1):
            t.put(x, y, glass[0])
            t.put(x + 1, y, C("2fd6c8") if (x + y) % 4 else C("c8fff6"))
    for i in range(N):
        t.put(i, 0, C("2fd6c8") if i % 5 else C("c8fff6"))
        t.put(0, i, C("2fd6c8") if i % 6 else C("c8fff6"))
        t.put(i, N - 1, glass[0])
        t.put(N - 1, i, glass[0])
    return t.image()


def main():
    for stage in range(len(STAGES)):
        tear_sheet(stage).save(os.path.join(BLOCK_DIR, f"garganta_tear_{stage}.png"))
    path = os.path.join(BLOCK_DIR, "garganta_current.png")
    current_sheet().save(path)
    with open(path + ".mcmeta", "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"animation": {"frametime": 2, "interpolate": False}}, fh, indent=2)
        fh.write("\n")
    splinter().save(os.path.join(BLOCK_DIR, "garganta_splinter.png"))


if __name__ == "__main__":
    main()
