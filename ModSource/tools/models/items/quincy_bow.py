"""quincy_bow: the 3D Reishi bows Kojaku and Ginrei Kojaku, drawn in four stages (idle and three pull stages).

Usage (from anywhere):  python ModSource/tools/models/items/quincy_bow.py
Writes, per bow (<id> = kojaku, ginrei_kojaku):
  assets/bleachmod/models/item/<id>_held.json            the bow at rest
  assets/bleachmod/models/item/<id>_pulling_{0,1,2}.json  the bow flexing back further each stage, a thread of light
                                                          to the nock, the Heilig Pfeil growing from a spark to a lance
  assets/bleachmod/textures/item/held/<id>.png           one atlas for all four stages
  assets/bleachmod/textures/item/held/<id>_fx.png        the same atlas under a second name: every face points at it,
                                                          so bleachmod:glowing_model draws the whole bow full-bright
  assets/bleachmod/items/<id>.json                       gui and shelf: the drawn sprite; everywhere else the 3D bow,
                                                          picked by minecraft:using_item and minecraft:use_duration
                                                          exactly as vanilla items/bow.json does (scale 0.05,
                                                          thresholds 0.65 and 0.9: 13 and 18 ticks of draw)
  tools/preview/quincy_bow/bows.png, stages.png, held.png offline renders of the written files; bows.png sets the
                                                          first pass (old_<id>.png, kept renders) beside the new bow

Designs (from the anime, drawn from description only):
  Kojaku         one huge crescent, forearm-thick at the fist, needle tips; clean white-cyan inner arc, flame tongues
                 trailing off the outer edge (longest at the middle), deep blue rim, a burst at the fist, tip shards.
  Ginrei Kojaku  a tall eight-pointed snowflake: an octagonal web (two sagging rings, eight spokes) whose spokes run
                 on as spikes (top/bottom longest, front/back medium, diagonals short) with back-swept barbs.

Built with heldkit (26.3 cuboid rules: free element rotation, extents -16..32). Model frame: the bow stands in the XY
plane, limbs along Y, the arrow flies toward -X, the string side is +X, thickness on Z. The fist is the model point
GRIP. In hand: 0.8 scale in third person (Kojaku 2.2 blocks tip to tip, Ginrei 2.4), 0.3 in first person.

Art: crisp flat colour steps (one ramp tone per part, 1-texel lit-edge highlights), no light, noise or gradients.
Glow is built from layers: the widest, thinnest part darkest, narrower parts standing proud and lighter.
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402
import palettes as pl  # noqa: E402
from heldkit import F, Mat  # noqa: E402

PREVIEW = os.path.join(hk.TOOLS, "preview", "quincy_bow")
STAGES = ("held", "pulling_0", "pulling_1", "pulling_2")
ALL = frozenset(range(4))

# Kojaku, light -> dark: white core, ice, light cyan (9FF0FF), pale cyan, mid cyan-blue (3FB8F0), blue, deep blue rim
# (1560C8), navy. No purple.
KOJAKU = hk.ramp("ffffff", "d8fbff", "9ff0ff", "6fd6f8", "3fb8f0", "2a8ce0", "1560c8", "0e4296")
# Ginrei Kojaku, silver-white: white nodes, core (EAF8FF), frost, pale blue edge (A8DCFF), sky, rim (5FA8F0), blue, navy.
GINREI = hk.ramp("ffffff", "eaf8ff", "cdeeff", "a8dcff", "84c4f8", "5fa8f0", "3f80d0", "24589f")
GRIP = np.array([8.0, 8.0, 8.0])
FLEX = (0.0, 0.3, 0.6, 1.0)          # how far the limbs / web bend back in each stage


def flat(name, ramp_, tone, hl=0.0):
    """A flat Reishi colour: one ramp step, no light, no noise, no AO; hl=1 gives lit exposed edges one step lighter
    (a crisp 1-texel highlight line). Full-bright through #fx."""
    return Mat(name, ramp_, tone=tone, noise=0, hl=hl, rim=0, light=0, ao=0, emit=15)


def kojaku_mats():
    K = KOJAKU
    return dict(core=flat("core", K, 0), light=flat("light", K, 2, hl=1), body=flat("body", K, 4, hl=1),
                rim=flat("rim", K, 6, hl=1))


def ginrei_mats():
    G = GINREI
    return dict(core=flat("core", G, 1), edge=flat("edge", G, 3, hl=1), rim=flat("rim", G, 5, hl=1),
                node=flat("node", G, 0), frost=flat("frost", G, 3))


