# Texture style (the refresh)

Every block and item texture follows these rules. The model is **modern vanilla Minecraft (1.14 and
later)**: soft, close value steps across a surface, deliberate shapes, and pixel-crisp edges. The
toolbox is `refresh.py` (`import refresh as R`, after `from pixlib import *` or `from art3 import *`).
`ModSource/tools/preview/refresh_pilot.png` shows the pilot: before, first pilot, revised. Which script
draws each texture is listed in `refresh_map.md`.

**Out of the refresh:**
- Bricks. Never touch a texture whose file name contains `brick`, or `forge_items.forge_brick`.
- The 20 Hollow mask blocks and `mask_trophy_back`, and `boss_drops.mask` / `mask_tex` / `plaque`.
  A Modeler is turning them into 3D models and owns them.

## 1. What to keep

- The texture's identity: its colours, its silhouette idea and its Bleach reference. Ichigo's mask
  stays a skull with a toothy grin and red stripes; the Asauchi stays a plain sealed katana.
- File name, size (16x16 blocks, 16x16 or 32x32 items) and, for animated strips, the frame count.
- Everything else may change. **A refresh is a redesign, not a recolour.** Rebuild construction and
  silhouette where the old one was vague. New outlines or a new palette on an old shape are not enough.

## 2. Light

- Light always comes from the **top-left**. Lit edges are top and left, shaded edges bottom and right.
  Held items drawn diagonally use the same screen light.
- One highlight edge per part (`R.rim_light`), one shadow edge (`R.shade_edge`). No pillow shading
  (a light middle fading to dark all round).

## 3. Colour and softness

- **Soft ramps.** Build every material from `R.soft_ramp(base, n)`: **4 to 6 close shades**, dark
  to light, with an even small step between neighbours. Hue shift is built in (darker shades cooler
  and a little more saturated, lights warmer). `spread` 0.25..0.35 for stone, wood and cloth; up to
  0.5 for metal, glaze and crystal that need a bright glint. `R.shade_ramp` (wide steps) is only for
  tiny parts that need contrast.
- **Soft value transitions across a surface.** A surface moves through its shades gently, the way
  vanilla stone, planks and iron do. Do it with a smooth field quantised onto the ramp
  (`R.soft_tile`, `R.field` + `R.quantise`) for blocks, or `R.soft_shade` across one item part.
  Neighbouring pixels then differ by one shade.
- **The occasional single-pixel step** for texture: `R.dots`, a handful per tile, kept apart.
- **Crisp everywhere else.** Edges, silhouettes, outlines, cracks, seams, joints, eyes and teeth
  are hard pixel lines. No blur, no anti-aliased outlines, no dithering, no random per-pixel noise.
- Pure black (below `#141414`) only for real voids such as Hollow eye holes, mouth gaps and stab
  holes. Everything else that is dark uses the material's own darkest shade.
- Ramp orientation: `refresh`, `pixlib` and most scripts are dark-first (index 0 = darkest).
  `art3.py` and the batch scripts built on it are light-first; flip with `R.dark_first(r)`.

## 4. Blocks: make the change show at a glance

A refreshed block must look different from the old one at a glance, the way Mojang's 2019 refresh did.
Timid palette tweaks are not a refresh.

- **Stone:** soft blotches (`R.soft_tile`) with a few readable features (cracks with a lit lower lip,
  distinct stones from `R.stone_cells` for cobble and rubble).
- **Planks:** `R.planks`. Each board is streaked lengthwise (top row leaning light, bottom row dark),
  with a dark seam under it, a butt joint with lit end grain, and nail heads.
- **Logs:** `R.bark_plates` for the side (deep fissures, plates shaded across their width) and
  `R.rings` for the top (clean rings, off-centre pith, heartwood and sapwood tones, a drying check).
- **Leaves:** `R.leaf_clumps`, with depth. Big dark clumps behind, small lit clumps in front, a shaded
  under edge on each, bright tips on the lit side, and see-through gaps.
- **Sand:** `R.ripples`, soft wind ripples with enough contrast to read as sand, plus a few grains.
- **Ores:** `R.ore_chunks`, a few **chunky, readable** pieces from `R.CHUNKS` (gem, shard, prism,
  nugget, flake, bone). Each is shaded H/L/M/D/X and set into a socket of the stone's darkest shade,
  on the **same stone** as the plain block.
