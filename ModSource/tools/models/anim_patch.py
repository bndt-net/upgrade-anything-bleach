"""Write the Hollows' attack animations into the animation files on disk, touching nothing else.

    python ModSource/tools/models/anim_patch.py [id ...]       # default: the 20 Hollows of attacks_hollow.ROSTER

For each mob: reads the .geo.json on disk (the bone names of the real model, hand-made ones included), builds
attack.strike / attack.cast / attack.special / attack.special2 with attacks_hollow, and replaces exactly those
entries in the .animation.json. Every other animation is kept as it is (checked after the write), the file keeps
its own layout (one-line generator JSON, or Blockbench's tab-indented JSON with "vector" keyframes) and its line
endings. Never writes a .geo.json or a texture. This is the only writer for the hand-made models listed in
tools/handmade.txt; generate.py applies the same builders to the models it generates.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from geo import MODEL_DIR, ANIM_DIR, dump_json  # noqa: E402
import attacks_hollow as ah  # noqa: E402


# A weapon bone (added by geo_patch.py) that exists only in the attack clips: every other clip of the file gets ONE
# added track, scale 0 on that bone, and nothing else in it changes.
HIDDEN = {"vasto_horned": "sword"}


class GeoRig:
    """Just enough of geo.Model for anims.Anim: the bone names of a .geo.json in file order."""

    def __init__(self, mid):
        g = json.load(open(os.path.join(MODEL_DIR, mid + ".geo.json"), encoding="utf-8"))["minecraft:geometry"][0]
        self.id = mid
        self.order = [b["name"] for b in g["bones"]]
        self.pivots = {b["name"]: b.get("pivot", [0, 0, 0]) for b in g["bones"]}
        self.params = {}
        self._names = set(self.order)

    def has(self, name):
        return name in self._names


def bb_json(o, ind=0):
    """Blockbench's layout: objects one key per line, tab indents; arrays of plain values on one line."""
    t = "\t"
    if isinstance(o, dict):
        if not o:
            return "{}"
        items = [t * (ind + 1) + json.dumps(k) + ": " + bb_json(v, ind + 1) for k, v in o.items()]
        return "{\n" + ",\n".join(items) + "\n" + t * ind + "}"
    if isinstance(o, list):
        if all(not isinstance(x, (dict, list)) for x in o):
            return "[" + ", ".join(json.dumps(x) for x in o) + "]"
        items = [t * (ind + 1) + bb_json(v, ind + 1) for v in o]
        return "[\n" + ",\n".join(items) + "\n" + t * ind + "]"
    return json.dumps(o)


def as_vectors(anim):
    """Blockbench files write each keyframe as {"vector": [...]}; do the same in them."""
    for chs in anim.get("bones", {}).values():
        for ch, keys in chs.items():
            for k, v in list(keys.items()):
                if isinstance(v, list):
                    keys[k] = {"vector": v}
    return anim


def patch(mid):
    path = os.path.join(ANIM_DIR, mid + ".animation.json")
    raw = open(path, "rb").read()
    text = raw.decode("utf-8")
    crlf = b"\r\n" in raw
    blockbench = text.lstrip().startswith("{\n\t") or text.lstrip().startswith("{\r\n\t")
    data = json.loads(text)
    before = json.loads(text)["animations"]
    rig = GeoRig(mid)
    new = {a.name: a.json() for a in ah.build(rig, mid)}
    anims = data["animations"]
    for name in ah.ATTACK_NAMES:
        if name in new:
            anims[name] = as_vectors(new[name]) if blockbench else new[name]
    hide = HIDDEN.get(mid)
    if hide and rig.has(hide):
        for name, a in anims.items():
            if name not in new:
                a.setdefault("bones", {})[hide] = {"scale": {"0": {"vector": [0, 0, 0]} if blockbench else [0, 0, 0]}}
    # every other animation must be exactly as it was (apart from that one hiding track)
    for name, a in before.items():
        if name in new:
            continue
        got = json.loads(json.dumps(anims[name]))
        if hide:
            got.get("bones", {}).pop(hide, None)
            a = json.loads(json.dumps(a))
            a.get("bones", {}).pop(hide, None)
        if got != a:
            raise RuntimeError("%s: %s changed" % (mid, name))
    if blockbench:
        out = bb_json(data)
        if text.endswith("\n"):
            out += "\n"
    else:
        out = dump_json(data)
    if crlf:
        out = out.replace("\r\n", "\n").replace("\n", "\r\n")
    if out.encode("utf-8") != raw:
        with open(path, "wb") as f:
            f.write(out.encode("utf-8"))
        return sorted(new)
    return []


def main(ids):
    ids = ids or list(ah.ROSTER)
    for mid in ids:
        changed = patch(mid)
        print("%-20s %s" % (mid, ", ".join("%s %.2fs" % (n, ah.TIMES[ah.HITS[mid][n][0]][1]) for n in changed) or "unchanged"))
    for w in ah.WARNINGS:
        print("WARN", w)
    return 0 if not ah.WARNINGS else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
