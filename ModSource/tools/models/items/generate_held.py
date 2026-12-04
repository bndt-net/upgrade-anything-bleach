"""Build, validate and preview the held (3D in-hand) item models.

Usage (from anywhere):  python ModSource/tools/models/items/generate_held.py [item_id ...]
Writes, per item:
  src/main/resources/assets/bleachmod/models/item/<id>_held.json
  src/main/resources/assets/bleachmod/textures/item/held/<id>.png
  src/main/resources/assets/bleachmod/items/<id>.json   (sprite in gui/ground/fixed/on_shelf)
  tools/preview/held/<id>.png  and  tools/preview/held/_contact_sheet.png
"""
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

ITEMS = ["zanpakuto_sealed", "zangetsu", "tensa_zangetsu", "hyorinmaru", "zabimaru", "hollow_mask"]
WORN = {"hollow_mask"}


def main(ids):
    ok = True
    for item in ids:
        t0 = time.time()
        mod = importlib.import_module("held_" + item)
        m = mod.build()
        D = m.write()
        errs, n = hk.validate(item)
        path, stats, _ = hr.sheet(item, extra_head=item in WORN,
                                  close=getattr(mod, "CLOSE_VIEW", (35.0, -20.0, -48.0)))
        print("%-18s %3d elements  %.2f texels/unit  fp cover %.1f%% (zone %.1f%%)  %.1fs %s" % (
            item, n, D, 100 * stats["screen"], 100 * stats["zone"], time.time() - t0,
            "OK" if not errs else "ERRORS"))
        for e in errs:
            print("   ", e)
            ok = False
    paths = [os.path.join(hk.PREVIEW_DIR, i + ".png") for i in ITEMS
             if os.path.exists(os.path.join(hk.PREVIEW_DIR, i + ".png"))]
    if paths:
        hr.contact(paths, os.path.join(hk.PREVIEW_DIR, "_contact_sheet.png"))
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:] or ITEMS) else 1)
