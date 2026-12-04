package com.bleachmod.entity;

/**
 * Every tunable number of the Soul Society wildlife (Design/HollowRoster.md, "Passive creatures" and the last three rows
 * of "Size and strength"): the Hell Butterfly, the Spirit Koi and the Rukongai Sweetfish. Sizes, health, speeds, spawn
 * caps and ranges, escort and signpost ranges, food values and the fishing weights all live here.
 */
public final class WildlifeStats {
    // ------------------------------------------------------------------ Hell Butterfly
    public static final float BUTTERFLY_WIDTH = 0.3f, BUTTERFLY_HEIGHT = 0.3f;
    public static final double BUTTERFLY_HEALTH = 2.0;
    /** Flying speed from the size table (0.25); steering speed per tick is derived from it. */
    public static final double BUTTERFLY_FLY_SPEED = 0.25;
    /** Blocks per tick the butterfly actually moves while wandering (a slow, uneven flutter). */
    public static final double BUTTERFLY_CRUISE = 0.09;
    /** Height above the ground it flutters at: 1 to 3 blocks. */
    public static final double BUTTERFLY_MIN_ALT = 1.0, BUTTERFLY_MAX_ALT = 3.0;
    /** Natural spawn: no spawn while this many wild butterflies are within {@link #BUTTERFLY_CAP_RANGE} blocks. */
    public static final int BUTTERFLY_CAP = 6;
    public static final int BUTTERFLY_CAP_RANGE = 48;
    /**
     * Wider cap: no spawn while this many are within {@link #BUTTERFLY_WIDE_CAP_RANGE}. Needed because butterflies take
     * no slot of the vanilla AMBIENT mob cap (they count as MISC for the spawn count), and vanilla spawns 24 to 128 blocks out.
     */
    public static final int BUTTERFLY_WIDE_CAP = 12, BUTTERFLY_WIDE_CAP_RANGE = 128;
    /** Spawn weight in the Soul Society ambient list, and group size (1 or 2 at a time). */
    public static final int BUTTERFLY_WEIGHT = 10, BUTTERFLY_GROUP_MIN = 1, BUTTERFLY_GROUP_MAX = 2;
    /** A player holding the Hell Butterfly item within this many blocks is followed and circled. */
    public static final double BUTTERFLY_FOLLOW_RANGE = 8.0;
    public static final double BUTTERFLY_CIRCLE_RADIUS = 1.6;
    /** Perching: blocks searched around it, tries per search, chance per AI tick to look for a perch, how long it sits. */
    public static final int PERCH_SEARCH_RADIUS = 6, PERCH_SEARCH_TRIES = 24, PERCH_CHANCE = 120;
    public static final int PERCH_MIN_TICKS = 100, PERCH_MAX_TICKS = 400;
    /** It gives up on a perch it has not reached in this many AI ticks. */
    public static final int PERCH_APPROACH_TICKS = 160;
    /** A player closer than this startles a perched butterfly. */
    public static final double PERCH_STARTLE_RANGE = 2.5;
    /** Wild ones leave at night: chance per AI tick to start leaving, and how long they rise before vanishing. */
    public static final int NIGHT_LEAVE_CHANCE = 200, LEAVE_TICKS = 80;
    /** Signpost: a wild butterfly spawned within this many blocks of a senkaimon_shrine drifts toward it. */
    public static final int SIGNPOST_RANGE = 96;
    /** It stops drifting once this close to the shrine (and wanders around it). */
    public static final double SIGNPOST_ARRIVED = 12.0;
    /** Gate escort: butterflies per lit Senkaimon, player range, how often each player is checked (ticks). */
    public static final int ESCORT_COUNT = 3, ESCORT_PLAYER_RANGE = 32, ESCORT_CHECK_TICKS = 40;
    /** An escort that has not been confirmed by a nearby player's check for this long leaves. */
    public static final int ESCORT_TIMEOUT_TICKS = 100;
    public static final double ESCORT_RADIUS = 2.6;
    /**
     * Height of the escort circle above the top-centre portal block. The lintel row is +1 to +2 and a Reishi Converter
     * may sit on it (+2 to +3), so the orbit (bob included, butterfly 0.3 tall) stays from +3.05 up: clear for widths 2 to 5.
     */
    public static final double ESCORT_HEIGHT = 3.25, ESCORT_BOB = 0.2;
    /** Radians per tick around the circle: 0.025 x 2.6 = 0.065 blocks/tick, well inside the escort's steering speed. */
    public static final double ESCORT_ANGULAR_SPEED = 0.025;
    /** Escort steering speed as a multiple of {@link #BUTTERFLY_CRUISE}. */
    public static final double ESCORT_SPEED_FACTOR = 1.4;

