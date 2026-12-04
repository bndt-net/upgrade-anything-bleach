"""Block models and blockstate of the Garganta rift (World lane).

    python tools/garganta_data.py

A rift is three `garganta_portal` blocks, one above the other, that together draw one tear in the air: three blocks
tall, up to two wide, pointed at both ends, with teeth down both sides. Each block draws its own third (`part`) of a
48x48 tear sheet on a thin upright plane that reaches one block out to either side of the column.

  stage 0   a crack of light
  stage 1   the teeth parting onto black
  stage 2   gaping: the black inside carries falling streaks (pieces fitted inside the shape, standing just proud of
            it), and slivers of broken air hang at an angle beside the rim on both faces

Nothing here is the Nether portal's pane. Models are drawn for a rift whose plane runs along X; the blockstate turns
them for Z. Textures and the shape itself come from tools/textures/garganta_rift.py.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "textures"))
from garganta_rift import SIZE, void_mask, depth_map  # noqa: E402

ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod")
NS = "bleachmod"
PARTS = ("top", "middle", "bottom")            # in sheet order, top row first
BAND = 4                                       # the inside is fitted in bands this many pixels tall


def write(kind, name, data):
    path = os.path.join(ASSETS, kind, name + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")


def tex(name):
    return f"{NS}:block/{name}"


def r3(v):
    return round(v, 3)


def tear_plane(index):
    """The third of the tear sheet this part shows, the same way round on both faces."""
    v1 = 16.0 * index / 3.0
    v2 = 16.0 * (index + 1) / 3.0
    return {
        "from": [-16, 0, 7.5], "to": [32, 16, 8.5], "light_emission": 15,
        "faces": {
            # south shows the sheet as drawn (sheet x 0 at model x -16); north is seen from behind, so it is flipped
            "south": {"uv": [0, r3(v1), 16, r3(v2)], "texture": "#tear"},
            "north": {"uv": [16, r3(v1), 0, r3(v2)], "texture": "#tear"},
        },
    }


def current_boxes(index, depth):
    """Pieces carrying the falling streaks, each kept at least three pixels inside the shape so none shows outside it."""
    out = []
    for band in range(16 // BAND):
        rows = range(index * 16 + band * BAND, index * 16 + (band + 1) * BAND)
        xs = [x for x in range(SIZE) if all(depth[y][x] >= 4 for y in rows)]
        if len(xs) < 3:
            continue
        # the longest unbroken run
        best, run = [], []
        for x in xs:
            run = run + [x] if run and x == run[-1] + 1 else [x]
            if len(run) > len(best):
                best = run
        if len(best) < 3:
            continue
        x1, x2 = best[0] - 16, best[-1] + 1 - 16
        y2 = 16 - band * BAND
        y1 = y2 - BAND
        u1 = best[0] % 16
        width = min(x2 - x1, 16)
        if u1 + width > 16:
            u1 = 16 - width
        uv = [u1, 16 - y2, u1 + width, 16 - y1]
        out.append({
            "from": [x1, y1, 7.25], "to": [x2, y2, 8.75], "light_emission": 12,
            "faces": {"south": {"uv": uv, "texture": "#current"}, "north": {"uv": [uv[2], uv[1], uv[0], uv[3]], "texture": "#current"}},
        })
    return out


# slivers of broken air beside the rim: (sheet row of the centre, side -1 left / +1 right, width, height, face -1 north / +1 south, turn)
SPLINTERS = [
    (7, 1, 3, 5, 1, 30), (12, -1, 4, 3, -1, -35),
    (19, -1, 3, 6, 1, -25), (23, 1, 5, 3, -1, 40), (28, 1, 3, 4, 1, 20), (30, -1, 4, 4, -1, -30),
    (36, 1, 4, 3, -1, 35), (40, -1, 3, 5, 1, -20),
]


def splinter_boxes(index, mask):
    out = []
    for row, side, w, h, face, turn in SPLINTERS:
        if not index * 16 <= row < (index + 1) * 16:
            continue
        inside = [x for x in range(SIZE) if mask[row][x]]
        if not inside:
            continue
        # two pixels clear of the rim, standing off the tear's plane
        cx = (inside[0] - 2.5 - w / 2.0) if side < 0 else (inside[-1] + 3.5 + w / 2.0)
        cx -= 16
        cy = 16 - (row - index * 16) - 0.5
        cz = 8 + face * 3.5
        frm = [r3(cx - w / 2.0), r3(max(0.0, cy - h / 2.0)), r3(cz - 0.3)]
        to = [r3(cx + w / 2.0), r3(min(16.0, cy + h / 2.0)), r3(cz + 0.3)]
        uv = [0, 0, w * 2, h * 2]
        edge = [0, 0, 1, h * 2]
        out.append({
            "from": frm, "to": to, "light_emission": 8,
            "rotation": {"origin": [r3(cx), r3(cy), r3(cz)], "axis": "y", "angle": turn},
            "faces": {
                "north": {"uv": uv, "texture": "#splinter"}, "south": {"uv": uv, "texture": "#splinter"},
                "east": {"uv": edge, "texture": "#splinter"}, "west": {"uv": edge, "texture": "#splinter"},
                "up": {"uv": [0, 0, w * 2, 1], "texture": "#splinter"}, "down": {"uv": [0, 0, w * 2, 1], "texture": "#splinter"},
            },
        })
    return out


def main():
    parts = []
    for stage in range(3):
        mask = void_mask(stage)
        depth = depth_map(mask)
        for index, part in enumerate(PARTS):
            elements = [tear_plane(index)]
            textures = {"particle": tex("garganta_splinter"), "tear": tex(f"garganta_tear_{stage}")}
            if stage == 2:
                textures["current"] = {"sprite": tex("garganta_current"), "force_translucent": True}
                textures["splinter"] = tex("garganta_splinter")
                elements += current_boxes(index, depth) + splinter_boxes(index, mask)
            name = f"garganta_rift_{stage}_{part}"
            write("models/block", name, {"textures": textures, "elements": elements})
            for axis, y in (("x", 0), ("z", 90)):
                apply = {"model": f"{NS}:block/{name}"}
                if y:
                    apply["y"] = y
                parts.append({"when": {"axis": axis, "part": part, "stage": str(stage)}, "apply": apply})
    write("blockstates", "garganta_portal", {"multipart": parts})
    # the pane models copied from the Nether portal are gone
    for old in ("garganta_portal_ns", "garganta_portal_ew"):
        path = os.path.join(ASSETS, "models", "block", old + ".json")
        if os.path.exists(path):
            os.remove(path)


if __name__ == "__main__":
    main()
