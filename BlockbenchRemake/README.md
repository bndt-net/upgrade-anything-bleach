# Blockbench remake of the mob models (started 2026-12-04)

A second set of mob models, built in Blockbench (through GeckoBench, `D:\ResourceLibraries\geckobench.cmd`) to see
how they differ from the set the mod uses. **The mod still uses its own models.** Nothing in this folder is built
into the jar and nothing here writes into `ModSource`.

Each mob is designed again from the anime references in `references.md` (and the design documents for the mod's
own characters), not converted from the current cubes. It keeps the current
model's bone names, pivots and locators, and takes the current model's animations, so a remake could replace
the mod's model file for file if it is ever wanted.

| Folder | What |
| --- | --- |
| `scripts\kit.js` | Shared building helpers: bones, boxes, rounded boxes, tapered limbs, rounded lumps, curved chains, painted materials, glow, animation borrowing, export and pictures |
| `scripts\<mob>.js` | One script per mob. `scripts\lib_<family>.js` holds what a family shares |
| `projects\<mob>.bbmodel` | The Blockbench project. Open one by hand: `D:\ResourceLibraries\geckobench.cmd app BlockbenchRemake\projects\<mob>.bbmodel` |
| `resources\assets\bleachmod\...` | The `.geo.json`, `.animation.json`, texture and glow mask, in the mod's layout |
| `pictures\<mob>\compare.png` | The current model (top row) against the remake (bottom row): front, side, back, angled, at the same scale |
| `pictures\<mob>\detail.png`, `pose_*.png` | The remake alone, large, and in a walking and a striking pose |

| `pictures\_sheets\*.png` | One page per family with every mob's comparison on it |
| `index.html` | Every comparison on one page; open it in a browser |
| `references.md` | What each character looks like in the anime, in our own words, from the Bleach Wiki |
| `scripts\make_sheets.py` | Rebuilds the family pages and `index.html` from the pictures |

## State on 2026-12-04

All 56 mobs are remade and matched to `references.md`. GeckoLib's loader reads the whole set with 0 errors and
0 warnings (`geckobench.cmd check BlockbenchRemake\resources`, 112 files). The remakes average 373 cubes a mob
against 194 in the mod's set (20,890 against 10,858 in all).

Where a remake is not a straight swap for the mod's file, or falls short:

- **Extra bones.** Many remakes add bones the mod's model does not have (forearms, hair locks, hakama pleats,
  sword parts, Shawlong's `mask_tail`, Harribel's `shark_tail`, White's `blade_left` and `hair`). Nothing animates
  them, so they only follow their parent.
- **Empty bones.** Where the anime has no such part, the bone stays with no cubes so the animations still load:
  `tail_*` and `hair_*` on `vasto_ulquiorra`, `arm3_*` on `espada_nnoitra_released`, `tail_*_2/3` on
  `privaron_cirucci`, barbels and fins on `bawabawa`.
- **One moved pivot.** `vasto_ulquiorra`: `wing_left` and `wing_right` sit at y 16.2, not 21.648, so the wings
  stay on the lower back when they flap.
- **Yylfordt** stays the mod's four-legged bull; in the anime his Adjuchas form is not drawn that way.
- **Sizes against hitboxes.** Jidanbo's hat, Gantenbainne's afro and Baraggan's crown points stand above their
  hitboxes. Shrieker and the Grand Fisher's lure are smaller than the anime gives them.
- **Over 500 cubes:** hooleer, runuganga, evolving_gillian, forest_gillian, vasto_baraggan,
  espada_ulquiorra_segunda, espada_starrk_released, espada_nnoitra_released, grand_fisher, vasto_harribel.
- **Weakest pictures:** `privaron_cirucci_released` (the feather columns beside the head read as extra arms),
  `bawabawa` (plain, stepped body), `grand_fisher` (the lure hangs in front of the mask),
  `espada_ulquiorra_released` (built from memory; the reference note for it is from memory too).
- **Not made:** the `gold` and `kuchiki` colour variants of the Spirit Koi.

Build one mob again (from the project folder, one run at a time):

```
D:\ResourceLibraries\geckobench.cmd run BlockbenchRemake\scripts\vasto_white.js
```