class BowModel(hk.HeldModel):
    """A HeldModel whose elements belong to stages. One atlas serves all stages; a face is hidden only by elements
    present in every stage the face is (the body never loses a face to one stage's string)."""

    def __init__(self, item_id):
        super().__init__(item_id, 512)
        self.stages = ALL

    def box(self, lo, hi, mat, fr=None, name=""):
        el = super().box(lo, hi, mat, fr, name)
        el.stages = self.stages
        return el

    def seg(self, p0, p1, w, z0, z1, mat, name="seg", ext=0.0):
        """A bar from p0 to p1 (XY, model units), w wide across the bar in the XY plane, z0..z1 thick, extended by
        ext at both ends (so a chain of bars closes its joints)."""
        p0 = np.asarray(p0, float)
        p1 = np.asarray(p1, float)
        d = p1 - p0
        L = float(np.hypot(d[0], d[1]))
        if L < 1e-6:
            return None
        rz = math.degrees(math.atan2(-d[0], d[1]))
        mid = (p0 + p1) / 2
        fr = F((mid[0], mid[1], 8.0), rz=rz)
        return self.box((-w / 2, -L / 2 - ext, z0 - 8), (w / 2, L / 2 + ext, z1 - 8), mat, fr, name)

    def diamond(self, at, r, z0, z1, mat, name="diamond"):
        """A square turned 45 degrees in the bow plane: a crisp lozenge of light."""
        a = np.asarray(at, float)
        fr = F((a[0], a[1], 8.0), rz=45.0)
        return self.box((-r, -r, z0 - 8), (r, r, z1 - 8), mat, fr, name)

    def _cull(self):
        for i, el in enumerate(self.els):
            el.hidden = set()
            others = [o for j, o in enumerate(self.els) if j != i and o.stages >= el.stages]
            for d in hk.FACES:
                c, U, V = el.face_geom(d)
                if np.linalg.norm(U) < 1e-6 or np.linalg.norm(V) < 1e-6:
                    el.hidden.add(d)
                    continue
                n_local = np.asarray(hk.FACES[d][0], float)
                g = np.linspace(0.04, 0.96, 5)
                ss, tt = np.meshgrid(g, g)
                pts = c + ss.reshape(-1, 1) * U + tt.reshape(-1, 1) * V + n_local * 0.03
                pts = el.to_model(pts)
                inside = np.zeros(len(pts), bool)
                for o in others:
                    inside |= o.contains(pts, eps=1e-4)
                    if inside.all():
                        break
                if inside.all():
                    el.hidden.add(d)
        self.els = [e for e in self.els if len(e.hidden) < 6]


def unit(v):
    v = np.asarray(v, float)
    return v / max(1e-9, float(np.hypot(v[0], v[1])))


