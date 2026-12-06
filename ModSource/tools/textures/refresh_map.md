# Refresh map

Which script and function draws every block and item texture, for the texture refresh in `STYLE.md`.
Bricks and spawn eggs are left out. Paths are under `ModSource/tools/` (scripts without a folder are in
`textures/`). Where two scripts write the same file, the one listed is the last to run in `build_all.py`, so
its drawing is what ships.

Built by tracing a full run of every module on 2026-12-05. **Bold** = already refreshed in the revised soft style (pilot).

Totals: 754 textures, 21 excluded (below), 727 drawn by a known script, 6 with no script, 28 refreshed.

## Excluded from the rollout

- Bricks: every texture whose name contains `brick`, and `forge_items.forge_brick` (another session owns them).
- The 20 Hollow mask blocks (`block/*_mask`) and `block/mask_trophy_back`, with `boss_drops.mask`, `mask_tex`,
  `plaque` and `plaque_face`: a Modeler is turning them into 3D models and owns them. They are left out of the
  tables below. The pilot's changes to them were reverted; the Modeler has since written its own textures there.
- Spawn eggs.

## Families (STYLE.md section 6, Distinct at a glance)

Refresh a family together and check its members side by side at 1x and 4x before finishing. Members must
differ in silhouette and shape, not only in tint.

| Family | Members |
|---|---|
| Teas and cups | tea_cup, unfired_tea_cup, cup_of_green_tea, cup_of_hojicha, cup_of_kakinoha_tea, cup_of_lunar_tea, cup_of_medicinal_tea, cup_of_bitter_tea (refreshed); tea_leaves, green_tea, dried_tea, roasted_tea, lunar_tea, lunar_tea_leaves; teapot, unfired_teapot, iron_kettle |
| Bars, ingots and raw ore | kan_ingot, soul_silver_ingot, spirit_steel_ingot; raw_hierro, raw_sekkiseki, raw_soul_silver, raw_spirit_steel |
| Plates, billets and blanks | temper_plate_1..5, temper_billet_1..5, asauchi_billet, hierro_plate, gillian_mask_plate; tsuba_blank, menuki_blank, hilt_wrap_blank, spirit_steel_{axe,hoe,pickaxe,shovel}_blank |
| Fragments and shards | garganta_shard, hollow_fragment, hollow_mask_shard, menos_shard, sekkiseki_shard, vasto_crown_shard, mask_fragment_charm |
| Orbs, gems and crystals | reishi_crystal (refreshed), negacion_crystal, soul_king_crystal, hogyoku |
| Books and scrolls | soul_handbook (refreshed); the 21 lore books (`item/lore/*`, all drawn by `lore_books.cover`) |
| Banners | item icons: gotei_banner, hell_butterfly_banner, las_noches_banner, quincy_banner, shiba_banner, substitute_banner, urahara_shop_banner; blocks: division_banner_1..13, gotei_banner_1..13 |
| Charms | the 21 charms drawn inline by `charms.py` (bone_charm, chappy_keychain, espada_sigil_1/4/5/6, fang_necklace, fullbring_focus, hell_butterfly, hogyoku, kenpachi_bells, kenpachi_eyepatch, lieutenants_badge, limiter_seal, mask_fragment_charm, omamori, quincy_cross, reishi_ward, sekkiseki_pendant, soul_chain_link, substitute_badge) |
| Seeds and crops | rice, cooked_rice, azuki_beans, soybeans, daikon, dried_daikon, healing_herb, dried_healing_herb, persimmon, dried_persimmon, and their crop stage blocks |
| Robes and clothes | shihakusho_kosode (refreshed), shihakusho_hakama, shihakusho_waraji, academy_kosode, academy_hakama, captains_haori, urahara_haori, kido_robe, onmitsu_garb, royal_guard_robe, royal_guard_hakama, arrancar_jacket, arrancar_hakama |

## Flags

No Python script draws these:

| Texture | Where it comes from |
|---|---|
| `block/great_forge`, `block/great_forge_glowmask` | `models/blocks/blockbench/great_forge.js` (GeckoBench; a 1024x512 GeckoLib texture, not a 16x16 tile) |
| `block/soul_king_crystal`, `block/soul_king_crystal_glowmask` | `models/blocks/blockbench/soul_king_crystal.js` (GeckoBench). The item icon is `expansion_blocks.soul_king_crystal`. |
| `item/held/kojaku_fx`, `item/held/ginrei_kojaku_fx` | no generator found; used by the `kojaku_*` and `ginrei_kojaku_*` item models. Needs a script before it can be refreshed. |

Shared functions (one change redraws many files):

- `models/items/generate_worn.worn_designs.py:write` draws 34
- `models/items/generate_held.heldkit.py:write` draws 29
- `looks/gen_looks.write` draws 24
- `lore_books.cover` draws 21
- `charms.main (inline)` draws 21
- `goods.division_banner` draws 13
- `decor_banners.gotei` draws 13
- `decor_banners.icon` draws 7
- `models/items/generate_held.soulblade_parts.py:write` draws 6
- `goods.soybean_stage` draws 6
- `goods.azuki_stage` draws 6
- `garments.hakama_icon` draws 5
- `forge_items.temper_plate` draws 5
- `forge_items.temper_billet` draws 5
- `world_new.half` draws 4
- `goods.tea_bush_stage` draws 4
- `goods.rice_stage` draws 4
- `goods.persimmon_leaves_stage` draws 4
- `goods.healing_herb_stage` draws 4
- `goods.daikon_stage` draws 4
- `forge_items.tool_blank` draws 4
- `forge_items.tool` draws 4
- `garganta_rift.tear_sheet` draws 3
- `combat_new.bone_tool` draws 3
- `batch5.privaron_tag` draws 3

Drawn by more than one script (the earlier drawing is overwritten): 42 files.

## By script

