"""Build, validate and preview the held (3D in-hand) item models.

Usage (from anywhere):  python ModSource/tools/models/items/generate_held.py [item_id ...]
Writes, per item:
  src/main/resources/assets/bleachmod/models/item/<id>_held.json
  src/main/resources/assets/bleachmod/textures/item/held/<id>.png
  src/main/resources/assets/bleachmod/items/<id>.json   (sprite in gui/ground/fixed/on_shelf)
  tools/preview/held/<id>.png  and  tools/preview/held/_contact_sheet*.png
and the overview sheets Design/sheets/held_swords*.png (all items, true scale next to the player).
"""
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

ITEMS = [
    # finished first pass
    "zanpakuto_sealed", "zangetsu", "tensa_zangetsu", "hyorinmaru", "zabimaru", "hollow_mask",
    # Shikai
    "sode_no_shirayuki", "senbonzakura", "ryujin_jakka", "shinso", "benihime", "suzumebachi",
    # Bankai
    "daiguren_hyorinmaru", "hakka_no_togame", "senbonzakura_kageyoshi", "hihio_zabimaru", "zanka_no_tachi",
    "kamishini_no_yari", "benihime_aratame", "jakuho_raikoben",
    # sealed forms
    "hyorinmaru_sealed", "sode_no_shirayuki_sealed", "senbonzakura_sealed", "zabimaru_sealed",
    "ryujin_jakka_sealed", "shinso_sealed", "benihime_sealed", "suzumebachi_sealed",
    # other blades
    "asauchi", "seele_schneider", "bokken", "sekkiseki_dagger", "bone_knife",
]
WORN = {"hollow_mask"}


def available(ids):
    return [i for i in ids if os.path.exists(os.path.join(HERE, "held_%s.py" % i))]


def main(ids, sheets=True):
    ok = True
    lengths = {}
    for item in ids:
        t0 = time.time()
        mod = importlib.import_module("held_" + item)
        m = mod.build()
        D = m.write()
        errs, n = hk.validate(item)
        path, stats, _ = hr.sheet(item, extra_head=item in WORN,
                                  close=getattr(mod, "CLOSE_VIEW", (35.0, -20.0, -48.0)),
                                  length=getattr(m, "true_length", None))
        lengths[item] = getattr(m, "true_length", None)
        print("%-26s %3d el  %.2f tx/u  %s  fp cover %.1f%% (zone %.1f%%)  %.1fs %s" % (
            item, n, D, ("%.2f m" % lengths[item]) if lengths[item] else "  -   ",
            100 * stats["screen"], 100 * stats["zone"], time.time() - t0, "OK" if not errs else "ERRORS"))
        for e in errs:
            print("   ", e)
            ok = False
    done = available(ITEMS)
    paths = [os.path.join(hk.PREVIEW_DIR, i + ".png") for i in done
             if os.path.exists(os.path.join(hk.PREVIEW_DIR, i + ".png"))]
    if paths:
        for k in range(0, len(paths), 12):
            name = "_contact_sheet.png" if k == 0 else "_contact_sheet_%d.png" % (k // 12 + 1)
            hr.contact(paths[k:k + 12], os.path.join(hk.PREVIEW_DIR, name))
    if sheets:
        hr.overview(done)
    return ok


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    sys.exit(0 if main(args or available(ITEMS), sheets="--no-sheets" not in sys.argv) else 1)