def dashed(m, a, b, w, z0, z1, mat, n, fill=0.62, name="dash"):
    """n dashes from a to b: a broken thread of light, not a solid string."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for k in range(n):
        s0 = k / n
        s1 = s0 + fill / n
        m.seg(a + (b - a) * s0, a + (b - a) * s1, w, z0, z1, mat, name)


def lance(m, M, nock, front, head, layers, name="lance"):
    """The Heilig Pfeil: a long thin lance of light from the nock (+X) to the point (-X), a narrow rhombus head and
    a white-hot core line. layers = (outer, body, core) materials (outer may be None)."""
    outer, body, core = layers
    y = GRIP[1]
    n, f = np.array([nock, y]), np.array([front, y])
    if outer is not None:
        m.seg(n, f + [head * 1.6, 0], 0.95, 7.72, 8.28, outer, name + "_rim")
    m.seg(n + [-0.3, 0], f + [head * 1.2, 0], 0.6, 7.6, 8.4, body, name)
    m.seg(n + [-0.6, 0], f + [head * 0.6, 0], 0.28, 7.48, 8.52, core, name + "_core")
    # head: a long narrow rhombus (two turned boxes) ending in a needle point
    hl, hw = 5.0 * head, 1.15 * head
    for s in (-1, 1):
        m.seg(f + [hl * 0.62, s * hw], f + [-0.2, 0], 0.55, 7.62, 8.38, body, name + "_head", ext=0.1)
        m.seg(f + [hl * 0.62, s * hw], f + [hl, 0], 0.55, 7.62, 8.38, outer or body, name + "_head", ext=0.1)
    m.seg(f + [-1.6 * head, 0], f + [hl * 0.95, 0], 0.4, 7.52, 8.48, core, name + "_point")
    # the nock: a small white knot, with two short swept vanes of light
    m.diamond(n, 0.55, 7.5, 8.5, core, name + "_nock")
    for s in (-1, 1):
        m.seg(n + [-0.8, 0], n + [1.9, s * 1.3], 0.32, 7.66, 8.34, body, name + "_vane")


# ----------------------------------------------------------------------------- Kojaku
# ----------------------------------------------------------------------------- Kojaku
K_H, K_D = 21.0, 8.4      # limb reach (tip at 8 +- 21 in Y, needles beyond) and sweep back (+X)


def k_centre(t, f):
    """Centre line of a Kojaku limb, t = 0 (fist) .. 1 (tip), upper limb; f = flex 0..1."""
    y = K_H * t * (1.0 - 0.07 * f * t * t)
    x = K_D * t ** 1.6 + 3.4 * f * t ** 2.4
    return np.array([GRIP[0] - 1.5 + x, GRIP[1] + y])


def k_width(t):
    """Blade width across the limb: about a forearm wide at the fist, tapering to a long needle."""
    return 0.4 + 6.2 * (1.0 - t) ** 1.25


def build_kojaku():
    """Kojaku: one sweeping crescent of raw Reishi, thick at the fist and tapering to needle tips. The inner
    (string-side) edge is a clean, sharp white-cyan arc; the outer (belly) edge is ragged with long swept streaks of
    flame trailing off it, longest at the middle, as if the bow burned away from the archer. Deep blue rim, a bright
    burst at the fist, loose shards off the tips. No grip, no solid string."""
    m = BowModel("kojaku")
    M = kojaku_mats()
    N = 10
    tips = []
    for st, f in enumerate(FLEX):
        m.stages = frozenset([st])
        tip_pair = []
        for sgn in (1, -1):
            P = lambda t: (lambda c: np.array([c[0], GRIP[1] + sgn * (c[1] - GRIP[1])]))(k_centre(t, f))

            def frame(t):
                tg = unit(P(min(1.0, t + 0.015)) - P(max(0.0, t - 0.015)))
                nin = unit([tg[1], -tg[0]])
                return tg, (nin if nin[0] >= 0 else -nin)       # nin points to the concave (string) side
            ts = [0.0 + (k / N) ** 0.9 for k in range(N + 1)]
            for k in range(N):
                t0, t1 = ts[k], ts[k + 1]
                tm = (t0 + t1) / 2
                w = k_width(tm)
                _, nin = frame(tm)
                a, b = P(t0), P(t1)
                ext = 0.4 if k < N - 1 else 0.05
                # deep blue rim (the whole blade, thinnest), mid cyan-blue body, then the clean inner arc: a light
                # cyan band and a white-hot line right on the string-side edge
                m.seg(a, b, w, 7.72, 8.28, M["rim"], "limb_rim", ext=ext)
                off = nin * w * 0.08
                m.seg(a + off, b + off, w * 0.7, 7.6, 8.4, M["body"], "limb", ext=ext)
                ib = max(0.3, w * 0.26)
                off = nin * (w / 2 - ib / 2)
                m.seg(a + off, b + off, ib, 7.5, 8.5, M["light"], "inner_arc", ext=ext)
                cw = max(0.22, w * 0.1)
                off = nin * (w / 2 - cw / 2)
                m.seg(a + off, b + off, cw, 7.42, 8.58, M["core"], "inner_edge", ext=ext)
            # the needle past the last segment: thin, white, curving on
            tip = P(1.0)
            tg, _ = frame(0.985)
            m.seg(tip - tg * 0.6, tip + tg * 2.4, 0.3, 7.48, 8.52, M["core"], "needle", ext=0.05)
            tip_pair.append(tip + tg * 2.4)
            # flame streaks off the outer (forward, -X) edge: tongues that leave the edge outward and curl toward the
            # tip, longest at the middle, alternating long and short; each a deep blue tongue in three tapering
            # pieces with a cyan-blue heart
            for i, tb in enumerate((0.05, 0.16, 0.27, 0.38, 0.5, 0.62, 0.75)):
                tg_b, nin = frame(tb)
                w = k_width(tb)
                L = (3.2 + 9.0 * (1.0 - tb) ** 1.2) * (1.0 if i % 2 == 0 else 0.6)
                wb = 0.7 + 1.5 * (1.0 - tb)
                p0 = P(tb) - nin * (w * 0.36)
                d0 = unit(-nin * 1.0 + tg_b * 0.55 + nin * 0.15 * f)
                p1 = p0 + d0 * L * 0.42
                d1 = unit(d0 + tg_b * 0.75)
                p2 = p1 + d1 * L * 0.33
                d2 = unit(d1 + tg_b * 0.9)
                p3 = p2 + d2 * L * 0.25
                m.seg(p0, p1, wb, 7.72, 8.28, M["rim"], "flame_rim", ext=0.2)
                m.seg(p1, p2, wb * 0.62, 7.72, 8.28, M["rim"], "flame_rim", ext=0.15)
                m.seg(p2, p3, wb * 0.32, 7.72, 8.28, M["rim"], "flame_rim", ext=0.1)
                m.seg(p0 + d0 * 0.2, p1 + d1 * L * 0.12, wb * 0.4, 7.6, 8.4, M["body"], "flame", ext=0.08)
            # floating shards off the tip: more of them, brighter, as the draw goes on
            tg, nin = frame(0.95)
            shards = [(3.9, -1.0, 0.6), (2.3, 1.4, 0.44), (5.6, 0.8, 0.36), (1.3, -2.7, 0.42), (6.6, -1.7, 0.3)]
            for j, (al, ac, r) in enumerate(shards[:(2, 2, 3, 5)[st]]):
                at = tip + tg * al + nin * ac
                at[1] = min(at[1], 31.2) if sgn > 0 else max(at[1], -15.2)
                m.diamond(at, r, 7.58, 8.42, M["light"] if j % 2 == 0 else M["core"], "shard")
        tips.append(tip_pair)
        # the burst at the fist: the hand is inside the light; it grows with the draw
        hc = GRIP + [-1.6, 0, 0]
        g = 0.8 + 0.1 * st
        m.diamond(hc, 2.4 * g, 7.4, 8.6, M["light"], "burst")
        m.diamond(hc, 1.3 * g, 7.32, 8.68, M["core"], "burst_core")
        for ang in (0, 90, 180, 270, 45, 135, 225, 315)[:4 + (0, 0, 2, 4)[st]]:
            d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
            ln = (4.4 if ang % 90 == 0 else 2.8) * g
            m.seg(hc[:2] + d * 1.2, hc[:2] + d * ln, 0.42 if ang % 90 == 0 else 0.3, 7.36, 8.64, M["core"], "ray")
    # the draw: stage 1 a spark at the nock, stage 2 a half lance, stage 3 the full lance (about as long as the bow is
    # tall); a broken thread of light from each tip to the nock
    for st, nock, front, head in ((1, 13.0, None, 0), (2, 19.0, -1.0, 0.8), (3, 25.5, -12.0, 1.0)):
        m.stages = frozenset([st])
        top, bot = tips[st]
        nk = np.array([nock, GRIP[1]])
        for tp in (top, bot):
            dashed(m, tp, nk, 0.22, 7.82, 8.18, M["light"], 4 + st)
        if front is None:
            m.diamond(nk, 0.9, 7.56, 8.44, M["light"], "spark")
            m.diamond(nk, 0.42, 7.44, 8.56, M["core"], "spark")
            m.seg(nk, nk + [-5.0, 0], 0.3, 7.6, 8.4, M["light"], "spark_trail")
        else:
            lance(m, M, nock, front, head, (None, M["light"], M["core"]))
    m.stages = ALL
    return m


# ----------------------------------------------------------------------------- Ginrei Kojaku
G_R1, G_R2 = 3.8, 10.0        # inner ring (about a hand across) and outer ring (about shoulder width) radius
G_SAG = 0.17                  # ring strands sag toward the centre between spokes
# spike length past the centre for each spoke (0 = forward along the arrow, counter-clockwise in 45 degree steps):
# top and bottom longest (the needles at y = 31.8 and -15.8: 2.4 blocks at scale 0.8), front/back medium, diagonals short
G_SPIKE = (17.0, 14.6, 23.8, 14.6, 17.0, 14.6, 23.8, 14.6)


def g_warp(p, f):
    """Flex toward the archer (+X): a shallow cone, the farther from the fist the more; spine tips bend most."""
    d = np.asarray(p, float) - GRIP[:2]
    r = float(np.hypot(d[0], d[1]))
    dx = f * (0.9 * (min(r, G_R2) / G_R2) ** 2 + 5.0 * (max(0.0, abs(d[1]) - G_R2) / (24.0 - G_R2)) ** 1.6)
    dy = -np.sign(d[1]) * f * 0.6 * max(0.0, abs(d[1]) - G_R2) / (24.0 - G_R2)
    return np.array([p[0] + dx, p[1] + dy])


def build_ginrei():
    """Ginrei Kojaku: a tall eight-pointed snowflake of silver-white light. At the centre an octagonal web, two rings
    whose strands sag inward between eight spokes; every spoke runs on past the outer ring as a tapering spike (top
    and bottom longest, taller than the archer; front and back medium; the diagonals short), each with small
    back-swept barbs near its base. Strands: a white core line on a pale blue edge; square nodes where spokes cross
    rings, lighting up through the draw."""
    m = BowModel("ginrei_kojaku")
    M = ginrei_mats()
    c0 = GRIP[:2]
    ang = [math.radians(180 + 45 * k) for k in range(8)]        # spoke 0 points forward (-X)
    sp = lambda r, k: c0 + r * np.array([math.cos(ang[k]), math.sin(ang[k])])
    ends = []
    for st, f in enumerate(FLEX):
        m.stages = frozenset([st])
        W = lambda p: g_warp(p, f)

        def line(a, b, w, name, ext=0.12):
            a, b = W(a), W(b)
            m.seg(a, b, w + 0.3, 7.78, 8.22, M["edge"], name + "_edge", ext=ext + 0.06)
            m.seg(a, b, w * 0.5, 7.66, 8.34, M["core"], name, ext=ext)

        # rings: each strand between two spokes is two bars meeting at a sagging midpoint
        for R, w, nm in ((G_R1, 0.36, "ring_in"), (G_R2, 0.46, "ring_out")):
            for k in range(8):
                a, b = sp(R, k), sp(R, (k + 1) % 8)
                mid = c0 + ((a + b) / 2 - c0) * (1.0 - G_SAG)
                line(a, mid, w, nm)
                line(mid, b, w, nm)
        # spokes and their spikes: from the inner ring out to the point, tapering
        for k in range(8):
            L = G_SPIKE[k]
            radii = [G_R1, G_R2] + ([G_R2 + (L - G_R2) * s for s in (0.3, 0.6, 0.85, 1.0)] if L > 20 else
                                    [G_R2 + (L - G_R2) * s for s in (0.5, 1.0)])
            n = len(radii) - 1
            for i in range(n):
                w = 0.5 if i == 0 else 0.5 * (1.0 - (i - 0.5) / n) + 0.1
                line(sp(radii[i], k), sp(radii[i + 1], k), w, "spike", ext=0.1 if i < n - 1 else 0.02)
            ends.append(sp(L, k))
            # back-swept barbs near the base of each spike (two pairs on the long vertical ones)
            u = np.array([math.cos(ang[k]), math.sin(ang[k])])
            v = np.array([-u[1], u[0]])
            for rb, lb in ((G_R2 + 1.8, 2.0),) + (((G_R2 + 6.5, 1.6),) if L > 20 else ()):
                for s in (-1, 1):
                    a = c0 + u * rb
                    b = a + v * s * lb - u * lb * 0.8
                    aw, bw = W(a), W(b)
                    m.seg(aw, bw, 0.36, 7.72, 8.28, M["edge"], "barb", ext=0.08)
        # nodes where the spokes cross the rings: square, brighter and more of them as the draw goes on
        nodes = [(sp(G_R2, k), 0.5, M["frost"] if st == 0 else M["node"]) for k in range(8)]
        if st >= 1:
            nodes += [(sp(G_R1, k), 0.4, M["frost"] if st == 1 else M["node"]) for k in range(8)]
        if st >= 3:
            for k in range(8):
                a, b = sp(G_R2, k), sp(G_R2, (k + 1) % 8)
                nodes.append((c0 + ((a + b) / 2 - c0) * (1.0 - G_SAG), 0.32, M["node"]))
            for k in (2, 6):
                nodes.append((sp(G_R2 + (G_SPIKE[k] - G_R2) * 0.3, k), 0.36, M["node"]))
                nodes.append((sp(G_R2 + (G_SPIKE[k] - G_R2) * 0.6, k), 0.3, M["node"]))
        for p, r, mat in nodes:
            q = W(p)
            r2 = r * (1.0 + 0.1 * st)
            m.box((q[0] - r2, q[1] - r2, 7.56), (q[0] + r2, q[1] + r2, 8.44), mat, None, "node")
        # the hub at the fist: a small white knot
        m.diamond(W(c0), 0.75 + 0.15 * st, 7.54, 8.46, M["node"], "hub")
    # the draw: thin threads from the outer ring's top and bottom to the nock, the arrow growing on them
    for st, nock, front, head in ((1, 16.0, None, 0), (2, 20.5, -2.0, 0.75), (3, 26.0, -13.0, 1.0)):
        m.stages = frozenset([st])
        f = FLEX[st]
        nk = np.array([nock, GRIP[1]])
        for k in (2, 6):
            m.seg(g_warp(sp(G_R2, k), f), nk, 0.2, 7.84, 8.16, M["frost"], "thread_draw", ext=0.05)
        if front is None:
            m.diamond(nk, 0.8, 7.56, 8.44, M["edge"], "spark")
            m.diamond(nk, 0.38, 7.44, 8.56, M["node"], "spark")
            m.seg(nk, nk + [-4.5, 0], 0.26, 7.62, 8.38, M["frost"], "spark_trail")
        else:
            lance(m, M, nock, front, head, (M["rim"], M["edge"], M["node"]))
    m.stages = ALL
    return m


# ----------------------------------------------------------------------------- display
# Held exactly like vanilla's bow (assets/minecraft/models/item/bow.json), so the vanilla BOW use pose in both views
# aims the arrow where vanilla's does. Vanilla's sprite has its arrow toward the top-left texel corner and its limbs
# along the other diagonal; this model's arrow is -X and its limbs +-Y, so every vanilla rotation gets Rz(-45) on the
# model side: Rx Ry Rz(z) Rz(-45) = Euler (x, y, z - 45). The translation is solved so the grip lands where the
# middle of vanilla's arc (sprite texel (5, 6.5), model point VANILLA_BOW_GRIP) lands. Scales: the true sizes below.
VANILLA_BOW = {
    "thirdperson_righthand": ((-80, 260, -40), (-1, -2, 2.5), 0.9),
    "firstperson_righthand": ((0, -90, 25), (1.13, 3.2, 1.13), 0.68),
}
VANILLA_BOW_GRIP = np.array([5.0, 9.5, 8.0])
# span of the bow (tip to tip, model units) times scale / 16 = blocks in the hand: Kojaku 44 units -> 2.2 blocks,
# Ginrei Kojaku 47.6 units -> 2.4 blocks. First person is much smaller so the bow keeps to the right third of the screen.
SCALE = {"kojaku": (0.8, 0.3), "ginrei_kojaku": (0.8, 0.3)}      # (third person, first person)


def bow_display(m, ctx, scale):
    rot, tr, sc = VANILLA_BOW[ctx]
    Rv = hk.transform_matrix(*rot)
    hand = np.asarray(tr, float) / 16.0 + Rv @ (sc * (VANILLA_BOW_GRIP / 16.0 - 0.5))
    mine = (rot[0], rot[1], rot[2] - 45.0)
    R = hk.transform_matrix(*mine)
    T = (hand - R @ (scale * (GRIP / 16.0 - 0.5))) * 16.0
    m.set_display(ctx, mine, T, scale)
    # left hand: ItemTransform negates rotation y, z and translation x; the entry repeats the right one mirrored
    left = ctx.replace("right", "left")
    m.set_display(left, (mine[0], -mine[1], -mine[2]), T, scale)


def set_display(m, item_id):
    tp, fp = SCALE[item_id]
    bow_display(m, "thirdperson_righthand", tp)
    bow_display(m, "firstperson_righthand", fp)
    # on the ground and in a frame: the whole bow, upright, small enough to sit inside the block
    m.set_display("ground", (0, 0, 0), (0, 2, 0), 0.26)
    m.set_display("fixed", (0, 180, 0), (0, 0, 0), 0.32)
    m.set_display("head", (0, 90, 0), (0, 10, 0), 0.45)


# ----------------------------------------------------------------------------- writing
def write(m, item_id):
    m.layout()
    img = m.paint()
    os.makedirs(hk.TEX_DIR, exist_ok=True)
    tex_path = os.path.join(hk.TEX_DIR, item_id + ".png")
    Image.fromarray(img, "RGBA").save(tex_path)
    shutil.copyfile(tex_path, os.path.join(hk.TEX_DIR, item_id + "_fx.png"))
    full = m.to_json()
    textures = {"tex": "bleachmod:item/held/" + item_id, "fx": "bleachmod:item/held/" + item_id + "_fx",
                "particle": "bleachmod:item/" + item_id}
    for e, el in zip(full["elements"], m.els):
        if el.mat.emit:
            for fc in e["faces"].values():
                fc["texture"] = "#fx"
    names = []
    for s, stage in enumerate(STAGES):
        els = [e for e, el in zip(full["elements"], m.els) if s in el.stages]
        obj = {"textures": textures, "elements": els, "display": full["display"]}
        name = item_id + "_" + stage
        with open(os.path.join(hk.MODEL_DIR, name + ".json"), "w", newline="\n") as f:
            f.write(hk.compact_json(obj))
        names.append(name)
    with open(os.path.join(hk.ITEMDEF_DIR, item_id + ".json"), "w", newline="\n") as f:
        json.dump(item_definition(item_id), f, indent=2)
        f.write("\n")
    return names


def glow(model):
    return {"type": "bleachmod:glowing_model", "model": "bleachmod:item/" + model}


def item_definition(item_id):
    """Sprite in the inventory and on shelves; the 3D bow everywhere else, drawn like vanilla's bow."""
    return {
        "model": {
            "type": "minecraft:select",
            "property": "minecraft:display_context",
            "cases": [{"when": ["gui", "on_shelf"],
                       "model": {"type": "minecraft:model", "model": "bleachmod:item/" + item_id}}],
            "fallback": {
                "type": "minecraft:condition",
                "property": "minecraft:using_item",
                "on_false": glow(item_id + "_held"),
                "on_true": {
                    "type": "minecraft:range_dispatch",
                    "property": "minecraft:use_duration",
                    "scale": 0.05,
                    "entries": [
                        {"threshold": 0.65, "model": glow(item_id + "_pulling_1")},
                        {"threshold": 0.9, "model": glow(item_id + "_pulling_2")},
                    ],
                    "fallback": glow(item_id + "_pulling_0"),
                },
            },
        }
    }


