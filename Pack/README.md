# Pack side: fitting bleachmod into Upgrade Anything 2.5.0

Target pack: **Upgrade Anything 2.5.0** (Upgrade Arsenal 1.5.0, base file
`References/ModPacks/Upgrade-Anything-2.5.0-preview-CurseForge.zip`). The mod still loads on 2.4.1 (Upgrade Arsenal 1.4.1):
the quest bridge only uses API that both versions have, and the 1.5.0-only content (ratings, crossover steps, loot
targets) is skipped when its ids are missing.

## What a 2.5.0 pack needs from this project

The owner's other session ships the official pack files. It has to add exactly these to the 2.5.0 pack (both formats):

| File | Goes to | Notes |
|---|---|---|
| `UsableMod/bleachmod-<version>.jar` | `overrides/mods/` | Built by `gradlew build`. GeckoLib is already in the pack. |
| `Pack/overrides/config/upgrader-common.toml` | `overrides/config/` (replaces the pack's) | The 2.5.0 file with every line kept, plus the bleachmod blacklist and three value overrides (below). |
| `Pack/overrides/config/bleachmod-balance.toml` | `overrides/config/` | The balance lane's pack values (`npcHealth` and `npcDamage` 1.25, the rest 1.0). |
| `Pack/upgradearsenal/` (optional, when it exists) | replaces `overrides/mods/upgradearsenal-1.5.0-preview.jar` | The patched Upgrade Arsenal build (`ModSource/libs/upgradearsenal-1.5.0-bleach.jar`). Without it the preview jar stays. |

Nothing else in the pack changes. The 13 CurseForge mods are the same files in 2.4.1 and 2.5.0.

Fallback builder: `python Pack/tools/build_packs.py` (or `--check` to only resolve the inputs). It starts from the 2.5.0
CurseForge zip, bundles the Upgrade Arsenal jar from `ModSource/libs` (the `-bleach` build if present, else the preview),
refuses a bleachmod jar older than the sources, and writes the `.mrpack` only while the base manifest lists the same 13
files that `Pack/tools/modrinth_lookup.json` was made from (it names the changed mod and skips the `.mrpack` otherwise).

## Verdict: can Upgrader upgrade bleachmod items?

Upgrader 1.3.1 is not an in-place upgrade: it is a gamble wheel. The player puts in any item and picks any target item;
the odds are the value ratio; a win **consumes the input and hands out a brand-new default stack of the target**
(`UpgraderMenu.applyResult`: `new ItemStack(target, count)`, no components). Its catalogue is **every registered item** that
is not blacklisted (built-in exclusions are only air, spawn eggs and `upgrader:*`). Items without a recipe are priced by
rarity (common 3, uncommon 150, rare 600, epic 2,500; a diamond is 400). So with no config change every bleachmod item
is both an input and a target, and an uncraftable progression item is buyable for a few diamonds.

Zanpakuto form swapping itself is safe: release, Bankai and Soul Affinity swaps use `ItemStack.transmuteCopy`, which keeps
every component. The danger is only Upgrader making or eating the items.

**Rule:** every earned or uncraftable progression item is blacklisted (input and target both): anything discipline 10
names, anything that grants Imprint, spirit XP, a stage, a form or a path, boss drops, relics, mask trophies, keys, rank
items, endgame-only loot, and items whose meaning lives in components (a blank stack would be broken). Crafted items
(food, tea set, building blocks, ores, Reishi Crystals, bone and spirit-steel tools, ordinary armour, crafted charms, the
baits, Caja Negacion, the sewing kit) stay in the catalogue at the price Upgrader computes. Upgrader has no per-mod or
per-tag blacklist, so the list is by item id; **a new earned item must be added here.**

## Overrides

| File | Change | Why |
|---|---|---|
| `overrides/config/upgrader-common.toml` | Rebased on the 2.5.0 file (every line kept). `blacklist`: the pack's 11 entries, then 139 bleachmod ids: every `#bleachmod:zanpakuto` item (Asauchi and all forms), the 20 Hollow masks, Hollow Mask and shard, Hell Butterfly, Garganta Shard, Asauchi Billet, Vasto core and the relics, quest and story keys (exile key, Hogyoku, Espada sigils, Privaron numbers, vault pieces, Pit gong, the Handbook), path items (Quincy Cross, Kojaku, Ginrei Kojaku, Memento, Fullbring Focus, Substitute Badge), Kan (coin, string, ingot), internal items, and since 2.5.0: Tenshintai, Tempering Stone, Name Slip, Converter Core, Pure Reishi Core, Captain's Haori, Lieutenant's Badge, Kenpachi's eyepatch and bells, the Royal Guard robes and Royal Feast, Arrancar uniform, Reforging Pool, Healing Spring, Kakaku Cannon, Temper Plates 1 to 5, hilt wrap, menuki, tsuba, Mod Soul Pill, Gigai Charm, keyed Hollow bait. `valueOverrides`: the pack's entries plus `bleachmod:hollow_fragment=4`, `menos_shard=16`, `adjuchas_fang=50` (plain mob drops, priced near the pack's mob drops). | Discipline 10, one sword per player, path unlocks, the Kan economy, Balance.md finding P1. |
| `overrides/config/bleachmod-balance.toml` | Balance lane's file (not edited here). | Balance.md section 13.4. |

