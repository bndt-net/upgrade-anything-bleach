"""daiguren_hyorinmaru: Toshiro's Bankai - Hyorinmaru's long katana turned to ice: an ice blade, the bronze star
guard gripped by ice dragon claws, and a pair of feathered ice wings spreading from the guard over the back of
the blade. 1.3 m sword (heldkit.LENGTHS), the wings extra and big."""
import heldkit as hk
import palettes as pl
import swordparts as sp
from held_hyorinmaru import star_guard
from heldkit import F, Mat

ID = "daiguren_hyorinmaru"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.HYO_WRAP, pl.HYO_SAME, fitting=pl.BRONZE, blade=pl.ICE, edge=pl.ICE, ha_alt=pl.ICE)
    mats["spine"].ramp = pl.ICE_DEEP
    mats["spine"].tone = 3.0
    bronze_hi = Mat("bronze_hi", pl.BRONZE, tone=1.2, noise=0.18, hl=1.2, rim=0.8)
    L = sp.katana(m, mats, blade_len=29.0, width=2.55, width_tip=2.0, thick=0.74, curve=1.1, hilt_len=8.6,
                  rings=5, guard=lambda m_, b, y0, y1: star_guard(m_, b @ F(ry=45), y0, y1, mats["fit"], bronze_hi))
    ice = Mat("ice", pl.ICE, tone=2.2, noise=0.12, hl=1.2, rim=0.8)
    ice_dk = Mat("ice_dk", pl.ICE_DEEP, tone=3.4, noise=0.12, hl=1.0, rim=0.7)
    feather = Mat("feather", pl.ICE, tone=1.8, noise=0.1, hl=1.1, rim=0.8, pattern=pl.bands_along_y(1.6, 0.18, 0.9))
    feather_dk = Mat("feather_dk", pl.ICE_DEEP, tone=2.4, noise=0.1, hl=1.0, rim=0.7)
    b = L.base
    # ---- ice claws: four curved talons over the guard, reaching back along the hilt
    for a in (20, 110, 200, 290):
        f = b @ F(ry=a) @ F((1.25, L.GUARD1 + 0.6, 0), rz=180 - 18)
        sp.tongue(m, f, 5.0, 0.9, [ice_dk, ice, ice], curl=-14, steps=3, thick=0.8)
    # ---- wings: from the guard over the spine (-X, up when held edge down), feathers fanned
    for sz in (-1, 1):
        root = b @ F((-1.2, L.GUARD1 + 0.8, sz * 0.9), ry=-sz * 28)
        m.box((-2.2, -0.8, -0.5), (0.5, 2.2, 0.5), ice_dk, root, "wing_root")
        feathers = [(22, 19.0, 2.8), (38, 17.5, 2.7), (54, 15.5, 2.6), (70, 13.5, 2.5), (86, 11.5, 2.3),
                    (102, 9.5, 2.1), (118, 7.5, 1.9)]
        for k, (rz, ln, w) in enumerate(feathers):
            f = root @ F((-0.4, 0.6, 0), rz=rz)
            mat = feather if k % 2 == 0 else feather_dk
            m.box((-w / 2, 0, -0.22), (w / 2, ln * 0.8, 0.22), mat, f, "feather")
            f2 = f @ F((0, ln * 0.8 - 0.05, 0), rz=-10)
            m.box((-w * 0.32, 0, -0.18), (w * 0.32, ln * 0.2, 0.18), mat, f2, "feather_tip")
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP), fp_rot=(0, 105, 18), fp_nudge=(0, 1.5, 0))
    return m
