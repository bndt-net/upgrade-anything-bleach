package com.bleachmod.entity;

/**
 * Every tunable number of Hollow spawning in Hueco Mundo (Design/HollowRoster.md, "Spawning in Hueco Mundo";
 * Design/Dimensions.md, "The Hollow tide"). Read by {@link HollowSpawns} (the ambient director) and
 * {@code world/HollowTide} (tide packs). Times are in ticks, distances in blocks.
 */
public final class SpawnStats {
    private SpawnStats() {
    }

    // ------------------------------------------------------------------ master multiplier

    /**
     * Master rate multiplier for ambient Hueco Mundo spawning: group intervals are divided by it (caps are not
     * raised). 0 turns ambient spawning off. Read from the balance config key {@code hollowSpawnRate}
     * (default 1.0, range 0.0 to 4.0).
     */
    public static double rateMultiplier() {
        return com.bleachmod.core.Balance.hollowSpawnRate();
    }

    // ------------------------------------------------------------------ spirit sense

    /**
     * Overworld: a Hollow may spawn only if the nearest player within this many blocks (the vanilla spawn reach) is
     * one Hollows hunt (Creative, or noticeable). Players who cannot sense Hollows get no Hollow spawns at all, in
     * the Overworld or from the Hueco Mundo director and tide.
     */
    public static final double OVERWORLD_HOST_RANGE = 128;

    // ------------------------------------------------------------------ director cadence

    /** The director looks at each player in Hueco Mundo once every this many ticks (1 s). */
    public static final int PASS_INTERVAL = 20;
    /** First group after a player arrives (or after a restart): this many ticks of quiet. */
    public static final int ARRIVAL_GRACE = 20 * 20;

    // ------------------------------------------------------------------ caps

    /** Hollows within this horizontal radius of a player count toward the zone's near cap (covers their follow range). */
    public static final double NEAR_RADIUS = 48;
    /** Hard cap: no ambient group while this many Hollows (any source) are within WIDE_RADIUS of the player. */
    public static final int WIDE_CAP = 12;
    public static final double WIDE_RADIUS = 80;
    /** Vertical reach of both counts (a Menos Forest cavern under a dune player is a different place). */
    public static final double CAP_HEIGHT = 32;
    /** No new group while this many Hollows already target the player (a fight is on). */
    public static final int ENGAGED_CAP = 4;
    /** Dimension ceiling for loaded, non-persistent Hollows: per player, and never above DIM_MAX. */
    public static final int DIM_PER_PLAYER = 12;
    public static final int DIM_MAX = 40;

    // ------------------------------------------------------------------ placement (out of sight)

    public static final int SPAWN_MIN_DIST = 24;
    public static final int SPAWN_MAX_DIST = 44;
    /** Group centres are picked within this many degrees either side of straight behind the player. */
    public static final double REAR_ARC_DEGREES = 110;
    /** Members stand within this many blocks of the group centre. */
    public static final int GROUP_SPREAD = 4;
    /** Tries for a centre, and per member. */
    public static final int CENTRE_TRIES = 8;
    public static final int MEMBER_TRIES = 6;
    /** A surface centre must be within this many blocks of the player's height (no spawning on far cliff tops). */
    public static final int SURFACE_HEIGHT_WINDOW = 20;
    /** Underground floor search: this many blocks above and below the player's feet. */
    public static final int CAVE_SCAN_UP = 6, CAVE_SCAN_DOWN = 12;
    /** A player whose feet are this far below the surface (and under a roof) is underground. */
    public static final int UNDERGROUND_DEPTH = 8;
    /** No Gillian-class or bigger Hollow spawns within this many blocks of another. */
    public static final double BIG_SPACING = 40;

    // ------------------------------------------------------------------ despawn turnover

    /** Ambient Hollows with no target, farther than this from every player and older than IDLE_MIN_AGE ... */
    public static final double IDLE_DESPAWN_DIST = 64;
    public static final int IDLE_MIN_AGE = 30 * 20;
    /** ... are removed with 1 chance in IDLE_DESPAWN_CHANCE per pass (about 10 s on average). Vanilla removes beyond 128. */
    public static final int IDLE_DESPAWN_CHANCE = 10;
    /** Entity tag on every Hollow this director spawned. */
    public static final String AMBIENT_TAG = "bleachmod.ambient_hollow";

    // ------------------------------------------------------------------ danger bands (distance from arrival point)

