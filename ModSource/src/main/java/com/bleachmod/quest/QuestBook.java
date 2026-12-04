package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The whole quest line in one table (Design/Quests.md). COMMON class: the server uses it to decide progress, the client to
 * draw the book. Text lives in the lang file under {@code quest.bleachmod.<id>.title / .desc / .obj<i>} (and
 * {@code .honour} for a quest that grants a title). Reward and icon items belong to other lanes and are named by id only;
 * they are looked up when needed, and {@link QuestChecks#validate} logs any that are missing at server start.
 */
public final class QuestBook {
    /** One thing to do. {@code target} "" means any; for STAGE it is the stage number reached; for LEVEL, ignored (count = level). */
    public record Objective(QuestEvent type, String target, int count) {
    }

    /** An item reward by registry id, e.g. {@code bleachmod:asauchi}. */
    public record Reward(String item, int count) {
    }

    /**
     * @param icon   item id drawn beside the quest's name
     * @param kan    Kan paid on claim (see {@link Pay})
     * @param honour completing it grants a title, shown under the book's header
     */
    public record Quest(String id, int chapter, String icon, List<String> requires, List<Objective> objectives, List<Reward> items,
                        int xp, int kan, boolean honour) {
        public String key(String part) {
            return "quest.bleachmod." + id + "." + part;
        }
    }

    /** Kan payouts by difficulty. The only place quest Kan numbers live. */
    public static final class Pay {
        public static final int TRIVIAL = 5;
        public static final int EASY = 15;
        public static final int MODEST = 30;
        public static final int FAIR = 60;
        public static final int HARD = 120;
        public static final int SEVERE = 250;
        public static final int LEGEND = 500;

        private Pay() {
        }
    }

    /** Chapter numbers are 1-based; names come from {@code quest.bleachmod.chapter.<n>}. */
    public static final int CHAPTERS = 14;

    private static final Map<String, Quest> BY_ID = new LinkedHashMap<>();
    private static final List<Quest> ALL = new ArrayList<>();

    // Item specs for HAVE_ITEM / CHARM (see QuestChecks): "path", "#tag" (distinct items), "*" (any), "...@component[.field]>=n".
    private static final String ANY = "*";

    static {
        // ============================================================ Chapter 1: Awakening
        q("something_in_the_dark", 1, "hollow_fragment").obj(QuestEvent.KILL_HOLLOW, "", 1)
                .give("asauchi", 1).kan(Pay.TRIVIAL).add();
        q("substitute", 1, "substitute_badge").needs("something_in_the_dark").obj(QuestEvent.STAGE, "1", 1)
                .give("shihakusho_kosode", 1).give("shihakusho_hakama", 1).give("shihakusho_waraji", 1).give("substitute_badge", 1)
                .kan(Pay.EASY).add();
        q("konso", 1, "soul_candy").needs("substitute").obj(QuestEvent.KONSO, "", 3)
                .give("reishi_crystal", 4).kan(Pay.EASY).add();
        q("hollow_hunter", 1, "hollow_fragment").needs("substitute").obj(QuestEvent.KILL_TIER, "1", 10)
                .give("spirit_thread", 1).xp(100).kan(Pay.MODEST).add();

        // ============================================================ Chapter 2: Zanpakuto
        q("sleep_with_your_sword", 2, "meditation_mat").needs("substitute").obj(QuestEvent.JINZEN_SECOND, "", 60)
                .give("reishi_crystal", 2).kan(Pay.EASY).add();
        q("a_blade_of_your_own", 2, "asauchi").needs("sleep_with_your_sword").obj(QuestEvent.IMPRINT_COMPLETE, "", 1)
                .give("hell_butterfly", 1).kan(Pay.MODEST).add();
        q("ask_its_name", 2, "name_slip").needs("a_blade_of_your_own").obj(QuestEvent.STAGE, "2", 1)
                .xp(150).kan(Pay.FAIR).add();
        q("first_technique", 2, "tempering_stone").needs("ask_its_name").obj(QuestEvent.ABILITY, "shikai_special", 10)
                .give("tempering_stone", 1).kan(Pay.MODEST).add();
        q("flash_step", 2, "onmitsu_tabi").needs("substitute").obj(QuestEvent.ABILITY, "shunpo", 25)
                .xp(50).kan(Pay.EASY).add();

        // ============================================================ Chapter 3: Soul Society
        q("gate_between_worlds", 3, "hell_butterfly").needs("a_blade_of_your_own").obj(QuestEvent.OPEN_GATE, "senkaimon", 1)
                .give("spirit_lantern", 2).xp(100).kan(Pay.MODEST).add();
        q("rukongai", 3, "rukon_planks").needs("gate_between_worlds").obj(QuestEvent.ENTER_DIMENSION, "soul_society", 1)
                .xp(200).kan(Pay.FAIR).add();

        // ============================================================ Chapter 4: Hueco Mundo
        q("garganta", 4, "garganta_shard").needs("ask_its_name").obj(QuestEvent.ENTER_DIMENSION, "hueco_mundo", 1)
                .give("garganta_shard", 2).kan(Pay.FAIR).add();
        q("menos_grande", 4, "gillian_mask").needs("garganta").obj(QuestEvent.KILL_TIER, "2", 1)
                .xp(300).kan(Pay.FAIR).add();
        // Tenshintai is no longer a quest reward (Design/Expansion.md section 5): Urahara and loot are its sources.
        q("forest_of_menos", 4, "menos_shard").needs("menos_grande").obj(QuestEvent.KILL_TIER, "2", 5)
                .give("menos_shard", 4).kan(Pay.HARD).add();
        q("adjuchas", 4, "adjuchas_fang").needs("menos_grande").obj(QuestEvent.KILL_TIER, "3", 3)
                .xp(600).kan(Pay.HARD).add();
        q("vasto_lorde", 4, "vasto_core").needs("adjuchas").obj(QuestEvent.KILL_TIER, "4", 1)
                .xp(1000).kan(Pay.SEVERE).add();
        q("bankai", 4, "tensa_zangetsu").needs("vasto_lorde").obj(QuestEvent.STAGE, "3", 1)
                .give("garganta_shard", 3).kan(Pay.SEVERE).add();

        // ============================================================ Chapter 5: Hollowfication
        q("the_other_me", 5, "vasto_horned_mask").needs("bankai").obj(QuestEvent.KILL_HOLLOW, "vasto_horned", 1)
                .xp(1500).kan(Pay.LEGEND).add();
        q("visored", 5, "hollow_mask").needs("the_other_me").obj(QuestEvent.STAGE, "4", 1)
                .give("vasto_core", 5).kan(Pay.SEVERE).add();
        q("cero", 5, "cero").needs("visored").obj(QuestEvent.ABILITY, "cero", 10)
                .xp(2000).kan(Pay.HARD).add();
        // Mask mastery (Design/Expansion.md 21.2): "mask_mastery" fires once per extra second earned (cap 60).
        q("the_mask_holds", 5, "hollow_mask").needs("visored", "garganta").obj(QuestEvent.ABILITY, "mask_mastery", 1)
                .xp(500).kan(Pay.FAIR).add();
        q("mastery_of_the_mask", 5, "hollow_mask").needs("the_mask_holds").obj(QuestEvent.ABILITY, "mask_mastery", 60)
                .give("hollow_mask_shard", 1).xp(3000).kan(Pay.LEGEND).add();

        // ============================================================ Chapter 6: Spirit Sense
        q("something_watching", 6, "soul_handbook").obj(QuestEvent.LATENT, "", 5)
                .give("soul_candy", 2).kan(Pay.TRIVIAL).add();
        q("first_charm", 6, "bone_charm").needs("something_watching").obj(QuestEvent.CHARM, ANY, 1)
                .give("spirit_thread", 1).kan(Pay.EASY).add();
        q("badge_rattles", 6, "substitute_badge").needs("first_charm").obj(QuestEvent.CHARM, "substitute_badge", 1)
                .xp(50).kan(Pay.EASY).add();
        q("three_knots", 6, "chappy_keychain").needs("first_charm").obj(QuestEvent.CHARM, ANY, 3)
                .give("reishi_crystal", 2).kan(Pay.MODEST).add();
        q("shopkeepers_trinkets", 6, "reishi_ward").needs("first_charm")
                .have("bone_charm", 1).have("reishi_ward", 1).have("soul_chain_link", 1)
                .give("candy_jar", 1).kan(Pay.FAIR).add();
        q("handmade_charms", 6, "limiter_seal").needs("first_charm")
                .have("limiter_seal", 1).have("chappy_keychain", 1).have("fang_necklace", 1).have("mask_fragment_charm", 1)
                .give("spirit_thread", 2).kan(Pay.FAIR).add();

        // ============================================================ Chapter 7: The Hunt
        // First-kill triggers fire once per kind, ever: these quests have no prerequisites so none is missed.
        q("know_your_enemy", 7, "fishbone_d_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_fishbone_d", 1).obj(QuestEvent.KILL_HOLLOW, "first_hexapodus", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_acidwire", 1).obj(QuestEvent.KILL_HOLLOW, "first_shrieker", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_grand_fisher", 1)
                .xp(150).kan(Pay.FAIR).add();
        q("giants_of_the_sand", 7, "gillian_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_gillian", 1).obj(QuestEvent.KILL_HOLLOW, "first_forest_gillian", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_evolving_gillian", 1).obj(QuestEvent.KILL_HOLLOW, "first_hooleer", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_runuganga", 1)
                .xp(600).kan(Pay.HARD).add();
        q("packs_and_pride", 7, "adjuchas_grimmjow_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_grimmjow", 1).obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_shawlong", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_yylfordt", 1).obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_apacci", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_sung_sun", 1)
                .xp(1200).kan(Pay.SEVERE).add();
        q("kings_of_hueco_mundo", 7, "vasto_white_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_vasto_harribel", 1).obj(QuestEvent.KILL_HOLLOW, "first_vasto_baraggan", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_vasto_ulquiorra", 1).obj(QuestEvent.KILL_HOLLOW, "first_vasto_white", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_vasto_horned", 1)
                .xp(2500).kan(Pay.LEGEND).add();
        q("complete_bestiary", 7, "soul_handbook").obj(QuestEvent.KILL_HOLLOW, "first_*", 20)
                .give("hollow_mask_shard", 2).xp(3000).kan(Pay.LEGEND).add();
        q("mask_for_the_wall", 7, "grand_fisher_mask").have("#hollow_masks", 1)
                .kan(Pay.EASY).add();
        q("gallery_of_masks", 7, "hooleer_mask").needs("mask_for_the_wall").have("#hollow_masks", 10)
                .give("hollow_mask_shard", 1).kan(Pay.HARD).add();
        q("relics_of_the_lesser", 7, "grand_fisher_lure").needs("mask_for_the_wall")
                .have("grand_fisher_lure", 1).have("shrieker_leech", 1).have("acidwire_gland", 1)
                .kan(Pay.FAIR).add();
        q("relics_of_the_great", 7, "hooleer_eye").needs("mask_for_the_wall")
                .have("hooleer_eye", 1).have("runuganga_heart", 1).have("gillian_mask_plate", 1)
                .have("adjuchas_horn", 1).have("adjuchas_pelt", 1)
                .kan(Pay.HARD).add();
        q("five_relics", 7, "vasto_crown_shard").needs("mask_for_the_wall")
                .have("vasto_crown_shard", 1).have("vasto_shark_tooth", 1).have("vasto_wing_bone", 1)
                .have("vasto_horn", 1).have("vasto_pale_mask", 1)
                .kan(Pay.SEVERE).add();
        q("crown_of_hueco_mundo", 7, "crown_of_hueco_mundo").needs("five_relics").have("crown_of_hueco_mundo", 1)
                .xp(3000).kan(Pay.LEGEND).add();

        // ============================================================ Chapter 8: The Endless Night
        q("embers_in_the_quartz", 8, "menos_ember").needs("garganta").have("menos_ember", 1).have("quartz_sap", 1)
                .kan(Pay.MODEST).add();
        q("steel_skin", 8, "hierro_plate").needs("embers_in_the_quartz").have("raw_hierro", 1).have("hierro_plate", 1)
                .kan(Pay.FAIR).add();
        q("hierro", 8, "hierro_cuirass").needs("steel_skin")
                .have("hierro_helm", 1).have("hierro_cuirass", 1).have("hierro_greaves", 1).have("hierro_sabatons", 1)
                .kan(Pay.SEVERE).add();
        q("heart_of_the_geode", 8, "pure_reishi_core").needs("garganta").have("pure_reishi_core", 1)
                .kan(Pay.HARD).add();
        q("flowers_under_the_moon", 8, "moon_lily").needs("garganta")
                .have("moon_lily", 1).have("moon_salve", 1).have("lunar_tea", 1)
                .kan(Pay.FAIR).add();
        q("the_red_moon", 8, "hollow_fragment").needs("garganta").obj(QuestEvent.ABILITY, "survived_tide", 1)
                .xp(500).kan(Pay.HARD).add();
        q("riding_the_sand_eel", 8, "hollow_bait").needs("garganta").obj(QuestEvent.RIDE, "bawabawa", 1)
                .kan(Pay.FAIR).add();
        q("wandering_exiles", 8, "kan_string").needs("garganta").obj(QuestEvent.TRADE, "exile_*", 1)
                .kan(Pay.MODEST).add();
        q("lost_expedition", 8, "shihakusho_kosode").needs("garganta").obj(QuestEvent.VISIT, "lost_expedition_camp", 1)
                .give("bandage", 3).kan(Pay.FAIR).add();
        q("the_privaron", 8, "privaron_number_103").needs("garganta")
                .obj(QuestEvent.KILL_HOLLOW, "privaron_dordoni", 1).obj(QuestEvent.KILL_HOLLOW, "privaron_cirucci", 1)
                .obj(QuestEvent.KILL_HOLLOW, "privaron_gantenbainne", 1)
                .xp(1500).kan(Pay.SEVERE).add();
        q("exile_key", 8, "exile_key").needs("the_privaron").have("exile_key", 1)
                .kan(Pay.HARD).add();
        // Needs only Hueco Mundo: the vault opens with the exile key or the four Espada sigils, and its trigger fires once.
        q("what_the_vault_keeps", 8, "hogyoku").needs("garganta").have("hogyoku", 1)
                .obj(QuestEvent.OPEN_GATE, "las_noches_vault", 1)
                .xp(2000).kan(Pay.LEGEND).add();

        // ============================================================ Chapter 9: The Proving Pit
        q("sunken_arena", 9, "pit_gong").needs("garganta").obj(QuestEvent.VISIT, "proving_pit", 1)
                .kan(Pay.MODEST).add();
        q("pit_tier_1", 9, "hollow_fragment").needs("sunken_arena").obj(QuestEvent.KILL_HOLLOW, "proving_pit_1", 1)
                .xp(200).kan(Pay.FAIR).add();
        q("pit_tier_2", 9, "menos_shard").needs("pit_tier_1").obj(QuestEvent.KILL_HOLLOW, "proving_pit_2", 1)
                .xp(400).kan(Pay.HARD).add();
        q("pit_tier_3", 9, "adjuchas_fang").needs("pit_tier_2").obj(QuestEvent.KILL_HOLLOW, "proving_pit_3", 1)
                .xp(800).kan(Pay.HARD).add();
        q("pit_tier_4", 9, "adjuchas_horn").needs("pit_tier_3").obj(QuestEvent.KILL_HOLLOW, "proving_pit_4", 1)
                .xp(1500).kan(Pay.SEVERE).add();
        q("pit_tier_5", 9, "vasto_core").needs("pit_tier_4").obj(QuestEvent.KILL_HOLLOW, "proving_pit_5", 1)
                .give("hollow_mask_shard", 2).xp(3000).kan(Pay.LEGEND).honour().add();

        // ============================================================ Chapter 10: The Forge
        q("spirit_steel", 10, "spirit_steel_ingot").have("spirit_steel_ingot", 1)
                .kan(Pay.EASY).add();
        q("the_smithy", 10, "soul_forge").needs("spirit_steel")
                .have("soul_forge", 1).have("forge_anvil", 1).have("quench_trough", 1).have("soul_forge_hammer", 1)
                .kan(Pay.MODEST).add();
        q("first_strike", 10, "soul_forge_hammer").needs("the_smithy").obj(QuestEvent.ABILITY, "forge", 1)
                .give("hollow_fragment", 8).kan(Pay.MODEST).add();
        q("sound_steel", 10, "tsuba").needs("first_strike").have(ANY + "@forge_quality>=1", 1)
                .kan(Pay.EASY).add();
        q("fine_work", 10, "menuki").needs("sound_steel").have(ANY + "@forge_quality>=2", 1)
                .kan(Pay.FAIR).add();
        q("masterwork", 10, "spirit_steel_pickaxe").needs("fine_work").have(ANY + "@forge_quality>=3", 1)
                .xp(300).kan(Pay.HARD).add();
        q("great_forge", 10, "forge_heart").needs("the_smithy")
                .have("forge_heart", 1).have("bellows", 1).have("forge_tongs", 1)
                .obj(QuestEvent.ABILITY, "forge_kindled", 1)
                .kan(Pay.HARD).add();
        q("temper_1", 10, "temper_plate_1").needs("great_forge").have("#zanpakuto@forged.temper>=1", 1)
                .kan(Pay.MODEST).add();
        q("temper_2", 10, "temper_plate_2").needs("temper_1").have("#zanpakuto@forged.temper>=2", 1)
                .kan(Pay.FAIR).add();
        q("temper_3", 10, "temper_plate_3").needs("temper_2").have("#zanpakuto@forged.temper>=3", 1)
                .kan(Pay.HARD).add();
        q("temper_4", 10, "temper_plate_4").needs("temper_3").have("#zanpakuto@forged.temper>=4", 1)
                .kan(Pay.SEVERE).add();
        q("temper_5", 10, "temper_plate_5").needs("temper_4").have("#zanpakuto@forged.temper>=5", 1)
                .xp(1000).kan(Pay.LEGEND).add();
        q("dressed_blade", 10, "hilt_wrap").needs("great_forge")
                .have("#zanpakuto@forged.tsuba>=0", 1).have("#zanpakuto@forged.wrap>=0", 1).have("#zanpakuto@forged.menuki>=0", 1)
                .kan(Pay.HARD).add();
        q("steel_for_a_soul", 10, "asauchi_billet").needs("great_forge", "bankai").have("asauchi_billet", 1)
                .kan(Pay.SEVERE).add();
        q("gift_from_the_forge", 10, "asauchi").have("asauchi@forge_imprint_bonus>=1", 1)
                .give("reishi_crystal", 4).kan(Pay.FAIR).add();
        q("refuses_to_die", 10, "minecraft:iron_sword").obj(QuestEvent.ABILITY, "sword_awakened", 1)
                .xp(200).kan(Pay.HARD).add();
        q("a_smith_of_souls", 10, "asauchi").needs("steel_for_a_soul").obj(QuestEvent.ABILITY, "forge_asauchi", 1)
                .xp(1500).kan(Pay.LEGEND).add();

        // ============================================================ Chapter 11: Circle and Stone
        q("bones_and_lanterns", 11, "summoning_brazier").needs("substitute").have("summoning_brazier", 1)
                .kan(Pay.MODEST).add();
        q("calling_the_hungry", 11, "hollow_bait").needs("bones_and_lanterns").obj(QuestEvent.ABILITY, "summon", 1)
                .give("hollow_fragment", 4).kan(Pay.FAIR).add();
        // One objective per offering the brazier accepts (combat/Summoning OFFERINGS): "summon_<item path>".
        q("every_offering", 11, "summoning_brazier").needs("calling_the_hungry")
                .obj(QuestEvent.ABILITY, "summon_hollow_fragment", 1).obj(QuestEvent.ABILITY, "summon_menos_shard", 1)
                .obj(QuestEvent.ABILITY, "summon_adjuchas_fang", 1).obj(QuestEvent.ABILITY, "summon_vasto_core", 1)
                .obj(QuestEvent.ABILITY, "summon_reishi_crystal", 1).obj(QuestEvent.ABILITY, "summon_soul_candy", 1)
                .obj(QuestEvent.ABILITY, "summon_hollow_bait", 1)
                .xp(1500).kan(Pay.SEVERE).add();
        q("killing_stone", 11, "sekkiseki_shard").have("sekkiseki_shard", 1)
                .kan(Pay.EASY).add();
        q("bind_them", 11, "sekkiseki_cuffs").needs("killing_stone").have("sekkiseki_cuffs", 1)
                .kan(Pay.FAIR).add();
        q("stone_against_light", 11, "sekkiseki_buckler").needs("killing_stone").have("sekkiseki_buckler", 1)
                .kan(Pay.FAIR).add();
        q("dull_the_pressure", 11, "sekkiseki_pendant").needs("killing_stone").obj(QuestEvent.CHARM, "sekkiseki_pendant", 1)
                .kan(Pay.MODEST).add();

        // ============================================================ Chapter 12: Craft and Kitchen
        q("rice_paddy", 12, "rice").have("rice", 8).have("cooked_rice", 4)
                .kan(Pay.EASY).add();
        q("fields_and_gardens", 12, "daikon").needs("rice_paddy")
                .have("persimmon", 1).have("daikon", 1).have("azuki_beans", 1).have("soybeans", 1).have("tea_leaves", 1)
                .kan(Pay.MODEST).add();
        q("hung_to_dry", 12, "drying_rack").needs("fields_and_gardens").have("dried_persimmon", 1).have("takuan", 1)
                .kan(Pay.MODEST).add();
        q("rukongai_kitchen", 12, "onigiri").needs("rice_paddy")
                .have("onigiri", 1).have("dango", 1).have("taiyaki", 1).have("miso_soup", 1).have("green_tea", 1)
                .kan(Pay.FAIR).add();
        q("the_big_meal", 12, "bento").needs("hung_to_dry", "rukongai_kitchen").have("bento", 1)
                .kan(Pay.FAIR).add();
        q("fourth_division", 12, "bandage")
                .have("healing_herb", 1).have("bandage", 1).have("healing_salve", 1).have("antidote", 1)
                .kan(Pay.MODEST).add();
        q("field_medic", 12, "squad_four_satchel").needs("fourth_division")
                .have("kaido_field_kit", 1).obj(QuestEvent.CHARM, "squad_four_satchel", 1)
                .kan(Pay.FAIR).add();
        q("training_yard", 12, "training_dummy")
                .have("training_dummy", 1).have("bokken", 1).have("meditation_mat", 1).have("reiatsu_weights", 1)
                .kan(Pay.FAIR).add();
        q("bone_craft", 12, "bone_knife").have("bone_knife", 1).have("bone_pickaxe", 1).have("menos_hide_bundle", 1)
                .kan(Pay.MODEST).add();
        q("hollow_bone_armour", 12, "bone_cuirass").needs("bone_craft")
                .have("bone_helm", 1).have("bone_cuirass", 1).have("bone_greaves", 1).have("bone_sabatons", 1)
                .kan(Pay.FAIR).add();
        q("silver_tubes", 12, "ginto").obj(QuestEvent.PATH, "2", 1)
                .obj(QuestEvent.ABILITY, "ginto_heizen", 1).obj(QuestEvent.ABILITY, "ginto_gritz", 1)
                .obj(QuestEvent.ABILITY, "ginto_wolke", 1).obj(QuestEvent.ABILITY, "ginto_sprenger", 1)
                .give("reishi_crystal", 3).kan(Pay.HARD).add();

        // ============================================================ Chapter 13: Kan and Trade
        q("coin_of_the_realm", 13, "kan_coin").have("kan_coin", 1)
                .kan(Pay.TRIVIAL).add();
        q("string_of_kan", 13, "kan_string").needs("coin_of_the_realm").have("kan_string", 1)
                .kan(Pay.EASY).add();
        q("open_for_business", 13, "candy_jar").obj(QuestEvent.TRADE, "urahara", 1)
                .kan(Pay.MODEST).add();
        q("rukongai_merchant", 13, "water_jug").obj(QuestEvent.TRADE, "rukongai_merchant", 1)
                .kan(Pay.MODEST).add();
        q("artificial_soul", 13, "mod_soul_pill").needs("open_for_business").have("mod_soul_pill", 1)
                .kan(Pay.HARD).add();
        q("plush_lion", 13, "kon_plush").needs("artificial_soul").have("kon_plush", 1)
                .kan(Pay.FAIR).add();
        q("lion_in_the_body", 13, "kon_plush").needs("plush_lion").obj(QuestEvent.ABILITY, "kon", 1)
                .kan(Pay.FAIR).add();

        // ============================================================ Chapter 14: A House in the Rukongai
        q("black_pine", 14, "pine_sapling").needs("rukongai").have("pine_log", 1).have("pine_sapling", 1)
                .kan(Pay.EASY).add();
        q("paper_walls", 14, "shoji_screen").needs("black_pine")
                .have("shoji_screen", 1).have("fusuma_door", 1).have("tatami", 1).have("orange_kawara_tiles", 8)
                .kan(Pay.MODEST).add();
        q("a_room_for_tea", 14, "tea_table").needs("paper_walls")
                .have("tea_table", 1).have("zabuton", 1).have("stone_lantern", 1).have("bonsai", 1)
                .kan(Pay.FAIR).add();

        // ============================================================ Expansion section 23: tea set, ores, baits (appended)
        q("first_pot_of_tea", 12, "teapot").needs("fields_and_gardens")
                .have("iron_kettle", 1).have("teapot", 1).have("tea_cup", 1).obj(QuestEvent.ABILITY, "tea_brewed", 1)
                .kan(Pay.MODEST).add();
        q("every_blend", 12, "tea_cup").needs("first_pot_of_tea")
                .obj(QuestEvent.ABILITY, "tea_blend_green", 1).obj(QuestEvent.ABILITY, "tea_blend_hojicha", 1)
                .obj(QuestEvent.ABILITY, "tea_blend_kakinoha", 1).obj(QuestEvent.ABILITY, "tea_blend_lunar", 1)
                .obj(QuestEvent.ABILITY, "tea_blend_medicinal", 1)
                .give("reishi_crystal", 2).kan(Pay.HARD).add();
        q("veins_of_reishi", 12, "reishi_ore").obj(QuestEvent.ABILITY, "mined_reishi_ore", 1)
                .kan(Pay.EASY).add();
        q("soul_silver", 12, "soul_silver_ingot").needs("veins_of_reishi").have("soul_silver_ingot", 1).have("sewing_kit", 1)
                .kan(Pay.MODEST).add();
        q("stone_that_seals", 11, "raw_sekkiseki").have("raw_sekkiseki", 1)
                .kan(Pay.MODEST).add();
        q("negacion", 8, "negacion_crystal").needs("garganta").have("negacion_crystal", 1).have("negacion_lamp", 1)
                .kan(Pay.FAIR).add();
        q("caja_negacion", 8, "caja_negacion").needs("negacion").have("caja_negacion", 1)
                .kan(Pay.HARD).add();
        q("baits_for_giants", 7, "gillian_bait").needs("mask_for_the_wall").have("gillian_bait", 1).have("adjuchas_bait", 1)
                .kan(Pay.HARD).add();
        q("keyed_bait", 7, "keyed_hollow_bait").have("keyed_hollow_bait", 1)
                .kan(Pay.MODEST).add();
    }

    public static List<Quest> all() {
        return Collections.unmodifiableList(ALL);
    }

    public static Quest get(String id) {
        return id == null ? null : BY_ID.get(id);
    }

    public static List<Quest> chapter(int chapter) {
        List<Quest> out = new ArrayList<>();
        for (Quest q : ALL) {
            if (q.chapter() == chapter) {
                out.add(q);
            }
        }
        return out;
    }

    public static String chapterKey(int chapter) {
        return "quest.bleachmod.chapter." + chapter;
    }

    /** An item id as written in the table: a bare path means {@code bleachmod:}. */
    static String itemId(String path) {
        return path.indexOf(':') >= 0 ? path : "bleachmod:" + path;
    }

    // ------------------------------------------------------------------ building the table

    private static Builder q(String id, int chapter, String icon) {
        return new Builder(id, chapter, itemId(icon));
    }

    private static final class Builder {
        private final String id;
        private final int chapter;
        private final String icon;
        private final List<String> requires = new ArrayList<>();
        private final List<Objective> objectives = new ArrayList<>();
        private final List<Reward> items = new ArrayList<>();
        private int xp;
        private int kan;
        private boolean honour;

        private Builder(String id, int chapter, String icon) {
            this.id = id;
            this.chapter = chapter;
            this.icon = icon;
        }

        Builder needs(String... ids) {
            this.requires.addAll(List.of(ids));
            return this;
        }

        Builder obj(QuestEvent type, String target, int count) {
            this.objectives.add(new Objective(type, target, count));
            return this;
        }

        /** Shorthand for a HAVE_ITEM objective. */
        Builder have(String spec, int count) {
            return obj(QuestEvent.HAVE_ITEM, spec, count);
        }

        Builder give(String path, int count) {
            this.items.add(new Reward(itemId(path), count));
            return this;
        }

        Builder xp(int amount) {
            this.xp = amount;
            return this;
        }

        Builder kan(int amount) {
            this.kan = amount;
            return this;
        }

        Builder honour() {
            this.honour = true;
            return this;
        }

        void add() {
            if (BY_ID.containsKey(id)) {
                throw new IllegalStateException("Duplicate quest " + id);
            }
            if (objectives.isEmpty()) {
                throw new IllegalStateException("Quest " + id + " has no objective");
            }
            if (chapter < 1 || chapter > CHAPTERS) {
                throw new IllegalStateException("Quest " + id + " is in unknown chapter " + chapter);
            }
            for (String r : requires) {
                if (!BY_ID.containsKey(r)) {
                    throw new IllegalStateException("Quest " + id + " requires unknown or later quest " + r);
                }
            }
            Quest q = new Quest(id, chapter, icon, List.copyOf(requires), List.copyOf(objectives), List.copyOf(items), xp, kan, honour);
            BY_ID.put(id, q);
            ALL.add(q);
        }
    }

    private QuestBook() {
    }
}
