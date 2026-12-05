"""Menos Forest Gillian and Evolving Gillian (second generation).

Both reuse the approved Gillian build (mob_gillian.gillian: the cloak that widens to the ground, long thin arms,
big white hands, spike collar, feet under the hem) and its animation set, then:
  - recolour the cloak, replace the hood and mask with the variant's own, and scale to the variant's hitbox.
Forest Gillian (4.0 x 9.0): shorter and hunched - the head thrust forward and down in front of a humped back,
  long arms drooping to the knees; a ragged ash grey-green cloak with tatters hanging from the middle and the hem;
  pale quartz branches growing from the shoulders and back; a broad, flat mask with slanted slit eyes, a short
  broken-off nose, a crack across it, a cracked lower jaw and two tusks rising from the jaw corners. Its signature
  is the stomp (the Gillian special already is one).
Evolving Gillian (4.0 x 10.5): the black cloak split down the front, showing a forming white body inside (ribs
  round the Hollow hole, a sternum) and a half-grown bony arm reaching out of the split; bone spurs breaking through
  the shoulders; a unique long shield-shaped mask with a jagged chin, red chevrons on the brow and red stripes down
  from glowing red eyes, two red-tipped horns, a short hooked nose and a fanged grin. Its special is devouring: it
  seizes something with both hands and crams it into the opening jaw.
Bones as Gillian: root, body, cloak_1, cloak_2, head, jaw, cero, arm_*(_lower), leg_*(_lower).
"""
import math

from geo import rgb
from registry import mob
import mob_gillian
from sculpt import blob, spike, rseg, oseg, plate, curve, lerp, smat, limb
from anims2 import track, put, clip, follow
from kit_hollow import scale_model, ramp

RED = "#ff2a2a"


