"""asauchi: the nameless blade every Soul Reaper starts with - a plain, honest katana (1.0 m): navy cord wrap over
cream ray skin, a small round gold tsuba with a darker rim, a gold habaki, a steel blade with a quiet misty hamon.
Nothing else: it has not found its shape yet. Palette from the sprite (weapons.asauchi). No glow."""
import heldkit as hk
import palettes as pl
import swordparts as sp
import setb_parts as sb

ID = "asauchi"


def build():
    m = hk.HeldModel(ID, 128)
    mats = sp.katana_mats(pl.NAVY, pl.CREAM, fitting=pl.GOLD)
    sb.crisp(mats)
    mats["spine"].tone = 3.6
    mats["flat"].tone = 2.6
    L = sp.katana(m, mats, blade_len=26.0, hilt_len=9.4, curve=1.1, segs=8,
                  guard=lambda m_, b, y0, y1: sp.guard_oval(2.2, 2.0, 4)(m_, b, y0, y1, mats["fit"], mats["fit_dk"]))
    sp.ring_xz(m, L.base, L.GUARD0 - 0.05, L.GUARD1 + 0.05, 2.0, 0.3, mats["fit_dk"], 10, "tsuba_rim")
    hk.sword_display(m, L.GRIP, span=(L.POMMEL, L.TIP))
    return m