| Script | Textures | Refreshed |
|---|---|---|
| `goods.py` | 104 | 1 |
| `batch6.py` | 46 | 11 |
| `decor.py` | 46 | 2 |
| `world_new.py` | 45 | 5 |
| `forge_items.py` | 44 | 0 |
| `blocks.py` | 41 | 3 |
| `models/items/generate_held.py` | 37 | 0 |
| `models/items/generate_worn.py` | 34 | 0 |
| `expansion_blocks.py` | 30 | 0 |
| `combat_new.py` | 29 | 1 |
| `decor_banners.py` | 28 | 0 |
| `weapons.py` | 28 | 1 |
| `looks/gen_looks.py` | 24 | 0 |
| `charms.py` | 21 | 0 |
| `lore_books.py` | 21 | 0 |
| `items.py` | 19 | 4 |
| `persimmon_rack_bars.py` | 18 | 0 |
| `boss_drops.py` | 17 | 0 |
| `armor_sets.py` | 14 | 0 |
| `batch5.py` | 14 | 0 |
| `garments.py` | 14 | 0 |
| `projectiles.py` | 14 | 0 |
| `faction_items.py` | 11 | 0 |
| `wildlife.py` | 6 | 0 |
| `garganta_rift.py` | 5 | 0 |
| `urahara_gear.py` | 5 | 0 |
| `hollow_path.py` | 4 | 0 |
| `senkaimon_gate.py` | 3 | 0 |
| `models/items/quincy_bow.py` | 2 | 0 |
| `hollow_skill_icons.py` | 1 | 0 |
| `goggles/gen_goggles.py` | 1 | 0 |
| `models/items/worn_hollow_mask.py` | 1 | 0 |

### goods.py (104)

| Function | Textures |
|---|---|
| `division_banner` (13) | block/division_banner_1, block/division_banner_10, block/division_banner_11, block/division_banner_12, block/division_banner_13, block/division_banner_2, block/division_banner_3, block/division_banner_4, block/division_banner_5, block/division_banner_6, block/division_banner_7, block/division_banner_8, block/division_banner_9 |
| `azuki_stage` (6) | block/azuki_stage0, block/azuki_stage1, block/azuki_stage2, block/azuki_stage3, block/azuki_stage4, block/azuki_stage5 |
| `soybean_stage` (6) | block/soybean_stage0, block/soybean_stage1, block/soybean_stage2, block/soybean_stage3, block/soybean_stage4, block/soybean_stage5 |
| `daikon_stage` (4) | block/daikon_stage0, block/daikon_stage1, block/daikon_stage2, block/daikon_stage3 |
| `healing_herb_stage` (4) | block/healing_herb_stage0, block/healing_herb_stage1, block/healing_herb_stage2, block/healing_herb_stage3 |
| `persimmon_leaves_stage` (4) | block/persimmon_leaves_stage0, block/persimmon_leaves_stage1, block/persimmon_leaves_stage2, block/persimmon_leaves_stage3 |
| `rice_stage` (4) | block/rice_stage0, block/rice_stage1, block/rice_stage2, block/rice_stage3 |
| `tea_bush_stage` (4) | block/tea_bush_stage0, block/tea_bush_stage1, block/tea_bush_stage2, block/tea_bush_stage3 |
| `amanatto` (1) | item/amanatto |
| `anko` (1) | item/anko |
| `antidote` (1) | item/antidote |
| `azuki_beans` (1) | item/azuki_beans |
| `bandage` (1) | item/bandage |
| `bento` (1) | item/bento |
| `bento_box` (1) | item/bento_box |
| `candy_jar` (1) | item/candy_jar |
| `cooked_rice` (1) | item/cooked_rice |
| `daifuku` (1) | item/daifuku |
| `daikon` (1) | item/daikon |
| `dango` (1) | item/dango |
| `denreishinki` (1) | item/denreishinki |
| `division_banner_wood` (1) | block/division_banner_wood |
| `dried_daikon` (1) | item/dried_daikon |
| `dried_persimmon` (1) | item/dried_persimmon |
| `dried_tea` (1) | item/dried_tea |
| `drying_rack_item` (1) | item/drying_rack |
| `drying_rack_rope` (1) | block/drying_rack_rope |
| `drying_rack_wood` (1) | block/drying_rack_wood |
| `fang_whetstone` (1) | item/fang_whetstone |
| `gigai_charm` (1) | item/gigai_charm |
| `green_tea` (1) | item/green_tea |
| `healing_herb` (1) | item/healing_herb |
| `healing_salve` (1) | item/healing_salve |
| `hollow_bait` (1) | item/hollow_bait |
| `hollow_bait_bone` (1) | block/hollow_bait_bone |
| `hollow_bait_flesh` (1) | block/hollow_bait_flesh |
| `kaido_field_kit` (1) | item/kaido_field_kit |
| `kon_plush_block` (1) | block/kon_plush |
| `kon_plush_item` (1) | item/kon_plush |
| `lunar_tea` (1) | item/lunar_tea |
| `menos_cloak` (1) | item/menos_cloak |
| `miso_soup` (1) | item/miso_soup |
| `mochi` (1) | item/mochi |
| `moon_salve` (1) | item/moon_salve |
| `ohagi` (1) | item/ohagi |
| `onigiri` (1) | **item/onigiri** |
| `paper_lantern_cap` (1) | block/paper_lantern_cap |
| `paper_lantern_item` (1) | item/paper_lantern |
| `paper_lantern_paper` (1) | block/paper_lantern_paper |
| `persimmon` (1) | item/persimmon |
| `persimmon_sapling` (1) | block/persimmon_sapling |
| `reishi_lamp_crystal` (1) | block/reishi_lamp_crystal |
| `reishi_lamp_glass` (1) | block/reishi_lamp_glass |
| `reishi_lamp_item` (1) | item/reishi_lamp |
| `reishi_lamp_stone` (1) | block/reishi_lamp_stone |
| `rice` (1) | item/rice |
| `sake_gourd` (1) | item/sake_gourd |
| `soul_glove` (1) | item/soul_glove |
| `soybeans` (1) | item/soybeans |
| `squad_four_satchel` (1) | item/squad_four_satchel |
| `taiyaki` (1) | item/taiyaki |
| `takuan` (1) | item/takuan |
| `tatami` (1) | block/tatami |
| `tea_leaves` (1) | item/tea_leaves |
| `tofu` (1) | item/tofu |
| `water_jug` (1) | item/water_jug |
| `zanpakuto_stand` (1) | block/zanpakuto_stand |

