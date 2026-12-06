package com.bleachmod.structure;

import java.util.List;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;

/**
 * The generated places of Design/Structures.md, with the numbers that shape where they may stand. Rarity lives
 * in the structure_set files (spacing / separation), loot in loot_table/chests, so pack makers can retune both.
 */
enum Site {
    //               id                      how it is placed     reach  below  above  steep
    URAHARA_SHOP("urahara_shop", Placement.SURFACE, 16, 24, 17, 5),
    HOLLOW_DEN("hollow_den", Placement.DEN, 26, 8, 24, 0),
    ACADEMY_DOJO("academy_dojo", Placement.SURFACE, 16, 14, 20, 5),
    SENKAIMON_SHRINE("senkaimon_shrine", Placement.SURFACE, 13, 14, 14, 6),
    LAS_NOCHES_OUTPOST("las_noches_outpost", Placement.SURFACE, 18, 12, 14, 8),
    MENOS_PIT("menos_pit", Placement.CAVERN, 20, 14, 22, 0),
    // the Overworld places where a Human finds a first Asauchi or another path (Design/Structures.md, "More Overworld")
    ROADSIDE_SHRINE("roadside_shrine", Placement.SURFACE, 6, 7, 8, 3),
    TORII_SHRINE("torii_shrine", Placement.SURFACE, 17, 12, 18, 8),
    SOUL_BURIAL_GROUND("soul_burial_ground", Placement.SURFACE, 13, 14, 10, 4),
    ABANDONED_CLINIC("abandoned_clinic", Placement.SURFACE, 10, 8, 18, 4),
    VISORED_WAREHOUSE("visored_warehouse", Placement.SURFACE, 23, 30, 16, 5),
    QUINCY_RUINS("quincy_ruins", Placement.SURFACE, 19, 9, 10, 6),
    XCUTION_HIDEOUT("xcution_hideout", Placement.SURFACE, 13, 16, 8, 4),
    // Soul Society landmarks (Design/Structures.md, Factions.md "Seireitei", Dimensions.md "The Royal Palace")
    RUKONGAI_VILLAGE("rukongai_village", Placement.SURFACE, 27, 10, 14, 6),
    SEIREITEI("seireitei", Placement.LEVELLED, 124, 26, 64, 0),
    SHIBA_HOUSE("shiba_house", Placement.SURFACE, 21, 12, 34, 8),
    ROYAL_PALACE("royal_palace", Placement.PALACE, 123, 60, 57, 0),
    // Hueco Mundo: the fortress of the Espada (Design/Factions.md, "Las Noches")
    LAS_NOCHES("las_noches", Placement.LEVELLED, 100, 26, 74, 0),
    // Hueco Mundo, Design/Expansion.md 21.2: the Proving Pit, the three Privaron towers, the lost expedition camps
    PROVING_PIT("proving_pit", Placement.SURFACE, 21, 13, 14, 8),
    PRIVARON_TOWER_DORDONI("privaron_tower_dordoni", Placement.SURFACE, 25, 6, 40, 10),
    PRIVARON_TOWER_CIRUCCI("privaron_tower_cirucci", Placement.SURFACE, 15, 6, 54, 10),
    PRIVARON_TOWER_GANTENBAINNE("privaron_tower_gantenbainne", Placement.SURFACE, 16, 6, 36, 10),
    LOST_EXPEDITION_CAMP("lost_expedition_camp", Placement.SURFACE, 14, 5, 8, 6),
    // Overworld: where a Menos Grande came through (Design/Structures.md, "Menos Rift")
    MENOS_RIFT("menos_rift", Placement.SURFACE, 16, 10, 22, 6);

    enum Placement {
        /** On the ground at the centre; refused on water or on ground steeper than {@code steep}. */
        SURFACE,
        /** A pocket dug {@link #DEN_DEPTH} below dry ground, with a tunnel up to the surface. */
        DEN,
        /** On the floor of a cavern well under the surface; one is dug if the column has none. */
        CAVERN,
        /** On the mean ground height around the centre, never refused: a city that must always stand. */
        LEVELLED,
        /**
         * In the sky over the centre of a {@link #PALACE_GRID} region, landing floor at {@link #PALACE_FLOOR_Y}; only the
         * chunk whose corner lies {@link #PALACE_START_DZ} blocks south (+z) of that centre may start one (the structure
         * set offers a candidate every 4 chunks).
         */
        PALACE
    }

