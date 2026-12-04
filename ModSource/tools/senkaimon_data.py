"""Block models, blockstates and item models of the Senkaimon (World lane).

    python tools/senkaimon_data.py

The gate is its own thing, not a ring of cubes around a pane:

  senkaimon_frame      a chamfered lacquered post, 14 px across; `base` adds a stone pad and a black boot with a gold
                       band, `cap` a collar and a dark bracket under the lintel
  senkaimon_threshold  a stone sill with a half-height step on its front and back (`axis` = the gate's plane)
  senkaimon_lintel     a lacquered beam under a small tiled roof whose eaves overhang front and back; `left` / `right`
                       run the roof on past the pillar and turn it up
  senkaimon_portal     one cell of the opened gate: `slide` 0 the Shoji Door still shut, 1 the leaf half way aside with
                       light in the gap, 2 only light; `edge` cells keep the stacked leaf ends beside the pillar

Every model is written with explicit UVs (pieces reach outside the 0..16 block, where Minecraft's default UVs would
run off the sprite). Coordinates follow the Shoji Door: a model is drawn for a gate whose plane runs along X.

Textures come from tools/textures/blocks.py and tools/textures/senkaimon_gate.py.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "bleachmod")
NS = "bleachmod"


def write(kind, name, data):
    path = os.path.join(ASSETS, kind, name + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")


# ---------------------------------------------------------------- geometry helpers

def span(a, b):
    """A stretch of the model mapped onto 0..16 of a sprite: kept 1:1 where it fits, squeezed where it is longer."""
    w = b - a
    if w >= 16:
        return 0, 16
    a2 = a % 16
    if a2 + w > 16:
        a2 = 16 - w
    return a2, a2 + w


def auto_uv(face, frm, to):
    (x1, y1, z1), (x2, y2, z2) = frm, to
    if face in ("north", "south"):
        u1, u2 = span(x1, x2)
        v2, v1 = span(y1, y2)
        return [u1, 16 - v1, u2, 16 - v2]
    if face in ("east", "west"):
        u1, u2 = span(z1, z2)
        v2, v1 = span(y1, y2)
        return [u1, 16 - v1, u2, 16 - v2]
    u1, u2 = span(x1, x2)
    v1, v2 = span(z1, z2)
    return [u1, v1, u2, v2]


FACES = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}


def box(frm, to, tex, faces="nsewud", uv=None, emit=0):
    """One cuboid. `tex` is a texture key or {face letter: key}; `uv` overrides {face letter: [u1, v1, u2, v2]}."""
    out = {}
    for letter in faces:
        key = tex[letter] if isinstance(tex, dict) else tex
        face = FACES[letter]
        out[face] = {"uv": (uv or {}).get(letter) or auto_uv(face, frm, to), "texture": "#" + key}
    element = {"from": list(frm), "to": list(to), "faces": out}
    if emit:
        element["light_emission"] = emit
    return element


def mirror_x(element):
    """The same cuboid on the other side of the block (x -> 16 - x), for the lintel's second roof end."""
    (x1, y1, z1), (x2, y2, z2) = element["from"], element["to"]
    swap = {"east": "west", "west": "east"}
    faces = {}
    for face, data in element["faces"].items():
        d = dict(data)
        if face in ("north", "south", "up", "down"):
            u1, v1, u2, v2 = d["uv"]
            d["uv"] = [u2, v1, u1, v2]
        faces[swap.get(face, face)] = d
    out = dict(element)
    out["from"] = [16 - x2, y1, z1]
    out["to"] = [16 - x1, y2, z2]
    out["faces"] = faces
    return out


def tex(name):
    return f"{NS}:block/{name}"


def model(name, textures, elements, display=None):
    data = {"parent": "minecraft:block/block", "textures": textures, "elements": elements}
    if display:
        data["display"] = display
    write("models/block", name, data)


def ref(name, y=0):
    out = {"model": f"{NS}:block/{name}"}
    if y % 360:
        out["y"] = y % 360
    return out


# ---------------------------------------------------------------- pillar

PILLAR_TEX = {
    "particle": tex("senkaimon_frame"),
    "side": tex("senkaimon_frame"),
    "end": tex("senkaimon_frame_top"),
    "stone": tex("senkaimon_threshold_side"),
    "stone_top": tex("senkaimon_threshold_top"),
    "fitting": tex("senkaimon_fitting"),
    "dark": tex("shoji_door_edge"),
}
SIDE_END = {"n": "side", "s": "side", "e": "side", "w": "side", "u": "end", "d": "end"}


def pillar_shaft():
    # two crossed boxes: a 14 px post with its four corners cut back one pixel
    return [
        box((1, 0, 2), (15, 16, 14), SIDE_END),
        box((2, 0, 1), (14, 16, 15), SIDE_END),
    ]