- **Polished and framed blocks** (Las Noches stone, polished rock, lamps): a soft gradient from the
  top-left inside a crisp lit/shaded frame.
- **Seamless.** Draw on `R.Tile` so every helper wraps. Tile 2x2 and look for seams and for
  obvious grid repeats. Framed blocks may have a deliberate frame on the edge.
- A block that depends on another (an ore on its rock) is redrawn together with it. Check every
  caller of a function you change (`grep -n "name(" *.py`).

## 5. Items

- A clear silhouette that reads at 16x16 in the hotbar, built from parts (blade, guard, grip;
  cranium, cheekbones, jaw, teeth; cover, pages, stamp).
- Shade each part softly with its own soft ramp (`R.soft_shade`, or bands such as
  `R.cylinder_bands` for round things). Then call `R.finish_item(s, ramp_a, ramp_b, ...)`: the
  one-pixel outline uses the **darkest shade of the touching part's ramp** (via `R.ink`). It is
  cooler and darker than the part, never pure black, and one hue all round a part.
- No translucent glows or halos. Steam, heat and magic are opaque pixels: hot bands of a fire
  ramp, steam wisps in two opaque tones drawn after the outline, sparkles as small crosses.

## 6. Distinct at a glance

Items in one family must differ in **silhouette and shape, not only in tint**. The families:
- teas and cups;
- bars and ingots;
- plates and billets;
- fragments and shards;
- orbs and gems;
- books and scrolls;
- banners;
- charms;
- seeds and crops;
- robes.

`refresh_map.md` lists the members of each.

- Every member needs its own outline. Change the vessel, the proportions, the pose, or the count.
  For example: a tall cup, a squat cup, a cup on a saucer, a round bowl, a conical bowl.
- Every member needs one feature you can read at 1x in the hotbar: steam, a leaf, a sprig,
  sparkles, a crack, a ribbon, a stamp.
- A filled or upgraded version may share the base shape, but it must add something to the
  silhouette (steam, contents rising above the rim, a gem set in it), not just change colour.
- **Before you finish, put every member of the family side by side at 1x and at 4x** (the
  family strip at the bottom of `refresh_pilot.png` is the pattern). If two members can only be
  told apart by colour at 1x, redesign one.

## 7. Workflow

1. Read the texture's current function (see `refresh_map.md`) and keep what it is.
2. Prototype in a scratch folder. Render only your functions and look at them at 8x (blocks tiled
   2x2) next to the old ones. Show the owner a picture early.
3. Before running a whole module, check that rerunning it unchanged reproduces the committed PNGs.
   Many modules redraw more than you are working on; if yours does, write only your ids, or restore
   the extras with `git checkout -- <those files>`. A file can be drawn by two modules; `build_all.py`
   runs them in order and the later one wins (for example `item/hell_butterfly` is drawn by
   `items.py`, then replaced by `charms.py`).
4. Keep each script's line endings when editing it. `items.py`, `blocks.py`, `batch6.py`,
   `boss_drops.py`, `forge_items.py`, `build_all.py` and others are CRLF; `world_new.py`,
   `weapons.py`, `goods.py`, `decor.py`, `combat_new.py`, `charms.py` and `refresh.py` are LF.
   Scripted edits must write bytes back the way they came.
5. Never hand-edit a PNG. Redraw by editing the script.
6. Do the family check (section 6) and mark the textures as refreshed in `refresh_map.md`.

## 8. Audit numbers

`R.audit(path)` returns these numbers. They are hints; the picture at 1x and 8x decides.

| Number | Meaning | Target |
|---|---|---|
| `colours` | distinct opaque colours | blocks about 5 to 10; items about 4 to 6 per part |
| `speckle` | share of pixels unlike all 4 neighbours | soft blocks up to about 0.15 (stair-steps between soft shades count); ores, leaves and sand up to about 0.27; diagonal held items exempt. Above that, look for noise. |
| `seam` | colour jump across the wrap edges over the jump inside | about 1 to 2 for open tiles; framed blocks score high by design |
| `black` | pixels darker than `#141414` | 0, except real voids |

## 9. Done means

- The rules above hold at 1x and 8x, and the change shows at a glance next to the old texture.
- The family check passes.
- The module reproduces every texture it does not own byte for byte.