The 2.5.0 handoff asks for `kamutoke`, `okkotsu_katana` and `executioner_sword` on the Upgrader blacklist. The 2.5.0-preview
file does **not** have them yet. Its blacklist is only the first 11 of 2.4.1's 106 Upgrade Arsenal entries (boss cores,
boss armour, serums, offerings, lures and the rest are no longer listed). Both are the pack's entries, so they are left
for the pack owner to confirm; this file follows the 2.5.0 file as asked.

## Bleachmod loot in Upgrade Arsenal's chests (mod side, for reference)

Two global loot modifiers (`data/bleachmod/loot_modifiers/arsenal_common.json` and `arsenal_rare.json`, type
`neoforge:add_table`, loaded only when `upgradearsenal` is loaded) roll an extra bleachmod table into Upgrade Arsenal's
chests. All targeted tables exist in 1.5.0. Ids that a pack lacks (the HxH chests on 2.4.1) simply never match.

| Table | Upgrade Arsenal chests | Rolls (each independent) |
|---|---|---|
| `bleachmod:compat/arsenal_common` | caves (`cave_*`), `common`, cursed sites and schools, `sunken`, Titan towns, and since 1.5.0 the Hunter x Hunter sites `hxh_chimera_nest`, `hxh_exam_site`, `hxh_greed_island`, `hxh_heavens_arena`, `hxh_hunter_hq`, `hxh_meteor_city`, `hxh_whale_island` | Reishi Crystal 35% (1-2), Spirit Thread 15%, Soul Candy 20% (1-2), a history book 6%, Name Slip 3%, Asauchi 8% |
| `bleachmod:compat/arsenal_rare` | cleared-site rewards, the five lairs, `malevolent_shrine`, `rare`, `titan_vault`, and since 1.5.0 the boss sites `hxh_gorteau_palace`, `hxh_troupe_hideout`, `hxh_yorknew_auction`, `hxh_zoldyck_estate` | Reishi Crystal 60% (2-4), Spirit Thread 35% (1-2), Tempering Stone 15%, a history book 15%, Name Slip 8%, Asauchi 20% |

Jujutsu High, the Gojo rooftop, Tokyo street, Kyoto gate, the Scout HQ, Kin settlements, Domain dungeons and the arc
instances have no loot tables (arc and Domain rewards are given in code), so nothing is added there and no arc-exclusive
reward is touched.

## Other configs

`upgradearsenal-loot.properties`, `-dungeons`, `-lairs`, `-titans`, `upgradearsenal-guard-synced.toml`: numbers only, no
item ids; nothing to change. `terralith.json`, `tectonic.json`, `lithostitched.json`: bleachmod's biome tags already cover
Terralith. All bleachmod key bindings are unbound by default, so there is no key conflict with the pack.