### batch6.py (46)

| Function | Textures |
|---|---|
| `adjuchas_bait` (1) | item/adjuchas_bait |
| `adjuchas_bait_fang` (1) | block/adjuchas_bait_fang |
| `adjuchas_bait_flesh` (1) | block/adjuchas_bait_flesh |
| `bitter_bowl` (1) | **item/cup_of_bitter_tea** |
| `caja_negacion` (1) | item/caja_negacion |
| `deepslate_reishi_ore` (1) | block/deepslate_reishi_ore |
| `deepslate_soul_silver_ore` (1) | block/deepslate_soul_silver_ore |
| `dried_healing_herb` (1) | item/dried_healing_herb |
| `dried_persimmon_leaves` (1) | item/dried_persimmon_leaves |
| `gillian_bait` (1) | item/gillian_bait |
| `gillian_bait_hide` (1) | block/gillian_bait_hide |
| `gillian_bait_mask` (1) | block/gillian_bait_mask |
| `hojicha_cup` (1) | **item/cup_of_hojicha** |
| `iron_kettle` (1) | item/iron_kettle |
| `iron_kettle_body` (1) | block/iron_kettle_body |
| `iron_kettle_iron` (1) | block/iron_kettle_iron |
| `kakinoha_cup` (1) | **item/cup_of_kakinoha_tea** |
| `keyed_bait_tag` (1) | block/keyed_bait_tag |
| `keyed_hollow_bait` (1) | item/keyed_hollow_bait |
| `lunar_cup` (1) | **item/cup_of_lunar_tea** |
| `lunar_tea_leaves` (1) | item/lunar_tea_leaves |
| `medicinal_bowl` (1) | **item/cup_of_medicinal_tea** |
| `negacion_crystal` (1) | item/negacion_crystal |
| `negacion_crystal_block` (1) | block/negacion_crystal_block |
| `negacion_lamp` (1) | **block/negacion_lamp** |
| `negacion_ore` (1) | **block/negacion_ore** |
| `raw_sekkiseki` (1) | item/raw_sekkiseki |
| `raw_soul_silver` (1) | item/raw_soul_silver |
| `raw_soul_silver_block` (1) | block/raw_soul_silver_block |
| `reishi_crystal_block` (1) | block/reishi_crystal_block |
| `reishi_ore` (1) | **block/reishi_ore** |
| `roasted_tea` (1) | item/roasted_tea |
| `sekkiseki_ore` (1) | block/sekkiseki_ore |
| `sewing_kit` (1) | item/sewing_kit |
| `soul_silver_block` (1) | block/soul_silver_block |
| `soul_silver_ingot` (1) | item/soul_silver_ingot |
| `soul_silver_ore` (1) | block/soul_silver_ore |
| `tea_cup` (1) | **item/tea_cup** |
| `tea_cup_block` (1) | block/tea_cup |
| `tea_cup_inside` (1) | block/tea_cup_inside |
| `tea_cup_of (sencha)` (1) | **item/cup_of_green_tea** |
| `teapot` (1) | item/teapot |
| `teapot_clay` (1) | block/teapot_clay |
| `teapot_leaf` (1) | block/teapot_leaf |
| `unfired_tea_cup` (1) | **item/unfired_tea_cup** |
| `unfired_teapot` (1) | item/unfired_teapot |

### decor.py (46)

| Function | Textures |
|---|---|
| `andon_paper` (1) | block/andon_paper |
| `andon_wood` (1) | block/andon_wood |
| `asphalt` (1) | block/asphalt |
| `bamboo_blind` (1) | block/bamboo_blind |
| `bamboo_blind_edge` (1) | block/bamboo_blind_edge |
| `bone_pile` (1) | block/bone_pile |
| `bone_pile_skull` (1) | block/bone_pile_skull |
| `chiseled_hueco_sandstone` (1) | block/chiseled_hueco_sandstone |
| `chiseled_las_noches_stone` (1) | block/chiseled_las_noches_stone |
| `chiseled_seireitei_wall` (1) | block/chiseled_seireitei_wall |
| `clay_jar_side` (1) | block/clay_jar_side |
| `clay_jar_top` (1) | block/clay_jar_top |
| `cut_hueco_sandstone` (1) | block/cut_hueco_sandstone |
| `dagashi_shelf_front` (1) | block/dagashi_shelf_front |
| `dagashi_shelf_side` (1) | block/dagashi_shelf_side |
| `earthen_plaster` (1) | **block/earthen_plaster** |
| `hanging_scroll` (1) | block/hanging_scroll |
| `las_noches_pillar` (1) | block/las_noches_pillar |
| `las_noches_pillar_top` (1) | block/las_noches_pillar_top |
| `las_noches_tiles` (1) | block/las_noches_tiles |
| `lined_asphalt` (1) | block/lined_asphalt |
| `namako_wall` (1) | block/namako_wall |
| `noren` (1) | block/noren |
| `pine_lattice` (1) | block/pine_lattice |
| `pine_lattice_edge` (1) | block/pine_lattice_edge |
| `polished_hueco_rock` (1) | **block/polished_hueco_rock** |
| `quincy_cross_tile` (1) | block/quincy_cross_tile |
| `quincy_pillar` (1) | block/quincy_pillar |
| `quincy_pillar_top` (1) | block/quincy_pillar_top |
| `quincy_stone` (1) | block/quincy_stone |
| `rice_bale_end` (1) | block/rice_bale_end |
| `rice_bale_side` (1) | block/rice_bale_side |
| `sake_barrel_side` (1) | block/sake_barrel_side |
| `sake_barrel_top` (1) | block/sake_barrel_top |
| `scroll_shelf` (1) | block/scroll_shelf |
| `seireitei_pillar` (1) | block/seireitei_pillar |
| `seireitei_pillar_top` (1) | block/seireitei_pillar_top |
| `shop_signboard` (1) | block/shop_signboard |
| `smooth_hueco_sandstone` (1) | block/smooth_hueco_sandstone |
| `stepping_stones` (1) | block/stepping_stones |
| `straw_mat` (1) | block/straw_mat |
| `tansu_front` (1) | block/tansu_front |
| `tansu_side` (1) | block/tansu_side |
| `tansu_top` (1) | block/tansu_top |
| `thatch` (1) | block/thatch |
| `timbered_plaster` (1) | block/timbered_plaster |

