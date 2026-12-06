"""Textures for the opened Senkaimon and the gate's fittings (World lane request, 2026-12-04).

    python tools/textures/senkaimon_gate.py

Writes into assets/bleachmod/textures/block/:

  senkaimon_light.png (+ .mcmeta)   the light behind the doors: warm white, slow shafts rising. Opaque.
  senkaimon_glow.png  (+ .mcmeta)   a veil of brighter shafts drifting sideways in front of the light. Translucent.
  senkaimon_fitting.png             black lacquer with a gold band and studs: pillar boot and collar, lintel band.

The light is nothing like the Nether portal's swirl on purpose: it is the plain bright doorway the anime shows behind
the sliding doors. Both animated sheets tile in every direction and loop exactly (one pixel of travel per frame, 16
frames), so neighbouring gate cells join without a seam. Drawn pixel by pixel, no official artwork.

The older senkaimon_portal.png (tools/textures/blocks.py) is no longer used by any model.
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

N = 16
FRAMES = 16

# warm white, dim..bright: the paper-lit cream of the doors up to pure white
LIGHT = [C("ffe2a8"), C("ffeac0"), C("fff2d6"), C("fff8ea"), C("ffffff")]     # refresh: five close warm steps
LACQUER = [C("0e0e12"), C("17171d"), C("22222a"), C("32323e")]
GOLD = [C("8a6420"), C("d0a040"), C("f4d070"), C("fff0b0")]


def shaft(x, phase):
    """Tileable brightness 0..1 of vertical shafts across x (period 16)."""
    a = 2 * math.pi * x / N
    return 0.5 + 0.30 * math.sin(a * 2 + phase) + 0.20 * math.sin(a * 3 + phase * 1.7 + 1.3)


def light_value(x, y):
    """Brightness 0..1 of the light at a pixel of the base tile (tileable both ways)."""
    b = 2 * math.pi * y / N
    swell = 0.5 + 0.5 * math.sin(b + 2 * math.pi * 2 * x / N)        # soft slanted bands, so the rise is visible
    return 0.62 * shaft(x, 0.4) + 0.38 * swell


def light_sheet():
    """16 frames, the base tile moving up one pixel a frame."""
    rng = random.Random(4212)
    sparks = {(rng.randrange(N), rng.randrange(N)) for _ in range(7)}
    im = Image.new("RGBA", (N, N * FRAMES), (0, 0, 0, 0))
    for f in range(FRAMES):
        for y in range(N):
            for x in range(N):
                sy = (y + f) % N                 # sample lower rows as time passes: the pattern rises
                v = light_value(x, sy)
                k = 4 if v > 0.80 else 3 if v > 0.64 else 2 if v > 0.46 else 1 if v > 0.28 else 0
                if (x, sy) in sparks:
                    k = 4
                im.putpixel((x, f * N + y), LIGHT[k])
    return im


def glow_sheet():
    """16 frames of sparse white shafts with soft alpha, drifting one pixel sideways a frame."""
    im = Image.new("RGBA", (N, N * FRAMES), (0, 0, 0, 0))
    for f in range(FRAMES):
        for y in range(N):
            # shafts are brightest low down, where the light spills over the sill, and thin out toward the lintel
            height = 1.0 - 0.45 * (1 - y / (N - 1))
            for x in range(N):
                sx = (x + f) % N
                v = shaft(sx, 2.1) * height
                a = 150 if v > 0.80 else 96 if v > 0.66 else 48 if v > 0.52 else 0
                if a:                                   # warm at the faint edge of a shaft, white at its core
                    im.putpixel((x, f * N + y), (255, 255, 255, a) if a == 150 else (255, 246, 222, a))
    return im


def fitting():
    """Black lacquer, softly lit from the top-left (no speckle); rows 0-1 a gold band, lit on top and shaded
    below, with a dark seam under it; two domed gold studs at y 7; tiles sideways."""
    lac = R.soft_ramp(C("1c1c24"), 6, 0.55)
    gold = R.soft_ramp(C("d0a040"), 5, 0.50)
    t = R.Tile(N)
    vals = {(x, y): -0.6 * y + 3.0 * R.field(907, N, ((1.0, 8), (0.5, 4)))[(x, y)] for y in range(N) for x in range(N)}
    R.quantise(t, vals, lac, (1, 2, 3), (3, 5, 2))
    for x in range(N):
        t.put(x, 0, gold[4] if x % 4 else gold[3])
        t.put(x, 1, gold[2] if x % 4 else gold[1])
        t.put(x, 2, lac[0])                               # the seam under the band
        t.put(x, 15, lac[0])
    for x in (3, 11):
        t.put(x, 7, gold[4])
        t.put(x + 1, 7, gold[2])
        t.put(x, 8, gold[2])
        t.put(x + 1, 8, gold[0])
        t.put(x + 2, 8, lac[0])                           # each stud's small cast shadow
    return t.image()


def write(name, im, frametime=None):
    path = os.path.join(BLOCK_DIR, name + ".png")
    im.save(path)
    if frametime is not None:
        with open(path + ".mcmeta", "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"animation": {"frametime": frametime, "interpolate": True}}, fh, indent=2)
            fh.write("\n")


def main():
    write("senkaimon_light", light_sheet(), frametime=4)
    write("senkaimon_glow", glow_sheet(), frametime=6)
    write("senkaimon_fitting", fitting())


if __name__ == "__main__":
    main()
