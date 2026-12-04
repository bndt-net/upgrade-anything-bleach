package com.bleachmod.quest;

import java.util.List;

/**
 * The generated structures the handbook's Structures tab describes ("Found in the world"). Ids match
 * {@code data/bleachmod/worldgen/structure/}; facts come from Design/Structures.md. Text keys:
 * {@code structure.bleachmod.<id>} (name) and {@code guide.bleachmod.found.<id>.about | rarity | guards | loot}.
 * Common code, no client classes.
 */
public final class StructureGuide {
    public enum Dimension {
        OVERWORLD, SOUL_SOCIETY, HUECO_MUNDO;

        public String key() {
            return "guide.bleachmod.ui.dim." + name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    /** One structure: its id, an item that stands for it, and its dimension. */
    public record Site(String id, String icon, Dimension dimension) {
        public String key(String part) {
            return "guide.bleachmod.found." + this.id + "." + part;
        }

        public String nameKey() {
            return "structure.bleachmod." + this.id;
        }

        public String locate() {
            return "/locate structure bleachmod:" + this.id;
        }
    }

    public static final List<Site> SITES = List.of(
            new Site("roadside_shrine", "bleachmod:reishi_crystal", Dimension.OVERWORLD),
            new Site("hollow_den", "bleachmod:hollow_fragment", Dimension.OVERWORLD),
            new Site("urahara_shop", "bleachmod:converter_core", Dimension.OVERWORLD),
            new Site("torii_shrine", "bleachmod:spirit_lantern", Dimension.OVERWORLD),
            new Site("soul_burial_ground", "bleachmod:soul_candy", Dimension.OVERWORLD),
            new Site("abandoned_clinic", "bleachmod:substitute_badge", Dimension.OVERWORLD),
            new Site("visored_warehouse", "bleachmod:tempering_stone", Dimension.OVERWORLD),
            new Site("quincy_ruins", "bleachmod:quincy_cross", Dimension.OVERWORLD),
            new Site("xcution_hideout", "bleachmod:memento", Dimension.OVERWORLD),
            new Site("menos_rift", "bleachmod:gillian_mask", Dimension.OVERWORLD),
            new Site("rukongai_village", "bleachmod:spirit_paper", Dimension.SOUL_SOCIETY),
            new Site("academy_dojo", "bleachmod:asauchi", Dimension.SOUL_SOCIETY),
            new Site("senkaimon_shrine", "bleachmod:hell_butterfly", Dimension.SOUL_SOCIETY),
            new Site("seireitei", "bleachmod:senkaimon_lintel", Dimension.SOUL_SOCIETY),
            new Site("shiba_house", "bleachmod:reishukaku", Dimension.SOUL_SOCIETY),
            new Site("royal_palace", "bleachmod:reforging_pool", Dimension.SOUL_SOCIETY),
            new Site("las_noches_outpost", "bleachmod:garganta_shard", Dimension.HUECO_MUNDO),
            new Site("menos_pit", "bleachmod:menos_shard", Dimension.HUECO_MUNDO),
            new Site("lost_expedition_camp", "bleachmod:hell_butterfly", Dimension.HUECO_MUNDO),
            new Site("proving_pit", "bleachmod:pure_reishi_core", Dimension.HUECO_MUNDO),
            new Site("privaron_tower_dordoni", "bleachmod:privaron_number_103", Dimension.HUECO_MUNDO),
            new Site("privaron_tower_cirucci", "bleachmod:privaron_number_105", Dimension.HUECO_MUNDO),
            new Site("privaron_tower_gantenbainne", "bleachmod:privaron_number_107", Dimension.HUECO_MUNDO),
            new Site("las_noches", "bleachmod:exile_key", Dimension.HUECO_MUNDO));

    private StructureGuide() {
    }
}
