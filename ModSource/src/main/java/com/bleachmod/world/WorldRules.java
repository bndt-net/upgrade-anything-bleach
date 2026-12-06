package com.bleachmod.world;

/** Every tunable number of the World lane, matching Design/Dimensions.md. */
public final class WorldRules {
    /** Portal cooldown after arriving through a Senkaimon or Garganta: 4 seconds. */
    public static final int ARRIVAL_COOLDOWN_TICKS = 4 * 20;

    /**
     * Ticks a player stands in the light of a Senkaimon before it carries them across (creative players go at once).
     * A doorway you walk through, not a portal you wait in: long enough that brushing past does nothing.
     */
    public static final int SENKAIMON_TRANSITION_TICKS = 16;
    /** Ticks between half-block steps of a Senkaimon's Shoji Doors sliding apart. */
    public static final int SENKAIMON_SLIDE_TICKS = 4;
    /** Client: ticks the white-out takes to clear once the traveller has left the light. */
    public static final int SENKAIMON_WHITEOUT_FADE_TICKS = 24;
    /** Client: the strongest the white-out gets (1 = the whole screen is light). */
    public static final float SENKAIMON_WHITEOUT_MAX = 0.94f;
    /** Client: colour of the white-out, the warm white of the gate's light. */
    public static final int SENKAIMON_WHITEOUT_COLOR = 0xFFFBEA;
    /** Ticks an entity stands in a Garganta before it carries them across. */
    public static final int GARGANTA_TRANSITION_TICKS = 15;

    /** Senkaimon: the inside (filled with Shoji Doors) is 2 to 5 wide and 3 to 5 tall. */
    public static final int SENKAIMON_MIN_WIDTH = 2;
    public static final int SENKAIMON_MAX_WIDTH = 5;
    public static final int SENKAIMON_MIN_HEIGHT = 3;
    public static final int SENKAIMON_MAX_HEIGHT = 5;
    /** Spirit Lanterns a Senkaimon needs before it can be lit. */
    public static final int SENKAIMON_LANTERNS = 2;
    /** How far (in blocks, any direction) a Spirit Lantern may stand from the gate's frame and still count. */
    public static final int SENKAIMON_LANTERN_RANGE = 3;
    /** Light level of a Spirit Lantern. */
    public static final int SPIRIT_LANTERN_LIGHT = 14;
    /** Light level of an open Senkaimon. */
    public static final int SENKAIMON_PORTAL_LIGHT = 15;
    /** Light level of a gate cell whose door has slid half way. */
    public static final int SENKAIMON_HALF_LIGHT = 9;

    /** A Garganta opened with a shard stays open this long: 20 seconds. */
    public static final int SHARD_RIFT_TICKS = 20 * 20;
    /** A Garganta left behind by a dying Hollow stays open this long: 30 seconds. */
    public static final int HOLLOW_RIFT_TICKS = 30 * 20;
    /** Chance that an ordinary Hollow (class 1) killed by a player in the Overworld leaves an open Garganta: 5%. */
    public static final float HOLLOW_RIFT_CHANCE = 0.05f;
    /** How far in front of the player a shard tears the rift. */
    public static final int RIFT_DISTANCE = 2;
    /** Rift height in blocks (1 wide). */
    public static final int RIFT_HEIGHT = 3;
    /** How often the server sweeps for expired rifts. */
    public static final int RIFT_SWEEP_INTERVAL = 10;
    /** Ticks a new Garganta hangs in the air as a crack before its teeth start to part. */
    public static final int RIFT_CRACK_TICKS = 6;
    /** Ticks the teeth take to part once they have started (and, at the end, each step of them snapping shut). */
    public static final int RIFT_PART_TICKS = 4;
    /** Light level of a Garganta as a crack, with its teeth parting, and open. */
    public static final int[] RIFT_LIGHT = {2, 4, 6};
    /** How often an open Garganta renews its drift of streaks (one {@code GARGANTA_DRIFT} lasts this long). */
    public static final int RIFT_DRIFT_INTERVAL = 40;
    /** Client: ticks the jaws take to part again once the traveller is through. */
    public static final int GARGANTA_MAW_OPEN_TICKS = 18;
    /** Client: teeth on each side of the screen when a Garganta closes over the traveller. */
    public static final int GARGANTA_MAW_TEETH = 6;
    /** Client: colour of those jaws, the black of the Garganta. */
    public static final int GARGANTA_MAW_COLOR = 0x050308;