    // ------------------------------------------------------------------ fish (both)
    /** Both fish: water at least this deep, never below this Y, only in these biomes (ids under bleachmod:). */
    public static final int FISH_MIN_DEPTH = 2, FISH_MIN_Y = 50;
    public static final String[] FISH_BIOMES = {"rukongai_plains", "rukongai_hills"};
    public static final int FISH_CAP_RANGE = 32;

    // ------------------------------------------------------------------ Spirit Koi
    public static final float KOI_WIDTH = 0.7f, KOI_HEIGHT = 0.4f;
    public static final double KOI_HEALTH = 6.0, KOI_SPEED = 0.7;
    public static final int KOI_CAP = 8;
    /** Spawn weight in the Soul Society water-ambient list; alone or in pairs. */
    public static final int KOI_WEIGHT = 10, KOI_GROUP_MIN = 1, KOI_GROUP_MAX = 2;
    /** Patterns: 0 red-and-white, 1 gold, 2 Kuchiki all-white (1 in {@link #KOI_KUCHIKI_ONE_IN}). */
    public static final int KOI_PATTERNS = 3, KOI_RED_WHITE = 0, KOI_GOLD = 1, KOI_KUCHIKI = 2, KOI_KUCHIKI_ONE_IN = 20;
    /** A player standing still this long within {@link #KOI_SURFACE_RANGE} blocks on the bank brings koi to the surface. */
    public static final int KOI_STILL_TICKS = 60;
    public static final double KOI_SURFACE_RANGE = 8.0, KOI_STILL_EPSILON = 0.15;
    /** Pairs drift back together when further apart than this. */
    public static final double KOI_PAIR_RANGE = 8.0, KOI_PAIR_CLOSE = 3.0;

    // ------------------------------------------------------------------ Rukongai Sweetfish
    public static final float AYU_WIDTH = 0.4f, AYU_HEIGHT = 0.25f;
    public static final double AYU_HEALTH = 3.0, AYU_SPEED = 0.9;
    public static final int AYU_CAP = 12;
    /** Spawn weight in the Soul Society water-ambient list; schools of 3 to 6. */
    public static final int AYU_WEIGHT = 15, AYU_SCHOOL_MIN = 3, AYU_SCHOOL_MAX = 6;
    /** A sprinting player within this range scatters a school. */
    public static final float AYU_SCATTER_RANGE = 10f;
    public static final double AYU_SCATTER_WALK = 1.6, AYU_SCATTER_SPRINT = 2.0;

    // ------------------------------------------------------------------ food (hunger / saturation modifier)
    public static final int KOI_RAW_FOOD = 2, KOI_GRILLED_FOOD = 6, AYU_RAW_FOOD = 1, AYU_SALTED_FOOD = 5;
    public static final float KOI_RAW_SAT = 0.1f, KOI_GRILLED_SAT = 0.8f, AYU_RAW_SAT = 0.1f, AYU_SALTED_SAT = 0.6f;

    // ------------------------------------------------------------------ fishing in Soul Society (fish pool weights)
    /** Vanilla fish pool total weight (cod 60, salmon 25, tropical 2, pufferfish 13). */
    public static final int VANILLA_FISH_WEIGHT = 100;
    public static final int FISHING_AYU_WEIGHT = 60, FISHING_KOI_WEIGHT = 15;

    private WildlifeStats() {
    }
}
