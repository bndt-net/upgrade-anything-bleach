"""Worn pictures of an armour outfit, drawn from the written model files with geo_view (so it shows what ships).

    python ModSource/tools/models/armor/blockbench/worn.py <outfit | item,item,...> [out.png] [title]

An outfit is a key of geo_armor.OUTFITS; the picture goes to tools/preview/blockbench/<outfit>.png unless a path
is given. Ten views: standing from five sides, a stride from two, a run with an arm raised, sneaking, an arm raised.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TOOLS, "models", "armor"))
import geo_armor as gx  # noqa: E402
import geo_view as gv  # noqa: E402
from PIL import Image  # noqa: E402

VIEWS = [(0, ("stand",), {}, "front"), (35, ("stand",), {}, "3/4"), (180, ("stand",), {}, "back"),
         (-62, ("stand",), {}, "left side"), (145, ("stand",), {}, "back 3/4"),
         (40, ("stand",), dict(walk_pos=0.0, speed=0.75, cape_lean=50.0, cape_flap=10.0), "stride"),
         (90, ("stand",), dict(walk_pos=0.0, speed=0.75, cape_lean=50.0, cape_flap=10.0), "stride, side"),
         (150, ("stand",), dict(walk_pos=4.7, speed=0.9, cape_lean=85.0, cape_flap=14.0, arms=(0.7, -1.35)), "run, arm raised"),
         (-90, ("crouch",), {}, "sneak"), (30, ("stand",), dict(arms=(-1.5, 0.0)), "arm raised")]


def sheet(worn, out, title, cols=5, W=300, H=456, pp=180.0):
    tiles = []
    for yaw, a, kw, t in VIEWS:
        p, st = gv.pose(*a, **kw)
        tiles.append(gv.panel(worn, yaw, p, st, (title + "  " if not tiles else "") + t, W=W, H=H, pp=pp))
    rows = (len(tiles) + cols - 1) // cols
    img = Image.new("RGB", (W * cols, H * rows), (150, 158, 172))
    for k, t in enumerate(tiles):
        img.paste(t, ((k % cols) * W, (k // cols) * H))
    img.save(out)
    return out


if __name__ == "__main__":
    name = sys.argv[1]
    worn = gx.OUTFITS[name] if name in gx.OUTFITS else name.split(",")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TOOLS, "preview", "blockbench", name.replace(",", "+") + ".png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    print(sheet(worn, out, sys.argv[3] if len(sys.argv) > 3 else name))
