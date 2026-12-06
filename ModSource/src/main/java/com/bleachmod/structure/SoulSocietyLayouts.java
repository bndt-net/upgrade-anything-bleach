package com.bleachmod.structure;

import static com.bleachmod.structure.OverworldLayouts.line;
import static com.bleachmod.structure.OverworldLayouts.pick;
import static com.bleachmod.structure.OverworldLayouts.s;
import static net.minecraft.core.Direction.EAST;
import static net.minecraft.core.Direction.NORTH;
import static net.minecraft.core.Direction.SOUTH;
import static net.minecraft.core.Direction.WEST;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Soul Society sites of Design/Structures.md other than Seireitei ({@link SeireiteiLayouts}) and the Royal Palace
 * ({@link PalaceLayouts}): the Shin'o Academy dojo, the Senkaimon shrine, the Rukongai village and the Shiba House with
 * its cannon. Local frames as in {@link Layouts}. The mod's own building set is the main material everywhere: white
 * Seireitei wall and floor, orange or blue kawara, pine, rukon and engawa boards, shoji, tatami, paper and stone
 * lanterns; vanilla blocks are filler and detail.
 */
final class SoulSocietyLayouts {
    private SoulSocietyLayouts() {
    }

    private static final Direction.Axis Y = Direction.Axis.Y;

    // ================================================================ Shin'o Academy dojo

    /** Middle line of the dojo's compound wall (its cap reaches one further: Site reach). */
    static final int DOJO_WALL = 15;
    static final int DOJO_WALL_H = 5;
    /** The training hall's post rectangle, floor and beam course. */
    static final int DOJO_X = 8, DOJO_Z1 = -2, DOJO_Z2 = 9, DOJO_FLOOR = 2, DOJO_TOP = 8;

    /**
     * The Shin'o Academy training hall inside its own white-walled compound: a roofed gate, a paved walk between stone
     * lanterns across a raked-gravel yard, the hall on a pale stone plinth (dark posts proud of white walls, shoji in
     * every bay, an engawa all round under a wide orange hip roof). Inside, polished boards, four practice dummies, sword
     * stands down both walls, meditation mats and the kamiza dais with the Academy chest. In the yard, makiwara posts, a
     * rest pavilion with a tea set, a water basin and a black pine.
     */
    static void academyDojo(Builder b) {
        int r = DOJO_WALL;
        int x1 = -DOJO_X, x2 = DOJO_X, z1 = DOJO_Z1, z2 = DOJO_Z2, fy = DOJO_FLOOR, top = DOJO_TOP;
        BlockState floor = SiteBlocks.ishidatami();
        BlockState gravel = s(Blocks.GRAVEL);
        Detail.terrace(b, -r, -r, r, r, 12, SiteBlocks.riverStone(), SiteBlocks.riverStone());

        // the yard: raked gravel, a paved walk to the steps, moss and soul grass in the corners
        b.columns(-r + 1, -r + 1, r - 1, r - 1, (x, z) -> {
            boolean walk = Math.abs(x) <= 1 && z < z1;
            boolean edge = Math.abs(x) >= r - 2 || z >= r - 2;
            b.set(x, 0, z, walk ? floor : edge ? pick(b, x, 0, z, 0.5, SiteBlocks.soulGrass(), 0.2, s(Blocks.MOSS_BLOCK), gravel)
                    : pick(b, x, 0, z, 0.08, floor, 0, gravel, gravel));
        });
        SoulDetail.seireiteiWall(b, -r, -r, r, r, DOJO_WALL_H, 0);
        SoulDetail.roofedGate(b, -r, 2, DOJO_WALL_H);
        b.fill(-1, 0, -r - 1, 1, 0, -r + 1, floor);

        // the hall on its plinth
        b.fill(x1 - 2, 1, z1 - 2, x2 + 2, fy - 1, z2 + 2, SiteBlocks.riverStone());
        SoulDetail.hall(b, x1, z1, x2, z2, fy, top, 2, 4, Detail.engawa());
        SoulDetail.shojiBand(b, x1, z1, x2, z2, 4, fy + 2, fy + 3);
        SoulDetail.doorway(b, 0, 1, z1, fy + 1, fy + 3);
        SoulDetail.steps(b, -2, 2, z1 - 3, fy, SiteBlocks.ishidatamiStairs(), SiteBlocks.riverStone());
        b.set(-2, top - 1, z1 - 1, Detail.paperLantern(true));
        b.set(2, top - 1, z1 - 1, Detail.paperLantern(true));
        b.set(-2, top, z1 - 1, Detail.pinePlanks());
        b.set(2, top, z1 - 1, Detail.pinePlanks());
        // a name board over the door
        b.fill(-2, top - 1, z1, 2, top - 1, z1, Detail.pinePlanks());
        b.fill(-1, top - 1, z1 - 1, 1, top - 1, z1 - 1, SiteBlocks.shutter(Detail.pineTrapdoor(), NORTH));

        // inside: the kamiza dais at the back with the chest, sword stands, mats, lanterns hung from the beams
        int ix1 = x1 + 2, ix2 = x2 - 2, iz2 = z2 - 2;
        b.fill(-4, fy + 1, iz2 - 1, 4, fy + 1, iz2, SiteBlocks.slab(Detail.pineSlab(), false));
        b.chest(0, fy + 1, iz2, NORTH, "academy_dojo");
        b.set(-3, fy + 1, iz2, Detail.bonsai());
        b.set(3, fy + 1, iz2, SoulDetail.teapot(NORTH));
        b.set(4, fy + 1, iz2, SiteBlocks.taikoDrum(NORTH));
        b.fill(-2, fy + 2, z2 - 1, 2, fy + 4, z2 - 1, Detail.pinePlanks());
        b.fill(-1, fy + 3, z2 - 1, 1, fy + 3, z2 - 1, SiteBlocks.mc("black_wool"));
        for (int x : new int[] {ix1, ix2}) {
            Direction in = x < 0 ? EAST : WEST;
            for (int z = z1 + 2; z <= z2 - 4; z += 2) b.set(x, fy + 1, z, SiteBlocks.swordRack(in));
            b.fill(x, fy + 3, z1 + 2, x, fy + 3, z2 - 4, SiteBlocks.slab(Detail.pineSlab(), true));
            b.set(x, fy + 4, z1 + 2, SoulDetail.lamp());
            b.set(x, fy + 4, z2 - 4, SoulDetail.lamp());
        }
        for (int x = -4; x <= 4; x += 4)
            for (int z = z1 + 3; z <= z2 - 2; z += 4) b.set(x, top, z, Detail.paperLantern(true));
        for (int x : new int[] {-5, -2, 2, 5}) b.dummy(x, fy + 1, 2, NORTH);
        for (int x : new int[] {-4, -1, 1, 4}) b.set(x, fy + 1, 5, SoulDetail.mat());

        // the yard: stone lanterns along the walk, makiwara posts, a rest pavilion, the basin, a black pine
        for (int z : new int[] {-12, -8}) {
            SoulDetail.tallToro(b, -3, 1, z);
            SoulDetail.tallToro(b, 3, 1, z);
        }
        for (int z = -12; z <= -6; z += 2) SoulDetail.makiwara(b, 10, z);
        SoulDetail.makiwara(b, 12, -9);
        SoulDetail.azumaya(b, -11, -10, 0);
        b.set(-11, 1, -10, SoulDetail.teapot(SOUTH));
        b.set(-10, 1, -10, SoulDetail.teaCup());
        SoulDetail.tsukubai(b, -12, -5);
        Detail.blackPine(b, -12, 12, 6, 1);
        SoulDetail.mapleTree(b, 12, 12, 6);
        Detail.toro(b, -10, 1, 13);
        Detail.toro(b, 10, 1, 13);
        b.set(11, 1, 4, SoulDetail.dryingRack(WEST));
        b.set(12, 1, 4, s(Blocks.HAY_BLOCK));
        b.set(13, 1, 4, SoulDetail.dryingRack(WEST));
        Detail.garden(b, -r + 1, -r + 1, r - 1, r - 1, 0.18, 21, s(Blocks.SHORT_GRASS), s(Blocks.FERN), SiteBlocks.mc("pink_petals"));

        // people (drawn last so the numbers above stay as they were): an instructor before the dummies, a student at the makiwara
        b.guardHome(0, fy + 1, 3, Site.SOUL_REAPERS, true, 0, fy + 1, 3, Site.POST_RADIUS);
        b.guardHome(8, 1, -9, Site.SOUL_REAPERS, true, 8, 1, -9, Site.POST_RADIUS);
    }