    /**
     * Must match the World lane's WorldRules.PALACE_GRID: the palace hangs over the centre of a 1024 x 1024 region. Since
     * 2026-12-05 only the region at the origin has one ({@link UniqueSites#PALACE_LANDING}).
     */
    static final int PALACE_GRID = 1024;
    /** Must match WorldRules.PALACE_LANDING_Y - 1: the landing disc's floor blocks. */
    static final int PALACE_FLOOR_Y = 261;
    /**
     * How far behind the landing (+z) the palace's start chunk lies. A structure's blocks are only written within 8
     * chunks of its start chunk (ChunkGenerator.createReferences), -128..+143 blocks from a chunk-corner start; the
     * palace reaches z -12..179 from the landing, so it starts 64 blocks further in (-64..+207). The site's local
     * (0, 0, 0) stays the landing floor. A multiple of 64: the structure set's grid is 4 chunks.
     */
    static final int PALACE_START_DZ = 64;

    /** One district of a site: a box in the site's local frame, built by its own piece. */
    record Part(int x1, int y1, int z1, int x2, int y2, int z2) {
    }

    /** Does the site take a random rotation? Seireitei keeps its gate on the west, Las Noches on the north; the palace keeps its plan. */
    boolean turns() {
        return this != SEIREITEI && this != ROYAL_PALACE && this != LAS_NOCHES && this != PROVING_PIT;
    }

    /** Is this a Privaron tower, kept {@link #PRIVARON_FORTRESS_GAP} chunks from the origin fortress? */
    boolean privaron() {
        return this == PRIVARON_TOWER_DORDONI || this == PRIVARON_TOWER_CIRUCCI || this == PRIVARON_TOWER_GANTENBAINNE;
    }

    /**
     * Least distance in chunks (square) from a Privaron tower to the origin Las Noches. The origin set (spacing 4096,
     * separation 4095) always starts the fortress in chunk (0, 0) of its 4096-chunk region; an exclusion zone stops at
     * 16 chunks (the codec's limit) and the set's one zone now keeps it off the Proving Pits, so the gap is checked in
     * {@link SiteStructure}.
     */
    static final int PRIVARON_FORTRESS_GAP = 20;
    static final int ORIGIN_REGION = 4096;
    /**
     * Least distance in chunks (square) from the Las Noches outpost and the Proving Pit to the origin Las Noches. Their
     * structure sets spend their one exclusion zone on keeping apart from each other (Design/Structures.md, "Spacing"),
     * so the old 9-chunk origin zone is checked here instead.
     */
    static final int HUECO_FORTRESS_GAP = 9;

    /** Chunks this site keeps from the origin Las Noches (0 when it has no such rule). */
    int originGap() {
        return switch (this) {
            case PRIVARON_TOWER_DORDONI, PRIVARON_TOWER_CIRUCCI, PRIVARON_TOWER_GANTENBAINNE -> PRIVARON_FORTRESS_GAP;
            case LAS_NOCHES_OUTPOST, PROVING_PIT -> HUECO_FORTRESS_GAP;
            default -> 0;
        };
    }

    /** The districts of the site, one piece each; a small site is one square part of its reach. */
    List<Part> parts() {
        return switch (this) {
            case SEIREITEI -> SeireiteiLayouts.SEIREITEI_PARTS;
            case ROYAL_PALACE -> PalaceLayouts.PARTS;
            case LAS_NOCHES -> LasNochesLayouts.PARTS;
            default -> List.of(new Part(-reach, -below, -reach, reach, above, reach));
        };
    }

    /** How far below the ground the floor of a Hollow den lies. */
    static final int DEN_DEPTH = 9;
    /** Least rock left over the top of the Menos pit cavern. */
    static final int CAVERN_COVER = 6;
    /** Height of the Menos pit cavern over its floor (Gillians stand 12 blocks tall). */
    static final int CAVERN_HEIGHT = 17;