    /** How far (horizontally) arrival looks for safe ground before building a platform. */
    public static final int SAFE_SEARCH_RADIUS = 16;
    /**
     * A Garganta arrival this close (horizontally) to Las Noches' footprint is moved out past it. Larger than
     * {@link #SAFE_SEARCH_RADIUS}, so the safe-ground search cannot drift back against the walls.
     */
    public static final int FORTRESS_ARRIVAL_MARGIN = 24;
    /** How far around the arrival point a Senkaimon looks for an existing gate before building one. */
    public static final int GATE_SEARCH_RADIUS = 12;

    // ---- The Dangai (Design/Dimensions.md, "The Dangai") ----
    /** Feet level of the tunnel: the floor block is at FLOOR_Y - 1. Must match worldgen/density_function/dangai/final_density.json. */
    public static final int DANGAI_FLOOR_Y = 64;
    /** Inside height of the tunnel (air from FLOOR_Y to FLOOR_Y + 7). */
    public static final int DANGAI_HEIGHT = 8;
    /** Tunnel inside spans Z = -HALF_WIDTH .. +HALF_WIDTH (9 wide, centred on Z = 0). */
    public static final int DANGAI_HALF_WIDTH = 4;
    /** Distance along X between two crossings' starts, so players never meet another crossing's Kototsu. */
    public static final int DANGAI_CROSSING_SPACING = 4096;
    /** Crossing slots before the X offset wraps back to the first (stays well inside the world border). */
    public static final int DANGAI_CROSSING_SLOTS = 7000;
    /** The exit doorway is this far ahead (+X) of the crossing's start. */
    public static final int DANGAI_EXIT_DISTANCE = 220;
    /** Players who enter the same gate within this many ticks share one crossing: 10 seconds. */
    public static final int DANGAI_SHARE_TICKS = 10 * 20;
    /** Two portal blocks this close (blocks) count as the same gate. */
    public static final int DANGAI_SAME_GATE_RANGE = 6;
    /** The Kototsu appears this long after the crossing starts: 15 seconds. */
    public static final int DANGAI_KOTOTSU_DELAY_TICKS = 15 * 20;
    /** ...this many blocks behind the start (or behind the rearmost player when it is re-spawned). */
    public static final int DANGAI_KOTOTSU_BEHIND = 40;
    /** Entity id of the Kototsu (Creature lane). Skipped silently while it is not registered. */
    public static final String DANGAI_KOTOTSU_ID = "kototsu";
    /** Standing still on the floor longer than this applies the Koryu's slowness: 2 seconds. */
    public static final int DANGAI_STILL_TICKS = 2 * 20;
    /** Horizontal movement per tick below which a player counts as standing still. */
    public static final double DANGAI_STILL_EPSILON = 0.01;
    /** Koryu slowness: Slowness IV (amplifier 3) for 3 seconds. */
    public static final int DANGAI_SLOW_AMPLIFIER = 3;
    public static final int DANGAI_SLOW_TICKS = 3 * 20;
    /** Time outside passes this many times faster than inside, for the leaving message only. */
    public static final int DANGAI_TIME_FACTOR = 2000;
    /** Light level of Koryu (faint glow) and of the exit doorway. */
    public static final int KORYU_LIGHT = 3;
    public static final int DANGAI_EXIT_LIGHT = 15;
    /** How often (ticks) crossings are checked for Kototsu spawning and cleanup. */
    public static final int DANGAI_CHECK_INTERVAL = 10;

    // ---- Kakaku Cannon and the Royal Palace (Design/Dimensions.md, "The Royal Palace") ----
    /** Spirit level needed to hold the cannonball sphere. */
    public static final int CANNON_MIN_LEVEL = 20;
    /** Reiatsu the firer spends. */
    public static final float CANNON_REIATSU_COST = 50f;
    /** Others holding a Reishukaku within this many blocks of the firer ride along. */
    public static final double CANNON_PASSENGER_RANGE = 3.0;
    /** Charge before firing: 3 seconds. */
    public static final int CANNON_CHARGE_TICKS = 3 * 20;
    /** Flight straight up before arriving: 4 seconds. */
    public static final int CANNON_FLIGHT_TICKS = 4 * 20;
    /** Levitation amplifier during the flight (about 1 block per tick upward). */
    public static final int CANNON_FLIGHT_LEVITATION = 19;
    /** Colour of the sphere's glow (VFX and dust), Kukaku's orange-gold. */
    public static final int CANNON_GLOW_COLOR = 0xFFB040;

