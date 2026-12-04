"""daiguren_hyorinmaru: Toshiro's Bankai. The sword stays Hyorinmaru's long katana; the ice dragon forms round it.
For the held model:
  * an ice dragon's head closes over the guard - the blade comes out of its wide-open jaws (upper jaw toward the
    back of the blade, lower jaw toward the edge, white crystal fangs), glowing eyes in dark sockets under a brow
    ridge, two horns lying back over the hilt; the gold star guard's points still pierce the ice;
  * two long cheek horns sweep back along the edge side of the hilt, over the fingers: the ice-dragon hand guard;
  * a pair of crystal dragon wings from the back of the head (spine side, up when held edge down): each a curved
    spar with three separate pointed crystal "fingers" spreading back, clear gaps between them;
  * the blade turned to ice: deep-blue back, faceted pale flats with frost creeping up from the jaws, a glowing
    edge, and crystals breaking out along it, thinning toward the tip.
1.3 m sword (heldkit.LENGTHS), the head and wings extra.
Glows: the eyes (15), the blade edge (8), the head, wings and crystals (6), the blade (3)."""
import heldkit as hk
import palettes as pl
import soulblade_parts as sb
import swordparts as sp
from held_hyorinmaru import star_guard
from heldkit import F, Mat

ID = "daiguren_hyorinmaru"
BLADE_LEN = 29.0


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.HYO_WRAP, pl.HYO_SAME, fitting=pl.GOLD, blade=pl.ICE, edge=pl.ICE, ha_alt=pl.ICE,
                          emit=3)
    ice_body = Mat("ice_body", sb.ICE_CLEAR, tone=2.6, noise=0.0, hl=1.6, rim=1.5, light=0.4, emit=6,
                   pattern=sb.facets(1.5, 0.9, 0.7))
    ice_dk = Mat("ice_dk", sb.ICE_CLEAR, tone=5.0, noise=0.0, hl=1.4, rim=1.3, light=0.4, emit=6,
                 pattern=sb.facets(1.3, 0.8, 0.6))
    ice_hi = Mat("ice_hi", sb.ICE_CLEAR, tone=1.0, noise=0.0, hl=0.8, rim=1.4, light=0.3, emit=8)
    socket = Mat("socket", sb.ICE_CLEAR, tone=7.4, noise=0.0, hl=0.6, rim=0.6, light=0.2, emit=6)
    fang = Mat("fang", sb.FROST, tone=0.8, noise=0.0, hl=0.3, rim=0.9, light=0.2, emit=8)
    eye = Mat("eye", sb.ICE_GLOW, tone=3.0, noise=0.0, hl=0.0, rim=0.0, light=0.0, ao=0.0, emit=15)
    spine = Mat("spine", sb.ICE_CLEAR, tone=5.4, noise=0.0, streak=0.2, hl=1.6, rim=0.8, emit=3)
    flat = Mat("flat", sb.ICE_CLEAR, tone=3.0, noise=0.0, hl=1.2, rim=0.6, emit=3, alts=[sb.FROST])
    ha = Mat("ha", sb.ICE_CLEAR, tone=1.8, noise=0.0, hl=1.0, rim=0.6, emit=3, alts=[sb.FROST])
    edge = Mat("edge", sb.ICE_GLOW, tone=1.4, noise=0.0, hl=0.8, rim=0.5, emit=8)
    gold_hi = Mat("gold_hi", pl.GOLD, tone=0.9, noise=0.08, hl=1.2, rim=0.9)
    strips = [(0.22, 1.0, spine), (0.55, 0.84, flat), (0.84, 0.5, ha), (1.0, 0.22, edge)]
    L = sp.katana(m, mats, blade_len=BLADE_LEN, width=2.55, width_tip=2.0, thick=0.74, curve=1.1, hilt_len=8.6,
                  rings=5, strips=strips, habaki=False,
                  guard=lambda m_, b, y0, y1: star_guard(m_, b @ F(ry=45), y0, y1, mats["fit"], gold_hi))
    # frost creeping up the flats from the jaws (set once the layout is known; painting happens at write())
    fr_ =sb.frost_creep(L.GUARD1 + 4.0, L.GUARD1 + 16.0, dmax=1.2, scale=1.8, power=1.5)
    flat.pattern = sb.combine(sb.facets(3.2, 0.7, 0.5), fr_)
    ha.pattern = sb.combine(sb.facets(3.2, 0.7, 0.4), fr_)
    b = L.base
    g = b @ F((0, L.GUARD1, 0))          # on the axis at the top of the guard; blade along +Y, edge +X

    # ---- the dragon's head round the guard: skull, brow, eyes in sockets
    m.box((-2.9, -2.9, -1.75), (2.2, 0.4, 1.75), ice_body, g, "skull")
    m.box((-2.5, -3.6, -1.35), (1.7, -2.8, 1.35), ice_dk, g, "skull_back")
    m.box((-2.4, 0.3, -1.4), (1.6, 1.3, 1.4), ice_dk, g, "skull_front")
    m.box((-3.5, -1.4, -1.35), (-2.7, 1.2, 1.35), ice_dk, g @ F(rz=-10), "brow")
    for sz in (-1, 1):
        m.box((-2.6, -0.1, sz * 1.42 - 0.1), (-0.9, 0.95, sz * 1.42 + 0.1), socket, g @ F(rz=-12), "socket")
        m.box((-2.3, 0.1, sz * 1.52 - 0.08), (-1.3, 0.7, sz * 1.52 + 0.08), eye, g @ F(rz=-12), "eye")
    # upper jaw: toward the back of the blade, opened wide (a V with the blade in the middle)
    uj = g @ F((-1.6, 0.9, 0), rz=24)
    m.box((-1.3, 0, -1.1), (0.2, 3.0, 1.1), ice_body, uj, "jaw_up")
    m.box((-1.05, 2.9, -0.85), (0.15, 5.0, 0.85), ice_body, uj, "snout")
    m.box((-1.3, 4.6, -0.6), (-0.1, 5.8, 0.6), ice_dk, uj, "nose")
    for k, y in enumerate((0.7, 1.9, 3.1, 4.3)):
        for sz in (-1, 1):
            sb.spike(m, uj @ F((0.15, y, sz * 0.62), rz=-96), 1.0 - 0.1 * k, 0.44, 0.3, [fang], steps=2,
                     name="fang")
    # lower jaw: toward the edge, dropped open
    lj = g @ F((1.7, 0.8, 0), rz=-26)
    m.box((-0.2, 0, -0.95), (1.1, 2.8, 0.95), ice_body, lj, "jaw_low")
    m.box((-0.1, 2.7, -0.7), (0.85, 4.2, 0.7), ice_dk, lj, "chin")
    for k, y in enumerate((0.7, 1.9, 3.1)):
        for sz in (-1, 1):
            sb.spike(m, lj @ F((-0.15, y, sz * 0.5), rz=96), 0.9 - 0.1 * k, 0.4, 0.28, [fang], steps=2,
                     name="fang")
    # two horns lying back over the hilt (spine side)
    for sz in (-1, 1):
        sb.spike(m, g @ F((-2.6, -3.0, sz * 0.8), rz=163, rx=sz * 10), 4.8, 0.95, 0.75, [ice_dk, ice_body, ice_hi],
                 steps=4, curl=-6, name="horn")
        # cheek horns sweeping back along the edge side of the hilt: the hand guard
        sb.spike(m, g @ F((1.9, -2.8, sz * 0.95), rz=186, rx=sz * 8), 6.2, 0.9, 0.7, [ice_body, ice_dk, ice_hi],
                 steps=4, curl=4, name="cheek_horn")

    # ---- wings: a curved spar from the back of the head and three separate crystal fingers spreading back
    for sz in (-1, 1):
        root = g @ F((-2.2, -1.3, sz * 1.3), ry=-sz * 28)
        loc = F(rz=80)
        joints = []
        for i, (ln, w) in enumerate(((3.0, 0.85), (2.8, 0.66), (2.4, 0.5))):
            m.box((-w / 2, 0, -0.3), (w / 2, ln + 0.05, 0.3), ice_dk if i == 0 else ice_body, root @ loc, "spar")
            loc = loc @ F((0, ln, 0), rz=20)
            joints.append(loc.t.copy())
        sb.spike(m, root @ loc, 1.8, 0.42, 0.28, [ice_hi], steps=2, name="spar_tip")
        for jt, ang, ln, w in zip(joints, (195, 180, 165), (5.0, 5.6, 5.0), (1.3, 1.25, 1.1)):
            sb.spike(m, root @ F(jt, rz=ang), ln, w, 0.28, [ice_body, ice_body, ice_hi], steps=3, curl=-3,
                     name="finger")

    # ---- crystals breaking out along the blade beyond the jaws, thinning toward the tip
    for k, (s, side, ln, ang) in enumerate(((6.4, -1, 2.6, 34), (7.6, 1, 2.2, -36), (9.2, -1, 2.0, 38),
                                             (11.0, 1, 1.6, -40), (13.0, -1, 1.3, 40), (15.4, -1, 1.0, 42))):
        x = side * 1.15 - 0.03 * s
        sb.crystal(m, g @ F((x, s, 0.0), rz=ang, rx=12 * (1 if k % 2 else -1)), ln, 0.34 - 0.025 * k,
                   ice_body, ice_hi)
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP), fp_rot=(0, 105, 18), fp_nudge=(0, 1.5, 0))
    return m
