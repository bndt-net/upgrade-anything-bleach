"""Shared pieces of the five Royal Guard (Squad Zero) NPCs: their white haori with the Royal Guard mark on the back
(kept simple: a bold ring standing for the zero) and the captain's patterned hem, the hard-edged palette, and
small helpers (bead strings, single-tooth geta). Looks checked against the Bleach Wiki appearance notes
(Research/ResearchLibrary.md); everything is drawn by script.
"""
import math

from geo import mix
from humanoid import Mat, haori, box, d_kanji

# the Royal Guard mark on the haori back: a bold ring (the zero) over a short bar
ZERO = [".###.", "#...#", "#...#", "#...#", ".###.", "", "#####"]

WHITE = Mat("#ecebe6", light="#fbfbf8", dark="#c8c6c0", edge="#9a9892", style="cloth")
BLACK = Mat("#24232a", light="#3c3b46", dark="#16151a", edge="#0a090e", style="cloth")
UNDER = Mat("#eae8e2", light="#fbfbf7", dark="#c6c4be", edge="#98968f", style="cloth")
GOLD = Mat("#e0b030", light="#fbe07a", dark="#a8801a", edge="#6a4c08", style="smooth")


def d_captain_hem(col="#1c1b22", rows=3):
    """Decal: the captain's haori hem, a band of small dark diamonds along the bottom of a panel face."""
    def fn(fc):
        if fc.face not in ("north", "south", "east", "west") or fc.h < rows + 1:
            return
        y0 = fc.h - rows - 1
        for x in range(fc.w):
            if not fc.get(x, y0 + 1)[3]:
                continue
            k = x % 4
            if k == 1:
                fc.px(x, y0, col)
                fc.px(x, y0 + 2, col)
            if k in (0, 1, 2):
                fc.px(x, y0 + 1, col)
            fc.px(x, fc.h - 1, mix(col, "#ffffff", 0.15) if k == 3 else col)
    return fn


def zero_haori(m, mat=WHITE, sleeves_kind="long", L=9.0, top=24.8, open_w=2.9, hem=True, mark=True):
    """The Royal Guard haori: haori() plus the mark on the back and the patterned hem on the hanging panels."""
    panels = haori(m, mat, None, sleeves_kind=sleeves_kind, L=L, top=top, open_w=open_w)
    back = m["haori"].cubes[0]                  # haori() builds the back panel first
    if mark:
        back.decal("south", d_kanji(ZERO, col="#1c1b22", y0=1))
    if hem:
        for p in panels:
            p.decal(("north", "south", "east", "west"), d_captain_hem())
    return panels


def beads(bone, pts, size, mat, gap=0.0):
    """A string of cube beads along the polyline pts (unscaled rig units), one every size + gap."""
    out = []
    step = size + gap
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        L = math.dist((x0, y0, z0), (x1, y1, z1))
        n = max(1, int(round(L / step)))
        for i in range(n):
            t = i / n
            c = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)
            out.append(bone.cube((size, size, size), c=c, mat=mat))
    return out


def single_geta(m, wood, strap="#7a1e1e", tabi="#eeeae0", tooth_h=1.3):
    """Tengu geta: a platform on one tall middle tooth, under each foot (replaces what hakama() put there)."""
    for side, sg in (("right", -1), ("left", 1)):
        leg = m[side + "_leg"]
        leg.cubes = [c for c in leg.cubes if not (c.o[1] < 2.0 and c.s[1] < 2.5 and getattr(c, "skin", None) is None)]
        cx = sg * 2.0
        box(leg, (cx - 2.2, tooth_h, -3.6), (cx + 2.2, tooth_h + 0.6, 2.3), wood)
        box(leg, (cx - 1.9, 0.0, -1.2), (cx + 1.9, tooth_h, -0.2), wood)
        box(leg, (cx - 1.7, tooth_h + 0.6, -3.4), (cx + 1.7, tooth_h + 1.6, -1.9), Mat(tabi, style="smooth"))
        box(leg, (cx - 0.3, tooth_h + 0.6, -3.5), (cx + 0.3, tooth_h + 1.8, -3.0), Mat(strap, style="smooth"))