    /**
     * Palace grid, the rule the World and Structure lanes share: the Royal Palace serving a cannon is centred on the
     * middle of the PALACE_GRID x PALACE_GRID region (aligned to 0) that contains the cannon, i.e.
     * {@code floorDiv(x, 1024) * 1024 + 512} (same for Z). Arrivals stand with their feet at Y = PALACE_LANDING_Y, so the
     * landing disc's floor blocks must be at Y = PALACE_LANDING_Y - 1 (261) at that X/Z.
     */
    public static final int PALACE_GRID = 1024;
    public static final int PALACE_LANDING_Y = 262;
    /** Side of the stand-in landing platform built when the palace has not been generated yet. */
    public static final int PALACE_PLATFORM_SIZE = 9;
    /** Below this Y (and not standing on anything) a palace visitor has stepped off the discs. */
    public static final int PALACE_FALL_Y = 255;
    /** Lowest Y of the palace band (Y 230 to 320). */
    public static final int PALACE_BAND_MIN_Y = 230;
    /** A visitor who steps off is moved to land within this many blocks of the cannon that fired them. */
    public static final int PALACE_FALL_LAND_RADIUS = 24;
    /** Slow Falling applied (and refreshed) while falling from the palace. */
    public static final int PALACE_SLOW_FALL_TICKS = 100;

    /** White Bone Hell spring: heals this much every HEAL_INTERVAL ticks (2 per second), clears harmful effects. */
    public static final float SPRING_HEAL = 2f;
    public static final int SPRING_HEAL_INTERVAL = 20;
    public static final int SPRING_LIGHT = 10;
    /** The potion a glass bottle fills with at the spring (registered by the Combat lane; looked up by id). */
    public static final String SPRING_WATER_POTION = "spring_water";
    /**
     * How the spring looks and sounds (client only). The game calls animateTick on a given block only about once every
     * two to three seconds, so each call draws a small burst rather than a single wisp; "one in N" is per call.
     */
    public static final int SPRING_STEAM_COLUMN_ONE_IN = 2;
    public static final int SPRING_MIST_PUFFS = 2;
    public static final int SPRING_BUBBLE_ONE_IN = 2;
    public static final int SPRING_SOUND_ONE_IN = 40;
    public static final float SPRING_SOUND_VOLUME = 0.25f;

    // ---- Hueco Mundo, the land itself (Design/Expansion.md 21.1) ----
    /** Reishi-dense air: Reiatsu regenerates 50% faster in Hueco Mundo. */
    public static final float HUECO_REIATSU_REGEN_MULTIPLIER = 1.5f;
    /** Reishi-dense air: Quincy techniques cost 20% less in Hueco Mundo. */
    public static final float HUECO_QUINCY_COST_MULTIPLIER = 0.8f;
    /** The hunting ground: spirit XP from Hollow kills is x1.25 in Hueco Mundo. */
    public static final float HUECO_HOLLOW_XP_MULTIPLIER = 1.25f;
    /** Light level of a Menos Ember knot. */
    public static final int MENOS_EMBER_LIGHT = 12;
    /** Light level of a Reishi Geode crystal node. */
    public static final int REISHI_GEODE_LIGHT = 7;
    /**
     * Menos Forest trunks (worldgen/feature/menos_trunk.json holds the shape numbers, these are the hard limits):
     * a trunk taller than this is not placed (the ceiling was not found).
     */
    public static final int MENOS_TRUNK_MAX_HEIGHT = 160;
    /** Moon Lily: one random tick in this many grows it a stage (3 stages: bulb, bud, bloom). */
    public static final int MOON_LILY_GROW_ONE_IN = 6;
    /** Quartz Sap: a tapped trunk block refills on one random tick in this many (about 15 minutes at default tick speed). */
    public static final int QUARTZ_SAP_REGROW_ONE_IN = 13;
    /** Drinking Quartz Sap: Night Vision for 3 minutes. */
    public static final int QUARTZ_SAP_NIGHT_VISION_TICKS = 3 * 60 * 20;

