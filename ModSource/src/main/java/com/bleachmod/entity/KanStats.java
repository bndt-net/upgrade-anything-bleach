package com.bleachmod.entity;

import java.util.Map;

/**
 * Every tunable number of Kan, the currency (Design/Expansion.md section 20), and of the traders that use it: Hollow
 * drops by tier, what Hollow materials are worth, the buying rates of Urahara and the wandering exiles, the Kan
 * mark-up on Urahara's counter and the Rukongai merchant's prices.
 */
public final class KanStats {
    /** 9 coins make a string, 9 strings make an ingot. */
    public static final int COINS_PER_STRING = 9, STRINGS_PER_INGOT = 9, COINS_PER_INGOT = COINS_PER_STRING * STRINGS_PER_INGOT;

    /** Kan dropped by a Hollow of each class (index = tier 1..4): min and max. First kill of a kind pays FIRST_KILL_MULTIPLIER. */
    public static final int[] DROP_MIN = {0, 1, 6, 15, 60};
    public static final int[] DROP_MAX = {0, 3, 10, 25, 100};
    public static final int FIRST_KILL_MULTIPLIER = 3;

    /** What a Hollow material is worth in Kan (by item path). Prices and buying rates are derived from it. */
    public static final Map<String, Integer> VALUE = Map.ofEntries(
            Map.entry("hollow_fragment", 2),
            Map.entry("reishi_crystal", 3),
            Map.entry("menos_shard", 8),
            Map.entry("gillian_mask_plate", 15),
            Map.entry("adjuchas_fang", 25),
            Map.entry("adjuchas_horn", 30),
            Map.entry("adjuchas_pelt", 30),
            Map.entry("vasto_core", 120));

    /** Urahara's Kan price for a counter trade = value of its item cost x this mark-up (rounded up). */
    public static final double URAHARA_MARKUP = 1.5;
    /** Share of a material's value Urahara pays when he buys it; the wandering exiles pay the best rate in the game. */
    public static final double URAHARA_BUY_RATE = 0.5, EXILE_BUY_RATE = 0.8;
    /** Materials Urahara and the exiles buy, and the lot size per trade (path, count). */
    public static final String[] BUY_ITEMS = {"hollow_fragment", "menos_shard", "gillian_mask_plate", "adjuchas_fang", "adjuchas_horn",
            "adjuchas_pelt", "vasto_core"};
    public static final int[] BUY_LOTS = {8, 4, 1, 2, 1, 1, 1};
    /** Times per Minecraft day each buy row can be used. */
    public static final int BUY_PER_DAY = 8;

    /** Exiles: price of the day's relic (one per player per real day), of moon lily bulbs, quartz sap and the pit map. */
    public static final int EXILE_RELIC_PRICE = 150, MOON_LILY_PRICE = 12, QUARTZ_SAP_PRICE = 10, PIT_MAP_PRICE = 20;
    /** Relics the exiles may offer, one per real day (Design/Expansion.md 13.1; the Vasto Lorde relics are never sold). */
    public static final String[] EXILE_RELICS = {"grand_fisher_lure", "shrieker_leech", "acidwire_gland", "hooleer_eye", "runuganga_heart",
            "gillian_mask_plate", "adjuchas_horn", "adjuchas_pelt"};

    /** Rukongai merchant: the day's rare (one of these, rotating per real day) and its price. */
    public static final String[] MERCHANT_RARES = {"omamori", "chappy_keychain", "fang_necklace", "bone_charm", "name_slip", "kenpachi_bells"};
    public static final int MERCHANT_RARE_PRICE = 90;

    /** One real day in milliseconds (daily relic, daily rare, daily pit reward). */
    public static final long REAL_DAY_MS = 24L * 60 * 60 * 1000;

    private KanStats() {
    }

    /** Today's number as a real (UTC) day. */
    public static long realDay() {
        return System.currentTimeMillis() / REAL_DAY_MS;
    }
}
