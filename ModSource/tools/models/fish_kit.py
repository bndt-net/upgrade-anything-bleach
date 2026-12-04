"""Shared fish builder and animation set for the passive fish (spirit_koi, rukon_ayu).

A fish is described by a spec dict (see mob_spirit_koi.py / mob_rukon_ayu.py) and built as:
  root
  body                 front of the fish: snout, eyes, gills, barbels, the thickest part   (pivot mid-body)
    fin_left/right     pectoral fins (flat, drooping outward)
    body_rear          the back half                                                        (pivot at the joint)
      fin_dorsal       the dorsal fin (+ adipose fin on fish that have one)
      fin_pelvic_left/right, anal fin (static, in body_rear)
      tail_1           the narrow tail stalk (caudal peduncle)
        tail_2         the tail fin (or its front half)
          tail_3       the back half of a long tail fin (optional)
No bone is named `head`: the renderer would turn it toward the look direction and twist the fish.
Faces north (-Z) like every mob in the mod.

Animations (names the Creature lane plays): move.swim, misc.idle, misc.flop (on land, lying on its side),
misc.die.
"""
import math

import numpy as np

from sculpt import oseg, smat
from anims2 import track, put, clip, wave
from kit_hollow import ramp
from passive_kit import loft, flat_poly, neutral, paint_all