def vadd3(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def _recolour(mat, base, light, dark, edge):
    mat.base, mat.light, mat.dark, mat.edge = rgb(base), rgb(light), rgb(dark), rgb(edge)


def _strip_head(m):
    m.bones["head"].cubes = []
    m.bones["jaw"].cubes = []


def _hood(m, head, mats):
    blob(head, (0, 146.0, 1.5), (12.0, 14.0, 11.5), mats["cloak"], layers=6)


def _eyes(head, mats, glow=None):
    for sx in (-1, 1):
        ec = (sx * 4.6, 148.6, -13.5)
        for (a, b) in ((4.4, 3.0), (3.0, 4.4)):
            head.cube((a, b, 1.0), c=ec, mat=mats["dark"], dens=1.5)
        if glow:
            from geo import Mat
            from sculpt import glow_dot
            head.cube((1.8, 1.8, 0.4), c=(ec[0], ec[1], ec[2] - 0.5), mat=Mat(glow, style="flat"), dens=2.0).decal(
                "all", glow_dot(glow, 0.7, 0.7))
        rseg(head, (sx * 1.5, 152.0, -14.2), (sx * 8.0, 151.0, -12.6), 2.2, 1.6, mats["mask"], k=0.75, dens=1.5)
        rseg(head, (sx * 9.2, 150.0, -11.5), (sx * 8.0, 139.0, -11.0), 1.6, 3.6, mats["mask"], k=1.0, dens=1.5)


def _shift_tree(m, root, d):
    """Move a bone, its cubes, locators and every bone under it by d."""
    under = {root}
    for n in m.order:
        if m.bones[n].parent in under:
            under.add(n)
    for n in under:
        b = m.bones[n]
        b.pivot = tuple(b.pivot[i] + d[i] for i in range(3))
        b.locators = {k: tuple(v[i] + d[i] for i in range(3)) for k, v in b.locators.items()}
        for c in b.cubes:
            c.o = tuple(c.o[i] + d[i] for i in range(3))
            if c.piv is not None:
                c.piv = tuple(c.piv[i] + d[i] for i in range(3))


def _hand(low, wr, sgn, white, finger=16.0):
    """A big white Gillian hand hanging from the wrist point wr."""
    x, y, z = wr
    blob(low, (x + sgn * 0.4, y - 7.0, z), (3.6, 6.4, 6.0), white, layers=3, ring=2, dens=1.3)
    for i, dz in enumerate((-4.2, -1.4, 1.4, 4.2)):
        L = finger if i in (1, 2) else finger - 3
        b0 = (x + sgn * 0.4, y - 12.0, z + dz)
        spike(low, b0, (x + sgn * 1.6, y - 12.0 - L, z + dz * 1.15 - 2.0), 2.8, white, w1=1.0, n=3,
              bend=(sgn * 0.8, 0, -1.2), dens=1.3)
    spike(low, (x - sgn * 2.4, y - 8.0, z - 4.5), (x - sgn * 3.4, y - 19.0, z - 8.5), 2.6, white, w1=1.0, n=2,
          dens=1.3)


# ----------------------------------------------------------------------------- Menos Forest Gillian
@mob("forest_gillian")
def forest_gillian():
    m = mob_gillian.gillian()
    m.id = "forest_gillian"
    mats = m.mats
    _recolour(mats["cloak"], "#4a5046", "#6e7666", "#2e332b", "#151913")
    _recolour(mats["fold"], "#545b4f", "#78806f", "#353a31", "#1a1d17")
    _recolour(mats["mask"], "#dcd8c8", "#f2efe4", "#b4ae9c", "#7a7464")
    cloak, fold, mask = mats["cloak"], mats["fold"], mats["mask"]
    quartz = smat(m, "quartz", "#d4e2d6", light="#f4fcf4", dark="#a4b8aa", edge="#687e70", style="ivory", hl=0.1)
    rag = smat(m, "rag", "#646c5a", light="#868e7a", dark="#41473b", edge="#1e221b", style="robe")
    _strip_head(m)
    head, jaw = m.bones["head"], m.bones["jaw"]
    body, c1, c2 = m.bones["body"], m.bones["cloak_1"], m.bones["cloak_2"]
    # ---- the hunch: a hump over the shoulders and upper back; the head thrust forward and down in front of it
    blob(body, (0, 125.0, 5.0), (15.5, 9.5, 11.5), cloak, layers=4)
    blob(body, (0, 132.0, 8.0), (11.0, 6.0, 8.0), cloak, layers=3)
    blob(body, (0, 126.0, -8.0), (10.0, 5.0, 6.0), cloak, layers=2)        # the neck jutting forward
    _shift_tree(m, "head", (0, -12.0, -13.0))
    # ---- head: hood and a broad, flat mask
    blob(head, (0, 134.0, -9.5), (13.0, 11.0, 11.0), cloak, layers=5)
    face = plate(head, (0, 134.5, -21.1), 27.0, 16.0, 2.6, mask, layers=6, bulge=0.6, round_=0.45, dens=1.5)
    for sx in (-1, 1):                                       # slanted slit eyes under a heavy flat brow
        head.cube((6.0, 1.6, 1.0), c=(sx * 6.0, 137.4, -23.5), mat=mats["dark"], rot=(0, 0, sx * 14),
                  piv=(sx * 6.0, 137.4, -23.5), dens=1.5)
        rseg(head, (sx * 1.2, 140.2, -24.1), (sx * 11.0, 139.6, -22.7), 2.6, 1.6, mask, k=1.0, dens=1.5)
    # short broken nose: a stub with a jagged snapped end
    rseg(head, (0, 136.5, -23.1), (0, 133.0, -28.5), 4.6, 3.6, mask, k=0.8, dens=1.5)
    for dx, dy in ((-1.2, 0.8), (1.0, -0.6)):
        spike(head, (dx, 133.4 + dy, -27.9), (dx * 1.4, 133.8 + dy, -30.1), 1.6, mask, w1=0.5, n=1, dens=2.0)
    # a crack running across the mask from the brow to the cheek
    for p0, p1 in (((-3.0, 141.6, -23.7), (-1.0, 138.6, -23.9)), ((-1.0, 138.6, -23.9), (-3.5, 135.4, -23.8)),
                   ((-3.5, 135.4, -23.8), (-1.8, 131.4, -23.5))):
        oseg(head, p0, p1, 0.6, 0.5, mats["mouth"], dens=2.0)
    # the mouth: a wide straight slit with a row of short teeth
    oseg(head, (-9.0, 129.2, -23.3), (9.0, 129.2, -23.3), 1.0, 1.8, mats["mouth"], dens=2.0)
    for i in range(11):
        x = -7.5 + 1.5 * i
        spike(head, (x, 130.0, -23.5), (x, 128.6, -23.7), 1.1, mask, w1=0.4, n=1, dens=2.0)
    # the lower jaw: broad and cracked through, two tusks rising from its corners
    m.bones["jaw"].pivot = (0, 129.0, -15.5)
    for sx in (-1, 1):
        plate(jaw, (sx * 5.6, 126.0, -23.0), 10.0, 5.0, 2.4, mask, layers=3, bulge=0.4, round_=0.5, dens=1.5)
        spike(jaw, (sx * 9.8, 125.2, -24.0), (sx * 13.4, 134.5, -28.5), 3.0, mask, w1=0.6, n=3,
              bend=(sx * 1.2, 0, -0.8), dens=1.5)
    for i in range(10):
        x = -6.75 + 1.5 * i
        if abs(x) < 1.0:
            continue                                         # the crack: a gap in the teeth
        spike(jaw, (x, 127.6, -24.4), (x, 129.0, -24.6), 1.1, mask, w1=0.4, n=1, dens=2.0)
    jaw.locators = {"cero_origin": (0, 128.0, -27.5)}
    head.locators = {}
    m.bones["cero"].pivot = (0, 128.0, -27.5)
    # ---- long drooping arms: rebuild the forearms so the hands hang near the knees
    for side, sgn in (("left", 1), ("right", -1)):
        low = m.bones["arm_%s_lower" % side]
        low.cubes = []
        el = (sgn * 19.0, 94.0, -1.5)
        wr = (sgn * 22.5, 40.0, -6.0)
        limb(low, [el, wr], [6.4, 4.8], cloak, sub=3)
        blob(low, (wr[0], 40.6, wr[2]), (4.0, 2.6, 4.0), fold, layers=2, ring=2)
        _hand(low, wr, sgn, mats["white"], finger=17.0)
        for k, (y, L) in enumerate(((80.0, 12.0), (62.0, 10.0))):              # rags hanging off the sleeve
            p0 = lerp(el, wr, (94.0 - y) / 54.0)
            oseg(low, (p0[0] + sgn * 3.0, y, p0[2] + 1.0), (p0[0] + sgn * 4.2, y - L, p0[2] + 2.0), 3.0, 0.5, rag,
                 dens=1.0)
    # ---- tatters: strips hanging from the middle of the cloak and flaring at the hem
    nt = 14
    for k in range(nt):
        lam = 2 * math.pi * (k + 0.25) / nt
        sx_, sz_ = math.sin(lam), -math.cos(lam)
        L = 14.0 + 7.0 * ((k * 7) % 5) / 4.0
        r0, r1 = mob_gillian.cloak_r(78.0) + 1.0, mob_gillian.cloak_r(78.0 - L) + 3.6
        oseg(c1, (r0 * sx_, 78.0, r0 * mob_gillian.ZK * sz_), (r1 * sx_, 78.0 - L, r1 * mob_gillian.ZK * sz_),
             4.0, 0.6, rag, dens=1.0)
        lam2 = lam + math.pi / nt
        sx2, sz2 = math.sin(lam2), -math.cos(lam2)
        L2 = 8.0 + 6.0 * ((k * 3) % 4) / 3.0
        y0 = 18.0
        q0, q1 = mob_gillian.cloak_r(y0) + 0.8, mob_gillian.cloak_r(0) + 3.5
        oseg(c2, (q0 * sx2, y0, q0 * mob_gillian.ZK * sz2), (q1 * sx2, max(1.0, y0 - L2 - 6.0), q1 * mob_gillian.ZK * sz2),
             4.6, 0.6, rag, dens=1.0)
    # ---- quartz branches growing from the shoulders and the hump
    def branch(base, tip, w, twigs):
        spike(body, base, tip, w, quartz, w1=w * 0.25, n=3, dens=1.3)
        for f, d in twigs:
            p = lerp(base, tip, f)
            spike(body, p, (p[0] + d[0], p[1] + d[1], p[2] + d[2]), w * 0.55, quartz, w1=0.5, n=2, dens=1.3)
    for sx in (-1, 1):
        branch((sx * 12.0, 128.0, 2.0), (sx * 20.0, 146.0, 6.0), 3.6, [(0.45, (sx * 6.0, 5.0, -2.0)),
                                                                     (0.7, (-sx * 2.0, 6.0, 4.0))])
        branch((sx * 7.0, 130.0, 10.0), (sx * 9.0, 147.0, 18.0), 3.0, [(0.5, (sx * 5.0, 4.0, 3.0))])
        branch((sx * 14.0, 116.0, 9.0), (sx * 21.0, 124.0, 15.0), 2.4, [(0.6, (0.0, 5.0, 2.0))])
    branch((0.0, 122.0, 13.5), (0.0, 140.0, 22.0), 3.2, [(0.4, (-4.0, 5.0, 3.0)), (0.65, (4.0, 4.0, 2.0))])
    scale_model(m, 0.95)
    return m


# ----------------------------------------------------------------------------- Evolving Gillian
@mob("evolving_gillian")
def evolving_gillian():
    m = mob_gillian.gillian()
    m.id = "evolving_gillian"
    mats = m.mats
    _strip_head(m)
    head, jaw = m.bones["head"], m.bones["jaw"]
    mask = mats["mask"]
    redm = smat(m, "red", "#b3161c", light="#d8262c", dark="#860f14", edge="#4a080b", style="soft")
    _hood(m, head, mats)
    # a long shield-shaped mask (narrowing to a jagged chin), red chevrons on the brow, red stripes down the cheeks
    face = plate(head, (0, 145.0, -10.4), 21.0, 25.0, 3.4, mask, layers=8, bulge=1.8, round_=0.6, dens=1.5)
    for k, (w, y) in enumerate(((13.0, 134.6), (8.0, 132.4))):
        head.cube((w, 2.4, 3.0), c=(0, y, -11.6), mat=mask, dens=1.5)
    for sx in (-0.6, 0.6):
        spike(head, (sx * 3.0, 133.0, -11.8), (sx * 4.0, 127.5, -12.6), 2.6, mask, w1=0.5, n=2, dens=1.5)
    spike(head, (0, 132.0, -11.8), (0, 126.5, -12.4), 2.2, mask, w1=0.4, n=2, dens=1.5)

    def markings(fc):                          # red stripes running down from the eyes
        for cx in (0.27, 0.73):
            x = fc.fx(cx)
            for y in range(fc.h):
                fc.px(x, y, RED, glow=True)
                fc.px(x + (1 if cx > 0.5 else -1), y, RED)
    for c in face[3:7]:
        c.decal("north", markings)
    for i, y in enumerate((155.0, 152.6)):    # chevrons on the brow
        for sx in (-1, 1):
            oseg(head, (0, y - 1.6, -14.6 + 0.3 * i), (sx * 5.0, y + 0.8, -13.9 + 0.3 * i), 1.0, 1.0, redm, dens=2.0)
    # ---- the cloak split down the front: a dark opening with the forming white body inside it
    body = m.bones["body"]
    white = mats["white"]
    ZK = mob_gillian.ZK

    def front(y, x=0.0):
        r = mob_gillian.cloak_r(y)
        return -math.sqrt(max(0.0, (r * ZK) ** 2 * (1 - (x / r) ** 2))) - 0.6
    y0, y1 = 86.0, 124.0
    n = 10
    for i in range(n):
        ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        w = 9.5 * math.sin(math.pi * ((ya + yb) / 2 - y0) / (y1 - y0)) + 1.0
        z = front((ya + yb) / 2) - 0.2
        body.cube((2 * w, yb - ya + 0.1, 1.0), c=(0, (ya + yb) / 2, z), mat=mats["dark"], dens=1.0)
        for sx in (-1, 1):                     # torn flaps peeled back at the edges of the split
            body.cube((2.4, yb - ya + 0.2, 1.2), c=(sx * (w + 0.6), (ya + yb) / 2, z - 0.9), mat=mats["cloak"],
                      rot=(0, sx * 28, 0), piv=(sx * w, (ya + yb) / 2, z - 0.4), dens=1.0)
    for y in (120.0, 116.4, 103.0, 99.0, 95.0):                      # ribs round the hole
        w = 9.5 * math.sin(math.pi * (y - y0) / (y1 - y0)) - 0.6
        for sx in (-1, 1):
            oseg(body, (sx * 1.0, y, front(y) - 1.0), (sx * w, y - 1.6, front(y) - 0.6), 1.6, 1.4, white, dens=1.3)
    oseg(body, (0, 123.0, front(123.0) - 1.2), (0, 114.5, front(114.5) - 1.2), 2.4, 1.6, white, dens=1.3)   # sternum
    oseg(body, (0, 105.0, front(105.0) - 1.2), (0, 90.0, front(90.0) - 1.2), 2.0, 1.4, white, dens=1.3)    # spine
    # a half-grown bony arm reaching out of the split, its claw open
    a0 = (-5.0, 100.0, front(100.0) - 0.8)
    a1 = (-11.0, 92.0, front(100.0) - 9.0)
    a2 = (-13.0, 82.0, front(100.0) - 14.0)
    limb(body, [a0, a1, a2], [3.0, 2.4, 2.0], white, sub=1, dens=1.3)
    for dz, dx in ((-1.4, -0.6), (0.0, 0.0), (1.4, 0.6)):
        spike(body, a2, (a2[0] - 1.0 + dx, a2[1] - 5.0, a2[2] - 2.0 + dz), 1.3, white, w1=0.3, n=2, dens=1.5)
    # bone spurs breaking through the shoulders
    for sx in (-1, 1):
        for k, (dx, ln) in enumerate(((0.0, 9.0), (3.5, 6.5))):
            b0 = (sx * (9.0 + dx), 126.0, 3.0 + 2.0 * k)
            spike(body, b0, (sx * (14.0 + dx * 1.6), 126.0 + ln, 6.0 + 2.0 * k), 3.0, white, w1=0.5, n=2, dens=1.3)
            spike(body, vadd3(b0, (sx * 0.0, ln * 0.6, 0.0)), (sx * (15.5 + dx * 1.6), 126.0 + ln + 0.8, 6.4 + 2 * k),
                  1.0, redm, w1=0.3, n=1, dens=1.5)
    _eyes(head, mats, glow=RED)
    # two horns rising from the brow, curving up and out
    for sx in (-1, 1):
        pts = curve((sx * 6.0, 154.0, -8.0), (sx * 9.0, 162.0, -9.0), (sx * 12.0, 170.0, -6.0), (sx * 11.0, 178.0, 0.0), 5)
        for i in range(5):
            w = lerp(4.6, 1.2, i / 4)
            mt = mask if i < 3 else redm
            if i < 4:
                rseg(head, pts[i], pts[i + 1], w, w, mt, k=0.7, overlap=0.8, dens=1.3)
            else:
                spike(head, pts[i], pts[i + 1], w, mt, n=2, dens=1.3)
        rseg(head, (sx * 2.0, 156.0, -12.8), (sx * 6.0, 154.0, -11.6), 2.0, 1.4, redm, k=1.0, dens=1.5)  # brow mark
    spike(head, (0, 144.5, -12.5), (0, 139.0, -24.0), 4.6, mask, w1=1.0, h0=4.0, n=3, bend=(0, 1.6, 0), dens=1.5)
    # fanged grin
    oseg(head, (-7.0, 138.4, -13.3), (7.0, 138.4, -13.3), 1.0, 2.6, mats["mouth"], dens=2.0)
    for i in range(9):
        x = -6.0 + 1.5 * i
        L = 3.2 if i in (1, 7) else 1.6
        spike(head, (x, 139.4, -13.7), (x, 139.4 - L, -13.9), 1.1, mask, w1=0.4, n=1, dens=2.0)
    plate(jaw, (0, 135.0, -10.6), 16.0, 5.4, 3.0, mask, layers=3, bulge=1.0, dens=1.5)
    for i in range(8):
        x = -5.25 + 1.5 * i
        L = 3.0 if i in (0, 7) else 1.6
        spike(jaw, (x, 136.8, -13.4), (x, 136.8 + L, -13.6), 1.1, mask, w1=0.4, n=1, dens=2.0)
    # the tongue (Tongue Spear, Design/MobAttacks.md): lies in the mouth behind the teeth; attack.special scales it
    # out along -z from the pivot at its root
    tongue = m.bone("tongue", "jaw", (0, 138.0, -8.0))
    tmat = smat(m, "tongue", "#8a2434", light="#b33c4c", dark="#5c1422", edge="#2e0810", style="soft")
    for w, h, z0, z1 in ((2.6, 1.1, -8.0, -10.2), (2.0, 1.0, -10.2, -12.2), (1.1, 0.8, -12.2, -13.4)):
        tongue.cube((w, h, z0 - z1), c=(0, 138.0, (z0 + z1) / 2), mat=tmat, dens=2.0)
    scale_model(m, 1.05)
    m.params.update(anims=evolving_anims)
    return m


def evolving_anims(m):
    """Gillian set with the special replaced by devouring."""
    out = [a for a in mob_gillian.gillian_anims(m) if a.name != "attack.special"]
    Z = (0, 0, 0)
    cl = ["cloak_1", "cloak_2"]
    L = 2.2
    arms = track([(0, Z), (0.55, (-80, 0, 35), "out"), (0.8, (-75, 0, -5), "in"), (1.3, (-130, 0, -8), "io"),
                  (1.55, (-135, 0, -10)), (L, Z)])
    low = track([(0, Z), (0.55, (-20, 0, 0)), (0.8, (-30, 0, 0)), (1.3, (-70, 0, 0)), (1.55, (-75, 0, 0)), (L, Z)])
    bod = track([(0, Z), (0.55, (14, 0, 0), "out"), (0.8, (16, 0, 0)), (1.3, (-4, 0, 0)), (L, Z)])
    hd = track([(0, Z), (0.8, (10, 0, 0)), (1.3, (-18, 0, 0), "out"), (1.55, (-14, 0, 0)), (L, Z)])
    jw = track([(0, (2, 0, 0)), (0.8, (10, 0, 0)), (1.3, (48, 0, 0), "out"), (1.5, (50, 0, 0)), (1.62, (0, 0, 0), "in"),
                (1.75, (20, 0, 0)), (1.85, (0, 0, 0)), (L, (2, 0, 0))])

    def special(t):
        d = {}
        a = arms(t)
        put(d, "arm_left", rot=(a[0], 0, -a[2]))
        put(d, "arm_right", rot=(a[0], 0, a[2]))
        put(d, "arm_left_lower", rot=low(t))
        put(d, "arm_right_lower", rot=low(t))
        put(d, "body", rot=bod(t))
        put(d, "head", rot=hd(t))
        put(d, "jaw", rot=jw(t))
        follow(d, cl, lambda tt: (-bod(tt)[0] * 0.4, 0, 0), t, lag=0.15, gain=1.0, t0=0)
        return d
    out.append(clip(m, "attack.special", L, False, special))
    return out