def validate(item_id, names):
    errs = []
    for name in names:
        with open(os.path.join(hk.MODEL_DIR, name + ".json")) as f:
            m = json.load(f)
        for k, ref in m["textures"].items():
            if not os.path.exists(os.path.join(hk.ASSETS, "textures", ref.split(":")[1] + ".png")):
                errs.append("%s: missing texture %s" % (name, ref))
        tex = np.asarray(Image.open(os.path.join(hk.TEX_DIR, item_id + ".png")).convert("RGBA"))
        S = tex.shape[0] / 16.0
        for i, e in enumerate(m["elements"]):
            for key in ("from", "to"):
                if any(v < hk.MIN_EXTENT or v > hk.MAX_EXTENT for v in e[key]):
                    errs.append("%s: element %d %s out of range %s" % (name, i, key, e[key]))
            if not e["faces"]:
                errs.append("%s: element %d has no faces" % (name, i))
            for d, fc in e["faces"].items():
                u0, v0, u1, v1 = fc["uv"]
                if not all(0 <= v <= 16 for v in (u0, v0, u1, v1)):
                    errs.append("%s: uv out of range" % name)
                a = tex[int(round(v0 * S)):int(round(v1 * S)), int(round(u0 * S)):int(round(u1 * S)), 3]
                if a.size == 0 or a.min() < 255:
                    errs.append("%s: face %s of element %d samples transparent texels" % (name, d, i))
            le = e.get("light_emission")
            if le is not None and not (isinstance(le, int) and 0 <= le <= 15):
                errs.append("%s: light_emission" % name)
        for ctx, d in m["display"].items():
            if any(abs(v) > hk.MAX_TRANSLATION for v in d["translation"]) or any(abs(v) > hk.MAX_SCALE for v in d["scale"]):
                errs.append("%s: display %s clamps" % (name, ctx))
    with open(os.path.join(hk.ITEMDEF_DIR, item_id + ".json")) as f:
        idef = json.load(f)

    def refs(node):
        out = []
        if isinstance(node, dict):
            if node.get("type") in ("minecraft:model", "bleachmod:glowing_model"):
                out.append(node["model"])
            for v in node.values():
                out += refs(v)
        elif isinstance(node, list):
            for v in node:
                out += refs(v)
        return out
    for ref in refs(idef["model"]):
        if not os.path.exists(os.path.join(hk.ASSETS, "models", ref.split(":")[1] + ".json")):
            errs.append("item definition: missing model " + ref)
    return errs