### world_new.py (45)

| Function | Textures |
|---|---|
| `half` (4) | block/fusuma_door_bottom, block/fusuma_door_top, block/pine_door_bottom, block/pine_door_top |
| `door_icon` (2) | item/fusuma_door, item/pine_door |
| `blue_kawara_tiles` (1) | block/blue_kawara_tiles |
| `bonsai_foliage` (1) | block/bonsai_foliage |
| `bonsai_pot` (1) | block/bonsai_pot |
| `bonsai_trunk` (1) | block/bonsai_trunk |
| `engawa_planks` (1) | block/engawa_planks |
| `hierro_ore` (1) | **block/hierro_ore** |
| `hierro_plate` (1) | item/hierro_plate |
| `koi_pond_basin` (1) | block/koi_pond_basin |
| `koi_pond_water` (1) | block/koi_pond_water |
| `menos_ember` (1) | block/menos_ember |
| `moon_lily_item` (1) | item/moon_lily |
| `moon_lily_stage0` (1) | block/moon_lily_stage0 |
| `moon_lily_stage1` (1) | block/moon_lily_stage1 |
| `moon_lily_stage2` (1) | block/moon_lily_stage2 |
| `orange_kawara_tiles` (1) | block/orange_kawara_tiles |
| `pine_leaves` (1) | **block/pine_leaves** |
| `pine_log` (1) | **block/pine_log** |
| `pine_log_top` (1) | **block/pine_log_top** |
| `pine_planks` (1) | **block/pine_planks** |
| `pine_sapling` (1) | block/pine_sapling |
| `pine_trapdoor` (1) | block/pine_trapdoor |
| `pit_gong` (1) | block/pit_gong |
| `pure_reishi_core` (1) | item/pure_reishi_core |
| `quartz_sap` (1) | item/quartz_sap |
| `raw_hierro` (1) | item/raw_hierro |
| `reishi_geode` (1) | block/reishi_geode |
| `reishi_geode_shell` (1) | block/reishi_geode_shell |
| `shoji_screen` (1) | block/shoji_screen |
| `shoji_screen_top` (1) | block/shoji_screen_top |
| `stone_lantern` (1) | block/stone_lantern |
| `stone_lantern_light` (1) | block/stone_lantern_light |
| `stripped_pine_log` (1) | block/stripped_pine_log |
| `stripped_pine_log_top` (1) | block/stripped_pine_log_top |
| `tea_table_leg` (1) | block/tea_table_leg |
| `tea_table_top` (1) | block/tea_table_top |
| `vault_seal` (1) | block/vault_seal |
| `vault_stone` (1) | block/vault_stone |
| `zabuton_side` (1) | block/zabuton_side |
| `zabuton_top` (1) | block/zabuton_top |

### forge_items.py (44)

`forge_brick` is excluded (another session owns it).

| Function | Textures |
|---|---|
| `temper_billet` (5) | item/temper_billet_1, item/temper_billet_2, item/temper_billet_3, item/temper_billet_4, item/temper_billet_5 |
| `temper_plate` (5) | item/temper_plate_1, item/temper_plate_2, item/temper_plate_3, item/temper_plate_4, item/temper_plate_5 |
| `tool` (4) | item/spirit_steel_axe, item/spirit_steel_hoe, item/spirit_steel_pickaxe, item/spirit_steel_shovel |
| `tool_blank` (4) | item/spirit_steel_axe_blank, item/spirit_steel_hoe_blank, item/spirit_steel_pickaxe_blank, item/spirit_steel_shovel_blank |
| `forge_heart_core` (2) | block/forge_heart, block/forge_heart_kindled |
| `asauchi_billet` (1) | item/asauchi_billet |
| `bellows_nozzle` (1) | block/bellows_nozzle |
| `bellows_side` (1) | block/bellows_side |
| `bellows_top` (1) | block/bellows_top |
| `condensed_reishi` (1) | item/condensed_reishi |
| `forge_anvil` (1) | block/forge_anvil |
| `forge_anvil_top` (1) | block/forge_anvil_top |
| `forge_iron` (1) | block/forge_iron |
| `forge_tongs` (1) | item/forge_tongs |
| `hilt_wrap` (1) | item/hilt_wrap |
| `hilt_wrap_blank` (1) | item/hilt_wrap_blank |
| `menuki` (1) | item/menuki |
| `menuki_blank` (1) | item/menuki_blank |
| `quench_trough` (1) | block/quench_trough |
| `quench_trough_water` (1) | block/quench_trough_water |
| `raw_spirit_steel` (1) | item/raw_spirit_steel |
| `soul_forge_coals` (1) | block/soul_forge_coals |
| `soul_forge_inner` (1) | block/soul_forge_inner |
| `soul_forge_side` (1) | block/soul_forge_side |
| `soul_forge_top` (1) | block/soul_forge_top |
| `spirit_steel_block` (1) | block/spirit_steel_block |
| `spirit_steel_ingot` (1) | item/spirit_steel_ingot |
| `tsuba` (1) | item/tsuba |
| `tsuba_blank` (1) | item/tsuba_blank |

### blocks.py (41)

