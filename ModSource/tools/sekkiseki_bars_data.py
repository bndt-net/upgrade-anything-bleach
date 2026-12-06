"""Models and blockstate of the Sekkiseki bars: a cell lattice cut from the spirit-sealing stone, not iron bars in
another colour.

    python tools/sekkiseki_bars_data.py

The block is still an IronBarsBlock (combat/CombatBlocks.java), so it joins its neighbours the same way and its id and
properties are unchanged. What it draws is its own:

  sekkiseki_bars_post   always drawn: one square stone bar through the middle of the block, a dressed joint block near
                        its head and its foot, and a slate cuff inlaid with lilac round its waist (the seal)
  sekkiseki_bars_arm    drawn once toward each neighbour it joins: a head rail and a foot rail out to the block's edge
                        and one more cuffed bar standing in them

Bars are two pixels square and stand a third of a block apart, so a run of blocks is one even lattice: three bars to
the block, the rails running through. Vanilla's pane pieces (post, post_ends, cap, side and their _alt twins) are gone.
Textures come from tools/textures/persimmon_rack_bars.py.
"""
import os

import world_data as wd

NS = wd.NS
BAR, RAIL, JOINT, SEAL = "#bar", "#rail", "#joint", "#seal"
HALF = 1.0                     # half a bar's thickness
RAILS = ((12, 15), (1, 4))     # head rail and foot rail (y)
CUFF = (7, 9)
ARM_BAR = 8 - 16 / 3.0         # centre of the arm's bar, measured from the block's north edge


def tex(name):
    return f"{NS}:block/{name}"


def r3(v):
    return round(v, 3)


def bar(cx, cz, shift):
    """A full-height bar centred on (cx, cz). `shift` picks which strips of the sheet its faces show."""
    sides = {}
    # the sheet's strips are three wide (lit, face, shaded): faces toward the light take the first two, the others the last two
    for i, f in enumerate(("north", "west", "south", "east")):
        u = (shift + i) % 4 * 3 + (0 if i < 2 else 1)
        sides[f] = {"uv": [u, 0, u + 2, 16], "texture": BAR}
    sides["up"] = {"uv": [9, 1, 11, 3], "texture": JOINT, "cullface": "up"}
    sides["down"] = {"uv": [9, 1, 11, 3], "texture": JOINT, "cullface": "down"}
    return {"from": [r3(cx - HALF), 0, r3(cz - HALF)], "to": [r3(cx + HALF), 16, r3(cz + HALF)], "faces": sides}


def cuff(cx, cz):
    side = {"uv": [0, 0, 3, 2], "texture": SEAL}
    cap = {"uv": [0, 4, 3, 7], "texture": SEAL}
    return {"from": [r3(cx - 1.5), CUFF[0], r3(cz - 1.5)], "to": [r3(cx + 1.5), CUFF[1], r3(cz + 1.5)],
            "faces": {"north": side, "south": side, "east": side, "west": side, "up": cap, "down": cap}}


def joint(y0, y1):
    side = {"uv": [0, 0, 4, 3], "texture": JOINT}
    cap = {"uv": [8, 0, 12, 4], "texture": JOINT}
    return {"from": [6, y0, 6], "to": [10, y1, 10],
            "faces": {"north": side, "south": side, "east": side, "west": side, "up": cap, "down": cap}}


def rail(y0, y1):
    """From the block's north edge to the joint block."""
    length = 6
    side = {"uv": [0, 0, length, 3], "texture": RAIL}
    top = {"uv": [0, 0, 3, length], "texture": BAR}
    return {"from": [6.5, y0, 0], "to": [9.5, y1, length], "faces": {
        "east": side, "west": side, "up": top, "down": top,
        "north": {"uv": [0, 0, 3, 3], "texture": RAIL, "cullface": "north"}}}



def handmade(rel):
    """True when tools/handmade.txt lists this file (relative to ModSource/): a Blockbench build owns it then."""
    listed = os.path.join(os.path.dirname(os.path.abspath(__file__)), "handmade.txt")
    with open(listed, encoding="utf-8") as f:
        return rel in {line.strip() for line in f if line.strip() and not line.startswith("#")}


def main():
    textures = {"particle": tex("sekkiseki_bar"), "bar": tex("sekkiseki_bar"), "rail": tex("sekkiseki_rail"),
                "joint": tex("sekkiseki_joint"), "seal": tex("sekkiseki_seal")}
    # the two models are built in Blockbench now (tools/models/blocks/blockbench/sekkiseki_bars.js) unless unlisted
    post_rel = "src/main/resources/assets/bleachmod/models/block/sekkiseki_bars_post.json"
    arm_rel = "src/main/resources/assets/bleachmod/models/block/sekkiseki_bars_arm.json"
    if not handmade(post_rel):
        wd.block_model("sekkiseki_bars_post", {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": textures,
                                               "elements": [bar(8, 8, 0), cuff(8, 8)] + [joint(a, b) for a, b in RAILS]})
    if not handmade(arm_rel):
        wd.block_model("sekkiseki_bars_arm", {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": textures,
                                              "elements": [rail(a, b) for a, b in RAILS] + [bar(8, ARM_BAR, 1), cuff(8, ARM_BAR)]})
    parts = [{"apply": {"model": tex("sekkiseki_bars_post")}}]
    for side, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        apply = {"model": tex("sekkiseki_bars_arm")}
        if y:
            apply["y"] = y
        parts.append({"when": {side: "true"}, "apply": apply})
    wd.blockstate("sekkiseki_bars", {"multipart": parts})
    wd.item_model("sekkiseki_bars", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/sekkiseki_bars"}})
    for old in ("post_ends", "cap", "cap_alt", "side", "side_alt"):
        path = os.path.join(wd.ASSETS, "models", "block", f"sekkiseki_bars_{old}.json")
        if os.path.exists(path):
            os.remove(path)
    print("sekkiseki_bars_data: wrote the lattice")


if __name__ == "__main__":
    main()
