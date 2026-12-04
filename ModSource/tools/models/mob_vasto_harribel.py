"""Harribel, Vasto Lorde form (second generation).

A slim, human-proportioned woman (dark tan skin) in white bone armour: a breastplate and back plate, plated hips
and armoured shins, and a bone mask that covers the lower half of her face like a shark's jaw (a row of teeth
across it). A tall shark fin of bone rises from her right shoulder; her right forearm ends in a broad flat blade
with an open slot down its middle. Short, ragged blonde hair with three braids at the back; green eyes.
Hitbox 0.8 x 2.0 blocks (12.8 x 32 px); the fin and blade reach outside it.
Bones: root, body, head, jaw, cero, arm_*(_lower), leg_*(_lower), fin, blade, braid_1..3.
"""
import math

from geo import Model
from parts import hole, cero_marker
from registry import mob
from sculpt import blob, limb, spike, rseg, oseg, smat, plate, curve, lerp, vadd
from anims2 import track, put, clip, follow, wave
from kit_hollow import humanoid2, vasto_set, ramp

GREEN = "#3ad18a"


@mob("vasto_harribel")
def vasto_harribel():
    m = Model("vasto_harribel", density=3.0, tex_max=512, rig="biped")
    skin = smat(m, "skin", "#a8744c", light="#c08b60", dark="#8a5c3a", edge="#55361f", style="soft", ao=0.12, hgrad=0.06)
    arm = smat(m, "armour", "#eeebe2", light="#fdfcf8", dark="#c9c4b6", edge="#878174", style="ivory", ao=0.1)
    hair = smat(m, "hair", "#e6c35a", light="#f7dc84", dark="#c39b38", edge="#7d5f1b", style="shag")
    teeth = smat(m, "teeth", "#f6f3ea", light="#ffffff", dark="#d3cdbe", edge="#958d7f", style="ivory", ao=0.0)
    steel = smat(m, "blade", "#e7e4dc", light="#fbfaf6", dark="#bdb7aa", edge="#77715f", style="ivory", ao=0.0)
    dark = m.mat("dark", "#140c10", style="flat")

    P = humanoid2(m, skin, H=31.0, wide=0.95, female=True, lower_leg=arm, foot=arm, claw_mat=arm, dens=1.0)
    s = P["s"]
    body, head = m.bones["body"], m.bones["head"]
    # ------------------------------------------------------------------ armour
    plate(body, (0, 22.9 * s, -1.9 * s), 6.0, 4.6 * s, 0.9, arm, layers=4, bulge=0.6)          # breastplate
    plate(body, (0, 23.0 * s, 1.9 * s), 6.0, 4.6 * s, 0.8, arm, layers=3, bulge=0.0)           # back plate
    blob(body, (0, 25.4 * s, 0.2), (3.0, 0.8, 1.9), arm, layers=1, ring=2)                       # collar
    for sx in (-1, 1):                                                                            # hip plates
        c = (sx * 2.6, 15.6 * s, -0.4)
        body.cube((1.0, 4.0, 3.8), c=c, mat=arm, rot=(0, 0, sx * -12), piv=c)
    plate(body, (0, 15.8 * s, -1.9), 4.4, 3.0, 0.6, arm, layers=2, bulge=0.3)
    hole(body, (0, 19.0 * s, -1.6), (1.4, 1.4), "north", rim_mat=arm, rim=0.3, depth=0.3)
    for side, sgn in (("left", 1), ("right", -1)):
        a = m.bones["arm_" + side]
        blob(a, (sgn * 4.2, 25.6 * s, 0), (1.5, 1.1, 1.6), arm, layers=2, ring=2)               # pauldron
    # the shark fin from the right shoulder: stacked tapering plates curving back
    fin = m.bone("fin", "arm_right", (-4.2, 26.0 * s, 0.6))
    pts = curve((-4.4, 26.0 * s, 0.6), (-4.8, 29.0 * s, 1.6), (-4.6, 32.0 * s, 3.6), (-3.8, 34.2 * s, 6.2), 4)
    for i in range(4):
        L = lerp(4.2, 1.2, i / 3)
        oseg(fin, pts[i], pts[i + 1], 0.7, L, arm, overlap=0.4, roll=0)
    # the blade on the right forearm
    wr = P["wr_right"]
    el = P["el_right"]
    lowr = m.bones["arm_right_lower"]
    rseg(lowr, lerp(el, wr, 0.1), wr, 1.9, 1.9, arm, k=0.7)                                   # bracer
    bl = m.bone("blade", "arm_right_lower", wr)
    top = (wr[0], wr[1] - 0.5, wr[2] - 0.4)
    tip = (wr[0], wr[1] - 10.0, wr[2] - 2.0)
    for k in range(3):
        a, b = lerp(top, tip, k / 3), lerp(top, tip, (k + 1) / 3)
        wdt = lerp(4.2, 2.0, (k + 0.5) / 3)
        c = oseg(bl, a, b, 0.6, wdt, steel, overlap=0.3, dens=1.5)
    spike(bl, tip, vadd(tip, (0, -2.4, -0.4)), 0.6, steel, n=1, h0=2.0)
    oseg(bl, lerp(top, tip, 0.2), lerp(top, tip, 0.75), 0.7, 0.9, dark, dens=2.0)            # open slot
    cero_marker(m, "blade", tip)

    # ------------------------------------------------------------------ head: lower-face jaw mask, hair, braids
    hc, hr = P["head_c"], P["head_r"]
    blob(head, hc, hr, skin, layers=3, dens=1.3)
    face = head.cube((2.6 * s, 1.2 * s, 0.25), c=(0, hc[1] + 0.35 * s, -hr[2] - 0.05), mat=skin, dens=4.0)

    def eyes(fc):
        for cx in (0.27, 0.73):
            fc.ellipse(cx, 0.5, 0.15, 0.3, "#1a1210")
            fc.ellipse(cx, 0.5, 0.08, 0.22, GREEN, glow=True)
    face.decal("north", eyes)
    # bone mask over mouth and jaw, wrapping the cheeks, a row of teeth across the front
    jaw = m.bone("jaw", "head", (0, hc[1] - 0.6 * s, 0))
    plate(jaw, (0, hc[1] - 1.2 * s, -hr[2] + 0.2), 4.4 * s, 2.6 * s, 0.9, arm, layers=3, bulge=0.5, dens=1.5)
    for sx in (-1, 1):
        rseg(jaw, (sx * 2.0 * s, hc[1] - 0.3 * s, -1.4 * s), (sx * 1.6 * s, hc[1] - 2.2 * s, -1.0 * s), 0.6, 1.2, arm,
             k=1.0, dens=1.5)
    for i in range(7):
        x = (-1.5 + 0.5 * i) * s
        spike(jaw, (x, hc[1] - 0.6 * s, -hr[2] - 0.55), (x, hc[1] - 1.3 * s, -hr[2] - 0.6), 0.4, teeth, n=1, w1=0.15,
              dens=2.0)
    # hair: a cap with ragged fringe and side locks
    blob(head, (hc[0], hc[1] + 0.4 * s, hc[2] + 0.6), (hr[0] * 1.12, hr[1] * 0.9, hr[2] * 1.02), hair, layers=3,
         ylim=(0.3, 1.0))
    blob(head, (hc[0], hc[1] - 0.2 * s, hc[2] + 1.0), (hr[0] * 1.1, hr[1] * 0.9, hr[2] * 0.75), hair, layers=2, ring=2)
    for i, x in enumerate((-1.4, -0.5, 0.5, 1.4)):
        spike(head, (x * s, hc[1] + 1.7 * s, -hr[2] + 0.4), (x * 1.2 * s, hc[1] + 0.95 * s, -hr[2] - 0.3), 0.9, hair, n=1)
    for sx in (-1, 1):
        oseg(head, (sx * 2.15 * s, hc[1] + 1.0 * s, -0.4), (sx * 2.3 * s, hc[1] - 1.6 * s, -0.2), 0.6, 1.6, hair)
    par = "head"
    for k, x in enumerate((-1.0, 0.0, 1.0)):
        p0 = (x * s, hc[1] + 0.2 * s, hr[2] + 0.2)
        p1 = (x * 1.2 * s, hc[1] - 3.6 * s, hr[2] + 0.8)
        b = m.bone("braid_%d" % (k + 1), "head", p0)
        oseg(b, p0, p1, 0.8, 0.8, hair, overlap=0.2)
        spike(b, p1, vadd(p1, (0, -1.2, 0.1)), 0.8, hair, n=1)

    m.params.update(anims=harribel_anims, hs=s)
    return m