# ----------------------------------------------------------------------------- preview
def load(name):
    """Quads of a written model (block units) with their texture; 'glow' marks faces on #fx (drawn unshaded)."""
    with open(os.path.join(hk.MODEL_DIR, name + ".json")) as f:
        m = json.load(f)
    ref = m["textures"]["tex"]
    tex = np.asarray(Image.open(os.path.join(hk.ASSETS, "textures", ref.split(":")[1] + ".png")).convert("RGBA"))
    T = tex.shape[0]
    quads = []
    for e in m["elements"]:
        lo, hi = np.asarray(e["from"], float), np.asarray(e["to"], float)
        R, o = np.eye(3), np.zeros(3)
        if "rotation" in e:
            r = e["rotation"]
            o = np.asarray(r["origin"], float)
            R = hk.element_matrix(r.get("x", 0), r.get("y", 0), r.get("z", 0))
        for d, P, n in hr.box_quads(lo, hi):
            if d not in e["faces"]:
                continue
            u0, v0, u1, v1 = e["faces"][d]["uv"]
            S = T / 16.0
            uv = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]) * S
            rect = (int(round(min(u0, u1) * S)), int(round(min(v0, v1) * S)),
                    int(round(max(u0, u1) * S)), int(round(max(v0, v1) * S)))
            Pm = (P - o) @ R.T + o
            quads.append({"P": Pm / 16.0, "uv": uv, "rect": rect, "n": R @ n,
                          "glow": e["faces"][d]["texture"] == "#fx"})
    return m, tex, quads