def build_fish(m, P, body_col, fin_col, eye_col=("#151515", "#c9a64a"), barbel_mat=None):
    """Build the fish described by spec P onto model m.
    body_col(x, y, z, face) / fin_col(kind)(x, y, z, face): positional colour functions (see passive_kit)."""
    Y = P["Y"]
    tint = neutral(m, "body", noise=0.02, ao=0.1, curve=0.0, hl=0.04)
    eye_m = smat(m, "eye", eye_col[0], light="#3a3a3a", dark="#0a0a0a", edge="#000000", style="soft", ao=0.0,
                 noise=0.0)
    mouth = smat(m, "mouth", P.get("mouth_col", "#3a2224"), style="soft", ao=0.0, noise=0.0)

    body = m.bone("body", "root", (0, Y, P["z_body"]))
    loft(body, P["front"], tint)
    rear = m.bone("body_rear", "body", (0, Y, P["z_rear"]))
    loft(rear, P["rear"], tint)
    t1 = m.bone("tail_1", "body_rear", (0, Y, P["z_t1"]))
    loft(t1, P["stalk"], tint)

    # eyes: a dark pupil with a thin gold ring
    ec, es = P["eye"]
    ring = eye_col[1]

    def eye_decal(fc):
        fc.rect(0, 0, -1, -1, ring)
        fc.ellipse(0.5, 0.5, 0.36, 0.36, eye_col[0])
        fc.px(fc.w // 2 - 1, fc.h // 2 - 1, "#e8e8e8")
    for sx in (-1, 1):
        c = body.cube(es, c=(sx * ec[0], ec[1], ec[2]), mat=eye_m, dens=P.get("eye_dens", 2.0))
        c.decal("east" if sx < 0 else "west", eye_decal)
    mc, ms = P["mouth"]
    body.cube(ms, c=mc, mat=mouth, dens=1.5)
    if P.get("barbels"):
        bm = barbel_mat or smat(m, "barbel", "#d9cfc0", style="soft", ao=0.0)
        for p0, p1, w in P["barbels"]:
            for sx in (-1, 1):
                oseg(body, (sx * p0[0], p0[1], p0[2]), (sx * p1[0], p1[1], p1[2]), w, w, bm, overlap=0.05, dens=1.5)

    # tail fin: one outline split over tail_2 (and tail_3)
    cpoly = P["caudal"]
    fins = {}

    def finmat(kind):
        if kind not in fins:
            fins[kind] = smat(m, "fin_" + kind, "#b4b4b4", style="flat", noise=0.0)
        return fins[kind]
    t2 = m.bone("tail_2", "tail_1", (0, Y, P["z_t2"]))
    split = P.get("z_t3")
    ct = P.get("fin_thick", 0.22)
    flat_poly(t2, cpoly, "yz", (0, Y, 0), ct, finmat("caudal"), step=P.get("fin_step", 0.4),
              brange=(-1e9, split if split else 1e9))
    if split:
        t3 = m.bone("tail_3", "tail_2", (0, Y, split))
        flat_poly(t3, cpoly, "yz", (0, Y, 0), ct, finmat("caudal"), step=P.get("fin_step", 0.4), brange=(split, 1e9))

    # dorsal (+ adipose) fin on the back half
    dz = m.bone("fin_dorsal", "body_rear", P["dorsal_pivot"])
    flat_poly(dz, P["dorsal"], "yz", (0, P["dorsal_y"], 0), ct, finmat("dorsal"), step=P.get("fin_step", 0.4))
    if P.get("adipose"):
        flat_poly(rear, P["adipose"], "yz", (0, P["adipose_y"], 0), ct, finmat("dorsal"), step=0.3)
    # anal fin under the back half
    flat_poly(rear, P["anal"], "yz", (0, P["anal_y"], 0), ct, finmat("anal"), step=0.35)

    # pectoral fins (bones, they paddle) and pelvic fins (fixed)
    for side, sx in (("left", 1), ("right", -1)):
        pv = P["pec_pivot"]
        b = m.bone("fin_" + side, "body", (sx * pv[0], pv[1], pv[2]), rot=(0, sx * P["pec_sweep"], sx * P["pec_droop"]))
        flat_poly(b, P["pec"], "xz", (sx * pv[0], pv[1], pv[2]), ct, finmat("pec"), step=0.3, sign=sx)
        pv = P["pel_pivot"]
        b = m.bone("fin_pelvic_" + side, "body_rear", (sx * pv[0], pv[1], pv[2]), rot=(0, 0, sx * P["pel_droop"]))
        flat_poly(b, P["pel"], "xz", (sx * pv[0], pv[1], pv[2]), ct, finmat("pel"), step=0.3, sign=sx)

    paint_all(m, tint, body_col)
    for kind, mt in fins.items():
        paint_all(m, mt, fin_col(kind))
    return m


# ============================================================================= animations
def fish_anims(m, A):
    """A: timing and amplitudes. swim / idle period (s), sway amplitudes per bone (deg), fin paddle (deg),
    flop period, hw (half width of the fish, its height when lying on its side), Y (body centre)."""
    chain = [b for b in ("body", "body_rear", "tail_1", "tail_2", "tail_3") if m.has(b)]
    out = []
    Y, hw = A["Y"], A["hw"]

    def sway(d, t, L, amps, lag=0.11, phase=0.0):
        for i, b in enumerate(chain):
            put(d, b, rot=(0, amps[i] * wave(t, L, phase - lag * i), 0))

    def pecs(d, t, L, amp, sweep, phase=0.0):
        for side, sg in (("left", 1), ("right", -1)):
            ph = phase + (0.0 if sg > 0 else 0.5)
            put(d, "fin_" + side, rot=(0, sg * sweep * wave(t, L, ph + 0.25), sg * amp * wave(t, L, ph)))

    # ---- swim: a wave travelling down the body into the tail, fins paddling
    L = A["swim"]

    def swim(t):
        d = {}
        sway(d, t, L, A["swim_amp"])
        put(d, "root", pos=(0, A.get("bob", 0.15) * wave(t, L / 2, 0.1), 0))
        pecs(d, t, L / 2, A["fin"], A["fin"] * 0.6)
        put(d, "fin_dorsal", rot=(0, 0, 5 * wave(t, L, -0.3)))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_pelvic_" + side, rot=(0, 0, sg * 6 * wave(t, L / 2, 0.2)))
        return d
    out.append(clip(m, "move.swim", L, True, swim, fps=max(12, int(round(10 / L * 2)))))

    # ---- idle: hovering in place, a slow tail sway, the fins fanning to hold position
    L = A["idle"]

    def idle(t):
        d = {}
        sway(d, t, L, A["idle_amp"], lag=0.13)
        put(d, "root", pos=(0, 0.3 * wave(t, L, 0.2), 0), rot=(1.5 * wave(t, L, 0.45), 0, 0))
        pecs(d, t, L / 4, A["fin"] * 0.9, A["fin"] * 0.4)
        put(d, "fin_dorsal", rot=(0, 0, 3 * wave(t, L, -0.2)))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_pelvic_" + side, rot=(0, 0, sg * 5 * wave(t, L / 4, 0.4)))
        return d
    out.append(clip(m, "misc.idle", L, True, idle, fps=12))

    # ---- flop: stranded on land, lying on its side, flexing and slapping in uneven hops
    L = A["flop"]
    K = track([(0, (0,)), (0.12 * L, (1.0,), "out"), (0.3 * L, (-0.55,), "io"), (0.42 * L, (0.1,), "io"),
               (0.55 * L, (0,)), (0.64 * L, (-0.8,), "out"), (0.8 * L, (0.45,), "io"), (L, (0,), "io")])
    H = track([(0, (0,)), (0.1 * L, (1.0,), "out"), (0.24 * L, (0,), "in"), (0.3 * L, (0.2,), "out"),
               (0.36 * L, (0,), "in"), (0.62 * L, (0,)), (0.7 * L, (0.6,), "out"), (0.82 * L, (0,), "in"), (L, (0,))])

    def flop(t):
        d = {}
        k = K(t)[0]
        h = H(t)[0]
        # lying on its left side: roll 90 degrees and move the centre back over the feet, resting on its flank
        put(d, "root", rot=(0, 0, 90 + 8 * k), pos=(-Y, hw + A["hop"] * h, 0))
        amps = A["flop_amp"]
        for i, b in enumerate(chain):
            put(d, b, rot=(0, amps[i] * k, 0))
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, sg * 10 * k, sg * 20 * wave(t, L / 3)))
        put(d, "fin_dorsal", rot=(0, 0, 10 * k))
        return d
    out.append(clip(m, "misc.flop", L, True, flop, fps=max(20, int(round(14 / L)))))

    # ---- die: a few convulsions that fade, the fins clamp to the body, it goes stiff and sinks a little
    L = A["die"]

    def die(t):
        d = {}
        f = 1 - ramp(t, 0.0, 0.75 * L)
        s = math.sin(t / L * 2 * math.pi * 3.0)
        for i, b in enumerate(chain):
            put(d, b, rot=(0, A["swim_amp"][i] * 1.4 * f * s + (6 + 2 * i) * (1 - f), 0))
        k = ramp(t, 0.0, 0.4 * L)
        for side, sg in (("left", 1), ("right", -1)):
            put(d, "fin_" + side, rot=(0, sg * 35 * k, -sg * 25 * k))
            put(d, "fin_pelvic_" + side, rot=(0, 0, -sg * 20 * k))
        put(d, "fin_dorsal", rot=(-25 * k, 0, 0), scl=(1, 1 - 0.5 * k, 1))
        # roll over onto its side, a little past (belly turning up), and settle a touch lower. The mod's renderer
        # has no death tip-over (EntityClient.MobRenderer.getDeathMaxRotation = 0), so the roll is all here.
        # The position keeps the body centre over the feet while rolling: rolling by th about z moves the centre
        # (0, Y) to (Y sin th, Y cos th); the centre ends at height hw (resting on its flank) minus the sink.
        g = ramp(t, 0.2 * L, 0.8 * L)
        th = math.radians(100 * g)
        sink = 0.4 * ramp(t, 0.6 * L, L)
        cy = Y + (hw - Y) * g - sink
        put(d, "root", rot=(0, 0, 100 * g), pos=(-Y * math.sin(th), cy - Y * math.cos(th), 0))
        return d
    out.append(clip(m, "misc.die", L, "hold", die, fps=24))
    return out