def harribel_anims(m):
    Z = (0, 0, 0)
    braids = ["braid_1", "braid_2", "braid_3"]

    def extra(d, t, name):
        for i, b in enumerate(braids):
            put(d, b, rot=(2 * wave(t, 2.0, -0.1 * i), 0, 2 * wave(t, 2.4, 0.2 * i)))

    # cast: Ola Azul - the blade raised level, energy gathers along it, then a hard forward slash
    Lc = 1.5
    arm = track([(0, Z), (0.4, (-85, 25, 0), "out"), (1.05, (-88, 26, 0)), (1.2, (-70, -30, 0), "in"), (Lc, Z)])
    bod = track([(0, Z), (0.4, (0, 22, 0), "out"), (1.05, (0, 24, 0)), (1.2, (6, -18, 0), "in"), (Lc, Z)])

    def cast(t):
        d = {}
        tr = 0.4 * math.sin(t * 55) if 0.4 < t < 1.05 else 0
        put(d, "arm_right", rot=vadd(arm(t), (tr, 0, 0)))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=(0, -bod(t)[1] * 0.7, 0))
        put(d, "arm_left", rot=(8, 0, -10))
        put(d, "leg_left", rot=(-12 * ramp(t, 0, 0.4) * (1 - ramp(t, 1.25, Lc)), 0, 0))
        extra(d, t, "attack.cast")
        return d
    cast_clip = clip(m, "attack.cast", Lc, False, cast)

    # special: La Gota - a spinning double slash, the blade sweeping a full circle at waist height
    L = 1.6
    spin = track([(0, Z), (0.45, (0, 40, 0), "out"), (1.05, (0, -320, 0), "io"), (1.25, (0, -360, 0), "out"), (L, (0, -360, 0))])
    arm = track([(0, Z), (0.45, (-80, 0, 40), "out"), (1.05, (-90, 0, 60)), (1.3, (-40, 0, 20), "out"), (L, Z)])
    rp = track([(0, Z), (0.45, (0, -1.5, 0), "out"), (1.05, (0, -0.5, -3.0)), (L, Z)])

    def special(t):
        d = {}
        v = spin(t)
        put(d, "root", rot=(0, v[1] + (360 if t >= 1.25 else 0) * 0, 0), pos=rp(t))
        put(d, "arm_right", rot=arm(t))
        put(d, "arm_left", rot=(-30 * ramp(t, 0.3, 0.5) * (1 - ramp(t, 1.2, L)), 0, -40 * ramp(t, 0.3, 0.5) *
                                (1 - ramp(t, 1.2, L))))
        put(d, "body", rot=(10 * ramp(t, 0.3, 0.6) * (1 - ramp(t, 1.2, L)), 0, 0))
        k = ramp(t, 0.3, 0.5) * (1 - ramp(t, 1.2, L))
        put(d, "leg_left", rot=(-20 * k, 0, -8 * k))
        put(d, "leg_right", rot=(15 * k, 0, 8 * k))
        put(d, "leg_right_lower", rot=(25 * k, 0, 0))
        for i, b in enumerate(braids):
            put(d, b, rot=(-25 * k, 0, 15 * k))
        return d
    special_clip = clip(m, "attack.special", L, False, special)
    return vasto_set(m, special_clip, cast=cast_clip, extra=extra)