def draw(cv, quads, M, cam, tex, lights=(hr.L0, hr.L1), is_item=True):
    """heldrender.Canvas.draw, except faces on #fx are full-bright (as GlowRender draws them)."""
    Ml = M[:3, :3]
    Nm = np.linalg.inv(Ml).T
    for q in quads:
        Pw = q["P"] @ Ml.T + M[:3, 3]
        nw = hk.vnorm(Nm @ q["n"])
        Pc = Pw @ cam.R.T + cam.t
        nc = hk.vnorm(cam.R @ nw)
        if cam.persp:
            if np.dot(nc, Pc.mean(0)) >= 0:
                continue
        elif nc[2] <= 0:
            continue
        if q.get("glow"):
            shade = 1.0
        else:
            shade = min(1.0, 0.4 + 0.6 * (max(0, float(np.dot(nw, lights[0]))) + max(0, float(np.dot(nw, lights[1])))))
        scr = cam.project(Pc)
        if scr is None:
            cv.clipped += 1
            continue
        for tri in ((0, 1, 2), (0, 2, 3)):
            cv._tri(scr[list(tri)], q["uv"][list(tri)] if tex is not None else None, q.get("rect"), tex,
                    q.get("col"), shade, is_item)


def view(name, W, H, yaw, pitch, bg=(28, 32, 44), fit=0.86, span=None):
    """The model alone, orthographic, turned by yaw (about Y) then pitch, fitted to the frame (or to `span` blocks)."""
    m, tex, quads = load(name)
    R = hk.Rx(-pitch) @ hk.Ry(yaw)
    pts = np.concatenate([q["P"] for q in quads]) @ R.T
    lo, hi = pts.min(0), pts.max(0)
    sc = span if span else 1.0 / max((hi[0] - lo[0]) / (W * fit), (hi[1] - lo[1]) / (H * fit))
    ctr = R @ (GRIP / 16.0)
    cam = hr.Camera(W, H, R, t=(-ctr[0], -ctr[1], 0), scale=sc, center=(W / 2, H / 2))
    cv = hr.Canvas(W, H, bg)
    lights = (hk.vnorm(R.T @ hk.vnorm((-0.3, 0.6, 0.75))), hk.vnorm(R.T @ hk.vnorm((0.4, 0.2, 0.6))))
    draw(cv, quads, np.eye(4), cam, tex, lights=lights)
    return cv.image(), sc


