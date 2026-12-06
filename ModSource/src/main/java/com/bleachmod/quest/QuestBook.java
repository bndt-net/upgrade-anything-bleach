package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import com.bleachmod.progression.SoulData;

/**
 * The whole quest line in one table (Design/Quests.md). COMMON class: the server uses it to decide progress, the client to
 * draw the book. Text lives in the lang file under {@code quest.bleachmod.<id>.title / .desc / .obj<i>} (and
 * {@code .honour} for a quest that grants a title). Reward and icon items belong to other lanes and are named by id only;
 * they are looked up when needed, and {@link QuestChecks#validate} logs any that are missing at server start.
 *
 * <p>This table is also what the pack's quest screen shows ({@code compat.arsenal.QuestBridge} builds its path from it),
 * so there is one list of quests and one list of rewards.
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
     * @param xp     spirit XP paid on claim (see {@link Tier})
     * @param kan    Kan paid on claim (see {@link Tier})
     * @param honour completing it grants a title, shown under the book's header
     * @param main   a link of the main line: each one needs the one before it (the chain the pack's quest screen draws)
     * @param finale the end of its chapter: pays {@link #FINALE_BONUS} times its tier
     * @param role   the path the quest belongs to ({@code SoulData.PATH_*}), or {@link #EVERY_ROLE}: see {@link #counts}
     */
    public record Quest(String id, int chapter, String icon, List<String> requires, List<Objective> objectives, List<Reward> items,
                        int xp, int kan, boolean honour, boolean main, boolean finale, int role) {
        public String key(String part) {
            return "quest.bleachmod." + id + "." + part;
        }
    }

    /** Kan payouts by difficulty. The only place quest Kan numbers live. */
    public static final class Pay {
        public static final int TRIVIAL = 10;
        public static final int EASY = 25;
        public static final int MODEST = 50;
        public static final int FAIR = 100;
        public static final int HARD = 200;
        public static final int SEVERE = 400;
        public static final int LEGEND = 800;

        private Pay() {
        }
    }

    /**
     * How hard a quest is, and what every quest of that difficulty pays: Kan ({@link Pay}) and spirit XP. A quest may name
     * more XP than its tier ({@code xp(n)}), never less. The only place quest XP numbers live.
     */
    public enum Tier {
        TRIVIAL(Pay.TRIVIAL, 20),
        EASY(Pay.EASY, 50),
        MODEST(Pay.MODEST, 100),
        FAIR(Pay.FAIR, 200),
        HARD(Pay.HARD, 400),
        SEVERE(Pay.SEVERE, 800),
        LEGEND(Pay.LEGEND, 1600);

        public final int kan;
        public final int xp;

        Tier(int kan, int xp) {
            this.kan = kan;
            this.xp = xp;
        }
    }

    /** The quest that ends a chapter pays this many times its Kan and XP. */
    public static final int FINALE_BONUS = 2;
    /** Most kinds of item one quest may give: the pack's quest screen shows them in one row. */
    public static final int MAX_REWARD_ITEMS = 6;

    /** Chapter numbers are 1-based; names come from {@code quest.bleachmod.chapter.<n>}. */
    public static final int CHAPTERS = 17;
    /** {@link Quest#role} of a quest every path can do. */
    public static final int EVERY_ROLE = SoulData.PATH_NONE;

    private static final Map<String, Quest> BY_ID = new LinkedHashMap<>();
    private static final List<Quest> ALL = new ArrayList<>();
    /** The last quest added with {@code main()}: the next one has to need it. */
    private static String lastMain;

    // Item specs for HAVE_ITEM / CHARM (see QuestChecks): "path", "#tag" (distinct items), "*" (any), "...@component[.field]>=n".
    private static final String ANY = "*";
    private static final int QUINCY = SoulData.PATH_QUINCY, FULLBRINGER = SoulData.PATH_FULLBRINGER, HOLLOW = SoulData.PATH_HOLLOW;

    // Rewards (Design/Quests.md, "Rewards"). Every quest pays its tier in Kan and spirit XP; main-line quests and chapter
    // ends add things to use. Discipline 10: Asauchi, Hell Butterfly, Garganta Shard, mask shards and Hollow drops are
    // handed out only where the design names them, in exactly those numbers.
    static {
        // ============================================================ Chapter 1: Awakening
        q("something_in_the_dark", 1, "hollow_fragment").obj(QuestEvent.KILL_HOLLOW, "", 1)
                .give("asauchi", 1).give("onigiri", 4).pay(Tier.TRIVIAL).main().add();
        q("substitute", 1, "substitute_badge").needs("something_in_the_dark").obj(QuestEvent.STAGE, "1", 1)
                .give("shihakusho_kosode", 1).give("shihakusho_hakama", 1).give("shihakusho_waraji", 1).give("substitute_badge", 1)
                .give("soul_candy", 3).pay(Tier.EASY).main().finale().add();
        q("konso", 1, "soul_candy").needs("substitute").obj(QuestEvent.KONSO, "", 3)
                .give("reishi_crystal", 6).give("soul_candy", 2).pay(Tier.EASY).add();
        q("hollow_hunter", 1, "hollow_fragment").needs("substitute").obj(QuestEvent.KILL_TIER, "1", 10)
                .give("spirit_thread", 2).give("bandage", 3).xp(150).pay(Tier.MODEST).add();

        // ============================================================ Chapter 2: Zanpakuto
        // The sword quests are the Soul Reaper's own (role). The main line runs through STAGE objectives, which every path
        // reaches at its own stage (Paths.md: Shikai / Ginrei Kojaku / Clad Fullbring / Adjuchas, then the third stage), so
        // the shared chapters open for all four roles. "shikai_special" is fired by every path's stage-2 technique
        // (PathTechnique.Tier.SHIKAI), so First Technique is shared too.
        q("sleep_with_your_sword", 2, "meditation_mat").needs("substitute").obj(QuestEvent.JINZEN_SECOND, "", 60)
                .give("reishi_crystal", 4).give("green_tea", 2).pay(Tier.EASY).role(SoulData.PATH_SOUL_REAPER).add();
        q("a_blade_of_your_own", 2, "asauchi").needs("sleep_with_your_sword").obj(QuestEvent.IMPRINT_COMPLETE, "", 1)
                .give("hell_butterfly", 1).give("reishi_crystal", 4).xp(200).pay(Tier.MODEST).role(SoulData.PATH_SOUL_REAPER).add();
        q("ask_its_name", 2, "name_slip").needs("substitute").obj(QuestEvent.STAGE, "2", 1)
                .give("tempering_stone", 1).give("spirit_thread", 2).give("soul_candy", 4).xp(300).pay(Tier.FAIR).main().finale().add();
        q("first_technique", 2, "tempering_stone").needs("ask_its_name").obj(QuestEvent.ABILITY, "shikai_special", 10)
                .give("tempering_stone", 1).give("reishi_crystal", 4).pay(Tier.MODEST).add();
        q("flash_step", 2, "onmitsu_tabi").needs("substitute").obj(QuestEvent.ABILITY, "shunpo", 25)
                .give("soul_candy", 3).pay(Tier.EASY).role(SoulData.PATH_SOUL_REAPER).add();

        // ============================================================ Chapter 3: Soul Society
        // Any awakened path may open a Senkaimon (Paths.md "Shared rules"); Hell Butterflies are also found as loot.
        q("gate_between_worlds", 3, "hell_butterfly").needs("ask_its_name").obj(QuestEvent.OPEN_GATE, "senkaimon", 1)
                .give("spirit_lantern", 4).give("onigiri", 4).xp(150).pay(Tier.MODEST).add();
        q("rukongai", 3, "rukon_planks").needs("gate_between_worlds").obj(QuestEvent.ENTER_DIMENSION, "soul_society", 1)
                .give("dango", 6).give("bento", 1).xp(300).pay(Tier.FAIR).finale().add();
        // Captain duels (Design/Factions.md, "Duels"; BossLine): a captain yields instead of dying and Duels.playerWon fires
        // KILL_HOLLOW with the captain's id. Only a Soul Reaper's Zanpakuto can challenge, so these are the Soul Reaper's.
        // Each needs only the Rukongai: the duel itself asks for the rank, and a win before the quest opened would be lost.
        q("duel_soi_fon", 3, "suzumebachi").needs("rukongai").obj(QuestEvent.KILL_HOLLOW, "captain_soi_fon", 1)
                .give("soul_candy", 4).give("healing_salve", 2).give("minecraft:golden_apple", 2).give("minecraft:diamond", 2)
                .pay(Tier.FAIR).role(SoulData.PATH_SOUL_REAPER).add();
        q("duel_byakuya", 3, "senbonzakura").needs("rukongai").obj(QuestEvent.KILL_HOLLOW, "captain_byakuya", 1)
                .give("tempering_stone", 1).give("healing_salve", 3).give("minecraft:diamond", 4).pay(Tier.HARD).role(SoulData.PATH_SOUL_REAPER).add();
        q("duel_hitsugaya", 3, "hyorinmaru").needs("rukongai").obj(QuestEvent.KILL_HOLLOW, "captain_hitsugaya", 1)
                .give("tempering_stone", 1).give("healing_salve", 3).give("minecraft:diamond", 4).pay(Tier.HARD).role(SoulData.PATH_SOUL_REAPER).add();
        q("duel_kenpachi", 3, "kenpachi_eyepatch").needs("rukongai").obj(QuestEvent.KILL_HOLLOW, "captain_kenpachi", 1)
                .give("tempering_stone", 1).give("minecraft:golden_apple", 2).give("minecraft:diamond", 6)
                .pay(Tier.SEVERE).role(SoulData.PATH_SOUL_REAPER).add();
        q("duel_yamamoto", 3, "ryujin_jakka").needs("rukongai").obj(QuestEvent.KILL_HOLLOW, "captain_yamamoto", 1)
                .give("tempering_stone", 2).give("minecraft:golden_apple", 4).give("minecraft:diamond", 8)
                .give("minecraft:netherite_ingot", 1).pay(Tier.LEGEND).role(SoulData.PATH_SOUL_REAPER).add();

        // ============================================================ Chapter 4: Hueco Mundo
        q("garganta", 4, "garganta_shard").needs("ask_its_name").obj(QuestEvent.ENTER_DIMENSION, "hueco_mundo", 1)
                .give("garganta_shard", 2).give("healing_salve", 2).pay(Tier.FAIR).main().add();
        q("menos_grande", 4, "gillian_mask").needs("garganta").obj(QuestEvent.KILL_TIER, "2", 1)
                .give("bandage", 4).give("soul_candy", 4).give("minecraft:golden_apple", 2).give("minecraft:diamond", 2).xp(400).pay(Tier.FAIR).main().add();
        // Tenshintai is no longer a quest reward (Design/Expansion.md section 5): Urahara and loot are its sources.
        q("forest_of_menos", 4, "menos_shard").needs("menos_grande").obj(QuestEvent.KILL_TIER, "2", 5)
                .give("menos_shard", 4).give("healing_salve", 3).pay(Tier.HARD).add();
        q("adjuchas", 4, "adjuchas_fang").needs("menos_grande").obj(QuestEvent.KILL_TIER, "3", 3)
                .give("tempering_stone", 1).give("minecraft:golden_apple", 2).give("minecraft:diamond", 3).xp(800).pay(Tier.HARD).main().add();
        q("vasto_lorde", 4, "vasto_core").needs("adjuchas").obj(QuestEvent.KILL_TIER, "4", 1)
                .give("healing_salve", 4).give("minecraft:golden_apple", 2).give("minecraft:diamond", 4).xp(1200).pay(Tier.SEVERE).main().add();
        q("bankai", 4, "tensa_zangetsu").needs("vasto_lorde").obj(QuestEvent.STAGE, "3", 1)
                .give("garganta_shard", 3).give("tempering_stone", 2).give("minecraft:golden_apple", 4).give("minecraft:diamond", 6)
                .pay(Tier.SEVERE).main().finale().add();

        // ============================================================ Chapter 5: Hollowfication
        // The main line ends at Ban-kai: from here every path goes its own way. The Horned Hollow is everyone's (it is the
        // Quincy's and the Hollow's stage-4 deed); the mask is the Soul Reaper's alone, and a Fullbringer has no stage 4.
        q("the_other_me", 5, "vasto_horned_mask").needs("bankai").obj(QuestEvent.KILL_HOLLOW, "vasto_horned", 1)
                .give("healing_salve", 4).give("minecraft:golden_apple", 2).give("minecraft:diamond", 6).xp(2000).pay(Tier.LEGEND).add();
        q("visored", 5, "hollow_mask").needs("the_other_me").obj(QuestEvent.STAGE, "4", 1)
                .give("vasto_core", 5).give("minecraft:golden_apple", 2).pay(Tier.SEVERE).role(SoulData.PATH_SOUL_REAPER).add();
        q("cero", 5, "cero").needs("visored").obj(QuestEvent.ABILITY, "cero", 10)
                .give("soul_candy", 8).xp(2000).pay(Tier.HARD).role(SoulData.PATH_SOUL_REAPER).add();
        // Mask mastery (Design/Expansion.md 21.2): "mask_mastery" fires once per extra second earned (cap 60).
        q("the_mask_holds", 5, "hollow_mask").needs("visored", "garganta").obj(QuestEvent.ABILITY, "mask_mastery", 1)
                .give("moon_salve", 2).xp(500).pay(Tier.FAIR).role(SoulData.PATH_SOUL_REAPER).add();
        q("mastery_of_the_mask", 5, "hollow_mask").needs("the_mask_holds").obj(QuestEvent.ABILITY, "mask_mastery", 60)
                .give("hollow_mask_shard", 1).give("tempering_stone", 2).give("minecraft:netherite_ingot", 1)
                .give("minecraft:enchanted_golden_apple", 1).pay(Tier.LEGEND).role(SoulData.PATH_SOUL_REAPER).finale().add();

        // ============================================================ Chapter 6: Spirit Sense
        q("something_watching", 6, "soul_handbook").obj(QuestEvent.LATENT, "", 5)
                .give("soul_candy", 4).pay(Tier.TRIVIAL).add();
        q("first_charm", 6, "bone_charm").needs("something_watching").obj(QuestEvent.CHARM, ANY, 1)
                .give("spirit_thread", 1).give("reishi_crystal", 2).pay(Tier.EASY).add();
        q("badge_rattles", 6, "substitute_badge").needs("first_charm").obj(QuestEvent.CHARM, "substitute_badge", 1)
                .give("soul_candy", 2).pay(Tier.EASY).add();
        q("three_knots", 6, "chappy_keychain").needs("first_charm").obj(QuestEvent.CHARM, ANY, 3)
                .give("reishi_crystal", 4).pay(Tier.MODEST).add();
        q("shopkeepers_trinkets", 6, "reishi_ward").needs("first_charm")
                .have("bone_charm", 1).have("reishi_ward", 1).have("soul_chain_link", 1)
                .give("candy_jar", 1).give("soul_candy", 4).pay(Tier.FAIR).add();
        q("handmade_charms", 6, "limiter_seal").needs("first_charm")
                .have("limiter_seal", 1).have("chappy_keychain", 1).have("fang_necklace", 1).have("mask_fragment_charm", 1)
                .give("spirit_thread", 3).give("reishi_crystal", 6).pay(Tier.FAIR).finale().add();

        // ============================================================ Chapter 7: The Hunt
        // First-kill triggers fire once per kind, ever: these quests have no prerequisites so none is missed.
        q("know_your_enemy", 7, "fishbone_d_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_fishbone_d", 1).obj(QuestEvent.KILL_HOLLOW, "first_hexapodus", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_acidwire", 1).obj(QuestEvent.KILL_HOLLOW, "first_shrieker", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_grand_fisher", 1)
                .give("bandage", 4).pay(Tier.FAIR).add();
        q("giants_of_the_sand", 7, "gillian_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_gillian", 1).obj(QuestEvent.KILL_HOLLOW, "first_forest_gillian", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_evolving_gillian", 1).obj(QuestEvent.KILL_HOLLOW, "first_hooleer", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_runuganga", 1)
                .give("healing_salve", 3).xp(600).pay(Tier.HARD).add();
        q("packs_and_pride", 7, "adjuchas_grimmjow_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_grimmjow", 1).obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_shawlong", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_yylfordt", 1).obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_apacci", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_adjuchas_sung_sun", 1)
                .give("tempering_stone", 1).xp(1200).pay(Tier.SEVERE).add();
        q("kings_of_hueco_mundo", 7, "vasto_white_mask")
                .obj(QuestEvent.KILL_HOLLOW, "first_vasto_harribel", 1).obj(QuestEvent.KILL_HOLLOW, "first_vasto_baraggan", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_vasto_ulquiorra", 1).obj(QuestEvent.KILL_HOLLOW, "first_vasto_white", 1)
                .obj(QuestEvent.KILL_HOLLOW, "first_vasto_horned", 1)
                .give("minecraft:golden_apple", 3).xp(2500).pay(Tier.LEGEND).add();
        // The named Hollows (BossLine): every kill of the kind counts (KILL_HOLLOW with the kind's id), so these have no
        // prerequisites either. The pack's quest screen can call each one with a Trial Seal.
        q("the_grand_fisher", 7, "grand_fisher_mask").obj(QuestEvent.KILL_HOLLOW, "grand_fisher", 1)
                .give("healing_salve", 2).give("bandage", 2).give("minecraft:golden_apple", 2).xp(300).pay(Tier.MODEST).add();
        q("hooleer_hunt", 7, "hooleer_mask").obj(QuestEvent.KILL_HOLLOW, "hooleer", 1)
                .give("healing_salve", 3).give("minecraft:golden_apple", 1).give("minecraft:diamond", 3).xp(600).pay(Tier.HARD).add();
        q("runuganga_hunt", 7, "runuganga_mask").obj(QuestEvent.KILL_HOLLOW, "runuganga", 1)
                .give("healing_salve", 3).give("minecraft:golden_apple", 1).give("minecraft:diamond", 3).xp(600).pay(Tier.HARD).add();
        q("complete_bestiary", 7, "soul_handbook").obj(QuestEvent.KILL_HOLLOW, "first_*", 20)
                .give("hollow_mask_shard", 2).give("minecraft:golden_apple", 3).xp(3000).pay(Tier.LEGEND).add();
        q("mask_for_the_wall", 7, "grand_fisher_mask").have("#hollow_masks", 1)
                .pay(Tier.EASY).add();
        q("gallery_of_masks", 7, "hooleer_mask").needs("mask_for_the_wall").have("#hollow_masks", 10)
                .give("hollow_mask_shard", 1).pay(Tier.HARD).add();
        q("relics_of_the_lesser", 7, "grand_fisher_lure").needs("mask_for_the_wall")
                .have("grand_fisher_lure", 1).have("shrieker_leech", 1).have("acidwire_gland", 1)
                .give("bandage", 4).pay(Tier.FAIR).add();
        q("relics_of_the_great", 7, "hooleer_eye").needs("mask_for_the_wall")
                .have("hooleer_eye", 1).have("runuganga_heart", 1).have("gillian_mask_plate", 1)
                .have("adjuchas_horn", 1).have("adjuchas_pelt", 1)
                .give("healing_salve", 4).pay(Tier.HARD).add();
        q("five_relics", 7, "vasto_crown_shard").needs("mask_for_the_wall")
                .have("vasto_crown_shard", 1).have("vasto_shark_tooth", 1).have("vasto_wing_bone", 1)
                .have("vasto_horn", 1).have("vasto_pale_mask", 1)
                .give("minecraft:golden_apple", 3).pay(Tier.SEVERE).add();
        q("crown_of_hueco_mundo", 7, "crown_of_hueco_mundo").needs("five_relics").have("crown_of_hueco_mundo", 1)
                .give("tempering_stone", 2).give("minecraft:diamond", 8).pay(Tier.LEGEND).finale().add();

        // ============================================================ Chapter 8: The Endless Night
        q("embers_in_the_quartz", 8, "menos_ember").needs("garganta").have("menos_ember", 1).have("quartz_sap", 1)
                .pay(Tier.MODEST).add();
        q("steel_skin", 8, "hierro_plate").needs("embers_in_the_quartz").have("raw_hierro", 1).have("hierro_plate", 1)
                .pay(Tier.FAIR).add();
        q("hierro", 8, "hierro_cuirass").needs("steel_skin")
                .have("hierro_helm", 1).have("hierro_cuirass", 1).have("hierro_greaves", 1).have("hierro_sabatons", 1)
                .give("healing_salve", 4).pay(Tier.SEVERE).add();
        q("heart_of_the_geode", 8, "pure_reishi_core").needs("garganta").have("pure_reishi_core", 1)
                .give("reishi_crystal", 8).pay(Tier.HARD).add();
        q("flowers_under_the_moon", 8, "moon_lily").needs("garganta")
                .have("moon_lily", 1).have("moon_salve", 1).have("lunar_tea", 1)
                .pay(Tier.FAIR).add();
        q("the_red_moon", 8, "hollow_fragment").needs("garganta").obj(QuestEvent.ABILITY, "survived_tide", 1)
                .give("moon_salve", 2).xp(500).pay(Tier.HARD).add();
        q("riding_the_sand_eel", 8, "hollow_bait").needs("garganta").obj(QuestEvent.RIDE, "bawabawa", 1)
                .pay(Tier.FAIR).add();
        q("wandering_exiles", 8, "kan_string").needs("garganta").obj(QuestEvent.TRADE, "exile_*", 1)
                .pay(Tier.MODEST).add();
        q("lost_expedition", 8, "shihakusho_kosode").needs("garganta").obj(QuestEvent.VISIT, "lost_expedition_camp", 1)
                .give("bandage", 6).pay(Tier.FAIR).add();
        q("the_privaron", 8, "privaron_number_103").needs("garganta")
                .obj(QuestEvent.KILL_HOLLOW, "privaron_dordoni", 1).obj(QuestEvent.KILL_HOLLOW, "privaron_cirucci", 1)
                .obj(QuestEvent.KILL_HOLLOW, "privaron_gantenbainne", 1)
                .give("minecraft:golden_apple", 2).give("minecraft:diamond", 6).give("minecraft:netherite_scrap", 2).xp(1500).pay(Tier.SEVERE).add();
        q("exile_key", 8, "exile_key").needs("the_privaron").have("exile_key", 1)
                .pay(Tier.HARD).add();
        // The Espada in their halls (BossLine; Design/Balance.md section 10). EspadaEntity fires KILL_HOLLOW with the
        // Espada's id for every player with a fifth of the damage. Each needs only Hueco Mundo: they can be fought in any
        // order, and a kill before the quest opened would be lost. The Espada pays its own Sigil; the quest never does.
        q("sixth_espada", 8, "espada_sigil_6").needs("garganta").obj(QuestEvent.KILL_HOLLOW, "espada_grimmjow", 1)
                .give("tempering_stone", 1).give("minecraft:golden_apple", 2).give("minecraft:diamond", 6).pay(Tier.SEVERE).add();
        q("fifth_espada", 8, "espada_sigil_5").needs("garganta").obj(QuestEvent.KILL_HOLLOW, "espada_nnoitra", 1)
                .give("tempering_stone", 1).give("minecraft:golden_apple", 2).give("minecraft:diamond", 6).pay(Tier.SEVERE).add();
        q("fourth_espada", 8, "espada_sigil_4").needs("garganta").obj(QuestEvent.KILL_HOLLOW, "espada_ulquiorra", 1)
                .give("tempering_stone", 1).give("minecraft:golden_apple", 3).give("minecraft:diamond", 8).pay(Tier.LEGEND).add();
        q("primera_espada", 8, "espada_sigil_1").needs("garganta").obj(QuestEvent.KILL_HOLLOW, "espada_starrk", 1)
                .give("tempering_stone", 2).give("minecraft:enchanted_golden_apple", 1).give("minecraft:diamond", 8)
                .give("minecraft:netherite_ingot", 1).pay(Tier.LEGEND).add();
        // Needs only Hueco Mundo: the vault opens with the exile key or the four Espada sigils, and its trigger fires once.
        q("what_the_vault_keeps", 8, "hogyoku").needs("garganta").have("hogyoku", 1)
                .obj(QuestEvent.OPEN_GATE, "las_noches_vault", 1)
                .give("tempering_stone", 2).give("minecraft:diamond", 8).pay(Tier.LEGEND).finale().add();

        // ============================================================ Chapter 9: The Proving Pit
        q("sunken_arena", 9, "pit_gong").needs("garganta").obj(QuestEvent.VISIT, "proving_pit", 1)
                .pay(Tier.MODEST).add();
        q("pit_tier_1", 9, "hollow_fragment").needs("sunken_arena").obj(QuestEvent.KILL_HOLLOW, "proving_pit_1", 1)
                .give("bandage", 4).pay(Tier.FAIR).add();
        q("pit_tier_2", 9, "menos_shard").needs("pit_tier_1").obj(QuestEvent.KILL_HOLLOW, "proving_pit_2", 1)
                .give("healing_salve", 3).pay(Tier.HARD).add();
        q("pit_tier_3", 9, "adjuchas_fang").needs("pit_tier_2").obj(QuestEvent.KILL_HOLLOW, "proving_pit_3", 1)
                .give("minecraft:golden_apple", 2).xp(800).pay(Tier.HARD).add();
        q("pit_tier_4", 9, "adjuchas_horn").needs("pit_tier_3").obj(QuestEvent.KILL_HOLLOW, "proving_pit_4", 1)
                .give("minecraft:golden_apple", 3).xp(1500).pay(Tier.SEVERE).add();
        q("pit_tier_5", 9, "vasto_core").needs("pit_tier_4").obj(QuestEvent.KILL_HOLLOW, "proving_pit_5", 1)
                .give("hollow_mask_shard", 2).give("tempering_stone", 2).give("minecraft:enchanted_golden_apple", 1)
                .pay(Tier.LEGEND).finale().honour().add();

        // ============================================================ Chapter 10: The Forge
        q("spirit_steel", 10, "spirit_steel_ingot").have("spirit_steel_ingot", 1)
                .pay(Tier.EASY).add();
        q("the_smithy", 10, "soul_forge").needs("spirit_steel")
                .have("soul_forge", 1).have("forge_anvil", 1).have("quench_trough", 1).have("soul_forge_hammer", 1)
                .pay(Tier.MODEST).add();
        q("first_strike", 10, "soul_forge_hammer").needs("the_smithy").obj(QuestEvent.ABILITY, "forge", 1)
                .give("hollow_fragment", 8).pay(Tier.MODEST).add();
        q("sound_steel", 10, "tsuba").needs("first_strike").have(ANY + "@forge_quality>=1", 1)
                .pay(Tier.EASY).add();
        q("fine_work", 10, "menuki").needs("sound_steel").have(ANY + "@forge_quality>=2", 1)
                .give("spirit_steel_ingot", 2).pay(Tier.FAIR).add();
        q("masterwork", 10, "spirit_steel_pickaxe").needs("fine_work").have(ANY + "@forge_quality>=3", 1)
                .give("spirit_steel_ingot", 4).pay(Tier.HARD).add();
        q("great_forge", 10, "forge_heart").needs("the_smithy")
                .have("forge_heart", 1).have("bellows", 1).have("forge_tongs", 1)
                .obj(QuestEvent.ABILITY, "forge_kindled", 1)
                .give("spirit_steel_ingot", 6).pay(Tier.HARD).add();
        q("temper_1", 10, "temper_plate_1").needs("great_forge").have("#zanpakuto@forged.temper>=1", 1)
                .pay(Tier.MODEST).add();
        q("temper_2", 10, "temper_plate_2").needs("temper_1").have("#zanpakuto@forged.temper>=2", 1)
                .pay(Tier.FAIR).add();
        q("temper_3", 10, "temper_plate_3").needs("temper_2").have("#zanpakuto@forged.temper>=3", 1)
                .pay(Tier.HARD).add();
        q("temper_4", 10, "temper_plate_4").needs("temper_3").have("#zanpakuto@forged.temper>=4", 1)
                .pay(Tier.SEVERE).add();
        q("temper_5", 10, "temper_plate_5").needs("temper_4").have("#zanpakuto@forged.temper>=5", 1)
                .give("minecraft:golden_apple", 3).pay(Tier.LEGEND).add();
        q("dressed_blade", 10, "hilt_wrap").needs("great_forge")
                .have("#zanpakuto@forged.tsuba>=0", 1).have("#zanpakuto@forged.wrap>=0", 1).have("#zanpakuto@forged.menuki>=0", 1)
                .pay(Tier.HARD).add();
        q("steel_for_a_soul", 10, "asauchi_billet").needs("great_forge", "bankai").have("asauchi_billet", 1)
                .pay(Tier.SEVERE).add();
        q("gift_from_the_forge", 10, "asauchi").have("asauchi@forge_imprint_bonus>=1", 1)
                .give("reishi_crystal", 6).pay(Tier.FAIR).add();
        q("refuses_to_die", 10, "minecraft:iron_sword").obj(QuestEvent.ABILITY, "sword_awakened", 1)
                .pay(Tier.HARD).add();
        q("a_smith_of_souls", 10, "asauchi").needs("steel_for_a_soul").obj(QuestEvent.ABILITY, "forge_asauchi", 1)
                .give("tempering_stone", 2).give("minecraft:diamond", 6).pay(Tier.LEGEND).finale().add();

        // ============================================================ Chapter 11: Circle and Stone
        q("bones_and_lanterns", 11, "summoning_brazier").needs("substitute").have("summoning_brazier", 1)
                .pay(Tier.MODEST).add();
        q("calling_the_hungry", 11, "hollow_bait").needs("bones_and_lanterns").obj(QuestEvent.ABILITY, "summon", 1)
                .give("hollow_fragment", 4).pay(Tier.FAIR).add();
        // One objective per offering the brazier accepts (combat/Summoning OFFERINGS): "summon_<item path>".
        q("every_offering", 11, "summoning_brazier").needs("calling_the_hungry")
                .obj(QuestEvent.ABILITY, "summon_hollow_fragment", 1).obj(QuestEvent.ABILITY, "summon_menos_shard", 1)
                .obj(QuestEvent.ABILITY, "summon_adjuchas_fang", 1).obj(QuestEvent.ABILITY, "summon_vasto_core", 1)
                .obj(QuestEvent.ABILITY, "summon_reishi_crystal", 1).obj(QuestEvent.ABILITY, "summon_soul_candy", 1)
                .obj(QuestEvent.ABILITY, "summon_hollow_bait", 1)
                .give("soul_candy", 8).give("tempering_stone", 1).pay(Tier.SEVERE).finale().add();
        q("killing_stone", 11, "sekkiseki_shard").have("sekkiseki_shard", 1)
                .pay(Tier.EASY).add();
        q("bind_them", 11, "sekkiseki_cuffs").needs("killing_stone").have("sekkiseki_cuffs", 1)
                .pay(Tier.FAIR).add();
        q("stone_against_light", 11, "sekkiseki_buckler").needs("killing_stone").have("sekkiseki_buckler", 1)
                .pay(Tier.FAIR).add();
        q("dull_the_pressure", 11, "sekkiseki_pendant").needs("killing_stone").obj(QuestEvent.CHARM, "sekkiseki_pendant", 1)
                .pay(Tier.MODEST).add();

        // ============================================================ Chapter 12: Craft and Kitchen
        q("rice_paddy", 12, "rice").have("rice", 8).have("cooked_rice", 4)
                .pay(Tier.EASY).add();
        q("fields_and_gardens", 12, "daikon").needs("rice_paddy")
                .have("persimmon", 1).have("daikon", 1).have("azuki_beans", 1).have("soybeans", 1).have("tea_leaves", 1)
                .pay(Tier.MODEST).add();
        q("hung_to_dry", 12, "drying_rack").needs("fields_and_gardens").have("dried_persimmon", 1).have("takuan", 1)
                .pay(Tier.MODEST).add();
        q("rukongai_kitchen", 12, "onigiri").needs("rice_paddy")
                .have("onigiri", 1).have("dango", 1).have("taiyaki", 1).have("miso_soup", 1).have("green_tea", 1)
                .pay(Tier.FAIR).add();
        q("the_big_meal", 12, "bento").needs("hung_to_dry", "rukongai_kitchen").have("bento", 1)
                .give("bento", 3).give("minecraft:golden_carrot", 16).pay(Tier.FAIR).finale().add();
        q("fourth_division", 12, "bandage")
                .have("healing_herb", 1).have("bandage", 1).have("healing_salve", 1).have("antidote", 1)
                .pay(Tier.MODEST).add();
        q("field_medic", 12, "squad_four_satchel").needs("fourth_division")
                .have("kaido_field_kit", 1).obj(QuestEvent.CHARM, "squad_four_satchel", 1)
                .give("healing_salve", 4).pay(Tier.FAIR).add();
        q("training_yard", 12, "training_dummy")
                .have("training_dummy", 1).have("bokken", 1).have("meditation_mat", 1).have("reiatsu_weights", 1)
                .pay(Tier.FAIR).add();
        q("bone_craft", 12, "bone_knife").have("bone_knife", 1).have("bone_pickaxe", 1).have("menos_hide_bundle", 1)
                .pay(Tier.MODEST).add();
        q("hollow_bone_armour", 12, "bone_cuirass").needs("bone_craft")
                .have("bone_helm", 1).have("bone_cuirass", 1).have("bone_greaves", 1).have("bone_sabatons", 1)
                .pay(Tier.FAIR).add();
        q("silver_tubes", 12, "ginto").obj(QuestEvent.PATH, "2", 1)
                .obj(QuestEvent.ABILITY, "ginto_heizen", 1).obj(QuestEvent.ABILITY, "ginto_gritz", 1)
                .obj(QuestEvent.ABILITY, "ginto_wolke", 1).obj(QuestEvent.ABILITY, "ginto_sprenger", 1)
                .give("reishi_crystal", 3).pay(Tier.HARD).role(SoulData.PATH_QUINCY).add();

        // ============================================================ Chapter 13: Kan and Trade
        q("coin_of_the_realm", 13, "kan_coin").have("kan_coin", 1)
                .pay(Tier.TRIVIAL).add();
        q("string_of_kan", 13, "kan_string").needs("coin_of_the_realm").have("kan_string", 1)
                .pay(Tier.EASY).add();
        q("open_for_business", 13, "candy_jar").obj(QuestEvent.TRADE, "urahara", 1)
                .give("soul_candy", 2).pay(Tier.MODEST).add();
        q("rukongai_merchant", 13, "water_jug").obj(QuestEvent.TRADE, "rukongai_merchant", 1)
                .give("onigiri", 4).pay(Tier.MODEST).add();
        q("artificial_soul", 13, "mod_soul_pill").needs("open_for_business").have("mod_soul_pill", 1)
                .pay(Tier.HARD).add();
        q("plush_lion", 13, "kon_plush").needs("artificial_soul").have("kon_plush", 1)
                .pay(Tier.FAIR).add();
        q("lion_in_the_body", 13, "kon_plush").needs("plush_lion").obj(QuestEvent.ABILITY, "kon", 1)
                .give("candy_jar", 1).give("soul_candy", 6).pay(Tier.FAIR).finale().add();

        // ============================================================ Chapter 14: A House in the Rukongai
        q("black_pine", 14, "pine_sapling").needs("rukongai").have("pine_log", 1).have("pine_sapling", 1)
                .give("pine_sapling", 4).pay(Tier.EASY).add();
        q("paper_walls", 14, "shoji_screen").needs("black_pine")
                .have("shoji_screen", 1).have("fusuma_door", 1).have("tatami", 1).have("orange_kawara_tiles", 8)
                .give("paper_lantern", 4).pay(Tier.MODEST).add();
        q("a_room_for_tea", 14, "tea_table").needs("paper_walls")
                .have("tea_table", 1).have("zabuton", 1).have("stone_lantern", 1).have("bonsai", 1)
                .give("paper_lantern", 6).give("dango", 8).pay(Tier.FAIR).finale().add();

        // ============================================================ Expansion section 23: tea set, ores, baits (appended)
        q("first_pot_of_tea", 12, "teapot").needs("fields_and_gardens")
                .have("iron_kettle", 1).have("teapot", 1).have("tea_cup", 1).obj(QuestEvent.ABILITY, "tea_brewed", 1)
                .pay(Tier.MODEST).add();
        q("every_blend", 12, "tea_cup").needs("first_pot_of_tea")
                .obj(QuestEvent.ABILITY, "tea_blend_green", 1).obj(QuestEvent.ABILITY, "tea_blend_hojicha", 1)
                .obj(QuestEvent.ABILITY, "tea_blend_kakinoha", 1).obj(QuestEvent.ABILITY, "tea_blend_lunar", 1)
                .obj(QuestEvent.ABILITY, "tea_blend_medicinal", 1)
                .give("reishi_crystal", 4).pay(Tier.HARD).add();
        q("veins_of_reishi", 12, "reishi_ore").obj(QuestEvent.ABILITY, "mined_reishi_ore", 1)
                .pay(Tier.EASY).add();
        q("soul_silver", 12, "soul_silver_ingot").needs("veins_of_reishi").have("soul_silver_ingot", 1).have("sewing_kit", 1)
                .pay(Tier.MODEST).add();
        q("stone_that_seals", 11, "raw_sekkiseki").have("raw_sekkiseki", 1)
                .pay(Tier.MODEST).add();
        q("negacion", 8, "negacion_crystal").needs("garganta").have("negacion_crystal", 1).have("negacion_lamp", 1)
                .pay(Tier.FAIR).add();
        q("caja_negacion", 8, "caja_negacion").needs("negacion").have("caja_negacion", 1)
                .pay(Tier.HARD).add();
        q("baits_for_giants", 7, "gillian_bait").needs("mask_for_the_wall").have("gillian_bait", 1).have("adjuchas_bait", 1)
                .pay(Tier.HARD).add();
        q("keyed_bait", 7, "keyed_hollow_bait").have("keyed_hollow_bait", 1)
                .pay(Tier.MODEST).add();

        // ============================================================ Chapter 15: The Hollow Road
        // The Hollow path's side chapter (Design/Quests.md "Chapter 15"), gated like Silver Tubes: STAGE ignores the
        // path, so every quest here needs chain_breaks (PATH 4). Techniques fire ABILITY <technique id> (combat/
        // PathTechniques), only for what the player has earned; "devour" once per meal and "hierro_block" per blow
        // (combat/Hollow). Descorrer also fires its own technique id, which tells it from a Garganta Shard.
        q("chain_breaks", 15, "broken_chain").obj(QuestEvent.PATH, "4", 1)
                .give("onigiri", 4).give("bandage", 2).pay(Tier.EASY).role(HOLLOW).add();
        q("first_meal", 15, "bound_mask").needs("chain_breaks").obj(QuestEvent.ABILITY, "devour", 5)
                .give("soul_candy", 3).pay(Tier.EASY).role(HOLLOW).add();
        q("tooth_and_claw", 15, "adjuchas_fang").needs("chain_breaks").obj(QuestEvent.ABILITY, "rend", 20)
                .give("bandage", 3).pay(Tier.EASY).role(HOLLOW).add();
        q("what_menos_become", 15, "menos_shard").needs("first_meal").obj(QuestEvent.STAGE, "2", 1)
                .give("soul_candy", 4).give("healing_salve", 2).xp(300).pay(Tier.FAIR).role(HOLLOW).add();
        q("hollow_flash", 15, "cero").needs("what_menos_become").obj(QuestEvent.ABILITY, "cero", 10)
                .give("soul_candy", 4).pay(Tier.MODEST).role(HOLLOW).add();
        q("the_mask_breaks", 15, "bound_mask").needs("what_menos_become").obj(QuestEvent.STAGE, "3", 1)
                .give("healing_salve", 4).give("minecraft:golden_apple", 2).pay(Tier.SEVERE).role(HOLLOW).add();
        q("sound_not_flash", 15, "onmitsu_tabi").needs("the_mask_breaks").obj(QuestEvent.ABILITY, "sonido", 25)
                .give("soul_candy", 3).pay(Tier.EASY).role(HOLLOW).add();
        q("skin_of_iron", 15, "hierro_plate").needs("the_mask_breaks").obj(QuestEvent.ABILITY, "hierro_block", 30)
                .give("moon_salve", 2).pay(Tier.MODEST).role(HOLLOW).add();
        q("road_of_ones_own", 15, "garganta_shard").needs("the_mask_breaks").obj(QuestEvent.ABILITY, "descorrer", 1)
                .give("healing_salve", 2).give("onigiri", 4).pay(Tier.FAIR).role(HOLLOW).add();
        q("return_of_the_blade", 15, "arrancar_zanpakuto").needs("the_mask_breaks").obj(QuestEvent.ABILITY, "resurreccion", 1)
                .give("minecraft:golden_apple", 4).give("minecraft:diamond", 6).give("moon_salve", 2)
                .pay(Tier.LEGEND).role(HOLLOW).finale().add();
        q("gran_rey_cero", 15, "cero").needs("return_of_the_blade").obj(QuestEvent.ABILITY, "gran_rey_cero", 3)
                .give("soul_candy", 8).pay(Tier.HARD).role(HOLLOW).add();

        // ============================================================ Chapter 16: The Last Quincy
        // The Quincy's own chapter (Design/Quests.md "Chapters 16 and 17"), shown to Quincy only. The first quest's PATH
        // objective also keeps the rest sealed in the pack's quest screen for the other roles. Arrows fire ABILITY
        // heilig_pfeil per shot (combat/Quincy via PathTechniques); "arrows landed" fires nothing, so shots are counted.
        q("the_cross_answers", 16, "quincy_cross").obj(QuestEvent.PATH, "2", 1)
                .give("onigiri", 4).give("bandage", 2).pay(Tier.EASY).role(QUINCY).add();
        q("holy_arrows", 16, "heilig_pfeil").needs("the_cross_answers").obj(QuestEvent.ABILITY, "heilig_pfeil", 50)
                .give("soul_candy", 3).pay(Tier.EASY).role(QUINCY).add();
        q("ginrei_kojaku", 16, "quincy_cross").needs("holy_arrows").obj(QuestEvent.STAGE, "2", 1)
                .give("soul_candy", 4).give("healing_salve", 2).xp(300).pay(Tier.FAIR).role(QUINCY).add();
        q("rain_and_vein", 16, "ginto_filled").needs("ginrei_kojaku")
                .obj(QuestEvent.ABILITY, "licht_regen", 10).obj(QuestEvent.ABILITY, "blut_vene", 3)
                .give("ginto_filled", 4).give("soul_candy", 4).pay(Tier.MODEST).role(QUINCY).add();
        q("vollstandig", 16, "quincy_cross").needs("ginrei_kojaku").obj(QuestEvent.STAGE, "3", 1)
                .give("healing_salve", 4).give("minecraft:golden_apple", 2).pay(Tier.SEVERE).role(QUINCY).add();
        q("sklaverei", 16, "ginto_filled").needs("vollstandig").obj(QuestEvent.ABILITY, "sklaverei", 1)
                .give("minecraft:golden_apple", 4).give("minecraft:diamond", 6).give("ginto_filled", 8).give("moon_salve", 2)
                .pay(Tier.LEGEND).role(QUINCY).finale().add();

        // ============================================================ Chapter 17: The Soul of Things
        // The Fullbringer's own chapter, shown to Fullbringers only; gated like chapter 16. Fragments absorbed through the
        // Focus fire nothing, so stage 2 itself (STAGE 2) stands for them. Fullbring ends at stage 3.
        q("the_memento_wakes", 17, "fullbring_focus").obj(QuestEvent.PATH, "3", 1)
                .give("onigiri", 4).give("bandage", 2).pay(Tier.EASY).role(FULLBRINGER).add();
        q("kick_and_step", 17, "fullbring_focus").needs("the_memento_wakes")
                .obj(QuestEvent.ABILITY, "dirty_boots", 10).obj(QuestEvent.ABILITY, "bringer_light", 25)
                .give("soul_candy", 3).pay(Tier.EASY).role(FULLBRINGER).add();
        q("clad_in_bone", 17, "fullbring_focus").needs("kick_and_step").obj(QuestEvent.STAGE, "2", 1)
                .give("soul_candy", 4).give("healing_salve", 2).xp(300).pay(Tier.FAIR).role(FULLBRINGER).add();
        q("soul_pull", 17, "fullbring_focus").needs("clad_in_bone").obj(QuestEvent.ABILITY, "soul_pull", 10)
                .give("soul_candy", 4).pay(Tier.MODEST).role(FULLBRINGER).add();
        q("completed_fullbring", 17, "fullbring_focus").needs("clad_in_bone").obj(QuestEvent.STAGE, "3", 1)
                .give("healing_salve", 4).give("minecraft:golden_apple", 2).pay(Tier.SEVERE).role(FULLBRINGER).add();
        q("la_muerte", 17, "fullbring_focus").needs("completed_fullbring").obj(QuestEvent.ABILITY, "la_muerte", 3)
                .give("minecraft:golden_apple", 4).give("minecraft:diamond", 6).give("moon_salve", 2)
                .pay(Tier.LEGEND).role(FULLBRINGER).finale().add();

        for (int c = 1; c <= CHAPTERS; c++) {
            int finales = 0;
            for (Quest quest : ALL) {
                if (quest.chapter() == c && quest.finale()) {
                    finales++;
                }
            }
            if (finales != 1) {
                throw new IllegalStateException("Chapter " + c + " has " + finales + " finale quests, it needs exactly one");
            }
        }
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

    /** Whether this quest's progress counts for a player on {@code path} (a SoulData.PATH_ constant). Server and client. */
    public static boolean counts(Quest quest, int path) {
        return quest.role() == EVERY_ROLE || quest.role() == path;
    }

    /**
     * Whether the handbook shows this quest to a player on {@code path}: every quest of every role before a path is
     * taken ({@code PATH_NONE}), afterwards only the shared ones and that path's own.
     */
    public static boolean shows(Quest quest, int path) {
        return path == SoulData.PATH_NONE || counts(quest, path);
    }

    /** The quests of a chapter the handbook shows to a player on {@code path}. */
    public static List<Quest> chapter(int chapter, int path) {
        List<Quest> out = new ArrayList<>();
        for (Quest q : ALL) {
            if (q.chapter() == chapter && shows(q, path)) {
                out.add(q);
            }
        }
        return out;
    }

    /** The chapters with at least one quest shown to a player on {@code path}, in order. */
    public static List<Integer> chapters(int path) {
        List<Integer> out = new ArrayList<>();
        for (int c = 1; c <= CHAPTERS; c++) {
            if (!chapter(c, path).isEmpty()) {
                out.add(c);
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
        private Tier tier;
        private int xp;
        private boolean honour;
        private boolean main;
        private boolean finale;
        private int role = EVERY_ROLE;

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

        /** More spirit XP than the quest's tier pays. */
        Builder xp(int amount) {
            this.xp = amount;
            return this;
        }

        /** What the quest pays in Kan and spirit XP. Every quest has a tier. */
        Builder pay(Tier tier) {
            this.tier = tier;
            return this;
        }

        Builder honour() {
            this.honour = true;
            return this;
        }

        /** A link of the main line. It has to need the main-line quest before it and nothing off the line. */
        Builder main() {
            this.main = true;
            return this;
        }

        /** Only a player on this path (SoulData.PATH_*) sees the quest in the handbook and makes progress in it. */
        Builder role(int path) {
            this.role = path;
            return this;
        }

        /** The end of its chapter (one per chapter): pays {@link #FINALE_BONUS} times its tier. */
        Builder finale() {
            this.finale = true;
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
                int needed = BY_ID.get(r).role();
                if (needed != EVERY_ROLE && needed != role) {
                    throw new IllegalStateException("Quest " + id + " would be shut to every other path by " + r + ", a quest of one path");
                }
            }
            if (main && role != EVERY_ROLE) {
                throw new IllegalStateException("Main-line quest " + id + " belongs to one path: the main line is every path's");
            }
            if (tier == null) {
                throw new IllegalStateException("Quest " + id + " has no tier: every quest pays Kan and spirit XP");
            }
            if (xp != 0 && xp <= tier.xp) {
                throw new IllegalStateException("Quest " + id + " names " + xp + " XP, which is not more than its tier pays");
            }
            if (items.size() > MAX_REWARD_ITEMS) {
                throw new IllegalStateException("Quest " + id + " gives more than " + MAX_REWARD_ITEMS + " kinds of item");
            }
            if (main) {
                // The pack's quest screen opens main-line quests one after the other. That adds no rule of its own only
                // when the handbook already asks for the same order.
                if (lastMain != null && !requires.contains(lastMain)) {
                    throw new IllegalStateException("Main-line quest " + id + " has to need the one before it, " + lastMain);
                }
                for (String r : requires) {
                    if (!BY_ID.get(r).main()) {
                        throw new IllegalStateException("Main-line quest " + id + " may not need " + r + ", which is off the main line");
                    }
                }
                if (lastMain != null && chapter < BY_ID.get(lastMain).chapter()) {
                    throw new IllegalStateException("Main-line quest " + id + " is in an earlier chapter than the one before it, " + lastMain);
                }
                lastMain = id;
            }
            int bonus = finale ? FINALE_BONUS : 1;
            Quest q = new Quest(id, chapter, icon, List.copyOf(requires), List.copyOf(objectives), List.copyOf(items),
                    Math.max(xp, tier.xp) * bonus, tier.kan * bonus, honour, main, finale, role);
            BY_ID.put(id, q);
            ALL.add(q);
        }
    }

    private QuestBook() {
    }
}