    // ---- The Hollow tide (Design/Expansion.md 21.2) ----
    /** A tide comes every third Hueco Mundo night-cycle. Hueco Mundo's time is fixed, so a cycle is 24000 ticks of game time. */
    public static final long TIDE_PERIOD_TICKS = 3L * 24000L;
    /** A tide lasts 5 minutes: the last TIDE_LENGTH_TICKS of each period. */
    public static final long TIDE_LENGTH_TICKS = 5L * 60L * 20L;
    /** A player must be in Hueco Mundo this soon after the tide starts to count as there for the whole tide. */
    public static final int TIDE_JOIN_GRACE_TICKS = 2 * 20;
    /** Spawning during a tide: every this many ticks, each player in Hueco Mundo may get one extra pack. */
    public static final int TIDE_PACK_INTERVAL_TICKS = 10 * 20;
    /** Chance per interval that the pack actually comes (with natural spawning this roughly triples the rate). */
    public static final float TIDE_PACK_CHANCE = 0.5f;
    /** A pack: one Adjuchas leader plus this many class 1 or class 2 Hollows. */
    public static final int TIDE_PACK_MIN_FOLLOWERS = 2;
    public static final int TIDE_PACK_MAX_FOLLOWERS = 4;
    /** Chance that a follower is a class 2 (Gillian) instead of an ordinary Hollow. */
    public static final float TIDE_GILLIAN_CHANCE = 0.15f;
    /** Packs appear this far (horizontally) from the player. */
    public static final int TIDE_PACK_MIN_DISTANCE = 24;
    public static final int TIDE_PACK_MAX_DISTANCE = 40;
    /** No new pack while this many Hollows are already within TIDE_CROWD_RANGE of the player. */
    public static final int TIDE_CROWD_CAP = 18;
    public static final double TIDE_CROWD_RANGE = 64.0;
    /** "Above ground": the player's feet are at most this far below the surface height at their X/Z. */
    public static final int TIDE_SURFACE_TOLERANCE = 3;
    /** Quest tick for surviving a whole tide above ground: QuestEvent.ABILITY with this target. */
    public static final String TIDE_QUEST_TARGET = "survived_tide";
    /** Red moon: how far the fog colour is pulled toward TIDE_FOG_COLOR during a tide (0..1), and the fade in/out time. */
    public static final float TIDE_FOG_BLEND = 0.45f;
    public static final int TIDE_FOG_COLOR = 0x8A1A14;
    public static final int TIDE_FOG_FADE_TICKS = 100;

    /** The palace centre of the grid region containing {@code x} (see PALACE_GRID). */
    public static int palaceCentre(int coordinate) {
        return Math.floorDiv(coordinate, PALACE_GRID) * PALACE_GRID + PALACE_GRID / 2;
    }

    // ------------------------------------------------------------------ ores (Design/Expansion.md 23.2)
    // Vein sizes, counts and heights are worldgen data written by tools/world_data.py (ORES there); these are the blocks.
    /** Reishi ore glows faintly; its XP when mined without Silk Touch. */
    public static final int REISHI_ORE_LIGHT = 3;
    public static final int REISHI_ORE_XP_MIN = 2;
    public static final int REISHI_ORE_XP_MAX = 5;
    public static final int SEKKISEKI_ORE_XP_MIN = 1;
    public static final int SEKKISEKI_ORE_XP_MAX = 3;
    /** Sekkiseki ore resists blasts like the stone itself, a little less. */
    public static final float SEKKISEKI_ORE_BLAST_RESISTANCE = 600f;
    public static final int NEGACION_ORE_LIGHT = 5;
    public static final int NEGACION_ORE_XP_MIN = 3;
    public static final int NEGACION_ORE_XP_MAX = 7;
    public static final int NEGACION_BLOCK_LIGHT = 8;
    public static final int NEGACION_LAMP_LIGHT = 15;
    public static final int REISHI_BLOCK_LIGHT = 6;

    private WorldRules() {
    }
}