PX_PER_BLOCK = 160          # bows.png: pixels per block of in-hand size (model size times third-person scale)
OLD_SCALE = {"kojaku": 0.62, "ginrei_kojaku": 0.66}   # the first pass's third-person scales (old_<id>.png renders)


def ruler(img, px):
    """A block ruler down the left edge: a tick every half block, a long one every block, centred on the grip."""
    d = ImageDraw.Draw(img)
    cy = img.height / 2
    d.line([12, 0, 12, img.height], fill=(90, 96, 112), width=1)
    for k in range(-8, 9):
        y = cy - k * px / 2
        if 0 <= y < img.height:
            L = 10 if k % 2 == 0 else 5
            d.line([12, y, 12 + L, y], fill=(150, 156, 172), width=1)


def bows_sheet():
    """Per bow: the first pass at rest, the new bow at rest, at full draw from the side and three-quarter. Every
    panel at in-hand size (model times third-person scale) on one scale, so old and new compare directly; the ruler
    ticks are half blocks around the grip."""
    W, H, LB = 380, 420, 30
    rows = []
    for item in ("kojaku", "ginrei_kojaku"):
        sc = PX_PER_BLOCK * SCALE[item][0]
        panels = []
        old = os.path.join(PREVIEW, "old_" + item + ".png")
        if os.path.exists(old):
            panels.append(("before (first pass), at rest", Image.open(old).convert("RGB")))
        for stage, yaw, pitch, title in (("held", 0, 0, "NEW, at rest"), ("pulling_2", 0, 0, "NEW, full draw"),
                                         ("pulling_2", -38, 14, "NEW, full draw, 3/4")):
            img, _ = view(item + "_" + stage, W, H, yaw, pitch, span=sc)
            panels.append((title, img))
        rows.append((item, panels))
    cols = max(len(p) for _, p in rows)
    out = Image.new("RGB", (W * cols + (cols + 1) * 6, (H + LB) * 2 + 3 * 6 + 34), (14, 14, 18))
    d = ImageDraw.Draw(out)
    d.text((8, 6), "Kojaku (top), Ginrei Kojaku (bottom): before vs new, all at in-hand size (ticks = half blocks)",
           fill=(235, 235, 235), font=hr.font(20))
    for r, (item, panels) in enumerate(rows):
        for c, (title, img) in enumerate(panels):
            ruler(img, PX_PER_BLOCK)
            tile = Image.new("RGB", (W, H + LB), (20, 20, 24))
            ImageDraw.Draw(tile).text((8, 6), "%s  %s" % (item, title), fill=(240, 240, 240), font=hr.font(17))
            tile.paste(img, (0, LB))
            out.paste(tile, (6 + c * (W + 6), 40 + r * (H + LB + 6)))
    os.makedirs(PREVIEW, exist_ok=True)
    path = os.path.join(PREVIEW, "bows.png")
    out.save(path)
    return path


def stages_sheet():
    W, H = 300, 380
    _, span = view("ginrei_kojaku_pulling_2", W, H, 0, 0, fit=0.84)
    out = Image.new("RGB", (W * 4 + 5 * 6, H * 2 + 3 * 6 + 34), (14, 14, 18))
    d = ImageDraw.Draw(out)
    d.text((8, 6), "Draw stages: at rest, pulling_0 (<13 ticks), pulling_1 (13-17), pulling_2 (18+)",
           fill=(235, 235, 235), font=hr.font(20))
    for r, item in enumerate(("kojaku", "ginrei_kojaku")):
        for c, stage in enumerate(STAGES):
            img, _ = view(item + "_" + stage, W, H, 0, 0, span=span)
            hr.label(img, "%s %s" % (item, stage), 16)
            out.paste(img, (6 + c * (W + 6), 40 + r * (H + 6)))
    path = os.path.join(PREVIEW, "stages.png")
    out.save(path)
    return path


# ---- in the hands: first person (vanilla bow-use chain) and third person (BOW_AND_ARROW arm pose)
def fp_matrix(display, power):
    """FirstPersonHandsAndItemsRenderer: applyItemArmTransform, then (while drawing a bow) the BOW case, then the item."""
    Mx = hr.M_T(0.56, -0.52, -0.72)
    if power is not None:
        Mx = (Mx @ hr.M_T(-0.2785682, 0.18344387, 0.15731531) @ hr.M_R(hk.Rx(-13.935)) @ hr.M_R(hk.Ry(35.3))
              @ hr.M_R(hk.Rz(-9.785)) @ hr.M_T(0, 0, power * 0.04) @ hr.M_S(1, 1, 1 + power * 0.2)
              @ hr.M_R(hk.Ry(-45)))
    return Mx @ hr.item_transform(display.get("firstperson_righthand"))


