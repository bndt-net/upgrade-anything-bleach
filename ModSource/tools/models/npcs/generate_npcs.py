"""Generate the player-shaped NPCs (Soul Reapers, captains, Jidanbo, Arrancar, Espada, Urahara; batch 2: Privaron,
wandering exiles, expedition survivor, Rukongai merchant, mod souls).

    python ModSource/tools/models/npcs/generate_npcs.py              # all 18 + batch 2
    python ModSource/tools/models/npcs/generate_npcs.py batch2       # just batch 2 (_npc_batch2_contact_sheet.png)
    python ModSource/tools/models/npcs/generate_npcs.py royal        # the Royal Guard (_squad_zero_sheet.png)
    python ModSource/tools/models/npcs/generate_npcs.py structures   # batch 3 (_npc_batch_structures_contact_sheet.png)
    python ModSource/tools/models/npcs/generate_npcs.py jidanbo      # just some
    python ModSource/tools/models/npcs/generate_npcs.py --no-preview

Writes (skipping anything in ModSource/tools/handmade.txt):
  assets/bleachmod/geckolib/models/entity/<id>.geo.json, .../animations/entity/<id>.animation.json,
  assets/bleachmod/textures/entity/<id>.png (+ _glowmask.png)
then validates them and renders tools/preview/models/<id>.png and _npc_contact_sheet.png (true relative scale).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.dirname(HERE)
sys.path.insert(0, MODELS)
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import geo  # noqa: E402
import preview as pv  # noqa: E402
import validate  # noqa: E402
from anims import anim_file  # noqa: E402
from registry import (NPC_ROSTER, NPC_CAPTAINS, NPC_FLIERS, NPC_BATCH2, NPC_FLIERS2, npc2_anims, NPC_ROYAL,  # noqa: E402
                      ROYAL_ANIMS, NPC_STRUCT, npc3_anims)
import humanoid  # noqa: E402
from humanoid import NPCS, standard_set  # noqa: E402

import importlib  # noqa: E402

for _mid in NPC_ROSTER + NPC_BATCH2 + NPC_ROYAL + NPC_STRUCT:         # one module per NPC: npc_<id>.py
    if os.path.exists(os.path.join(HERE, "npc_%s.py" % _mid)):
        importlib.import_module("npc_" + _mid)


def extras(mid):
    if mid in NPC_ROYAL:
        return ()
    if mid in NPC_STRUCT:
        return tuple(n.split(".", 1)[1] for n in npc3_anims(mid) if n in ("misc.release", "misc.roar"))
    if mid in NPC_BATCH2:
        e = []
        if mid.startswith("privaron_"):
            e += ["release", "roar"]
        if mid in NPC_FLIERS2:
            e.append("fly")
        return tuple(e)
    if mid == "urahara":
        return ("trade",)
    e = []
    if mid in NPC_CAPTAINS:
        e += ["challenge", "yield", "release"]
    if mid.startswith("espada_"):
        e += ["release", "roar"]
    if mid in NPC_FLIERS:
        e.append("fly")
    if mid == "jidanbo":
        e.append("slam")
    return tuple(e)


def build(mid):
    m = NPCS[mid]()
    anims = standard_set(m, extras(mid))
    if mid == "urahara":
        keep = {"misc.idle", "move.walk", "misc.hurt", "misc.trade"}
        anims = [a for a in anims if a.name in keep]
    if mid in NPC_BATCH2:                     # exactly the names the entity class plays
        keep = set(npc2_anims(mid))
        anims = [a for a in anims if a.name in keep]
    if mid in NPC_ROYAL:                      # peaceful: exactly the Royal Guard set
        anims = [a for a in anims if a.name in ROYAL_ANIMS]
    if mid in NPC_STRUCT:
        keep = set(npc3_anims(mid))
        anims = [a for a in anims if a.name in keep]
    hook = m.params.get("anim_hook")
    if hook:
        anims = hook(m, anims)
    import attacks                            # the fighters' own attacks (Design/MobAttacks.md), see attacks.py
    anims = attacks.apply(m, anims, mid)
    return m, anims


# ----------------------------------------------------------------------------- previews
POSES = [("misc.idle", 0.5), ("move.walk", 0.25), ("move.fly", 0.3), ("attack.strike", 0.17), ("attack.strike", 0.3),
         ("attack.cast", 0.45), ("attack.special", 0.4), ("attack.slam", 0.45), ("misc.hurt", 0.05),
         ("misc.challenge", 1.3), ("misc.yield", None), ("misc.release", 1.2), ("misc.roar", 0.6),
         ("misc.trade", 0.8), ("misc.die", 0.7), ("misc.die", None)]


def load(mid):
    g = json.load(open(os.path.join(geo.MODEL_DIR, mid + ".geo.json")))
    a = json.load(open(os.path.join(geo.ANIM_DIR, mid + ".animation.json")))["animations"]
    t = Image.open(os.path.join(geo.TEX_DIR, mid + ".png"))
    return g, a, t


def rest_scale(anims):
    """The scale keys misc.idle holds at its start, as a pose: a prop that only forms in an attack (scale 0 at
    rest) stays hidden in the still views, as in game."""
    p = pv.pose_at(anims.get("misc.idle"), 0.0)
    return {b: {"scale": chs["scale"]} for b, chs in p.items() if "scale" in chs}


def sheet(mid):
    g, anims, tex = load(mid)
    rest = rest_scale(anims)
    lo, hi = pv.model_extent(g)
    span = max(hi[1] - min(0, lo[1]), hi[0] - lo[0], hi[2] - lo[2]) * 1.12
    big = 300
    scale = big * 0.86 / span
    panels = []
    for yaw, pitch, label in [(0, 0, "front"), (-38, 14, "3/4"), (-90, 0, "side"), (180, 0, "back")]:
        im = pv.render(g, tex, rest, yaw, pitch, (big, big), scale, (0, 0))
        ImageDraw.Draw(im).text((4, 2), label, fill=(200, 200, 210))
        panels.append(im)
    bones = {b["name"]: b for b in g["minecraft:geometry"][0]["bones"]}
    hb = bones["head"]
    hy = hb["pivot"][1]
    reg = 16 * (hy / 24.0) * 0.95
    hs = big * 0.9 / reg
    for yaw in (-25, 0):
        V = pv.rx(math.radians(8))[:3, :3] @ pv.ry(math.radians(yaw))[:3, :3]
        pvt = V @ np.array([0, hy + reg * 0.18, 0], dtype=float)
        im = pv.render(g, tex, rest, yaw, 8, (big, big), hs, (pvt[0], pvt[1] - reg * 0.42))
        ImageDraw.Draw(im).text((4, 2), "head", fill=(200, 200, 210))
        panels.append(im)
    small = 190
    s2 = small * 0.80 / span
    poses = []
    for name, tt in POSES:
        if name not in anims:
            continue
        a = anims[name]
        L = a.get("animation_length", 1)
        t = L if tt is None else min(L, tt)
        yaw = 40 if name.startswith("attack") or name in ("misc.challenge", "misc.release") else -50
        im = pv.render(g, tex, pv.pose_at(a, t), yaw, 10, (small, small), s2, (0, 0))
        ImageDraw.Draw(im).text((4, 2), "%s %.2f" % (name, t), fill=(200, 200, 210))
        poses.append(im)
    W = max(big * len(panels), small * len(poses))
    out = Image.new("RGB", (W, big + small + 18), (16, 14, 20))
    for i, p in enumerate(panels):
        out.paste(p, (i * big, 18))
    for i, p in enumerate(poses):
        out.paste(p, (i * small, big + 18))
    gg = g["minecraft:geometry"][0]
    nc = sum(len(b.get("cubes", [])) for b in gg["bones"])
    ImageDraw.Draw(out).text((4, 3), "%s  bones %d  cubes %d  tex %dx%d  height %.2f blocks" % (
        mid, len(gg["bones"]), nc, gg["description"]["texture_width"], gg["description"]["texture_height"],
        hi[1] / 16), fill=(235, 235, 240))
    os.makedirs(pv.OUT, exist_ok=True)
    out.save(os.path.join(pv.OUT, mid + ".png"))


def contact_sheet(ids, cols=6, name="_npc_contact_sheet.png"):
    """All NPCs in a grid: a large three-quarter view (each fitted to its tile, height in blocks printed) and a
    face close-up below it, so clothing depth and faces can be judged."""
    TW, TH, FH = 300, 380, 200
    tiles = []
    for mid in ids:
        g, a, tex = load(mid)
        lo, hi = pv.model_extent(g)
        span = max(hi[1] - min(0, lo[1]), (hi[0] - lo[0]) * 0.8)
        s = TH * 0.86 / span
        rest = rest_scale(a)
        body = pv.render(g, tex, rest, -32, 8, (TW, TH), s, (0, 0))
        bones = {b["name"]: b for b in g["minecraft:geometry"][0]["bones"]}
        hy = bones["head"]["pivot"][1]
        sy = hy / 24.0                        # rig height scale
        sx = abs(bones["left_arm"]["pivot"][0]) / 5.0
        hs = FH * 0.9 / (12.0 * max(sx, sy))
        V = pv.rx(math.radians(5))[:3, :3] @ pv.ry(math.radians(-22))[:3, :3]
        p = V @ np.array([0, hy + 4.0 * sy, 0])
        face = pv.render(g, tex, rest, -22, 5, (TW, FH), hs, (p[0], p[1] - (FH * 0.42) / hs))
        tiles.append((mid, body, face, hi[1] / 16))
    rows = (len(tiles) + cols - 1) // cols
    CH = 18 + TH + FH
    out = Image.new("RGB", (cols * TW, rows * CH), (16, 14, 20))
    d = ImageDraw.Draw(out)
    for i, (mid, body, face, h) in enumerate(tiles):
        x, y = (i % cols) * TW, (i // cols) * CH
        out.paste(body, (x, y + 18))
        out.paste(face, (x, y + 18 + TH))
        d.text((x + 4, y + 3), "%s  %.2f b" % (mid, h), fill=(230, 230, 235))
        d.line([(x, y), (x, y + CH)], fill=(40, 38, 48))
    out.save(os.path.join(pv.OUT, name))


def main(argv):
    do_preview = "--no-preview" not in argv
    ids = [a for a in argv if not a.startswith("--")]
    if ids == ["batch2"]:
        ids = list(NPC_BATCH2)
    if ids == ["royal"]:
        ids = list(NPC_ROYAL)
    if ids == ["structures"]:
        ids = list(NPC_STRUCT)
    ids = ids or list(NPC_ROSTER) + list(NPC_BATCH2) + list(NPC_ROYAL) + list(NPC_STRUCT)
    handmade = geo.load_handmade()
    for mid in ids:
        m, anims = build(mid)
        written = geo.write_model(m, anim_file(anims), handmade)
        if m.params.get("wear") and any(p.endswith(mid + ".geo.json") for p in written):
            import wear                       # the mod's own armour, copied onto the NPC (see wear.py)
            wear.dress(mid, scale=m.scale[1], **m.params["wear"])
        print("%-28s bones=%3d cubes=%4d tex=%dx%d files=%d" % (
            mid, len(m.order), sum(1 for _ in m.all_cubes()), m.tex_w, m.tex_h, len(written)))
    ok = validate.main(ids)
    if do_preview:
        for mid in ids:
            sheet(mid)
        if all(i in ids for i in NPC_ROSTER):
            contact_sheet(NPC_ROSTER)
        if all(i in ids for i in NPC_BATCH2):
            contact_sheet(NPC_BATCH2, 5, "_npc_batch2_contact_sheet.png")
        if all(i in ids for i in NPC_ROYAL):
            contact_sheet(NPC_ROYAL, 5, "_npc_royal_contact_sheet.png")
        if all(i in ids for i in NPC_STRUCT):
            contact_sheet(NPC_STRUCT, 4, "_npc_batch_structures_contact_sheet.png")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
