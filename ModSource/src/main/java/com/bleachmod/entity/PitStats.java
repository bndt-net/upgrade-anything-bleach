package com.bleachmod.entity;

import java.util.List;

/**
 * Every tunable number of the Proving Pit (Design/Expansion.md 21.2), in one place. Arrays are indexed by tier - 1
 * (tiers I..V), wave arrays by wave - 1 (waves 1..4; wave 5 is the champion).
 */
public final class PitStats {
    public static final int TIERS = 5, WAVES = 5;
    /** The arena: radius around the gong (players are pushed back inside); Hollows appear this far from the gong. */
    public static final double ARENA_RADIUS = 14, SPAWN_MIN = 6, SPAWN_MAX = 11;
    /** Hollows that stray this far past the arena edge are put back in the middle. */
    public static final double LEASH_MARGIN = 4;
    /** Ticks between waves (the first wave too), and the longest a run may last (20 minutes) before it fails. */
    public static final int WAVE_PAUSE_TICKS = 100, MAX_RUN_TICKS = 20 * 60 * 20;

    /** Kan offering to ring each tier, and the Kan reward for clearing it. */
    public static final int[] COST = {15, 30, 60, 120, 240};
    public static final int[] REWARD_KAN = {35, 80, 170, 360, 800};
    /** The first clear of a tier on a real day pays this many times the Kan and always rolls a relic (the "fullest chest"). */
    public static final int DAILY_KAN_MULTIPLIER = 2;
    /** Chance of a relic on a clear that is not the day's first. */
    public static final float[] RELIC_CHANCE = {0.10f, 0.15f, 0.20f, 0.30f, 0.40f};
    /** Spirit XP tier paid to every participant on a clear (Progression.xpForTier). */
    public static final int[] CLEAR_XP_TIER = {1, 2, 3, 3, 4};
    /** Tier V always gives this item (World lane id; skipped while unregistered). */
    public static final String TIER_V_REWARD = "pure_reishi_core";

    /** Light Hollows per wave, by tier, and the pool they come from (HollowKind ids). */
    public static final int[][] LIGHT = {{3, 4, 5, 6}, {3, 3, 4, 4}, {1, 1, 2, 2}, {2, 3, 3, 4}, {2, 3, 3, 3}};
    /** Heavy Hollows (Gillians, Vasto Lordes) per wave, by tier. */
    public static final int[][] HEAVY = {{0, 0, 0, 0}, {0, 1, 1, 2}, {1, 1, 1, 2}, {0, 0, 1, 1}, {0, 1, 1, 2}};
    public static final List<List<HollowKind>> LIGHT_POOL = List.of(
            List.of(HollowKind.FISHBONE_D, HollowKind.HEXAPODUS, HollowKind.ACIDWIRE, HollowKind.SHRIEKER),
            List.of(HollowKind.FISHBONE_D, HollowKind.HEXAPODUS, HollowKind.ACIDWIRE, HollowKind.SHRIEKER),
            List.of(HollowKind.ADJUCHAS_SHAWLONG, HollowKind.ADJUCHAS_APACCI, HollowKind.ADJUCHAS_SUNG_SUN),
            List.of(HollowKind.ADJUCHAS_GRIMMJOW, HollowKind.ADJUCHAS_SHAWLONG, HollowKind.ADJUCHAS_YYLFORDT, HollowKind.ADJUCHAS_APACCI,
                    HollowKind.ADJUCHAS_SUNG_SUN),
            List.of(HollowKind.ADJUCHAS_GRIMMJOW, HollowKind.ADJUCHAS_SHAWLONG, HollowKind.ADJUCHAS_YYLFORDT, HollowKind.ADJUCHAS_APACCI,
                    HollowKind.ADJUCHAS_SUNG_SUN));
    public static final List<List<HollowKind>> HEAVY_POOL = List.of(
            List.of(),
            List.of(HollowKind.GILLIAN, HollowKind.FOREST_GILLIAN),
            List.of(HollowKind.GILLIAN, HollowKind.FOREST_GILLIAN),
            List.of(HollowKind.EVOLVING_GILLIAN),
            List.of(HollowKind.VASTO_HARRIBEL, HollowKind.VASTO_WHITE, HollowKind.VASTO_ULQUIORRA, HollowKind.VASTO_BARAGGAN));
    /** The champion of wave 5: kind pool per tier, health and attack multipliers. */
    public static final List<List<HollowKind>> CHAMPION_POOL = List.of(
            List.of(HollowKind.GRAND_FISHER),
            List.of(HollowKind.EVOLVING_GILLIAN),
            List.of(HollowKind.ADJUCHAS_GRIMMJOW, HollowKind.ADJUCHAS_YYLFORDT),
            List.of(HollowKind.VASTO_HARRIBEL, HollowKind.VASTO_WHITE),
            List.of(HollowKind.VASTO_HORNED));
    public static final double[] CHAMPION_HEALTH = {2.0, 1.5, 2.5, 1.5, 1.5};
    public static final double CHAMPION_ATTACK = 1.25;
    /** Champion names of our own: lang keys pit.bleachmod.champion.0 .. CHAMPION_NAMES-1. */
    public static final int CHAMPION_NAMES = 12;

    private PitStats() {
    }
}
