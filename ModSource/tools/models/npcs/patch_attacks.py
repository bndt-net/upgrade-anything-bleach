"""Write only the attack clips of the human-shaped fighters into their existing animation files.

    python ModSource/tools/models/npcs/patch_attacks.py              # every fighter in attacks.ROSTER
    python ModSource/tools/models/npcs/patch_attacks.py captain_kenpachi espada_starrk
    python ModSource/tools/models/npcs/patch_attacks.py --check      # validate only, write nothing

Every other clip in the file (idle, walk, hurt, die, release, ...) is left exactly as it is; the file is written
with the generator's own JSON formatting and LF line endings. A file listed in tools/handmade.txt is patched in
place too (only the attack clips change), never regenerated. Then checks: names, bones, NaN, lengths, hit keys.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(HERE)
for _p in (MODELS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import geo  # noqa: E402
import generate_npcs  # noqa: E402,F401  (imports every npc_<id> module)
from humanoid import NPCS  # noqa: E402
import attacks  # noqa: E402

ATTACK_NAMES = ("attack.strike", "attack.cast", "attack.special", "attack.special2", "attack.slam")


def anim_path(mid):
    return os.path.join(geo.ANIM_DIR, mid + ".animation.json")


def patch(mid, write=True):
    m = NPCS[mid]()
    clips = attacks.build_clips(m, mid)
    p = anim_path(mid)
    with open(p, encoding="utf-8", newline="") as f:
        text = f.read()
    data = json.loads(text)
    anims = data["animations"]
    for c in clips:
        anims[c.name] = c.json()            # an existing name keeps its place in the file; new ones go last
    prop = attacks.PROPS.get(mid)
    if prop and m.has(prop[0]):             # the prop stays hidden (scale 0) in every other clip
        for name, a in anims.items():
            if name != prop[1] and prop[0] not in a["bones"]:
                a["bones"][prop[0]] = {"scale": {"0": [0.0, 0.0, 0.0]}}
    out = geo.dump_json(data)
    if "\r\n" in text:
        out = out.replace("\n", "\r\n")
    changed = out != text
    if write and changed:
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(out)
    return changed, [c.name for c in clips]


def check(mid):
    """Problems with this fighter's attack clips as written: [] if none."""
    errs = []
    with open(os.path.join(geo.MODEL_DIR, mid + ".geo.json"), encoding="utf-8") as f:
        bones = {b["name"] for b in json.load(f)["minecraft:geometry"][0]["bones"]}
    with open(anim_path(mid), encoding="utf-8") as f:
        anims = json.load(f)["animations"]
    for mv in attacks.moves(mid):
        a = anims.get(mv.name)
        if a is None:
            errs.append("%s: missing %s" % (mid, mv.name))
            continue
        L = a.get("animation_length")
        if abs(L - mv.length) > 1e-6:
            errs.append("%s %s: length %s, want %s" % (mid, mv.name, L, mv.length))
        want_loop = "hold_on_last_frame" if mv.cls == attacks.MOTION else None
        if a.get("loop") != want_loop:
            errs.append("%s %s: loop %r, want %r" % (mid, mv.name, a.get("loop"), want_loop))
        for b, chs in a["bones"].items():
            if b not in bones:
                errs.append("%s %s: bone %s not in the model" % (mid, mv.name, b))
            for chn, keys in chs.items():
                if mv.hit not in [float(k) for k in keys] and chn == "rotation" and b in ("body", "right_arm"):
                    errs.append("%s %s: no key at the hit time %.2f on %s" % (mid, mv.name, mv.hit, b))
                for k, v in keys.items():
                    vec = v["vector"] if isinstance(v, dict) else v
                    if float(k) > L + 1e-6:
                        errs.append("%s %s: key %s past the end" % (mid, mv.name, k))
                    if any(not math.isfinite(x) for x in vec):
                        errs.append("%s %s: NaN/inf on %s %s at %s" % (mid, mv.name, b, chn, k))
    prop = attacks.PROPS.get(mid)
    if prop and prop[0] in bones:
        for name, a in anims.items():
            sc = a["bones"].get(prop[0], {}).get("scale")
            if name == prop[1]:
                if not sc:
                    errs.append("%s %s: prop %s never shown" % (mid, name, prop[0]))
            elif not sc or any(any(x != 0 for x in (v["vector"] if isinstance(v, dict) else v)) for v in sc.values()):
                errs.append("%s %s: prop %s not hidden" % (mid, name, prop[0]))
    if mid == "jidanbo" and "attack.slam" not in anims:
        errs.append("jidanbo: missing attack.slam")
    return errs


def main(argv):
    only_check = "--check" in argv
    ids = [a for a in argv if not a.startswith("--")] or list(attacks.ROSTER)
    for mid in ids:
        if not only_check:
            changed, names = patch(mid)
            print("%-32s %s  %s" % (mid, "written" if changed else "same   ", " ".join(names)))
    errs = []
    for mid in ids:
        errs += check(mid)
    for e in errs:
        print("ERROR", e)
    print("checked %d files: %s" % (len(ids), "OK" if not errs else "%d problems" % len(errs)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