def pillar_base():
    lacquer = [1, 4, 15, 15]                       # the plain black part of the fitting sheet
    band = [0, 0, 16, 3]                           # its gold band and the shadow under it
    return [
        box((0, 0, 0), (16, 2, 16), {"n": "stone", "s": "stone", "e": "stone", "w": "stone", "u": "stone_top", "d": "stone_top"}),
        box((0.5, 2, 0.5), (15.5, 5, 15.5), "fitting", "nsewu",
            uv={"n": band, "s": band, "e": band, "w": band, "u": lacquer}),
    ]


def pillar_cap():
    band = [0, 0, 16, 2]
    lacquer = [1, 4, 15, 15]
    return [
        box((0.5, 10, 0.5), (15.5, 12, 15.5), "fitting", "nsewd",
            uv={"n": band, "s": band, "e": band, "w": band, "d": lacquer}),
        box((0, 12, 0), (16, 16, 16), "dark"),
    ]


def pillar():
    model("senkaimon_frame", PILLAR_TEX, pillar_shaft())
    model("senkaimon_frame_base", PILLAR_TEX, pillar_base())
    model("senkaimon_frame_cap", PILLAR_TEX, pillar_cap())
    write("blockstates", "senkaimon_frame", {"multipart": [
        {"apply": ref("senkaimon_frame")},
        {"when": {"base": "true"}, "apply": ref("senkaimon_frame_base")},
        {"when": {"cap": "true"}, "apply": ref("senkaimon_frame_cap")},
    ]})
    # in the hand: the whole post, footing and collar together
    write("items", "senkaimon_frame", {"model": {"type": "minecraft:composite", "models": [
        {"type": "minecraft:model", "model": f"{NS}:block/senkaimon_frame"},
        {"type": "minecraft:model", "model": f"{NS}:block/senkaimon_frame_base"},
        {"type": "minecraft:model", "model": f"{NS}:block/senkaimon_frame_cap"},
    ]}})


# ---------------------------------------------------------------- threshold

def threshold():
    stone = {"n": "side", "s": "side", "e": "side", "w": "side", "u": "top", "d": "top"}
    model("senkaimon_threshold", {
        "particle": tex("senkaimon_threshold_side"),
        "side": tex("senkaimon_threshold_side"),
        "top": tex("senkaimon_threshold_top"),
    }, [
        box((0, 0, 0), (16, 8, 16), stone),            # the step: full width and depth
        box((0, 8, 3), (16, 16, 13), stone, "nsewu"),  # the sill the doors run on
    ])
    write("blockstates", "senkaimon_threshold", {"variants": {
        "axis=x": ref("senkaimon_threshold"),
        "axis=z": ref("senkaimon_threshold", 90),
    }})
    write("items", "senkaimon_threshold", {"model": {"type": "minecraft:model", "model": f"{NS}:block/senkaimon_threshold"}})


# ---------------------------------------------------------------- lintel

LINTEL_TEX = {
    "particle": tex("senkaimon_lintel_bottom"),
    "beam": tex("senkaimon_lintel_bottom"),
    "tiles": tex("senkaimon_lintel_top"),
    "dark": tex("shoji_door_edge"),
    "fitting": tex("senkaimon_fitting"),
}
GOLD_ROW = [0, 0, 16, 1]


def lintel_mid():
    return [
        # the lacquered beam the doors hang under
        box((0, 0, 2), (16, 7, 14), "beam", "nsdew"),
        # a gold band, then the black upper beam
        box((0, 7, 1.5), (16, 8, 14.5), "fitting", "nsewd",
            uv={"n": GOLD_ROW, "s": GOLD_ROW, "e": GOLD_ROW, "w": GOLD_ROW, "d": GOLD_ROW}),
        box((0, 8, 1), (16, 11, 15), "dark", "nsewd"),
        # the tiled roof: eaves out past the block front and back, then two courses up to the ridge
        box((0, 11, -2), (16, 13, 18), {"u": "tiles", "n": "tiles", "s": "tiles", "e": "tiles", "w": "tiles", "d": "dark"}),
        box((0, 13, 1), (16, 15, 15), "tiles", "nsewu"),
        box((0, 15, 5), (16, 16, 11), "tiles", "nsewu"),
    ]