    /** Calm radius around the player's Hueco Mundo arrival point: lowest tier only, no Grand Fisher. */
    public static final double CALM_RADIUS = 128;
    /** Band 1 to BAND2_FROM, band 2 to BAND3_FROM, band 3 beyond. */
    public static final double BAND2_FROM = 400;
    public static final double BAND3_FROM = 900;
    /** Inside the calm radius, tier-1 kinds with more health than this are left out (Grand Fisher). */
    public static final double CALM_MAX_HEALTH = 50;
    /** Menos Forest below this Y counts one band deeper. */
    public static final int DEEP_FOREST_Y = -24;
    /** Leaving Hueco Mundo for longer than this resets the arrival point on return. */
    public static final int ARRIVAL_RESET_GAP = 100;

    // ------------------------------------------------------------------ zones

    /**
     * One zone's numbers.
     *
     * @param intervalMin    ticks after a group before the next can come (lower bound)
     * @param intervalMax    upper bound (divided by {@link #rateMultiplier()})
     * @param groupMin       smallest ordinary group
     * @param groupMax       largest ordinary group
     * @param nearCap        no group while this many Hollows are within NEAR_RADIUS
     * @param adjuchasChance per band 0..3: chance a group is an Adjuchas leader with followers
     * @param colossusChance per band 0..3: chance a group is one Hooleer or Runuganga alone
     * @param gillianChance  per band 0..3: chance a group is one Gillian-class Hollow alone
     */
    public record Zone(int intervalMin, int intervalMax, int groupMin, int groupMax, int nearCap, float[] adjuchasChance,
                       float[] colossusChance, float[] gillianChance) {
    }

    /** Open dunes: a small group of low Hollows every 45 to 75 s; colossi and stray Adjuchas only far out. */
    public static final Zone DUNES = new Zone(45 * 20, 75 * 20, 2, 3, 8,
            new float[] {0f, 0f, 0.05f, 0.10f},
            new float[] {0f, 0f, 0.03f, 0.06f},
            new float[] {0f, 0f, 0f, 0f});
    /** Rocklands: denser, and the Adjuchas' hunting ground. */
    public static final Zone ROCKLANDS = new Zone(30 * 20, 55 * 20, 2, 4, 10,
            new float[] {0f, 0.15f, 0.25f, 0.35f},
            new float[] {0f, 0f, 0f, 0f},
            new float[] {0f, 0f, 0f, 0f});
    /** Menos Forest (and any cave): few, big, well spaced. Inside the calm radius only small groups. */
    public static final Zone FOREST = new Zone(60 * 20, 100 * 20, 2, 2, 5,
            new float[] {0f, 0.15f, 0.25f, 0.35f},
            new float[] {0f, 0f, 0f, 0f},
            new float[] {0f, 0.60f, 0.55f, 0.50f});
    /** Followers with an Adjuchas leader (tier 1). */
    public static final int ADJUCHAS_FOLLOWERS_MIN = 1, ADJUCHAS_FOLLOWERS_MAX = 2;
    /** Gillian-class picks in the forest (Design/Dimensions.md weights); the Evolving Gillian only from band 2. */
    public static final int GILLIAN_WEIGHT = 40, FOREST_GILLIAN_WEIGHT = 30, EVOLVING_GILLIAN_WEIGHT = 10;
    public static final int EVOLVING_GILLIAN_MIN_BAND = 2;

    // ------------------------------------------------------------------ Vasto Lorde encounter (never ambient)

    /** Band 3 only: chance per group roll that a lone Vasto Lorde appears instead. */
    public static final float VASTO_ENCOUNTER_CHANCE = 0.01f;
    /** Per player, at most one Vasto Lorde encounter per this many ticks (20 minutes). */
    public static final int VASTO_ENCOUNTER_COOLDOWN = 20 * 60 * 20;
    /** And never within this many blocks of another Vasto Lorde. */
    public static final double VASTO_ENCOUNTER_SPACING = 256;

    // ------------------------------------------------------------------ Hollow tide packs (replace ambient groups during a tide)

    public static final int TIDE_PACK_INTERVAL = 10 * 20;
    public static final float TIDE_PACK_CHANCE = 0.5f;
    public static final int TIDE_FOLLOWERS_MIN = 2, TIDE_FOLLOWERS_MAX = 3;
    /** A follower is a Gillian with this chance (outside the calm radius only). */
    public static final float TIDE_GILLIAN_CHANCE = 0.15f;
    /** No new tide pack while this many Hollows are within TIDE_CROWD_RANGE of the player. */
    public static final int TIDE_CROWD_CAP = 16;
    public static final double TIDE_CROWD_RANGE = 64;
}