| Function | Textures |
|---|---|
| `dangai_exit` (1) | block/dangai_exit |
| `garganta_portal` (1) | block/garganta_portal |
| `healing_spring_stone` (1) | block/healing_spring_stone |
| `healing_spring_water` (1) | block/healing_spring_water |
| `hueco_rock` (1) | **block/hueco_rock** |
| `hueco_sand` (1) | **block/hueco_sand** |
| `hueco_sandstone` (1) | block/hueco_sandstone |
| `kakaku_cannon_bottom` (1) | block/kakaku_cannon_bottom |
| `kakaku_cannon_side` (1) | block/kakaku_cannon_side |
| `kakaku_cannon_top` (1) | block/kakaku_cannon_top |
| `koryu` (1) | block/koryu |
| `las_noches_stone` (1) | **block/las_noches_stone** |
| `quartz_tree_branch` (1) | block/quartz_tree_branch |
| `quartz_tree_log` (1) | block/quartz_tree_log |
| `quartz_tree_log_top` (1) | block/quartz_tree_log_top |
| `reforging_pool_stone` (1) | block/reforging_pool_stone |
| `reforging_pool_water` (1) | block/reforging_pool_water |
| `reishi_converter_bottom` (1) | block/reishi_converter_bottom |
| `reishi_converter_side` (1) | block/reishi_converter_side |
| `reishi_converter_top` (1) | block/reishi_converter_top |
| `rukon_planks` (1) | block/rukon_planks |
| `seireitei_floor` (1) | block/seireitei_floor |
| `seireitei_roof` (1) | block/seireitei_roof |
| `seireitei_wall` (1) | block/seireitei_wall |
| `sekkiseki` (1) | block/sekkiseki |
| `senkaimon_frame` (1) | block/senkaimon_frame |
| `senkaimon_frame_top` (1) | block/senkaimon_frame_top |
| `senkaimon_lintel_bottom` (1) | block/senkaimon_lintel_bottom |
| `senkaimon_lintel_end` (1) | block/senkaimon_lintel_end |
| `senkaimon_lintel_front` (1) | block/senkaimon_lintel_front |
| `senkaimon_lintel_top` (1) | block/senkaimon_lintel_top |
| `senkaimon_portal` (1) | block/senkaimon_portal |
| `senkaimon_threshold_side` (1) | block/senkaimon_threshold_side |
| `senkaimon_threshold_top` (1) | block/senkaimon_threshold_top |
| `shoji_door` (1) | block/shoji_door |
| `shoji_door_edge` (1) | block/shoji_door_edge |
| `soul_dirt` (1) | block/soul_dirt |
| `soul_grass_side` (1) | block/soul_grass_side |
| `soul_grass_top` (1) | block/soul_grass_top |
| `spirit_lantern_paper` (1) | block/spirit_lantern_paper |
| `spirit_lantern_wood` (1) | block/spirit_lantern_wood |

### models/items/generate_held.py (37)

3D held-model textures (`item/held/`), not hotbar icons.

| Function | Textures |
|---|---|
| `heldkit.py:write` (29) | item/held/asauchi, item/held/benihime, item/held/benihime_aratame, item/held/benihime_sealed, item/held/bokken, item/held/bone_knife, item/held/daiguren_hyorinmaru, item/held/hihio_zabimaru, item/held/hollow_mask, item/held/hyorinmaru, item/held/hyorinmaru_sealed, item/held/jakuho_raikoben, item/held/kamishini_no_yari, item/held/ryujin_jakka_sealed, item/held/seele_schneider, item/held/sekkiseki_dagger, item/held/senbonzakura_sealed, item/held/shinso, item/held/shinso_sealed, item/held/sode_no_shirayuki, item/held/sode_no_shirayuki_sealed, item/held/suzumebachi, item/held/suzumebachi_sealed, item/held/tensa_zangetsu, item/held/zabimaru, item/held/zabimaru_sealed, item/held/zangetsu, item/held/zanka_no_tachi, item/held/zanpakuto_sealed |
| `soulblade_parts.py:write` (6) | item/held/hakka_no_togame, item/held/hakka_no_togame_fx, item/held/senbonzakura, item/held/senbonzakura_fx, item/held/senbonzakura_kageyoshi, item/held/senbonzakura_kageyoshi_fx |
| `held_ryujin_jakka.py:write` (2) | item/held/ryujin_jakka, item/held/ryujin_jakka_fire |

### models/items/generate_worn.py (34)

worn-model textures (`item/worn/`).

| Function | Textures |
|---|---|
| `worn_designs.py:write` (34) | item/worn/bone_charm, item/worn/chappy_keychain, item/worn/espada_sigil_1, item/worn/espada_sigil_4, item/worn/espada_sigil_5, item/worn/espada_sigil_6, item/worn/fang_necklace, item/worn/fullbring_focus, item/worn/gigai_charm, item/worn/grand_fisher_lure, item/worn/hell_butterfly, item/worn/hogyoku, item/worn/kenpachi_bells, item/worn/kenpachi_eyepatch, item/worn/lieutenants_badge, item/worn/limiter_seal, item/worn/mask_fragment_charm, item/worn/omamori, item/worn/privaron_number_103, item/worn/privaron_number_105, item/worn/privaron_number_107, item/worn/quincy_cross, item/worn/reiatsu_weights, item/worn/reishi_ward, item/worn/runuganga_heart, item/worn/sekkiseki_pendant, item/worn/soul_chain_link, item/worn/squad_four_satchel, item/worn/substitute_badge, item/worn/vasto_crown_shard, item/worn/vasto_horn, item/worn/vasto_pale_mask, item/worn/vasto_shark_tooth, item/worn/vasto_wing_bone |

### expansion_blocks.py (30)

untracked; owned by the expansion session. Coordinate before refreshing.

| Function | Textures |
|---|---|
| `black_lacquer_planks` (1) | block/black_lacquer_planks |
| `byobu_screen_back` (1) | block/byobu_screen_back |
| `byobu_screen_front` (1) | block/byobu_screen_front |
| `cedar_leaves` (1) | block/cedar_leaves |
| `cedar_log` (1) | block/cedar_log |
| `cedar_log_top` (1) | block/cedar_log_top |
| `cedar_planks` (1) | block/cedar_planks |
| `cedar_sapling` (1) | block/cedar_sapling |
| `ginkgo_leaves` (1) | block/ginkgo_leaves |
| `ginkgo_sapling` (1) | block/ginkgo_sapling |
| `gold_leaf_trim` (1) | block/gold_leaf_trim |
| `incense_burner` (1) | block/incense_burner |
| `ishidatami` (1) | block/ishidatami |
| `maple_leaves` (1) | block/maple_leaves |
| `maple_log` (1) | block/maple_log |
| `maple_log_top` (1) | block/maple_log_top |
| `maple_sapling` (1) | block/maple_sapling |
| `river_stone` (1) | block/river_stone |
| `shishi_odoshi_bamboo` (1) | block/shishi_odoshi_bamboo |
| `soul_king_crystal` (1) | item/soul_king_crystal |
| `soul_king_marble` (1) | block/soul_king_marble |
| `sword_rack_blade` (1) | block/sword_rack_blade |
| `sword_rack_wood` (1) | block/sword_rack_wood |
| `taiko_drum_body` (1) | block/taiko_drum_body |
| `taiko_drum_head` (1) | block/taiko_drum_head |
| `vermilion_pillar` (1) | block/vermilion_pillar |
| `vermilion_pillar_top` (1) | block/vermilion_pillar_top |
| `vermilion_planks` (1) | block/vermilion_planks |
| `weathered_plaster` (1) | block/weathered_plaster |
| `weathered_plaster_patched` (1) | block/weathered_plaster_patched |