    // ================================================================ Senkaimon shrine

    /** Half width and depth of the shrine terrace and the height of its low walls. */
    static final int GATE_TERRACE = 9, GATE_WALL_H = 3;

    /**
     * A walled stone terrace with the Senkaimon in its middle. The gate itself (threshold, pillars, lintel, Shoji Doors,
     * the two Spirit Lanterns and the dark crossbeam over it) is laid exactly as before, block for block; round it the
     * shrine: a small orange roof over the crossbeam, a two-step platform of Seireitei floor, a white wall with an orange
     * cap on three sides, tall stone lanterns, a small hokora behind the gate holding the offering chest, black pines in
     * the back corners and a gravel approach with stone steps. No Sekkiseki: it would seal the gate's user.
     */
    static void senkaimonShrine(Builder b) {
        int t = GATE_TERRACE;
        BlockState floor = SiteBlocks.ishidatami();
        BlockState stone = SiteBlocks.riverStone();
        BlockState frame = SiteBlocks.senkaimonFrame();
        Detail.terrace(b, -t, -t - 3, t, t, 12, stone, stone);

        // the courtyard: gravel raked round a paved platform, moss at the edges
        b.columns(-t, -t - 3, t, t, (x, z) -> b.set(x, 0, z, Math.abs(x) >= t - 1 || z >= t - 1
                ? pick(b, x, 0, z, 0.4, s(Blocks.MOSS_BLOCK), 0.3, SiteBlocks.soulGrass(), s(Blocks.GRAVEL)) : s(Blocks.GRAVEL)));
        b.fill(-1, 0, -t - 3, 1, 0, -6, floor);
        // the platform: a pine-edged course, then the floor the gate stands on, steps at the front
        b.fill(-6, 0, -5, 6, 0, 6, stone);
        b.fill(-5, 1, -4, 5, 1, 5, floor);
        BlockState rim = SiteBlocks.slab(Detail.pineSlab(), false);
        b.fill(-6, 1, -5, 6, 1, -5, rim);
        b.fill(-6, 1, -4, -6, 1, 6, rim);
        b.fill(6, 1, -4, 6, 1, 6, rim);
        b.fill(-5, 1, 6, 5, 1, 6, rim);
        b.fill(-1, 1, -5, 1, 1, -5, SiteBlocks.stair(Detail.pineStairs(), SOUTH, false));

        // the gate, exactly as it was (World lane's SenkaimonShape): threshold row y 2, pillars x -2 and x 1 for y 3..5,
        // lintel row y 6, a 2 x 3 inside of closed Shoji Doors, and two Spirit Lanterns within reach. The gate plane runs
        // along local x; Builder.set turns the doors' axis and the lintel's facing with the building.
        int fz = 1;
        b.fill(-2, 2, fz, 1, 2, fz, SiteBlocks.senkaimonThreshold());
        b.pillar(-2, fz, 3, 5, frame);
        b.pillar(1, fz, 3, 5, frame);
        b.fill(-2, 6, fz, 1, 6, fz, SiteBlocks.senkaimonLintel(NORTH));
        b.fill(-1, 3, fz, 0, 5, fz, SiteBlocks.shojiDoor(Direction.Axis.X));
        b.set(-3, 2, 0, SiteBlocks.spiritLantern());
        b.set(2, 2, 0, SiteBlocks.spiritLantern());
        b.fill(-4, 7, fz, 3, 7, fz, Blocks.DARK_OAK_PLANKS.defaultBlockState());
        b.set(-4, 7, fz, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, EAST, true));
        b.set(3, 7, fz, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, WEST, true));
        b.fill(-3, 8, fz, 2, 8, fz, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));

        // a little tiled roof riding on the crossbeam, its ends kicked up past the beam
        Block tiles = Detail.orangeKawaraStairs();
        b.fill(-4, 9, fz - 1, 3, 9, fz - 1, SiteBlocks.stair(tiles, SOUTH, false));
        b.fill(-4, 9, fz + 1, 3, 9, fz + 1, SiteBlocks.stair(tiles, NORTH, false));
        b.fill(-4, 9, fz, 3, 9, fz, Detail.orangeKawara());
        b.fill(-4, 10, fz, 3, 10, fz, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        b.set(-5, 10, fz, SiteBlocks.stair(tiles, WEST, false));
        b.set(4, 10, fz, SiteBlocks.stair(tiles, EAST, false));
        for (int x : new int[] {-5, 4}) {
            b.set(x, 9, fz - 1, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
            b.set(x, 9, fz + 1, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        }

        // tall stone lanterns before the gate and at the foot of the steps
        for (int x : new int[] {-5, 4}) SoulDetail.tallToro(b, x, 2, -2);
        for (int x : new int[] {-3, 3}) SoulDetail.tallToro(b, x, 1, -8);

        // the hokora behind the gate: a stone plinth, a dark wooden body, an orange roof; the offerings and the chest
        b.fill(-3, 2, 4, 1, 2, 5, Detail.pinePlanks());
        b.set(-3, 2, 4, SoulDetail.teaCup());
        b.set(1, 2, 4, SiteBlocks.incenseBurner(NORTH));
        b.chest(-1, 2, 4, NORTH, "senkaimon_shrine");
        b.fill(-2, 2, 5, 0, 3, 5, Detail.pinePlanks());
        b.set(-1, 3, 5, SiteBlocks.shutter(Detail.pineTrapdoor(), NORTH));
        OverworldLayouts.gableMini(b, -4, 2, 3, 6, 4, tiles, Detail.orangeKawara(), Detail.orangeKawaraSlab());
        b.fill(-3, 4, 4, 1, 4, 5, Detail.pinePlanks());

        // the low white wall on three sides with an orange tiled cap, black pines in the back corners
        SoulDetail.seireiteiWall(b, -t + 1, t - 1, t - 1, t - 1, GATE_WALL_H, 0);
        SoulDetail.seireiteiWall(b, -t + 1, -t + 4, -t + 1, t - 1, GATE_WALL_H, 0);
        SoulDetail.seireiteiWall(b, t - 1, -t + 4, t - 1, t - 1, GATE_WALL_H, 0);
        Detail.blackPine(b, -6, 7, 5, 1);
        SoulDetail.cedarTree(b, 6, 7, 14);
        SoulDetail.tsukubai(b, 5, -3);
        Detail.garden(b, -t, -t - 3, t, t, 0.2, 31, s(Blocks.SHORT_GRASS), s(Blocks.FERN));

        // two Soul Reapers guard the gate, one either side of the platform's front (drawn last)
        b.guardHome(-3, 2, -3, Site.SOUL_REAPERS, true, -3, 2, -3, Site.POST_RADIUS);
        b.guardHome(2, 2, -3, Site.SOUL_REAPERS, true, 2, 2, -3, Site.POST_RADIUS);
    }

    // ================================================================ Rukongai village

    /** House slots round the well: x, z and the turn that points the house's door at the well. */
    private static final int[][] SLOTS = {{0, -15, 2}, {15, 0, 3}, {0, 15, 0}, {-15, 0, 1}, {-12, -12, 2}, {12, -12, 2},
            {12, 12, 0}, {-12, 12, 0}};
    private static final Rotation[] TURNS = {Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180, Rotation.COUNTERCLOCKWISE_90};

    /**
     * A poor Rukongai hamlet: 4-8 small plank huts (thatched, the better ones under blue kawara) round a roofed well,
     * dirt paths to each door, paper lanterns on posts, two plots of rice, daikon, azuki or soybeans; a few Plus souls
     * live here. A chest in every second house.
     */
    static void rukongaiVillage(Builder b) {
        int r = VILLAGE_R;
        Detail.terrace(b, -r, -r, r, r, 8, SiteBlocks.soulDirt(), SiteBlocks.riverStone());
        BlockState grass = SiteBlocks.soulGrass();
        BlockState dirt = SiteBlocks.soulDirt();
        b.columns(-r, -r, r, r, (x, z) -> b.set(x, 0, z, pick(b, x, 0, z, 0.15, dirt, 0.1, s(Blocks.COARSE_DIRT), grass)));

        // which houses stand, in a shuffled order every chunk agrees on
        int n = 4 + b.random.nextInt(5);
        int[] order = {0, 1, 2, 3, 4, 5, 6, 7};
        for (int i = order.length - 1; i > 0; i--) {
            int j = b.random.nextInt(i + 1);
            int t = order[i];
            order[i] = order[j];
            order[j] = t;
        }
        // paths first, so the houses stand on them
        BlockState path = s(Blocks.DIRT_PATH);
        BlockState worn = dirt;
        for (int k = 0; k < n; k++) {
            int[] sl = SLOTS[order[k]];
            line(b, 0, 0, sl[0] * 0.8, sl[1] * 0.8, 0, path);
            line(b, 1, 0, sl[0] * 0.8 + 1, sl[1] * 0.8, 0, b.chance(sl[0], 5, sl[1], 0.5) ? worn : path);
        }
        line(b, 0, -3, 0, -r, 0, path);
        line(b, -1, -3, -1, -r, 0, worn);
        b.columns(-4, -4, 4, 4, (x, z) -> {
            if (x * x + z * z <= 17) b.set(x, 0, z, pick(b, x, 0, z, 0.6, path, 0.25, worn, s(Blocks.GRAVEL)));
        });

        // the well, roofed in thatch, in the middle of the trampled square
        SoulDetail.well(b);

        // the houses
        for (int k = 0; k < n; k++) {
            int[] sl = SLOTS[order[k]];
            hut(b.sub(sl[0], 0, sl[1], TURNS[sl[2]], 100 + order[k]), k % 2 == 0);
        }
        // the empty slots: a tumbledown ruin, a drying frame or a persimmon tree where a house once stood
        for (int k = n; k < SLOTS.length; k++) {
            int[] sl = SLOTS[order[k]];
            Builder e = b.sub(sl[0], 0, sl[1], TURNS[sl[2]], 200 + order[k]);
            switch (order[k] % 3) {
                case 0 -> ruin(e);
                case 1 -> {
                    SoulDetail.dryingRack(e, -3, 3, 0);
                    e.fill(-2, 1, 2, -1, 1, 2, s(Blocks.HAY_BLOCK));
                    e.set(2, 1, 2, s(Blocks.BARREL));
                }
                default -> SoulDetail.persimmonTree(e, 0, 1, 4);
            }
        }

        // the merchant's stall by the main path, its counter facing the path (draws nothing from b.random)
        stall(b.sub(5, 0, -8, Rotation.COUNTERCLOCKWISE_90, 300));

        // two crop plots
        cropPlot(b, 21, 10);
        cropPlot(b, -21, -10);

        // paper lanterns on posts round the square; a cedar and a maple at the village's edge
        for (int[] p : new int[][] {{-5, -5}, {5, -5}, {5, 5}, {-5, 5}}) lanternPost(b, p[0], p[1]);
        SoulDetail.cedarTree(b, -22, 21, 13);
        SoulDetail.mapleTree(b, 22, -21, 6);

        // 2-5 Plus souls
        int souls = 2 + b.random.nextInt(4);
        int[][] spots = {{3, -3}, {-4, 2}, {6, 6}, {-7, -6}, {2, 8}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], Site.PLUS, i < souls);
    }

    /**
     * A Rukongai market stall in its own frame, counter at the front (-z): plank floor, a counter of barrels and pine
     * slabs with a teapot and cups, four posts under a cloth awning that overhangs the front, a hanging paper lantern, a
     * back wall of goods; the merchant stands behind the counter.
     */
    private static void stall(Builder b) {
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = Detail.strippedPine(Y);
        b.clearAbove(-3, -3, 3, 3, 1);
        b.foundation(-2, -1, 2, 2, 0, 6, s(Blocks.DIRT));
        b.fill(-2, 0, -1, 2, 0, 2, planks);
        b.air(-2, 1, -1, 2, 3, 2);
        // the counter
        b.fill(-1, 1, -1, 1, 1, -1, SiteBlocks.slab(Detail.pineSlab(), true));
        b.set(-2, 1, -1, s(Blocks.BARREL));
        b.set(2, 1, -1, s(Blocks.BARREL));
        b.set(-1, 2, -1, SoulDetail.teapot(NORTH));
        b.set(1, 2, -1, SoulDetail.teaCup());
        // posts, back wall of shelves, the awning
        for (int x : new int[] {-2, 2}) {
            b.pillar(x, -1, 2, 3, Detail.pineFence());
            b.pillar(x, 2, 1, 3, post);
        }
        b.fill(-1, 1, 2, 1, 1, 2, s(Blocks.BARREL));
        b.fill(-1, 2, 2, 1, 2, 2, s(Blocks.CHISELED_BOOKSHELF));
        b.fill(-1, 3, 2, 1, 3, 2, planks);
        b.fill(-2, 4, -2, 2, 4, 2, SiteBlocks.mc("red_wool"));
        b.fill(-2, 4, -2, 2, 4, -2, SiteBlocks.mc("white_wool"));
        b.set(0, 3, -1, Detail.paperLantern(true));
        b.resident(0, 1, 1, Site.RUKONGAI_MERCHANT, NORTH, 2);
    }

    /** Half width of the village plot. */
    static final int VILLAGE_R = 26;
    /** Hut depth (posts z -2..HUT_D) and the beam course over its walls. */
    static final int HUT_D = 3, HUT_TOP = 4;

    /**
     * A poor Rukongai hut in its own frame, door at -z: an earth floor on corner stones, a frame of weathered pine posts
     * and beams with patched rukon-plank walls (some boards missing), a steep gable roof with deep eaves (thatch with a
     * straw ridge, or blue kawara on the sounder huts), a slatted window and a propped shutter, a porch bench. Inside a
     * sunken hearth with an iron kettle, a tatami mat, a water jar, a lantern; maybe the village chest. Firewood and
     * pots outside.
     */
    private static void hut(Builder b, boolean chest) {
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = Detail.strippedPine(Y);
        boolean wide = b.random.nextBoolean();
        boolean shabby = b.random.nextBoolean();
        int hw = wide ? 4 : 3;
        int d = HUT_D;
        int top = HUT_TOP;
        b.clearAbove(-hw - 2, -4, hw + 2, d + 2, 1);
        b.fill(-hw, 0, -2, hw, 0, d, SiteBlocks.soulDirt());
        for (int x : new int[] {-hw, hw})
            for (int z : new int[] {-2, d}) b.set(x, 0, z, SiteBlocks.riverStone());
        b.air(-hw + 1, 1, -1, hw - 1, top + 6, d - 1);
        // the shabby huts are all boards; the others have cracked plaster walls patched with boards
        BlockState infill = shabby ? planks : SiteBlocks.weatheredPlaster();
        BlockState patch = shabby ? Detail.pinePlanks() : planks;
        Detail.frameWalls(b, -hw, -2, hw, d, 1, top, post, infill, null, 2 * hw, false);
        // patched walls: darker patches, a few boards gone (never the corner posts)
        double holes = shabby ? 0.08 : 0.03;
        b.columns(-hw, -2, hw, d, (x, z) -> {
            boolean onX = Math.abs(x) == hw;
            boolean onZ = z == -2 || z == d;
            if (onX == onZ) return;
            for (int y = 1; y < top; y++) {
                double n = b.noise(x, y, z);
                if (n < holes && y > 1) b.set(x, y, z, Builder.AIR);
                else if (n < 0.25) b.set(x, y, z, patch);
            }
        });
        // door, window, shutter
        b.air(0, 1, -2, 0, 2, -2);
        b.set(-2, 2, -2, Detail.pineFence());
        b.set(2, 2, -2, SiteBlocks.shutter(Detail.pineTrapdoor(), NORTH));
        b.set(-hw, 2, 1, Detail.pineFence());
        b.set(hw, 2, 0, Detail.pineFence());
        int ridgeY = top + (d + 2 + 2) / 2;
        if (!shabby && wide) {
            // a sounder house under blue kawara
            b.gableRoof(-hw, -2, hw, d, top, 1, Detail.kawaraStairs(), Detail.kawara(), planks);
            Detail.gableEnds(b, -hw, -2, hw, d, top, 1, Detail.kawaraStairs(), Detail.kawaraSlab());
            b.fill(-hw, ridgeY + 1, 0, hw, ridgeY + 1, 1, SiteBlocks.slab(Detail.kawaraSlab(), false));
        } else {
            // the thatch: a steep gable with deep eaves, a straw ridge held by a pole
            b.gableRoof(-hw, -2, hw, d, top, 1, SoulDetail.thatchStairs(), SoulDetail.thatch(), planks);
            Detail.gableEnds(b, -hw, -2, hw, d, top, 1, SoulDetail.thatchStairs(), SoulDetail.thatchSlab());
            b.fill(-hw, ridgeY + 1, 0, hw, ridgeY + 1, 1, SiteBlocks.slab(SoulDetail.thatchSlab(), false));
            for (int x = -hw + 1; x < hw; x += 2) b.set(x, ridgeY + 1, 0, Detail.pineLog(Direction.Axis.Z));
            if (shabby) {
                // a patch of fresh straw over a leak
                b.set(-1, top + 2, -1, s(Blocks.HAY_BLOCK));
                b.set(hw - 1, top + 1, d + 1, SiteBlocks.slab(SoulDetail.thatchSlab(), false));
            }
        }
        // the porch: a bench under the eave, a lantern on a peg
        b.fill(-hw + 1, 1, -3, -2, 1, -3, SiteBlocks.slab(Detail.pineSlab(), false));
        b.set(1, top - 1, -3, Detail.paperLantern(true));
        b.set(1, top, -3, Detail.pineFence());
        // inside: the hearth with its kettle, a tatami mat, a water jar, a lantern, the chest
        int hx = -hw + 2;
        b.set(hx, 0, 1, s(Blocks.CAMPFIRE));
        b.set(hx, 1, 1, SoulDetail.kettle(NORTH));
        for (int[] q : new int[][] {{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) b.set(hx + q[0], 0, 1 + q[1], SiteBlocks.riverStone());
        b.fill(1, 1, 0, hw - 1, 1, d - 1, Detail.tatami());
        b.set(hw - 1, 1, d - 1, s(Blocks.DECORATED_POT));
        b.set(-hw + 1, 1, d - 1, s(Blocks.BARREL));
        b.set(-hw + 1, 2, d - 1, SoulDetail.lamp());
        if (chest) b.chest(0, 1, 2, NORTH, "rukongai_village");
        else b.set(0, 1, 2, SoulDetail.teaCup());
        // outside: firewood against the wall, a rain barrel, a drying rack
        b.fill(-hw - 1, 1, -1, -hw - 1, 1, 1, Detail.pineLog(Direction.Axis.Z));
        b.set(-hw - 1, 2, 0, Detail.pineLog(Direction.Axis.Z));
        b.set(hw + 1, 1, d - 1, s(Blocks.BARREL));
        b.set(hw + 1, 1, -1, SoulDetail.dryingRack(EAST));
    }

    /** A collapsed hut in its own frame: corner posts at odd heights, a few wall boards, fallen thatch, weeds. */
    private static void ruin(Builder b) {
        BlockState planks = SiteBlocks.rukonPlanks();
        b.clearAbove(-4, -3, 4, 4, 1);
        b.fill(-3, 0, -2, 3, 0, 3, SiteBlocks.soulDirt());
        int[] hs = {3, 1, 2, 0};
        int i = 0;
        for (int x : new int[] {-3, 3})
            for (int z : new int[] {-2, 3}) {
                int h = hs[i++];
                if (h > 0) b.pillar(x, z, 1, h, Detail.strippedPine(Y));
            }
        b.fill(-2, 1, 3, 1, 1, 3, SiteBlocks.weatheredPlaster());
        b.fill(-2, 2, 3, -1, 2, 3, planks);
        b.fill(-3, 1, -1, -3, 1, 1, SiteBlocks.weatheredPlaster());
        b.set(-3, 3, -1, SiteBlocks.stair(SoulDetail.thatchStairs(), EAST, false));
        b.fill(-2, 1, 0, 0, 1, 1, SiteBlocks.slab(SoulDetail.thatchSlab(), false));
        b.set(1, 1, 1, s(Blocks.HAY_BLOCK));
        b.set(2, 1, -1, Detail.pineLog(Direction.Axis.X));
        b.set(1, 1, -1, Detail.pineLog(Direction.Axis.X));
        Detail.garden(b, -4, -3, 4, 4, 0.35, 41, s(Blocks.SHORT_GRASS), s(Blocks.FERN));
    }

    /** A small field: farmland round a water channel, rice, daikon, azuki or soybeans at random ripeness. */
    private static void cropPlot(Builder b, int cx, int cz) {
        String[] crops = {"rice_crop", "daikon_crop", "azuki_crop", "soybean_crop"};
        int[] ages = {8, 4, 6, 6};
        int c = b.random.nextInt(crops.length);
        for (int x = cx - 3; x <= cx + 3; x++)
            for (int z = cz - 3; z <= cz + 3; z++) {
                boolean edge = Math.abs(x - cx) == 3 || Math.abs(z - cz) == 3;
                if (edge) {
                    b.set(x, 0, z, Detail.pineLog(Math.abs(x - cx) == 3 ? Direction.Axis.Z : Direction.Axis.X));
                    b.set(x, 1, z, Builder.AIR);
                } else if (x == cx) {
                    b.set(x, 0, z, s(Blocks.WATER));
                    b.set(x, 1, z, Builder.AIR);
                } else {
                    b.set(x, 0, z, SiteBlocks.with(s(Blocks.FARMLAND), "moisture", "7"));
                    b.set(x, 1, z, SoulDetail.crop(crops[c], (int) (b.noise(x, 1, z) * ages[c])));
                }
            }
    }

    /** A pine post with an arm and a paper lantern hanging from it. */
    private static void lanternPost(Builder b, int x, int z) {
        b.pillar(x, z, 1, 3, Detail.pineFence());
        b.set(x, 4, z, Detail.pineFence());
        b.set(x + 1, 4, z, Detail.pineFence());
        b.set(x + 1, 3, z, Detail.paperLantern(true));
    }

    // ================================================================ Shiba House

    /**
     * Kukaku Shiba's house: a low, wide house; two giant stone arms rising from the ground either side holding a banner
     * between their fists on a pole; behind it the tall barrel of the cannon. Under the barrel, reached by a stair from
     * the house, the cellar firing chamber with the Kakaku Cannon in its floor and open air above it up the barrel.
     */
    static void shibaHouse(Builder b) {
        BlockState stone = SiteBlocks.riverStone();
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState lantern = SoulDetail.lamp();

        Detail.terrace(b, -18, -14, 18, 18, 12, s(Blocks.STONE), SiteBlocks.riverStone());
        b.columns(-18, -14, 18, 18, (x, z) -> b.set(x, 0, z, Math.abs(x) <= 1 && z < -6 ? s(Blocks.DIRT_PATH)
                : pick(b, x, 0, z, 0.12, SiteBlocks.soulDirt(), 0.05, s(Blocks.COARSE_DIRT), SiteBlocks.soulGrass())));

        // ---- the cellar, dug first: walls of river stone, a plank floor, the stair down from the house
        int f = -8;
        b.fill(-7, f - 1, 5, 7, 0, 18, stone);
        b.air(-6, f + 1, 7, 6, -1, 17);
        b.fill(-6, f, 7, 6, f, 17, planks);
        b.fill(3, f, -2, 6, -1, 6, stone);
        for (int k = 0; k < 7; k++) {
            int z = -1 + k;
            int y = -1 - k;
            for (int x = 4; x <= 5; x++) {
                b.set(x, y, z, SiteBlocks.stair(Detail.pineStairs(), NORTH, false));
                b.air(x, y + 1, z, x, y + 3, z);
            }
        }
        b.fill(4, f, 6, 5, f, 6, planks);
        b.air(4, f + 1, 6, 5, f + 3, 6);
        // pine posts along the cellar walls
        for (int z = 8; z <= 16; z += 4)
            for (int x : new int[] {-6, 6}) b.pillar(x, z, f + 1, -1, Detail.pineLog(Y));
        // the cannon in the floor under the barrel's axis, a ring of Seireitei floor round it
        int bz = 12;
        for (int x = -1; x <= 1; x++)
            for (int z = bz - 1; z <= bz + 1; z++) b.set(x, f, z, SiteBlocks.seireiteiFloor());
        b.set(0, f, bz, SiteBlocks.kakakuCannon());
        // the cellar's things: the chest, fireworks crates, lanterns
        b.chest(-5, f + 1, 16, EAST, "shiba_house");
        b.fill(-5, f + 1, 8, -5, f + 2, 10, SiteBlocks.mc("red_wool"));
        b.set(-4, f + 1, 8, SiteBlocks.mc("white_wool"));
        b.set(5, f + 1, 16, s(Blocks.BARREL));
        b.set(5, f + 1, 15, s(Blocks.BARREL));
        for (int[] q : new int[][] {{-4, 9}, {4, 15}, {-4, 15}}) b.set(q[0], -1, q[1], Detail.paperLantern(true));
        b.set(3, f + 1, 8, lantern);

        // ---- the barrel: a wide round chimney of dark brick with iron bands on a stone drum, hollow, open from the
        // cellar to the sky, its mouth flared
        double outer = 3.6;
        double inner = 2.3;
        int barrelTop = SHIBA_BARREL_TOP;
        b.columns(-6, bz - 6, 6, bz + 6, (x, z) -> {
            double d = Math.sqrt(x * x + (z - bz) * (z - bz));
            if (d <= inner) {
                b.air(x, f + 1, z, x, barrelTop + 2, z);
            } else if (d <= outer) {
                for (int y = 0; y <= barrelTop; y++)
                    b.set(x, y, z, y % 6 == 5 ? s(Blocks.IRON_BLOCK) : s(Blocks.POLISHED_BLACKSTONE_BRICKS));
                b.set(x, barrelTop + 1, z, SiteBlocks.slab(Blocks.POLISHED_BLACKSTONE_BRICK_SLAB, false));
            } else if (d <= outer + 1.2) {
                b.fill(x, 1, z, x, 4, z, stone);
                b.set(x, 5, z, SiteBlocks.slab(SiteBlocks.ishidatamiSlab(), false));
                b.fill(x, barrelTop - 1, z, x, barrelTop, z, s(Blocks.POLISHED_BLACKSTONE_BRICKS));
                b.set(x, barrelTop - 2, z, s(Blocks.IRON_BLOCK));
            } else if (d <= outer + 2.2) {
                b.set(x, 1, z, pick(b, x, 1, z, 0.3, s(Blocks.MOSSY_COBBLESTONE), 0, stone, stone));
            }
        });

        // ---- the house: low and wide on a stone sill, dark posts proud of white walls, shoji, a dark kawara hip roof
        int hx = SHIBA_HOUSE_X;
        int hz = SHIBA_HOUSE_Z;
        int top = SHIBA_HOUSE_TOP;
        b.fill(-hx - 1, 0, -hz - 1, hx + 1, 0, hz + 1, Detail.engawa());
        b.fill(-hx + 1, 0, -hz + 1, hx - 1, 0, hz - 1, planks);
        b.air(-hx + 1, 1, -hz + 1, hx - 1, top, hz - 1);
        Detail.frameWalls(b, -hx, -hz, hx, hz, 1, top, Detail.pineLog(Y), SiteBlocks.weatheredPlaster(), Detail.pinePlanks(), 5, true);
        SoulDetail.shojiBand(b, -hx, -hz, hx, hz, 5, 2, 3);
        Detail.hipRoof(b, -hx, -hz, hx, hz, top + 1, 2, Detail.kawaraStairs(), Detail.kawaraSlab(), Detail.kawara(), Detail.pineStairs());
        SoulDetail.doorway(b, 0, 1, -hz, 1, 3);
        b.fill(-1, top - 1, -hz + 1, 1, top - 1, -hz + 1, SiteBlocks.mc("red_wool")); // the noren over the door
        for (int x : new int[] {-3, 3}) b.set(x, top, -hz - 1, Detail.paperLantern(true));
        // inside: mats, a low table with tea, crates of fireworks, the stairwell with its rail
        b.fill(-8, 1, -3, -2, 1, 3, Detail.tatami());
        b.set(-5, 1, 0, Detail.teaTable());
        b.set(-6, 1, 0, Detail.zabuton());
        b.set(-4, 1, 0, Detail.zabuton());
        b.set(-5, 1, 1, SoulDetail.teapot(NORTH));
        b.set(-5, 1, -1, SoulDetail.teaCup());
        b.fill(7, 1, 2, 8, 1, 3, SiteBlocks.mc("red_wool"));
        b.set(8, 2, 3, SiteBlocks.mc("white_wool"));
        b.set(7, 1, -3, s(Blocks.BARREL));
        b.fill(3, 1, -2, 3, 1, 2, Detail.pineFence());
        b.fill(6, 1, -2, 6, 1, 2, Detail.pineFence());
        b.set(-8, 1, 3, lantern);
        b.set(0, 1, 3, s(Blocks.BARREL));
        b.set(0, 2, 3, lantern);
        b.set(-8, 1, -3, SoulDetail.swordStand(EAST));
        b.set(-5, top, -1, Detail.paperLantern(true));
        b.set(5, top, 2, Detail.paperLantern(true));
        b.air(4, 0, -1, 5, 0, 1); // the stairwell through the house floor

        // ---- the yard: a paved walk between lanterns, a bamboo fence along the front, fireworks stacked to dry
        for (int z = -14; z <= -hz - 2; z++) b.fill(-1, 0, z, 1, 0, z, Math.abs(z) % 3 == 0 ? SiteBlocks.ishidatami() : s(Blocks.GRAVEL));
        b.fill(-1, 0, -hz - 2, 1, 0, -hz - 2, SiteBlocks.stair(Detail.pineStairs(), SOUTH, false));
        for (int x : new int[] {-3, 3}) SoulDetail.tallToro(b, x, 1, -11);
        for (int x = -18; x <= 18; x++) if (Math.abs(x) > 2 && Math.abs(x) < 11) b.set(x, 1, -13, s(Blocks.BAMBOO_FENCE));
        for (int[] c : new int[][] {{-8, -10}, {-7, -10}, {-8, -9}, {7, -9}, {8, -9}}) {
            b.set(c[0], 1, c[1], SiteBlocks.mc((c[0] + c[1]) % 2 == 0 ? "red_wool" : "white_wool"));
        }
        b.set(-8, 2, -10, SiteBlocks.mc("red_wool"));
        b.set(-7, 1, -8, s(Blocks.BARREL));
        b.set(8, 1, -10, s(Blocks.BARREL));
        SoulDetail.dryingRack(b.sub(-9, 0, 9, Rotation.NONE, 77), -3, 3, 0);
        Detail.blackPine(b, -16, 14, 6, 1);
        SoulDetail.mapleTree(b, 16, -10, 7);
        // a stone basin by the maple with a shishi-odoshi tipping into it
        b.set(12, 1, -10, SoulDetail.koiBasin());
        SoulDetail.shishiOdoshi(b, 13, -10, WEST);
        Detail.garden(b, -18, -14, 18, 18, 0.1, 51, s(Blocks.SHORT_GRASS), s(Blocks.FERN), s(Blocks.SHORT_GRASS));
        b.set(7, 2, -3, lantern);

        // ---- the two stone arms and the banner between their fists
        int pole = SHIBA_POLE;
        for (int sgn : new int[] {-1, 1}) arm(b, sgn * SHIBA_ARM_X, sgn, pole);
        b.fill(-SHIBA_ARM_X, pole, 0, SHIBA_ARM_X, pole, 0, Detail.strippedPine(Direction.Axis.X));
        BlockState cloth = SiteBlocks.mc("white_wool");
        BlockState border = SiteBlocks.mc("red_wool");
        BlockState ink = SiteBlocks.mc("black_wool");
        int bw = SHIBA_BANNER_W;
        int bottom = pole - 10;
        for (int x = -bw; x <= bw; x++)
            for (int y = bottom; y < pole; y++) b.set(x, y, 0, y == bottom || Math.abs(x) == bw ? border : cloth);
        // the name in four brushed glyphs, read from the front (right to left along +x)
        for (int g = 0; g < SHIBA_NAME.length; g++)
            for (int row = 0; row < 7; row++)
                for (int col = 0; col < 5; col++) {
                    if (SHIBA_NAME[g][row].charAt(col) != '#') continue;
                    b.set(bw - 1 - g * 6 - col, pole - 2 - row, 0, ink);
                }
        // tassels at the banner's lower corners
        for (int x : new int[] {-bw, bw}) b.set(x, bottom - 1, 0, SiteBlocks.mc("red_carpet"));

        // Kukaku's two servants (Rukongai folk: Plus souls) at the front walk (drawn last)
        b.guardHome(-2, 1, -9, Site.PLUS, true, -2, 1, -9, Site.LINGER_RADIUS);
        b.guardHome(2, 1, -9, Site.PLUS, true, 2, 1, -9, Site.LINGER_RADIUS);
        // Kukaku herself, down in the firing chamber by her cannon (after the servants)
        int[] k = Site.KUKAKU_SPOT;
        b.guardHome(k[0], k[1], k[2], Site.KUKAKU, true, k[0], k[1], k[2], Site.KUKAKU_RADIUS);
    }

    static final int SHIBA_BARREL_TOP = 30;
    static final int SHIBA_HOUSE_X = 10, SHIBA_HOUSE_Z = 5, SHIBA_HOUSE_TOP = 5;
    /** The banner pole's height, the arms' x and the banner's half width. */
    static final int SHIBA_POLE = 25, SHIBA_ARM_X = 16, SHIBA_BANNER_W = 12;
    /** "Shiba Kukaku" as four 5 x 7 brush glyphs (seen from the front, top row first). */
    private static final String[][] SHIBA_NAME = {
            {"..#..", "#####", "..#..", ".###.", ".....", "#.#.#", ".###."},
            {"#.###", "..#.#", "#.###", "..##.", "#.#.#", "..#.#", "#.##."},
            {"..#..", "#####", ".#.#.", "#...#", "#####", "..#..", "#####"},
            {"#.###", "####.", "#.###", "####.", "#.###", "###.#", "#.#.#"}};

    /**
     * A giant stone arm bursting from a rubble mound: a round, slightly tapering forearm with a mossy crack or two, a
     * bandage wound round the wrist with a loose end, and a clenched fist round the banner pole at {@code pole} with
     * four knuckles at the front and the thumb wrapped over the pole on the inside.
     */
    private static void arm(Builder b, int x0, int sgn, int pole) {
        BlockState rock = s(Blocks.STONE);
        BlockState skin = s(Blocks.SMOOTH_STONE);
        BlockState band = SiteBlocks.mc("white_wool");
        int wrist = pole - 6;
        // the mound it rises from
        b.columns(x0 - 5, -5, x0 + 5, 5, (x, z) -> {
            double d = Math.hypot(x - x0, z) + b.noise(x, 600, z) * 0.8;
            if (d <= 5.0) b.fill(x, 1, z, x, d <= 2.8 ? 3 : d <= 4 ? 2 : 1, z,
                    pick(b, x, 1, z, 0.3, SiteBlocks.riverStone(), 0.2, s(Blocks.MOSSY_COBBLESTONE), rock));
        });
        // the forearm: radius 2.4 at the ground, 1.8 at the wrist
        b.columns(x0 - 3, -3, x0 + 3, 3, (x, z) -> {
            double d = Math.hypot(x - x0, z);
            for (int y = 1; y < wrist + 4; y++) {
                double r = 2.4 - 0.6 * Math.min(1.0, y / (double) wrist);
                if (d > r) continue;
                boolean bandage = y >= wrist && y < wrist + 3 && d > r - 1;
                b.set(x, y, z, bandage ? band : pick(b, x, y, z, 0.18, s(Blocks.STONE_BRICKS), 0.06, s(Blocks.MOSSY_STONE_BRICKS), skin));
            }
        });
        // the bandage's loose end, fluttering outwards
        b.set(x0 + sgn * 2, wrist - 1, -1, band);
        // the fist round the pole: a rounded block, knuckles in front, the thumb on top towards the banner
        int f0 = wrist + 3;
        for (int x = x0 - 2; x <= x0 + 2; x++)
            for (int z = -2; z <= 2; z++)
                for (int y = f0; y <= f0 + 4; y++) {
                    boolean corner = (Math.abs(x - x0) == 2 && Math.abs(z) == 2) && (y == f0 || y == f0 + 4);
                    if (!corner) b.set(x, y, z, skin);
                }
        for (int x = x0 - 2; x <= x0 + 1; x++) {
            boolean even = Math.floorMod(x - x0, 2) == 0;
            b.fill(x, f0 + 1, -3, x, f0 + 2, -3, even ? s(Blocks.STONE_BRICKS) : skin);
            b.set(x, f0 + 3, -3, SiteBlocks.stair(Blocks.STONE_STAIRS, SOUTH, false));
        }
        int tx = x0 - sgn * 3;
        b.fill(tx, f0 + 1, -1, tx, f0 + 3, 1, skin);
        b.set(tx, f0 + 4, 0, SiteBlocks.stair(Blocks.STONE_STAIRS, sgn > 0 ? EAST : WEST, false));
    }
}
