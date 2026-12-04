"""Private runner for one Modeler's set (Ryujin Jakka, Shinso, Benihime, Suzumebachi families and the plain
blades): builds, validates and previews only the named items. Unlike generate_held.py it never touches the
shared contact sheets or Design/sheets/held_swords*.png.

Usage:  python setb_run.py [item_id ...]        (no ids: the whole set)
        python setb_run.py --stats [item_id ...] (first-person cover of the CURRENT files, nothing rebuilt)
"""
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import heldkit as hk  # noqa: E402
import heldrender as hr  # noqa: E402

SET = ["ryujin_jakka", "zanka_no_tachi", "ryujin_jakka_sealed",
       "shinso", "kamishini_no_yari", "shinso_sealed",
       "benihime", "benihime_aratame", "benihime_sealed",
       "suzumebachi", "jakuho_raikoben", "suzumebachi_sealed",
       "asauchi", "bokken", "bone_knife", "seele_schneider", "sekkiseki_dagger"]


def stats(ids):
    for item in ids:
        m, tex, quads = hr.load_model(item)
        _, st = hr.panel_first_person(m, tex, quads)
        print("%-22s %3d el  fp cover %.1f%%  zone %.1f%%" % (item, len(m["elements"]), 100 * st["screen"],
                                                              100 * st["zone"]))


def run(ids):
    ok = True
    for item in ids:
        assert item in SET, item
        t0 = time.time()
        mod = importlib.import_module("held_" + item)
        m = mod.build()
        D = m.write()
        L = getattr(m, "true_length", None)
        if hasattr(mod, "preview"):          # models with their own validator and sheet (animated cutout fire)
            errs = mod.validate()
            st, n = mod.preview()
            print("    fire:", getattr(m, "fire", None), " fp cover mean %.1f%%" % (100 * st.get("mean", 0)))
        else:
            errs, n = hk.validate(item)
            _, st, _ = hr.sheet(item, close=getattr(mod, "CLOSE_VIEW", (35.0, -20.0, -48.0)), length=L)
        glow = sorted({e.mat.name for e in m.els if getattr(e.mat, "emit", 0)})
        print("%-22s %3d el  %.2f tx/u  %s  fp cover %.1f%% (zone %.1f%%)  %.1fs %s  glow: %s" % (
            item, n, D, ("%.2f m" % L) if L else "  -   ", 100 * st["screen"], 100 * st["zone"],
            time.time() - t0, "OK" if not errs else "ERRORS", ", ".join(glow) or "-"))
        for e in errs:
            print("   ", e)
            ok = False
    return ok


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if "--stats" in sys.argv:
        stats(args or SET)
    else:
        sys.exit(0 if run(args or SET) else 1)
