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

N = 16
FRAMES = 16

# warm white, dim..bright: the paper-lit cream of the doors up to pure white
LIGHT = [C("ffeec2"), C("fff6da"), C("fffbec"), C("ffffff")]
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
                k = 3 if v > 0.74 else 2 if v > 0.50 else 1 if v > 0.27 else 0
                if (x, sy) in sparks:
                    k = 3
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
                if a:
                    im.putpixel((x, f * N + y), (255, 255, 255, a))
    return im


def fitting():
    """Black lacquer; rows 0-1 a gold band, a row of gold studs at y 7; tiles sideways."""
    im = Image.new("RGBA", (N, N), LACQUER[1])
    rng = random.Random(907)
    for y in range(N):
        for x in range(N):
            k = 1
            if y in (2, 15):
                k = 0                                   # shadow under the band, and at the foot
            elif (x * 3 + y * 5) % 11 == 0:
                k = 2                                   # faint lacquer glints
            elif rng.random() < 0.06:
                k = 0
            im.putpixel((x, y), LACQUER[k])
    for x in range(N):
        im.putpixel((x, 0), GOLD[2] if x % 4 else GOLD[3])
        im.putpixel((x, 1), GOLD[1] if x % 4 else GOLD[0])
    for x in (3, 11):
        im.putpixel((x, 7), GOLD[2])
        im.putpixel((x + 1, 7), GOLD[1])
        im.putpixel((x, 8), GOLD[1])
        im.putpixel((x + 1, 8), GOLD[0])
    return im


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