    /** Ordinary Hollows that guard a den (Design/HollowRoster.md, Hollow tier; Grand Fisher is left out as too rare). */
    static final List<String> ORDINARY_HOLLOWS = List.of("bleachmod:fishbone_d", "bleachmod:hexapodus", "bleachmod:acidwire",
            "bleachmod:shrieker");
    static final List<String> ADJUCHAS = List.of("bleachmod:adjuchas_grimmjow", "bleachmod:adjuchas_shawlong",
            "bleachmod:adjuchas_yylfordt", "bleachmod:adjuchas_apacci", "bleachmod:adjuchas_sung_sun");
    static final List<String> GILLIAN = List.of("bleachmod:gillian");
    /** The wandering Plus soul of the Overworld shrines and graveyards. */
    static final List<String> PLUS = List.of("bleachmod:plus");
    static final List<String> SOUL_REAPERS = List.of("bleachmod:soul_reaper");
    static final List<String> JIDANBO = List.of("bleachmod:jidanbo");
    /** The shopkeeper behind the Urahara Shop counter (Design/Expansion.md, section 5). */
    static final String URAHARA = "bleachmod:urahara";
    /** Fish for the Xcution tank. */
    static final List<String> TANK_FISH = List.of("minecraft:tropical_fish");
    /** The Rukongai stall keeper (Design/Expansion.md 21). */
    static final String RUKONGAI_MERCHANT = "bleachmod:rukongai_merchant";
    /** The Arrancar grunt (NpcKind.ARRANCAR): Las Noches, and one holding each outpost's chamber. */
    static final List<String> ARRANCAR = List.of("bleachmod:arrancar");
    /**
     * People added 2026-12-05 to sites that had none (owner: "NPCs in structures that have none"): Soul Reapers keep
     * within POST_RADIUS of their post (Senkaimon shrine gate guards, the Academy dojo's instructor and student), the
     * outpost's Arrancar within OUTPOST_RADIUS of its chamber, Plus souls within LINGER_RADIUS of their spot (the Shiba
     * House's two servants, the abandoned clinic's waiting ghost, there CLINIC_GHOST_CHANCE of the time).
     */
    static final int POST_RADIUS = 6, OUTPOST_RADIUS = 10, LINGER_RADIUS = 5;
    static final float CLINIC_GHOST_CHANCE = 0.5F;
    /**
     * The people made for the sites that still had nobody (Entity lane's FolkEntity, 2026-12-05): one each, always there,
     * drawn after everything else in the layout. Spots are local (x, y, z); each keeps within its radius (these match
     * NpcKind's *_HOME, which a spawn-egg copy uses).
     */
    static final List<String> SHINJI = List.of("bleachmod:visored_shinji"), GINJO = List.of("bleachmod:xcution_ginjo"),
            QUINCY = List.of("bleachmod:quincy_wanderer"), PIT_MASTER = List.of("bleachmod:pit_master"),
            KUKAKU = List.of("bleachmod:kukaku_shiba"), DOCTOR = List.of("bleachmod:clinic_doctor");
    /** Shinji on the training cavern's floor by the camp and its dummy (cavern floor y -26). */
    static final int[] SHINJI_SPOT = {10, -25, -10};
    /** Ginjo in the lounge beside the sofa pit (lounge floor y -12). */
    static final int[] GINJO_SPOT = {9, -11, 3};
    /** The Quincy in the courtyard, a few steps behind the soul-silver heart of the cross. */
    static final int[] QUINCY_SPOT = {0, 1, 3};
    /** The pit master on the top tier at the south side, looking down at the gong. */
    static final int[] PIT_MASTER_SPOT = {3, 1, 15};
    /** Kukaku in the cellar firing chamber, beside the cannon (out of its 3-block firing ring). */
    static final int[] KUKAKU_SPOT = {-3, -7, 10};
    /** The doctor in the examination room. */
    static final int[] DOCTOR_SPOT = {1, 1, 3};
    static final int SHINJI_RADIUS = 14, GINJO_RADIUS = 8, QUINCY_RADIUS = 10, PIT_MASTER_RADIUS = 6, KUKAKU_RADIUS = 4, DOCTOR_RADIUS = 4;

    static final Codec<Site> CODEC = Codec.STRING.comapFlatMap(s -> {
        Site site = byId(s);
        return site == null ? DataResult.error(() -> "unknown bleachmod site " + s) : DataResult.success(site);
    }, s -> s.id);

    final String id;
    final Placement placement;
    /** Half width of the piece's square box: every block the layout touches lies within it. */
    final int reach;
    /** Blocks the box reaches under the centre. */
    final int below;
    /** Blocks the box reaches over the centre. */
    final int above;
    /** Largest height difference of the ground sampled under a surface site. */
    final int steep;

    Site(String id, Placement placement, int reach, int below, int above, int steep) {
        this.id = id;
        this.placement = placement;
        this.reach = reach;
        this.below = below;
        this.above = above;
        this.steep = steep;
    }

    static Site byId(String id) {
        for (Site s : values()) if (s.id.equals(id)) return s;
        return null;
    }
}