def tp_matrix(display, drawing):
    """Third person: idle = ITEM arm pose; drawing = BOW_AND_ARROW (right arm straight forward, yRot -0.1 rad)."""
    if not drawing:
        return hr.third_person_matrix(display)
    # ModelPart rotation: Rz Ry Rx; in heldrender's flipped entity frame the angles keep the model's signs (ARM_X)
    arm = hr.M_R(hk.Ry(math.degrees(-0.1))) @ hr.M_R(hk.Rx(-90))
    return (hr.entity_matrix(0) @ hr.M_T(-5 / 16, 2 / 16, 0) @ arm
            @ hr.M_R(hk.Rx(-90)) @ hr.M_R(hk.Ry(180)) @ hr.M_T(1 / 16, 2 / 16, -10 / 16)
            @ hr.item_transform(display.get("thirdperson_righthand")))


def player(drawing):
    out = []
    for name, (pv, lo, hi, xr) in hr.PLAYER.items():
        yr = 0
        if drawing and name in ("right_arm", "left_arm"):
            xr = -90
            yr = math.degrees(-0.1) if name == "right_arm" else math.degrees(0.1 + 0.4)
        m = hr.M_T(*(np.asarray(pv, float) / 16)) @ hr.M_R(hk.Ry(yr)) @ hr.M_R(hk.Rx(xr)) @ hr.M_S(1 / 16)
        for d, P, n in hr.box_quads(lo, hi):
            Pm = P @ m[:3, :3].T + m[:3, 3]
            out.append({"P": Pm, "n": hk.vnorm(m[:3, :3] @ n), "col": hr.PLAYER_COL[name]})
    return out


VANILLA_TEX = os.path.join(hk.MODSRC, "..", "References", "ModdingDocs", "minecraft-sources-26.3", "assets",
                           "minecraft", "textures", "item")
VANILLA_DISPLAY = {"thirdperson_righthand": {"rotation": [-80, 260, -40], "translation": [-1, -2, 2.5], "scale": [0.9] * 3},
                   "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68] * 3}}


def vanilla_bow(name):
    """Vanilla's bow sprite as a flat card (reference for where the hand and the aim are)."""
    tex = np.asarray(Image.open(os.path.join(VANILLA_TEX, name + ".png")).convert("RGBA"))
    k = tex.shape[0] / 16.0
    quads = []
    for z, n in ((8.5, (0, 0, 1)), (7.5, (0, 0, -1))):
        if n[2] > 0:
            P = np.array([[0, 16, z], [16, 16, z], [16, 0, z], [0, 0, z]], float) / 16
            uv = np.array([[0, 0], [16, 0], [16, 16], [0, 16]], float) * k
        else:
            P = np.array([[16, 16, z], [0, 16, z], [0, 0, z], [16, 0, z]], float) / 16
            uv = np.array([[16, 0], [0, 0], [0, 16], [16, 16]], float) * k
        quads.append({"P": P, "uv": uv, "rect": (0, 0, tex.shape[1], tex.shape[0]), "n": np.array(n, float)})
    return tex, quads


def held_sheet():
    tiles = []
    for item in ("kojaku", "ginrei_kojaku"):
        for stage, power in (("held", None), ("pulling_2", 1.0)):
            m, tex, quads = load(item + "_" + stage)
            # first person; vanilla's bow ghosted in the left half for reference (same chain, mirrored to x < 0)
            W, H = 640, 420
            cv = hr.Canvas(W, H, hr.sky)
            cam = hr.Camera(W, H, persp=True)
            vt, vq = vanilla_bow("bow" if power is None else "bow_pulling_2")
            draw(cv, vq, hr.M_S(-1, 1, 1) @ fp_matrix(VANILLA_DISPLAY, power), cam, vt, is_item=False)
            draw(cv, quads, fp_matrix(m["display"], power), cam, tex)
            fp = cv.image()
            dd = ImageDraw.Draw(fp)
            dd.line([W // 2 - 7, H // 2, W // 2 + 7, H // 2], fill=(255, 255, 255), width=2)
            dd.line([W // 2, H // 2 - 7, W // 2, H // 2 + 7], fill=(255, 255, 255), width=2)
            hr.label(fp, "%s first person, %s" % (item, "drawing (full)" if power else "held"), 16)
            # third person: from the right side and from behind-right
            tps = []
            for yaw in (90, 150):
                W2, H2 = 360, 420
                cv = hr.Canvas(W2, H2, (196, 204, 214))
                R = hk.Rx(8) @ hk.Ry(yaw)
                cam = hr.Camera(W2, H2, R, t=-(R @ np.array([0, 1.32, 0])), scale=122, center=(W2 / 2, H2 / 2))
                draw(cv, player(power is not None), hr.entity_matrix(0), cam, None, is_item=False)
                draw(cv, quads, tp_matrix(m["display"], power is not None), cam, tex)
                im = cv.image()
                hr.label(im, "third person, yaw %d" % yaw, 16)
                tps.append(im)
            tiles.append((fp, tps))
    W = 640 + 2 * 360 + 4 * 6
    H = len(tiles) * (420 + 6) + 6
    out = Image.new("RGB", (W, H), (14, 14, 18))
    for r, (fp, tps) in enumerate(tiles):
        y = 6 + r * 426
        out.paste(fp, (6, y))
        out.paste(tps[0], (6 + 640 + 6, y))
        out.paste(tps[1], (6 + 640 + 6 + 366, y))
    path = os.path.join(PREVIEW, "held.png")
    out.save(path)
    return path


def main():
    ok = True
    for item_id, builder in (("kojaku", build_kojaku), ("ginrei_kojaku", build_ginrei)):
        m = builder()
        set_display(m, item_id)
        names = write(m, item_id)
        errs = validate(item_id, names)
        print("%-14s %3d elements, %.2f texels/unit, %s" % (item_id, len(m.els), m.density, "OK" if not errs else "ERRORS"))
        for e in errs:
            print("   ", e)
            ok = False
    os.makedirs(PREVIEW, exist_ok=True)
    print(bows_sheet())
    print(stages_sheet())
    print(held_sheet())
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