### combat_new.py (29)

| Function | Textures |
|---|---|
| `bone_tool` (3) | item/bone_axe, item/bone_pickaxe, item/bone_shovel |
| `bokken` (1) | item/bokken |
| `bone_knife` (1) | item/bone_knife |
| `bone_spear` (1) | item/bone_spear |
| `ginto_gritz` (1) | item/ginto_gritz |
| `ginto_heizen` (1) | item/ginto_heizen |
| `ginto_sprenger` (1) | item/ginto_sprenger |
| `ginto_wolke` (1) | item/ginto_wolke |
| `meditation_mat` (1) | block/meditation_mat |
| `menos_hide_bundle` (1) | item/menos_hide_bundle |
| `recall_talisman` (1) | item/recall_talisman |
| `reiatsu_weights` (1) | item/reiatsu_weights |
| `reiraku_compass` (1) | item/reiraku_compass |
| `sekkiseki_bars` (1) | block/sekkiseki_bars |
| `sekkiseki_buckler` (1) | item/sekkiseki_buckler |
| `sekkiseki_cuffs` (1) | item/sekkiseki_cuffs |
| `sekkiseki_dagger` (1) | item/sekkiseki_dagger |
| `sekkiseki_shard` (1) | item/sekkiseki_shard |
| `shunko_wraps` (1) | item/shunko_wraps |
| `soul_forge_hammer` (1) | **item/soul_forge_hammer** |
| `spirit_arrow_quiver` (1) | item/spirit_arrow_quiver |
| `summoning_brazier_bottom` (1) | block/summoning_brazier_bottom |
| `summoning_brazier_side` (1) | block/summoning_brazier_side |
| `summoning_brazier_top` (1) | block/summoning_brazier_top |
| `summoning_brazier_top_lit` (1) | block/summoning_brazier_top_lit |
| `tentoken` (1) | item/tentoken |
| `training_dummy` (1) | item/training_dummy |

### decor_banners.py (28)

| Function | Textures |
|---|---|
| `gotei` (13) | block/gotei_banner_1, block/gotei_banner_10, block/gotei_banner_11, block/gotei_banner_12, block/gotei_banner_13, block/gotei_banner_2, block/gotei_banner_3, block/gotei_banner_4, block/gotei_banner_5, block/gotei_banner_6, block/gotei_banner_7, block/gotei_banner_8, block/gotei_banner_9 |
| `icon` (7) | item/gotei_banner, item/hell_butterfly_banner, item/las_noches_banner, item/quincy_banner, item/shiba_banner, item/substitute_banner, item/urahara_shop_banner |
| `banner_brass` (1) | block/banner_brass |
| `banner_stone` (1) | block/banner_stone |
| `hell_butterfly` (1) | block/hell_butterfly_banner |
| `las_noches` (1) | block/las_noches_banner |
| `quincy` (1) | block/quincy_banner |
| `shiba` (1) | block/shiba_banner |
| `substitute` (1) | block/substitute_banner |
| `urahara_shop` (1) | block/urahara_shop_banner |

### weapons.py (28)

| Function | Textures |
|---|---|
| `asauchi` (1) | **item/asauchi** |
| `benihime` (1) | item/benihime |
| `benihime_aratame` (1) | item/benihime_aratame |
| `benihime_sealed` (1) | item/benihime_sealed |
| `daiguren_hyorinmaru` (1) | item/daiguren_hyorinmaru |
| `hakka_no_togame` (1) | item/hakka_no_togame |
| `hihio_zabimaru` (1) | item/hihio_zabimaru |
| `hyorinmaru` (1) | item/hyorinmaru |
| `hyorinmaru_sealed` (1) | item/hyorinmaru_sealed |
| `jakuho_raikoben` (1) | item/jakuho_raikoben |
| `kamishini_no_yari` (1) | item/kamishini_no_yari |
| `ryujin_jakka` (1) | item/ryujin_jakka |
| `ryujin_jakka_sealed` (1) | item/ryujin_jakka_sealed |
| `senbonzakura` (1) | item/senbonzakura |
| `senbonzakura_kageyoshi` (1) | item/senbonzakura_kageyoshi |
| `senbonzakura_sealed` (1) | item/senbonzakura_sealed |
| `shinso` (1) | item/shinso |
| `shinso_sealed` (1) | item/shinso_sealed |
| `sode_no_shirayuki` (1) | item/sode_no_shirayuki |
| `sode_no_shirayuki_sealed` (1) | item/sode_no_shirayuki_sealed |
| `suzumebachi` (1) | item/suzumebachi |
| `suzumebachi_sealed` (1) | item/suzumebachi_sealed |
| `tensa_zangetsu` (1) | item/tensa_zangetsu |
| `zabimaru` (1) | item/zabimaru |
| `zabimaru_sealed` (1) | item/zabimaru_sealed |
| `zangetsu` (1) | item/zangetsu |
| `zanka_no_tachi` (1) | item/zanka_no_tachi |
| `zanpakuto_sealed` (1) | item/zanpakuto_sealed |

### looks/gen_looks.py (24)

Shikai/Bankai look textures (`item/look/`).

