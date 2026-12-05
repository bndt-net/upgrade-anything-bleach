"""Generate every Hollow / Plus model, animation and texture.

    python ModSource/tools/models/generate.py            # all mobs
    python ModSource/tools/models/generate.py gillian    # just some

Outputs (skipped when listed in ModSource/tools/handmade.txt):
  assets/bleachmod/geckolib/models/entity/<id>.geo.json
  assets/bleachmod/geckolib/animations/entity/<id>.animation.json
  assets/bleachmod/textures/entity/<id>.png  (+ <id>_glowmask.png)
Deterministic: same input -> byte-identical output.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import geo  # noqa: E402
from anims import RIG_SETS, anim_file  # noqa: E402
from registry import MOBS  # noqa: E402
import mobs_hollow, mobs_menos, mobs_adjuchas, mobs_vasto, mobs_plus  # noqa: E402,F401
# second-generation (sculpted) models; imported last so they replace the first-generation builders
import mob_fishbone_d, mob_grand_fisher, mob_gillian, mob_vasto_ulquiorra  # noqa: E402,F401
# second-generation rework of the rest of the roster (one module per mob)
import mob_adjuchas_grimmjow  # noqa: E402,F401
import mob_plus  # noqa: E402,F401
import mob_vasto_horned  # noqa: E402,F401
import mob_vasto_white  # noqa: E402,F401
import mob_vasto_baraggan  # noqa: E402,F401
import mob_vasto_harribel  # noqa: E402,F401
import mob_runuganga  # noqa: E402,F401
import mob_hooleer  # noqa: E402,F401
import mob_gillian_variants  # noqa: E402,F401
import mob_shrieker  # noqa: E402,F401
import mob_acidwire  # noqa: E402,F401
import mob_hexapodus  # noqa: E402,F401
import mob_adjuchas_sung_sun  # noqa: E402,F401
import mob_adjuchas_apacci  # noqa: E402,F401
import mob_adjuchas_yylfordt  # noqa: E402,F401
import mob_adjuchas_shawlong  # noqa: E402,F401
# mounts and companions (expansion)
import mob_bawabawa  # noqa: E402,F401
# passive creatures (Soul Society wildlife)
import mob_hell_butterfly, mob_spirit_koi, mob_rukon_ayu  # noqa: E402,F401
import validate  # noqa: E402
import attacks_hollow  # noqa: E402  (the Hollows' attack clips, Design/MobAttacks.md)


def build(mid):
    m = MOBS[mid]()
    if "anims" in m.params:            # second-generation models carry their own animation set
        return m, attacks_hollow.apply(m, m.params["anims"](m))
    anims = RIG_SETS[m.rig](m)
    extra = m.params.get("extra_anims")
    if extra:
        anims = extra(m, anims)
    return m, attacks_hollow.apply(m, anims)


def write_variants(m, handmade):
    """Extra textures on the same model (m.params["tex_variants"]: suffix -> builder of a re-painted copy).
    The copy must pack to the identical UV layout; it is checked texel rect by texel rect."""
    out = []
    for suffix, builder in m.params.get("tex_variants", {}).items():
        v = builder()
        v.pack()
        v.paint()
        a = [c.uv for c in m.all_cubes()]
        b = [c.uv for c in v.all_cubes()]
        if (v.tex_w, v.tex_h) != (m.tex_w, m.tex_h) or a != b:
            raise RuntimeError("texture variant %s_%s does not share the UV layout" % (m.id, suffix))
        p = os.path.join(geo.TEX_DIR, "%s_%s.png" % (m.id, suffix))
        if geo.guarded(p, handmade):
            v.texture.save(p, optimize=False)
            out.append(p)
    return out


def main(ids):
    handmade = geo.load_handmade()
    ids = ids or list(MOBS)
    total = 0
    for mid in ids:
        m, anims = build(mid)
        written = geo.write_model(m, anim_file(anims), handmade)
        written += write_variants(m, handmade)
        total += len(written)
        print("%-20s rig=%-12s bones=%3d cubes=%4d tex=%dx%d dens=%.2f files=%d" % (
            mid, m.rig, len(m.order), sum(1 for _ in m.all_cubes()), m.tex_w, m.tex_h, m.used_density, len(written)))
    print("wrote %d files" % total)
    ok = validate.main(ids)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