def lintel_tip():
    """The roof running on past the pillar toward +x and turning up at its end."""
    roof = {"u": "tiles", "n": "tiles", "s": "tiles", "e": "tiles", "w": "tiles", "d": "dark"}
    return [
        # the beam's own end, capped in black lacquer with a gold band
        box((16, 1, 3), (21, 7, 13), {"n": "beam", "s": "beam", "u": "beam", "d": "beam", "e": "fitting"}, "nsude",
            uv={"e": [3, 0, 13, 6]}),
        box((16, 8, 1), (23, 11, 15), "dark", "nseud"),
        box((16, 11, -2), (24, 13, 18), roof, "nseud"),
        box((16, 13, 1), (20, 15, 15), "tiles", "nsu"),
        box((20, 13, -1), (26, 15, 17), roof),
        box((24, 15, 0), (28, 17, 16), roof),
    ]


def lintel():
    model("senkaimon_lintel", LINTEL_TEX, lintel_mid())
    model("senkaimon_lintel_tip", LINTEL_TEX, lintel_tip())
    tip = lintel_tip()
    # in the hand: the beam with both roof ends, scaled down to fit a slot
    model("senkaimon_lintel_inventory", LINTEL_TEX, lintel_mid() + tip + [mirror_x(e) for e in tip], display={
        "gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.2, 0.2, 0.2]},
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.36, 0.36, 0.36]},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.28, 0.28, 0.28]},
        "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.3, 0.3, 0.3]},
        "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.3, 0.3, 0.3]},
    })
    parts = []
    for facing, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        parts.append({"when": {"facing": facing}, "apply": ref("senkaimon_lintel", y)})
        # left = facing turned clockwise, which is +x on the north-facing model
        parts.append({"when": {"facing": facing, "left": "true"}, "apply": ref("senkaimon_lintel_tip", y)})
        parts.append({"when": {"facing": facing, "right": "true"}, "apply": ref("senkaimon_lintel_tip", y + 180)})
    write("blockstates", "senkaimon_lintel", {"multipart": parts})
    write("items", "senkaimon_lintel", {"model": {"type": "minecraft:model", "model": f"{NS}:block/senkaimon_lintel_inventory"}})


# ---------------------------------------------------------------- the opened gate

GATE_TEX = {
    "particle": tex("senkaimon_light"),
    "light": tex("senkaimon_light"),
    "glow": {"sprite": tex("senkaimon_glow"), "force_translucent": True},
    "panel": tex("shoji_door"),
    "edge": tex("shoji_door_edge"),
}


def light(x1, x2):
    """The light between x1 and x2: a bright sheet in the door's plane and a veil of shafts standing off each side."""
    return [
        box((x1, 0, 7.5), (x2, 16, 8.5), "light", "ns", emit=15),
        box((x1, 0, 4), (x2, 16, 12), "glow", "ns", emit=15),
    ]


def gate():
    model("senkaimon_light", GATE_TEX, light(0, 16))
    # the leaf half way to the -x pillar: its inner half still in view, light in the gap it has left
    model("senkaimon_slide", GATE_TEX, [
        box((0, 0, 7), (8, 16, 9), {"n": "panel", "s": "panel", "e": "edge"}, "nse",
            uv={"n": [8, 0, 16, 16], "s": [0, 0, 8, 16], "e": [7, 0, 9, 16]}),
    ] + light(8, 16))
    # open: the ends of the stacked leaves stand against the -x pillar (and close the pixel between cell and post)
    model("senkaimon_stile", GATE_TEX, [
        box((-1, 0, 6), (2, 16, 8), "edge", "nse"),
        box((-1, 0, 8), (1, 16, 10), "edge", "nse"),
    ])
    parts = []
    for axis, y in (("x", 0), ("z", 90)):
        parts.append({"when": {"axis": axis, "slide": "0"}, "apply": ref("shoji_door", y)})
        parts.append({"when": {"axis": axis, "slide": "1", "leaf": "neg|both"}, "apply": ref("senkaimon_slide", y)})
        parts.append({"when": {"axis": axis, "slide": "1", "leaf": "pos"}, "apply": ref("senkaimon_slide", y + 180)})
        parts.append({"when": {"axis": axis, "slide": "2"}, "apply": ref("senkaimon_light", y)})
        parts.append({"when": {"axis": axis, "slide": "2", "edge": "true", "leaf": "neg"}, "apply": ref("senkaimon_stile", y)})
        parts.append({"when": {"axis": axis, "slide": "2", "edge": "true", "leaf": "pos"}, "apply": ref("senkaimon_stile", y + 180)})
    write("blockstates", "senkaimon_portal", {"multipart": parts})


def main():
    pillar()
    threshold()
    lintel()
    gate()
    # the pane models copied from the Nether portal are gone
    for old in ("senkaimon_portal_ns", "senkaimon_portal_ew"):
        path = os.path.join(ASSETS, "models", "block", old + ".json")
        if os.path.exists(path):
            os.remove(path)


if __name__ == "__main__":
    main()