| Function | Textures |
|---|---|
| `write` (24) | item/look/back_spines, item/look/beast_horns, item/look/beast_jaw, item/look/beast_tail, item/look/chain_of_fate, item/look/gauntlet_l, item/look/gauntlet_r, item/look/half_helm, item/look/jaw_remnant, item/look/mask_full, item/look/res_blade_l, item/look/res_blade_r, item/look/res_helm, item/look/res_pauldron_l, item/look/res_pauldron_r, item/look/res_ribs, item/look/res_shin_l, item/look/res_shin_r, item/look/res_spine, item/look/res_tail, item/look/sheath, item/look/sheath_hilt, item/look/spikes_l, item/look/spikes_r |

### charms.py (21)

| Function | Textures |
|---|---|
| `main (inline)` (21) | item/bone_charm, item/chappy_keychain, item/espada_sigil_1, item/espada_sigil_4, item/espada_sigil_5, item/espada_sigil_6, item/fang_necklace, item/fullbring_focus, item/hell_butterfly, item/hogyoku, item/kenpachi_bells, item/kenpachi_eyepatch, item/lieutenants_badge, item/limiter_seal, item/mask_fragment_charm, item/omamori, item/quincy_cross, item/reishi_ward, item/sekkiseki_pendant, item/soul_chain_link, item/substitute_badge |

### lore_books.py (21)

| Function | Textures |
|---|---|
| `cover` (21) | item/lore/asauchi_and_the_naming_of_swords, item/lore/expedition_journal_1, item/lore/expedition_journal_2, item/lore/expedition_journal_3, item/lore/founding_of_the_gotei_13, item/lore/fullbring_the_soul_of_things, item/lore/hueco_mundo_and_las_noches, item/lore/kido_the_demon_arts, item/lore/on_souls_and_hollows, item/lore/shikai_and_bankai, item/lore/the_arrancar_and_the_espada, item/lore/the_balance_of_souls, item/lore/the_dangai, item/lore/the_menos_classes, item/lore/the_quincy_and_the_great_purge, item/lore/the_royal_guard, item/lore/the_shiba_clan_and_the_cannon, item/lore/the_soul_king, item/lore/the_thirteen_divisions, item/lore/the_visored, item/lore/urahara_field_notes |

### items.py (19)

`hell_butterfly` and `substitute_badge` are drawn here first, then replaced by `charms.py`.

| Function | Textures |
|---|---|
| `adjuchas_fang` (1) | item/adjuchas_fang |
| `converter_core` (1) | item/converter_core |
| `garganta_shard` (1) | item/garganta_shard |
| `hollow_fragment` (1) | item/hollow_fragment |
| `hollow_mask` (1) | **item/hollow_mask** |
| `kikanshinki` (1) | item/kikanshinki |
| `kosode` (1) | **item/shihakusho_kosode** |
| `menos_shard` (1) | item/menos_shard |
| `name_slip` (1) | item/name_slip |
| `reishi_crystal` (1) | **item/reishi_crystal** |
| `reishi_dust` (1) | item/reishi_dust |
| `reishukaku` (1) | item/reishukaku |
| `soul_candy` (1) | item/soul_candy |
| `soul_handbook` (1) | **item/soul_handbook** |
| `spirit_paper` (1) | item/spirit_paper |
| `spirit_thread` (1) | item/spirit_thread |
| `tempering_stone` (1) | item/tempering_stone |
| `tenshintai` (1) | item/tenshintai |
| `vasto_core` (1) | item/vasto_core |

### persimmon_rack_bars.py (18)

| Function | Textures |
|---|---|
| `end_grain` (2) | block/persimmon_log_top, block/stripped_persimmon_log_top |
| `fruit` (2) | block/persimmon_fruit_green, block/persimmon_fruit_ripe |
| `drying_rack_bamboo` (1) | block/drying_rack_bamboo |
| `drying_rack_bamboo_end` (1) | block/drying_rack_bamboo_end |
| `drying_rack_lashing` (1) | block/drying_rack_lashing |
| `persimmon_blossom` (1) | block/persimmon_blossom |
| `persimmon_foliage` (1) | block/persimmon_foliage |
| `persimmon_log` (1) | block/persimmon_log |
| `persimmon_planks` (1) | block/persimmon_planks |
| `persimmon_sprout` (1) | block/persimmon_sprout |
| `sekkiseki_bar` (1) | block/sekkiseki_bar |
| `sekkiseki_bars_icon` (1) | item/sekkiseki_bars |
| `sekkiseki_joint` (1) | block/sekkiseki_joint |
| `sekkiseki_rail` (1) | block/sekkiseki_rail |
| `sekkiseki_seal` (1) | block/sekkiseki_seal |
| `stripped_persimmon_log` (1) | block/stripped_persimmon_log |

### boss_drops.py (17)

| Function | Textures |
|---|---|
| `watcher` (2) | block/hooleer_watcher, block/hooleer_watcher_on |
| `acidwire_gland` (1) | item/acidwire_gland |
| `adjuchas_horn` (1) | item/adjuchas_horn |
| `adjuchas_pelt` (1) | item/adjuchas_pelt |
| `crown_of_hueco_mundo` (1) | item/crown_of_hueco_mundo |
| `gillian_mask_plate` (1) | item/gillian_mask_plate |
| `grand_fisher_lure` (1) | item/grand_fisher_lure |
| `hide_bedroll` (1) | block/hide_bedroll |
| `hooleer_eye` (1) | item/hooleer_eye |
| `runuganga_heart` (1) | item/runuganga_heart |
| `shrieker_leech` (1) | item/shrieker_leech |
| `vasto_crown_shard` (1) | item/vasto_crown_shard |
| `vasto_horn` (1) | item/vasto_horn |
| `vasto_pale_mask` (1) | item/vasto_pale_mask |
| `vasto_shark_tooth` (1) | item/vasto_shark_tooth |
| `vasto_wing_bone` (1) | item/vasto_wing_bone |

### armor_sets.py (14)

| Function | Textures |
|---|---|
| `academy_kosode` (1) | item/academy_kosode |
| `adjuchas_mantle` (1) | item/adjuchas_mantle |
| `adjuchas_mask` (1) | item/adjuchas_mask |
| `arrancar_jacket` (1) | item/arrancar_jacket |
| `bone_cuirass` (1) | item/bone_cuirass |
| `bone_helm` (1) | item/bone_helm |
| `captains_haori` (1) | item/captains_haori |
| `kido_hood` (1) | item/kido_hood |
| `kido_robe` (1) | item/kido_robe |
| `onmitsu_garb` (1) | item/onmitsu_garb |
| `onmitsu_hood` (1) | item/onmitsu_hood |
| `quincy_mantle` (1) | item/quincy_mantle |
| `quincy_tunic` (1) | item/quincy_tunic |
| `royal_guard_robe` (1) | item/royal_guard_robe |

### batch5.py (14)

| Function | Textures |
|---|---|
| `privaron_tag` (3) | item/privaron_number_103, item/privaron_number_105, item/privaron_number_107 |
| `exile_key` (1) | item/exile_key |
| `ginto` (1) | item/ginto |
| `ginto_filled` (1) | item/ginto_filled |
| `hierro_cuirass` (1) | item/hierro_cuirass |
| `hierro_greaves` (1) | item/hierro_greaves |
| `hierro_helm` (1) | item/hierro_helm |
| `hierro_sabatons` (1) | item/hierro_sabatons |
| `kan_coin` (1) | item/kan_coin |
| `kan_ingot` (1) | item/kan_ingot |
| `kan_string` (1) | item/kan_string |
| `mod_soul_pill` (1) | item/mod_soul_pill |

### garments.py (14)

| Function | Textures |
|---|---|
| `hakama_icon` (5) | item/academy_hakama, item/arrancar_hakama, item/kido_sash, item/royal_guard_hakama, item/shihakusho_hakama |
| `claws_icon` (1) | item/adjuchas_claws |
| `greaves_icon` (1) | item/bone_greaves |
| `hide_leggings_icon` (1) | item/adjuchas_leggings |
| `sabatons_icon` (1) | item/bone_sabatons |
| `tabi_icon` (1) | item/onmitsu_tabi |
| `trousers_icon` (1) | item/quincy_trousers |
| `waraji_icon` (1) | item/shihakusho_waraji |
| `wraps_icon` (1) | item/onmitsu_leggings |
| `zori_icon` (1) | item/royal_guard_zori |

### projectiles.py (14)

| Function | Textures |
|---|---|
| `acid_spit` (1) | item/acid_spit |
| `cero` (1) | item/cero |
| `cero_black` (1) | item/cero_black |
| `cero_green` (1) | item/cero_green |
| `flame_wave` (1) | item/flame_wave |
| `getsuga_tensho` (1) | item/getsuga_tensho |
| `getsuga_tensho_black` (1) | item/getsuga_tensho_black |
| `hikotsu_taiho` (1) | item/hikotsu_taiho |
| `ice_dragon` (1) | item/ice_dragon |
| `leech_bomb` (1) | item/leech_bomb |
| `nake` (1) | item/nake |
| `raikoben_missile` (1) | item/raikoben_missile |
| `ryusenka` (1) | item/ryusenka |
| `shakkaho` (1) | item/shakkaho |

### faction_items.py (11)

| Function | Textures |
|---|---|
| `bala` (1) | item/bala |
| `bringer_blade` (1) | item/bringer_blade |
| `bringer_blast` (1) | item/bringer_blast |
| `ginrei_kojaku` (1) | item/ginrei_kojaku |
| `heilig_pfeil` (1) | item/heilig_pfeil |
| `hollow_mask_shard` (1) | item/hollow_mask_shard |
| `kojaku` (1) | item/kojaku |
| `luz_de_la_luna` (1) | item/luz_de_la_luna |
| `memento` (1) | item/memento |
| `royal_feast` (1) | item/royal_feast |
| `seele_schneider` (1) | item/seele_schneider |

### wildlife.py (6)

| Function | Textures |
|---|---|
| `grilled_spirit_koi` (1) | item/grilled_spirit_koi |
| `rukon_ayu` (1) | item/rukon_ayu |
| `rukon_ayu_bucket` (1) | item/rukon_ayu_bucket |
| `salted_ayu` (1) | item/salted_ayu |
| `spirit_koi` (1) | item/spirit_koi |
| `spirit_koi_bucket` (1) | item/spirit_koi_bucket |

### garganta_rift.py (5)

| Function | Textures |
|---|---|
| `tear_sheet` (3) | block/garganta_tear_0, block/garganta_tear_1, block/garganta_tear_2 |
| `current_sheet` (1) | block/garganta_current |
| `splinter` (1) | block/garganta_splinter |

### urahara_gear.py (5)

| Function | Textures |
|---|---|
| `fan_icon` (1) | item/urahara_fan |
| `geta_icon` (1) | item/urahara_geta |
| `haori_icon` (1) | item/urahara_haori |
| `hat_icon` (1) | item/urahara_hat |
| `samue_icon` (1) | item/urahara_samue |

### hollow_path.py (4)

| Function | Textures |
|---|---|
| `arrancar_zanpakuto` (1) | item/arrancar_zanpakuto |
| `bound_mask` (1) | item/bound_mask |
| `bound_mask_remnant` (1) | item/bound_mask_remnant |
| `broken_chain` (1) | item/broken_chain |

### senkaimon_gate.py (3)

| Function | Textures |
|---|---|
| `fitting` (1) | block/senkaimon_fitting |
| `glow_sheet` (1) | block/senkaimon_glow |
| `light_sheet` (1) | block/senkaimon_light |

### models/items/quincy_bow.py (2)

| Function | Textures |
|---|---|
| `write` (2) | item/held/ginrei_kojaku, item/held/kojaku |

### hollow_skill_icons.py (1)

| Function | Textures |
|---|---|
| `gran_rey_cero` (1) | item/gran_rey_cero |

### goggles/gen_goggles.py (1)

| Function | Textures |
|---|---|
| `main (inline)` (1) | item/reiatsu_goggles |

### models/items/worn_hollow_mask.py (1)

| Function | Textures |
|---|---|
| `write` (1) | item/worn/hollow_mask |
