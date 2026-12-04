package com.bleachmod.structure;

import static com.bleachmod.structure.OverworldLayouts.line;
import static com.bleachmod.structure.OverworldLayouts.log;
import static com.bleachmod.structure.OverworldLayouts.pick;
import static com.bleachmod.structure.OverworldLayouts.s;
import static com.bleachmod.structure.OverworldLayouts.toro;
import static net.minecraft.core.Direction.EAST;
import static net.minecraft.core.Direction.NORTH;
import static net.minecraft.core.Direction.SOUTH;
import static net.minecraft.core.Direction.WEST;

import java.util.List;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Soul Society landmarks of Design/Structures.md: the Rukongai village, the walled court of Seireitei (built as several
 * district pieces, see {@link #SEIREITEI_PARTS}) and the Shiba House with its cannon. Local frames as in {@link Layouts};
 * districts are built through {@link Builder#sub} frames whose -z front faces their street.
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
     * lanterns across a raked-gravel yard, the hall on a grey stone plinth (dark posts proud of white walls, shoji in
     * every bay, an engawa all round under a wide orange hip roof). Inside, polished boards, four practice dummies, sword
     * racks down both walls and the kamiza dais with the Academy chest. In the yard, makiwara posts, a rest pavilion,
     * a water basin and a black pine.
     */
    static void academyDojo(Builder b) {
        int r = DOJO_WALL;
        int x1 = -DOJO_X, x2 = DOJO_X, z1 = DOJO_Z1, z2 = DOJO_Z2, fy = DOJO_FLOOR, top = DOJO_TOP;
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState gravel = s(Blocks.GRAVEL);
        Detail.terrace(b, -r, -r, r, r, 12, SiteBlocks.sekkiseki(), s(Blocks.STONE_BRICKS));

        // the yard: raked gravel, a paved walk to the steps, moss and soul grass in the corners
        b.columns(-r + 1, -r + 1, r - 1, r - 1, (x, z) -> {
            boolean walk = Math.abs(x) <= 1 && z < z1;
            boolean edge = Math.abs(x) >= r - 2 || z >= r - 2;
            b.set(x, 0, z, walk ? floor : edge ? pick(b, x, 0, z, 0.5, SiteBlocks.soulGrass(), 0.2, s(Blocks.MOSS_BLOCK), gravel)
                    : pick(b, x, 0, z, 0.08, s(Blocks.SMOOTH_STONE), 0, gravel, gravel));
        });
        SoulDetail.seireiteiWall(b, -r, -r, r, r, DOJO_WALL_H, 0);
        SoulDetail.roofedGate(b, -r, 2, DOJO_WALL_H);
        b.fill(-1, 0, -r - 1, 1, 0, -r + 1, floor);

        // the hall on its plinth
        b.fill(x1 - 2, 1, z1 - 2, x2 + 2, fy - 1, z2 + 2, SoulDetail.footing());
        SoulDetail.hall(b, x1, z1, x2, z2, fy, top, 2, 4, Detail.engawa());
        SoulDetail.shojiBand(b, x1, z1, x2, z2, 4, fy + 2, fy + 3);
        SoulDetail.doorway(b, 0, 1, z1, fy + 1, fy + 3);
        SoulDetail.steps(b, -2, 2, z1 - 3, fy, Blocks.STONE_BRICK_STAIRS, SoulDetail.footing());
        b.set(-2, top - 1, z1 - 1, Detail.paperLantern(true));
        b.set(2, top - 1, z1 - 1, Detail.paperLantern(true));
        b.set(-2, top, z1 - 1, Detail.pinePlanks());
        b.set(2, top, z1 - 1, Detail.pinePlanks());
        // a name board over the door
        b.fill(-2, top - 1, z1, 2, top - 1, z1, Detail.pinePlanks());
        b.fill(-1, top - 1, z1 - 1, 1, top - 1, z1 - 1, SiteBlocks.shutter(Detail.pineTrapdoor(), NORTH));

        // inside: the kamiza dais at the back with the chest, sword racks, lanterns hung from the beams
        int ix1 = x1 + 2, ix2 = x2 - 2, iz2 = z2 - 2;
        b.fill(-4, fy + 1, iz2 - 1, 4, fy + 1, iz2, SiteBlocks.slab(Detail.pineSlab(), false));
        b.chest(0, fy + 1, iz2, NORTH, "academy_dojo");
        b.set(-3, fy + 1, iz2, Detail.bonsai());
        b.set(3, fy + 1, iz2, s(Blocks.CANDLE));
        b.fill(-2, fy + 2, z2 - 1, 2, fy + 4, z2 - 1, Detail.pinePlanks());
        b.fill(-1, fy + 3, z2 - 1, 1, fy + 3, z2 - 1, SiteBlocks.mc("black_wool"));
        for (int x : new int[] {ix1, ix2}) {
            for (int z = z1 + 2; z <= z2 - 4; z += 2) b.pillar(x, z, fy + 1, fy + 2, Detail.pineFence());
            b.fill(x, fy + 3, z1 + 2, x, fy + 3, z2 - 4, SiteBlocks.slab(Detail.pineSlab(), true));
            b.set(x, fy + 4, z1 + 2, SiteBlocks.lantern(Blocks.LANTERN, false));
            b.set(x, fy + 4, z2 - 4, SiteBlocks.lantern(Blocks.LANTERN, false));
        }
        for (int x = -4; x <= 4; x += 4)
            for (int z = z1 + 3; z <= z2 - 2; z += 4) b.set(x, top, z, Detail.paperLantern(true));
        for (int x : new int[] {-5, -2, 2, 5}) b.dummy(x, fy + 1, 2, NORTH);

        // the yard: stone lanterns along the walk, makiwara posts, a rest pavilion, the basin, a black pine
        for (int z : new int[] {-12, -8}) {
            SoulDetail.tallToro(b, -3, 1, z);
            SoulDetail.tallToro(b, 3, 1, z);
        }
        for (int z = -12; z <= -6; z += 2) SoulDetail.makiwara(b, 10, z);
        SoulDetail.makiwara(b, 12, -9);
        SoulDetail.azumaya(b, -11, -10, 0);
        SoulDetail.tsukubai(b, -12, -5);
        Detail.blackPine(b, -12, 12, 6, 1);
        Detail.blackPine(b, 12, 12, 5, 3);
        Detail.toro(b, -10, 1, 13);
        Detail.toro(b, 10, 1, 13);
        b.fill(11, 1, 4, 13, 1, 4, s(Blocks.HAY_BLOCK));
        b.set(12, 2, 4, s(Blocks.HAY_BLOCK));
        Detail.garden(b, -r + 1, -r + 1, r - 1, r - 1, 0.18, 21, s(Blocks.SHORT_GRASS), s(Blocks.FERN), SiteBlocks.mc("pink_petals"));
    }

    // ================================================================ Senkaimon shrine

    /** Half width and depth of the shrine terrace and the height of its low walls. */
    static final int GATE_TERRACE = 9, GATE_WALL_H = 3;

    /**
     * A walled stone terrace with the Senkaimon in its middle. The gate itself (threshold, pillars, lintel, Shoji Doors,
     * the two Spirit Lanterns and the dark crossbeam over it) is laid exactly as before, block for block; round it the
     * shrine: a small orange roof over the crossbeam, a two-step platform of Seireitei floor, a white wall with an orange
     * cap on three sides, tall stone lanterns, a small hokora behind the gate holding the offering chest, black pines in
     * the back corners and a gravel approach with stone steps.
     */
    static void senkaimonShrine(Builder b) {
        int t = GATE_TERRACE;
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState stone = SiteBlocks.sekkiseki();
        BlockState frame = SiteBlocks.senkaimonFrame();
        Detail.terrace(b, -t, -t - 3, t, t, 12, stone, s(Blocks.STONE_BRICKS));

        // the courtyard: gravel raked round a paved platform, moss at the edges
        b.columns(-t, -t - 3, t, t, (x, z) -> b.set(x, 0, z, Math.abs(x) >= t - 1 || z >= t - 1
                ? pick(b, x, 0, z, 0.4, s(Blocks.MOSS_BLOCK), 0.3, SiteBlocks.soulGrass(), s(Blocks.GRAVEL)) : s(Blocks.GRAVEL)));
        b.fill(-1, 0, -t - 3, 1, 0, -6, floor);
        // the platform: a stone course, then the floor the gate stands on, steps at the front
        b.fill(-6, 0, -5, 6, 0, 6, stone);
        b.fill(-5, 1, -4, 5, 1, 5, floor);
        BlockState rim = SiteBlocks.slab(Blocks.SMOOTH_STONE_SLAB, false);
        b.fill(-6, 1, -5, 6, 1, -5, rim);
        b.fill(-6, 1, -4, -6, 1, 6, rim);
        b.fill(6, 1, -4, 6, 1, 6, rim);
        b.fill(-5, 1, 6, 5, 1, 6, rim);
        b.fill(-1, 1, -5, 1, 1, -5, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));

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
        b.set(-3, 2, 4, s(Blocks.CANDLE));
        b.set(1, 2, 4, s(Blocks.CANDLE));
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
        Detail.blackPine(b, 6, 7, 6, 3);
        SoulDetail.tsukubai(b, 5, -3);
        Detail.garden(b, -t, -t - 3, t, t, 0.2, 31, s(Blocks.SHORT_GRASS), s(Blocks.FERN));
    }

    // ================================================================ Rukongai village

    /** House slots round the well: x, z and the turn that points the house's door at the well. */
    private static final int[][] SLOTS = {{0, -15, 2}, {15, 0, 3}, {0, 15, 0}, {-15, 0, 1}, {-12, -12, 2}, {12, -12, 2},
            {12, 12, 0}, {-12, 12, 0}};
    private static final Rotation[] TURNS = {Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180, Rotation.COUNTERCLOCKWISE_90};

    /**
     * A poor Rukongai hamlet: 4-8 small plank huts with thatched roofs round a roofed well, dirt paths to each door,
     * paper lanterns on posts, two crop plots; a few Plus souls live here. A chest in every second house.
     */
    static void rukongaiVillage(Builder b) {
        int r = VILLAGE_R;
        Detail.terrace(b, -r, -r, r, r, 8, SiteBlocks.soulDirt(), s(Blocks.COBBLESTONE));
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
        BlockState worn = s(Blocks.COARSE_DIRT);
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
        // the empty slots: a tumbledown ruin, a drying rack or a tree where a house once stood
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
                default -> Detail.roundTree(e, 0, 1, 4, log(Blocks.OAK_LOG, Y), SiteBlocks.leaves(Blocks.OAK_LEAVES), 2.6);
            }
        }

        // the merchant's stall by the main path, its counter facing the path (draws nothing from b.random)
        stall(b.sub(5, 0, -8, Rotation.COUNTERCLOCKWISE_90, 300));

        // two crop plots
        cropPlot(b, 21, 10);
        cropPlot(b, -21, -10);

        // paper lanterns on posts round the square
        for (int[] p : new int[][] {{-5, -5}, {5, -5}, {5, 5}, {-5, 5}}) lanternPost(b, p[0], p[1]);

        // 2-5 Plus souls
        int souls = 2 + b.random.nextInt(4);
        int[][] spots = {{3, -3}, {-4, 2}, {6, 6}, {-7, -6}, {2, 8}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], Site.PLUS, i < souls);
    }

    /**
     * A Rukongai market stall in its own frame, counter at the front (-z): plank floor, a counter of barrels and slabs,
     * four posts under a cloth awning that overhangs the front, a hanging lantern, a back wall of goods; the merchant
     * stands behind the counter.
     */
    private static void stall(Builder b) {
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.STRIPPED_SPRUCE_LOG, Y);
        b.clearAbove(-3, -3, 3, 3, 1);
        b.foundation(-2, -1, 2, 2, 0, 6, s(Blocks.DIRT));
        b.fill(-2, 0, -1, 2, 0, 2, planks);
        b.air(-2, 1, -1, 2, 3, 2);
        // the counter
        b.fill(-1, 1, -1, 1, 1, -1, SiteBlocks.slab(Blocks.SPRUCE_SLAB, true));
        b.set(-2, 1, -1, s(Blocks.BARREL));
        b.set(2, 1, -1, s(Blocks.BARREL));
        b.set(-1, 2, -1, SiteBlocks.mc("flower_pot"));
        b.set(1, 2, -1, SiteBlocks.lantern(Blocks.LANTERN, false));
        // posts, back wall of shelves, the awning
        for (int x : new int[] {-2, 2}) {
            b.pillar(x, -1, 2, 3, s(Blocks.SPRUCE_FENCE));
            b.pillar(x, 2, 1, 3, post);
        }
        b.fill(-1, 1, 2, 1, 1, 2, s(Blocks.BARREL));
        b.fill(-1, 2, 2, 1, 2, 2, s(Blocks.CHISELED_BOOKSHELF));
        b.fill(-1, 3, 2, 1, 3, 2, planks);
        b.fill(-2, 4, -2, 2, 4, 2, SiteBlocks.mc("red_wool"));
        b.fill(-2, 4, -2, 2, 4, -2, SiteBlocks.mc("white_wool"));
        b.set(0, 3, -1, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.resident(0, 1, 1, Site.RUKONGAI_MERCHANT, NORTH, 2);
    }

    /** Half width of the village plot. */
    static final int VILLAGE_R = 26;
    /** Hut depth (posts z -2..HUT_D) and the beam course over its walls. */
    static final int HUT_D = 3, HUT_TOP = 4;

    /**
     * A poor Rukongai hut in its own frame, door at -z: a packed-earth floor on corner stones, a frame of weathered
     * posts and beams with patched plank walls (some boards missing), a steep thatched gable roof with deep eaves and a
     * straw ridge, a slatted window and a propped shutter, a lean-to porch bench. Inside a sunken hearth, a straw mat,
     * a water jar, a lantern; maybe the village chest. Firewood and pots outside.
     */
    private static void hut(Builder b, boolean chest) {
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.STRIPPED_SPRUCE_LOG, Y);
        boolean wide = b.random.nextBoolean();
        boolean shabby = b.random.nextBoolean();
        int hw = wide ? 4 : 3;
        int d = HUT_D;
        int top = HUT_TOP;
        b.clearAbove(-hw - 2, -4, hw + 2, d + 2, 1);
        b.fill(-hw, 0, -2, hw, 0, d, s(Blocks.PACKED_MUD));
        for (int x : new int[] {-hw, hw})
            for (int z : new int[] {-2, d}) b.set(x, 0, z, s(Blocks.COBBLESTONE));
        b.air(-hw + 1, 1, -1, hw - 1, top + 6, d - 1);
        Detail.frameWalls(b, -hw, -2, hw, d, 1, top, post, planks, null, 2 * hw, false);
        // patched walls: darker spruce patches, a few boards gone (never the corner posts)
        double holes = shabby ? 0.08 : 0.03;
        b.columns(-hw, -2, hw, d, (x, z) -> {
            boolean onX = Math.abs(x) == hw;
            boolean onZ = z == -2 || z == d;
            if (onX == onZ) return;
            for (int y = 1; y < top; y++) {
                double n = b.noise(x, y, z);
                if (n < holes && y > 1) b.set(x, y, z, Builder.AIR);
                else if (n < 0.25) b.set(x, y, z, s(Blocks.SPRUCE_PLANKS));
            }
        });
        // door, window, shutter
        b.air(0, 1, -2, 0, 2, -2);
        b.set(-2, 2, -2, s(Blocks.SPRUCE_FENCE));
        b.set(2, 2, -2, SiteBlocks.shutter(Blocks.SPRUCE_TRAPDOOR, NORTH));
        b.set(-hw, 2, 1, s(Blocks.SPRUCE_FENCE));
        b.set(hw, 2, 0, s(Blocks.SPRUCE_FENCE));
        // the thatch: a steep gable with deep eaves, a straw ridge held by a pole
        b.gableRoof(-hw, -2, hw, d, top, 1, SoulDetail.thatchStairs(), SoulDetail.thatch(), planks);
        Detail.gableEnds(b, -hw, -2, hw, d, top, 1, SoulDetail.thatchStairs(), SoulDetail.thatchSlab());
        int ridgeY = top + (d + 2 + 2) / 2;
        b.fill(-hw, ridgeY + 1, 0, hw, ridgeY + 1, 1, SiteBlocks.slab(SoulDetail.thatchSlab(), false));
        for (int x = -hw + 1; x < hw; x += 2) b.set(x, ridgeY + 1, 0, log(Blocks.SPRUCE_LOG, Direction.Axis.Z));
        if (shabby) {
            // a patch of fresh straw over a leak
            b.set(-1, top + 2, -1, s(Blocks.HAY_BLOCK));
            b.set(hw - 1, top + 1, d + 1, SiteBlocks.slab(SoulDetail.thatchSlab(), false));
        }
        // the porch: a bench under the eave, a lantern on a peg
        b.fill(-hw + 1, 1, -3, -2, 1, -3, SiteBlocks.slab(Blocks.SPRUCE_SLAB, false));
        b.set(1, top - 1, -3, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(1, top, -3, s(Blocks.SPRUCE_FENCE));
        // inside: the hearth with a kettle hook, a straw mat, a water jar, a lantern, the chest
        int hx = -hw + 2;
        b.set(hx, 0, 1, s(Blocks.CAMPFIRE));
        for (int[] q : new int[][] {{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) b.set(hx + q[0], 0, 1 + q[1], s(Blocks.COBBLESTONE));
        b.fill(1, 1, 0, hw - 1, 1, d - 1, SiteBlocks.mc("white_carpet"));
        b.set(hw - 1, 1, d - 1, s(Blocks.DECORATED_POT));
        b.set(-hw + 1, 1, d - 1, s(Blocks.BARREL));
        b.set(-hw + 1, 2, d - 1, SiteBlocks.lantern(Blocks.LANTERN, false));
        if (chest) b.chest(0, 1, 2, NORTH, "rukongai_village");
        else b.set(0, 1, 2, s(Blocks.CRAFTING_TABLE));
        // outside: firewood against the wall, a rain barrel, a flower pot
        b.fill(-hw - 1, 1, -1, -hw - 1, 1, 1, log(Blocks.OAK_LOG, Direction.Axis.Z));
        b.set(-hw - 1, 2, 0, log(Blocks.OAK_LOG, Direction.Axis.Z));
        b.set(hw + 1, 1, d - 1, s(Blocks.BARREL));
        b.set(hw + 1, 1, -1, s(Blocks.FLOWER_POT));
    }

    /** A collapsed hut in its own frame: corner posts at odd heights, a few wall boards, fallen thatch, weeds. */
    private static void ruin(Builder b) {
        BlockState planks = SiteBlocks.rukonPlanks();
        b.clearAbove(-4, -3, 4, 4, 1);
        b.fill(-3, 0, -2, 3, 0, 3, s(Blocks.PACKED_MUD));
        int[] hs = {3, 1, 2, 0};
        int i = 0;
        for (int x : new int[] {-3, 3})
            for (int z : new int[] {-2, 3}) {
                int h = hs[i++];
                if (h > 0) b.pillar(x, z, 1, h, log(Blocks.STRIPPED_SPRUCE_LOG, Y));
            }
        b.fill(-2, 1, 3, 1, 1, 3, planks);
        b.fill(-2, 2, 3, -1, 2, 3, planks);
        b.fill(-3, 1, -1, -3, 1, 1, planks);
        b.set(-3, 3, -1, SiteBlocks.stair(SoulDetail.thatchStairs(), EAST, false));
        b.fill(-2, 1, 0, 0, 1, 1, SiteBlocks.slab(SoulDetail.thatchSlab(), false));
        b.set(1, 1, 1, s(Blocks.HAY_BLOCK));
        b.set(2, 1, -1, log(Blocks.SPRUCE_LOG, Direction.Axis.X));
        b.set(1, 1, -1, log(Blocks.SPRUCE_LOG, Direction.Axis.X));
        Detail.garden(b, -4, -3, 4, 4, 0.35, 41, s(Blocks.SHORT_GRASS), s(Blocks.FERN));
    }

    /** A small field: farmland round a water channel, wheat, carrots or potatoes at random ripeness. */
    private static void cropPlot(Builder b, int cx, int cz) {
        String[] crops = {"wheat", "carrots", "potatoes", "beetroots"};
        String crop = crops[b.random.nextInt(crops.length)];
        BlockState plant = SiteBlocks.mc(crop);
        for (int x = cx - 3; x <= cx + 3; x++)
            for (int z = cz - 3; z <= cz + 3; z++) {
                boolean edge = Math.abs(x - cx) == 3 || Math.abs(z - cz) == 3;
                if (edge) {
                    b.set(x, 0, z, log(Blocks.OAK_LOG, Math.abs(x - cx) == 3 ? Direction.Axis.Z : Direction.Axis.X));
                    b.set(x, 1, z, Builder.AIR);
                } else if (x == cx) {
                    b.set(x, 0, z, s(Blocks.WATER));
                    b.set(x, 1, z, Builder.AIR);
                } else {
                    b.set(x, 0, z, SiteBlocks.with(s(Blocks.FARMLAND), "moisture", "7"));
                    int age = (int) (b.noise(x, 1, z) * 8);
                    b.set(x, 1, z, SiteBlocks.with(plant, "age", Integer.toString(crop.equals("beetroots") ? age / 2 : age)));
                }
            }
    }

    /** A fence post with an arm and a paper lantern hanging from it. */
    private static void lanternPost(Builder b, int x, int z) {
        b.pillar(x, z, 1, 3, s(Blocks.SPRUCE_FENCE));
        b.set(x, 4, z, s(Blocks.SPRUCE_FENCE));
        b.set(x + 1, 4, z, s(Blocks.SPRUCE_FENCE));
        b.set(x + 1, 3, z, SiteBlocks.lantern(Blocks.LANTERN, true));
    }

    // ================================================================ Seireitei

    /** The districts of Seireitei, one piece each. Order matters: the grounds are laid before the buildings. */
    static final List<Site.Part> SEIREITEI_PARTS = List.of(
            new Site.Part(-81, -26, -81, 81, 60, 81), // 0 grounds: terrain, paving, streets, outer wall, White Road Gate
            new Site.Part(-30, -2, -30, 30, 50, 30), // 1 Sokyoku Hill
            new Site.Part(27, -4, -21, 73, 32, 21), // 2 First Division, at the hill's foot
            new Site.Part(-75, -4, -75, -33, 30, -33), // 3 Second Division
            new Site.Part(33, -4, -75, 75, 30, -33), // 4 Sixth Division
            new Site.Part(-75, -4, 33, -33, 30, 75), // 5 Tenth Division
            new Site.Part(33, -4, 33, 75, 30, 75), // 6 Eleventh Division
            new Site.Part(-20, -4, -77, 20, 30, -38), // 7 Shin'o Academy annex
            new Site.Part(-20, -4, 38, 20, 30, 77)); // 8 garden

    /** A Gotei division: its number, its captain and the loot table of its hall chest. */
    enum Div {
        FIRST(1, "bleachmod:captain_yamamoto", "seireitei_first_division", "red"),
        SECOND(2, "bleachmod:captain_soi_fon", "seireitei_barracks", "black"),
        SIXTH(6, "bleachmod:captain_byakuya", "seireitei_barracks", "pink"),
        TENTH(10, "bleachmod:captain_hitsugaya", "seireitei_barracks", "light_blue"),
        ELEVENTH(11, "bleachmod:captain_kenpachi", "seireitei_barracks", "brown");

        final int number;
        final List<String> captain;
        final String table;
        final String colour;

        Div(int number, String captain, String table, String colour) {
            this.number = number;
            this.captain = List.of(captain);
            this.table = table;
            this.colour = colour;
        }
    }

    static void seireitei(Builder b, int part) {
        switch (part) {
            case 0 -> grounds(b);
            case 1 -> sokyokuHill(b);
            case 2 -> barracks(b.sub(50, 0, 0, Rotation.COUNTERCLOCKWISE_90, 1), Div.FIRST, 20, 22);
            case 3 -> barracks(b.sub(-54, 0, -54, Rotation.CLOCKWISE_180, 2), Div.SECOND, 20, 20);
            case 4 -> barracks(b.sub(54, 0, -54, Rotation.CLOCKWISE_180, 6), Div.SIXTH, 20, 20);
            case 5 -> barracks(b.sub(-54, 0, 54, Rotation.NONE, 10), Div.TENTH, 20, 20);
            case 6 -> barracks(b.sub(54, 0, 54, Rotation.NONE, 11), Div.ELEVENTH, 20, 20);
            case 7 -> academyAnnex(b.sub(0, 0, -58, Rotation.CLOCKWISE_180, 7));
            case 8 -> garden(b.sub(0, 0, 58, Rotation.NONE, 8));
            default -> {
            }
        }
    }

    /** Terrain, paving and streets, the 12-high outer wall with its Sekkiseki core, the White Road Gate and Jidanbo. */
    private static void grounds(Builder b) {
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState kerb = SiteBlocks.sekkiseki();
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState roof = SiteBlocks.seireiteiRoof();

        b.clearAbove(-81, -81, 81, 81, 1);
        b.foundation(-81, -81, 81, 81, -1, 24, s(Blocks.STONE));
        b.columns(-80, -80, 80, 80, (x, z) -> {
            int ax = Math.abs(x);
            int az = Math.abs(z);
            double d = Math.sqrt(x * x + z * z);
            boolean avenueKerb = (az == 5 && ax >= 27) || (ax == 5 && az >= 27);
            boolean ringKerb = d >= 28.0 && d < 29.0 && ax > 5 && az > 5;
            b.set(x, 0, z, avenueKerb || ringKerb ? kerb : floor);
        });

        // the outer wall: three thick on a grey footing, white faces round a Sekkiseki core, an orange tiled ridge
        int m = OUTER_WALL;
        SoulDetail.seireiteiWall(b, -m, -m, m, m, OUTER_WALL_H, 1);
        b.walls(-m, 2, -m, m, OUTER_WALL_H, m, kerb);
        // buttress piers every 16 blocks on the inner face, a stone lantern between them
        for (int k = -64; k <= 64; k += 16) {
            for (int[] p : new int[][] {{k, -m + 2}, {k, m - 2}, {m - 2, k}, {-m + 2, k}}) {
                if (Math.abs(p[1]) <= 8 && p[0] == -m + 2) continue;
                b.pillar(p[0], p[1], 1, OUTER_WALL_H - 1, wall);
                b.set(p[0], 1, p[1], kerb);
            }
        }

        // the White Road Gate on the west side: a deep opening through the wall between double posts, a tiled
        // gatehouse roof standing over the wall's ridge, lanterns on both faces, the two great doors swung open
        int gw = GATE_HALF;
        int gh = GATE_H;
        b.air(-m - 2, 1, -gw, -m + 2, OUTER_WALL_H + 4, gw);
        BlockState post = Detail.pineLog(Y);
        for (int z : new int[] {-gw - 2, -gw - 1, gw + 1, gw + 2}) b.fill(-m - 1, 1, z, -m + 1, gh + 2, z, post);
        b.fill(-m - 2, gh + 1, -gw - 2, -m + 2, gh + 2, gw + 2, Detail.strippedPine(Direction.Axis.Z));
        b.fill(-m - 1, gh + 3, -gw - 2, -m + 1, OUTER_WALL_H + 1, gw + 2, wall);
        SoulDetail.orangeRoof(b, -m - 1, -gw - 3, -m + 1, gw + 3, OUTER_WALL_H + 2, 1);
        for (int z : new int[] {-gw + 1, gw - 1}) {
            b.set(-m - 2, gh, z, Detail.paperLantern(true));
            b.set(-m + 2, gh, z, Detail.paperLantern(true));
        }
        // the doors, folded back against the inner face of the wall either side
        for (int sgn : new int[] {-1, 1})
            b.fill(-m + 2, 1, sgn * (gw + 3), -m + 2, gh, sgn * (gw + 3 + gw), Detail.pinePlanks());
        b.fill(-m - 2, 0, -gw, -m + 2, 0, gw, kerb);
        b.guard(-79, 1, 0, Site.JIDANBO);

        // two walled noble compounds either side of the west avenue, their gates on the avenue
        compound(b.sub(-55, 0, 19, Rotation.NONE, 31), 31);
        compound(b.sub(-55, 0, -19, Rotation.CLOCKWISE_180, 32), 32);

        // stone lanterns along the avenues and round the hill
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);
        for (int x = -72; x <= -32; x += 10) {
            toro(b, x, 1, -6, lantern);
            toro(b, x, 1, 6, lantern);
        }
        for (int z : new int[] {-32, 32}) {
            toro(b, -6, 1, z, lantern);
            toro(b, 6, 1, z, lantern);
        }
        for (int[] p : new int[][] {{-21, -21}, {21, -21}, {21, 21}, {-21, 21}}) toro(b, p[0], 1, p[1], lantern);
        // and in the alley inside the wall
        for (int k = -70; k <= 70; k += 20) {
            toro(b, k, 1, -76, lantern);
            toro(b, k, 1, 76, lantern);
            toro(b, 76, 1, k, lantern);
            if (Math.abs(k) > 8) toro(b, -76, 1, k, lantern);
        }
    }

    /** Middle line and height of the Seireitei outer wall; half width and height of the White Road Gate's opening. */
    static final int OUTER_WALL = 79, OUTER_WALL_H = 12, GATE_HALF = 4, GATE_H = 9;

    /**
     * A noble house in its own frame, gate at -z: a white wall with an orange cap round a gravel court, a roofed gate,
     * a hall with an engawa and shoji under an orange hip roof (tatami, a low table and cushions inside), a white kura
     * storehouse, a black pine, stone lanterns and a water basin.
     */
    private static void compound(Builder b, int salt) {
        int hw = 18, z1 = -9, z2 = 8;
        b.columns(-hw + 1, z1 + 1, hw - 1, z2 - 1, (x, z) -> b.set(x, 0, z,
                pick(b, x, 0, z, 0.75, s(Blocks.GRAVEL), 0.12, s(Blocks.MOSS_BLOCK), SiteBlocks.soulGrass())));
        SoulDetail.seireiteiWall(b, -hw, z1, hw, z2, 4, 0);
        SoulDetail.roofedGate(b, z1, 2, 4);
        // the hall
        int hx1 = -14, hx2 = 4, hz1 = -3, hz2 = 5, cx = -5;
        SoulDetail.hall(b, hx1, hz1, hx2, hz2, 1, 6, 2, 4, Detail.pinePlanks());
        SoulDetail.shojiBand(b, hx1, hz1, hx2, hz2, 4, 3, 4);
        SoulDetail.doorway(b, cx, 1, hz1, 2, 4);
        b.fill(hx1 + 2, 2, hz1 + 2, hx2 - 2, 2, hz2 - 2, Detail.tatami());
        b.set(cx, 2, 1, Detail.teaTable());
        b.set(cx - 1, 2, 1, Detail.zabuton());
        b.set(cx + 1, 2, 1, Detail.zabuton());
        b.set(hx1 + 2, 2, hz2 - 2, Detail.bonsai());
        for (int x : new int[] {hx1 + 4, hx2 - 4}) b.set(x, 6, 1, Detail.paperLantern(true));
        // the walk from the gate, the kura, the garden
        line(b, 0, z1, cx, hz1 - 2, 0, SiteBlocks.seireiteiFloor());
        line(b, 1, z1, cx + 1, hz1 - 2, 0, SiteBlocks.seireiteiFloor());
        SoulDetail.kura(b.sub(12, 0, 2, Rotation.NONE, salt), 2, 2, 5);
        Detail.blackPine(b, 14, -6, 5, salt);
        Detail.toro(b, 3, 1, -7);
        Detail.toro(b, -3, 1, -7);
        SoulDetail.tsukubai(b, 8, -6);
        Detail.toro(b, -16, 1, -7);
    }

    /** Sokyoku Hill: the plateau's height, its radius, and the radius where the hill meets the streets. */
    static final int HILL_TOP = 24, HILL_PLATEAU = 7, HILL_FOOT = 27;

    /** Height of the hill's ground at a column: a plateau, then a rough rocky slope, 0 where it meets the streets. */
    private static int hillHeight(Builder b, int x, int z) {
        double d = Math.sqrt(x * x + z * z);
        if (d <= HILL_PLATEAU) return HILL_TOP;
        double f = (HILL_FOOT - d) / (HILL_FOOT - HILL_PLATEAU);
        if (f <= 0) return 0;
        double h = HILL_TOP * Math.pow(f, 0.8) + (Detail.clouds(b, x, z) - 0.5) * 5.0;
        return (int) Math.max(1, Math.min(HILL_TOP - 1, Math.round(h)));
    }

    /**
     * Sokyoku Hill: a craggy hill of grey rock rising from the middle of the court, grass and pines clinging to its
     * ledges, a paved plateau on top. Stone stairs cut straight through it east and west with walls either side and
     * lanterns on the landings. On the plateau the Sokyoku: a towering wooden scaffold of posts, beams and braces with
     * the great halberd hanging point-down inside it, and the execution pier running out north over the cliff to the
     * post where the condemned is bound.
     */
    private static void sokyokuHill(Builder b) {
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState grass = SiteBlocks.soulGrass();
        BlockState earth = SiteBlocks.soulDirt();
        BlockState core = SiteBlocks.sekkiseki();
        int R = HILL_FOOT;
        b.columns(-R, -R, R, R, (x, z) -> {
            int h = hillHeight(b, x, z);
            if (h <= 0) return;
            int steep = 0;
            for (int[] q : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) steep = Math.max(steep, h - hillHeight(b, x + q[0], z + q[1]));
            double d = Math.sqrt(x * x + z * z);
            for (int y = 1; y <= h; y++) {
                double n = b.noise(x, y, z);
                BlockState rock = y % 4 == 0 && n < 0.4 ? s(Blocks.ANDESITE) : n < 0.15 ? s(Blocks.TUFF) : n < 0.25 ? s(Blocks.COBBLESTONE) : s(Blocks.STONE);
                b.set(x, y, z, y >= h - 1 && steep <= 1 ? earth : rock);
            }
            if (d <= HILL_PLATEAU) b.set(x, h, z, d > HILL_PLATEAU - 1 ? core : floor);
            else if (steep <= 1) b.set(x, h, z, b.chance(x, h, z, 0.15) ? s(Blocks.MOSS_BLOCK) : grass);
            else if (steep <= 2 && b.chance(x, h, z, 0.4)) b.set(x, h, z, s(Blocks.MOSSY_COBBLESTONE));
        });
        // grass, ferns and pines on the ledges
        b.columns(-R, -R, R, R, (x, z) -> {
            int h = hillHeight(b, x, z);
            double d = Math.sqrt(x * x + z * z);
            if (h <= 0 || d <= HILL_PLATEAU + 1 || Math.abs(z) <= 3) return;
            if (b.get(x, h, z).getBlock() == grass.getBlock() && b.chance(x, 650, z, 0.25)) b.setIfOpen(x, h + 1, z, b.chance(x, 651, z, 0.5) ? s(Blocks.FERN) : s(Blocks.SHORT_GRASS));
        });
        int[][] pines = {{-12, -14, 0}, {13, 11, 2}, {-15, 9, 1}, {10, -16, 3}, {-4, 19, 2}, {18, -3, 0}};
        for (int[] p : pines) {
            if (!b.touches(p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3)) continue;
            Detail.blackPine(b.sub(p[0], hillHeight(b, p[0], p[1]), p[1], Rotation.NONE, 40 + p[2]), 0, 0, 4 + p[2] % 2, p[2]);
        }

        // the stairs: straight flights east and west from the plateau down to the ring road, cut through the rock
        for (int sgn : new int[] {1, -1}) {
            Direction up = sgn > 0 ? WEST : EAST;
            for (int i = HILL_PLATEAU - 1; i <= R + 2; i++) {
                int x = sgn * i;
                int y = HILL_TOP - (i - HILL_PLATEAU + 1);
                if (y < 1) break;
                for (int z = -2; z <= 2; z++) {
                    b.fill(x, 1, z, x, y - 1, z, core);
                    b.set(x, y, z, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, up, false));
                    b.air(x, y + 1, z, x, y + 5, z);
                }
                for (int z : new int[] {-3, 3}) {
                    b.fill(x, 1, z, x, y, z, s(Blocks.STONE_BRICKS));
                    b.set(x, y + 1, z, s(Blocks.STONE_BRICK_WALL));
                    if (i % 6 == 0) b.set(x, y + 2, z, Detail.stoneLantern());
                }
            }
        }

        // ---- the Sokyoku: a scaffold tower round the hanging halberd
        int y0 = HILL_TOP + 1;
        int sTop = SOKYOKU_TOP;
        BlockState beamX = Detail.strippedPine(Direction.Axis.X);
        BlockState beamZ = Detail.strippedPine(Direction.Axis.Z);
        for (int x : new int[] {-4, 4})
            for (int z : new int[] {-2, 2}) b.pillar(x, z, y0, sTop, Detail.pineLog(Y));
        for (int y = y0 + 5; y < sTop; y += 6) {
            b.fill(-5, y, -2, 5, y, -2, beamX);
            b.fill(-5, y, 2, 5, y, 2, beamX);
            b.fill(-4, y, -1, -4, y, 1, beamZ);
            b.fill(4, y, -1, 4, y, 1, beamZ);
        }
        // braces: stairs in the corners of each bay on the sides
        for (int y = y0; y < sTop - 2; y += 6)
            for (int x : new int[] {-4, 4}) {
                b.set(x, y + 4, -1, SiteBlocks.stair(Detail.pineStairs(), NORTH, true));
                b.set(x, y + 4, 1, SiteBlocks.stair(Detail.pineStairs(), SOUTH, true));
            }
        // the crown: a heavy beam with upturned ends, a tiled cap
        b.fill(-7, sTop + 1, -2, 7, sTop + 1, 2, beamX);
        b.fill(-6, sTop + 2, -1, 6, sTop + 2, 1, Detail.orangeKawara());
        b.fill(-6, sTop + 3, 0, 6, sTop + 3, 0, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        for (int sgn : new int[] {-1, 1}) {
            b.fill(sgn * 8, sTop + 1, -2, sgn * 8, sTop + 1, 2, SiteBlocks.stair(Detail.pineStairs(), sgn > 0 ? WEST : EAST, true));
            b.set(sgn * 7, sTop + 2, 0, SiteBlocks.stair(Detail.orangeKawaraStairs(), sgn > 0 ? EAST : WEST, false));
        }
        // the halberd: chains from the crown, a gold guard, an iron blade narrowing to the point
        b.fill(-1, sTop - 3, 0, -1, sTop, 0, SiteBlocks.mc("iron_chain"));
        b.fill(1, sTop - 3, 0, 1, sTop, 0, SiteBlocks.mc("iron_chain"));
        b.fill(0, sTop - 6, 0, 0, sTop, 0, log(Blocks.STRIPPED_DARK_OAK_LOG, Y));
        b.fill(-2, sTop - 7, 0, 2, sTop - 7, 0, s(Blocks.GOLD_BLOCK));
        b.fill(-1, sTop - 10, 0, 1, sTop - 8, 0, s(Blocks.IRON_BLOCK));
        b.fill(0, sTop - 13, 0, 0, sTop - 11, 0, s(Blocks.IRON_BLOCK));
        b.set(0, sTop - 14, 0, SiteBlocks.with(SiteBlocks.mc("lightning_rod"), "facing", "down"));
        // the plateau's lanterns
        for (int[] q : new int[][] {{-6, -4}, {6, -4}, {-6, 4}, {6, 4}}) SoulDetail.tallToro(b, q[0], y0, q[1]);

        // the execution pier: a plank walk with rails out north over the cliff on tall posts, the binding post at its end
        int pz = -SOKYOKU_PIER;
        for (int z = -HILL_PLATEAU; z >= pz; z--) {
            b.fill(-1, HILL_TOP, z, 1, HILL_TOP, z, Detail.pinePlanks());
            b.set(-2, HILL_TOP + 1, z, Detail.pineFence());
            b.set(2, HILL_TOP + 1, z, Detail.pineFence());
            if (Math.floorMod(z, 4) == 0)
                for (int x : new int[] {-2, 2}) {
                    int g = hillHeight(b, x, z);
                    b.fill(x, g + 1, z, x, HILL_TOP, z, Detail.pineLog(Y));
                }
        }
        b.fill(-2, HILL_TOP, pz - 1, 2, HILL_TOP, pz - 1, Detail.pinePlanks());
        b.pillar(0, pz - 1, HILL_TOP + 1, HILL_TOP + 7, Detail.pineLog(Y));
        b.fill(-2, HILL_TOP + 6, pz - 1, 2, HILL_TOP + 6, pz - 1, beamX);
        b.set(0, HILL_TOP + 3, pz, SiteBlocks.mc("iron_chain"));
    }

    /** Top of the Sokyoku scaffold; length of the execution pier from the hill's centre. */
    static final int SOKYOKU_TOP = 45, SOKYOKU_PIER = 17;


    /**
     * One division's barracks in its own frame (gate at -z): a walled yard with a duel ring (radius 8, centred on the
     * captain's home), a hall in Seireitei style with the division number above its door, a chest inside, the captain
     * beside the ring and 2-4 unseated Soul Reapers. Each division's yard has its own character.
     */
    private static void barracks(Builder b, Div div, int W, int D) {
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState lantern = SiteBlocks.lantern(div == Div.SECOND ? Blocks.SOUL_LANTERN : Blocks.LANTERN, false);
        boolean grand = div == Div.FIRST;
        int R = 8;
        int ringZ = -D + 11;
        int hz1 = ringZ + R + 4;
        int hz2 = D - 3;
        int hw = grand ? W - 4 : W - 5;
        int top = grand ? 13 : 12;

        // the yard floor, then the ring marked in it
        b.columns(-W + 1, -D + 1, W - 1, D - 1, (x, z) -> b.set(x, 0, z, yardFloor(b, div, x, z, floor)));
        BlockState ringLine = SiteBlocks.mc(div.colour + "_concrete");
        BlockState ringIn = div == Div.ELEVENTH ? s(Blocks.COARSE_DIRT) : s(Blocks.SMOOTH_SANDSTONE);
        b.columns(-R - 1, ringZ - R - 1, R + 1, ringZ + R + 1, (x, z) -> {
            double d = Math.sqrt(x * x + (z - ringZ) * (z - ringZ));
            if (d <= R + 0.5) b.set(x, 0, z, d >= R - 0.5 ? ringLine : ringIn);
        });

        // the yard wall with its tiled cap, the roofed gate, the division's colour hung either side of it
        SoulDetail.seireiteiWall(b, -W, -D, W, D, YARD_WALL_H, 0);
        if (div == Div.ELEVENTH) {
            // the Eleventh's wall is battered: chunks knocked out, cracked stone patched in
            b.columns(-W - 1, -D - 1, W + 1, D + 1, (x, z) -> {
                if (Math.abs(x) != W && Math.abs(z) != D) return;
                double n = b.noise(x, 3, z);
                if (n < 0.08) b.air(x, 3, z, x, YARD_WALL_H + 3, z);
                else if (n < 0.2) b.set(x, 3, z, s(Blocks.CRACKED_STONE_BRICKS));
            });
        }
        SoulDetail.roofedGate(b, -D, 3, YARD_WALL_H);
        BlockState flag = SiteBlocks.mc(div.colour + "_wool");
        for (int x : new int[] {-6, 6}) b.fill(x, 2, -D - 1, x, YARD_WALL_H - 1, -D - 1, flag);

        // the hall on a grey plinth: engawa, dark posts proud of white walls, shoji, an orange hip roof
        int fy = 2;
        b.fill(-hw - 2, 1, hz1 - 1, hw + 2, fy - 1, hz2 + 2, SoulDetail.footing());
        int ridge = SoulDetail.hall(b, -hw, hz1, hw, hz2, fy, top, 2, 5, planks);
        SoulDetail.shojiBand(b, -hw, hz1, hw, hz2, 5, fy + 2, fy + 4);
        SoulDetail.shojiBand(b, -hw, hz1, hw, hz2, 5, top - 2, top - 2);
        SoulDetail.doorway(b, 0, 1, hz1, fy + 1, fy + 3);
        SoulDetail.steps(b, -3, 3, hz1 - 2, fy, Blocks.STONE_BRICK_STAIRS, SoulDetail.footing());
        if (grand) {
            // the First's hall wears gold on its ridge ends and a second, smaller roof over the ridge
            b.fill(-hw + 6, ridge - 1, (hz1 + hz2) / 2 - 1, hw - 6, ridge + 1, (hz1 + hz2) / 2 + 1, wall);
            SoulDetail.orangeRoof(b, -hw + 6, (hz1 + hz2) / 2 - 1, hw - 6, (hz1 + hz2) / 2 + 1, ridge + 2, 1);
            b.set(-hw + 5, ridge + 3, (hz1 + hz2) / 2, s(Blocks.GOLD_BLOCK));
            b.set(hw - 5, ridge + 3, (hz1 + hz2) / 2, s(Blocks.GOLD_BLOCK));
        }
        plaque(b, div.number, hz1, top);
        for (int x : new int[] {-3, 3}) b.set(x, top, hz1 - 1, Detail.paperLantern(true));

        // inside: a runner to the dais, weapon racks, lanterns, the chest
        int ix = hw - 2;
        int iz2 = hz2 - 2;
        b.fill(-1, fy + 1, hz1 + 2, 1, fy + 1, iz2 - 2, SiteBlocks.mc(div.colour + "_carpet"));
        b.fill(-4, fy + 1, iz2 - 1, 4, fy + 1, iz2, SiteBlocks.slab(Detail.pineSlab(), false));
        b.chest(0, fy + 1, iz2, NORTH, div.table);
        for (int x : new int[] {-ix, ix}) {
            for (int z = hz1 + 3; z <= iz2 - 1; z += 2) b.pillar(x, z, fy + 1, fy + 2, Detail.pineFence());
            b.fill(x, fy + 3, hz1 + 3, x, fy + 3, iz2 - 1, SiteBlocks.slab(Detail.pineSlab(), true));
            b.set(x, fy + 4, hz1 + 3, lantern);
            b.set(x, fy + 4, iz2 - 1, lantern);
        }
        b.set(-3, fy + 2, iz2, lantern);
        b.set(3, fy + 2, iz2, lantern);
        for (int x = -hw + 5; x <= hw - 5; x += 5)
            for (int z = hz1 + 4; z <= iz2 - 2; z += 5) b.set(x, top, z, Detail.paperLantern(true));

        // light in the yard
        for (int x : new int[] {-W + 2, W - 2}) {
            toro(b, x, 1, -D + 2, lantern);
            toro(b, x, 1, hz1 - 2, lantern);
        }
        yardCharacter(b, div, W, D, ringZ, R, hz1, lantern);

        // residents: 2-4 Soul Reapers, the captain beside the ring with the ring as his home
        int n = 2 + b.random.nextInt(3);
        int[][] spots = {{-W + 4, ringZ}, {W - 4, ringZ}, {-6, hz1 - 2}, {6, hz1 - 2}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], Site.SOUL_REAPERS, i < n);
        b.guardHome(R + 2, 1, ringZ, div.captain, true, 0, 1, ringZ, 24);
    }

    /** Height of a barracks yard wall (its cap sits above). */
    static final int YARD_WALL_H = 4;

    private static BlockState yardFloor(Builder b, Div div, int x, int z, BlockState floor) {
        return switch (div) {
            case FIRST -> Math.abs(x) <= 2 ? SiteBlocks.sekkiseki() : floor;
            case SECOND -> pick(b, x, 0, z, 0.55, s(Blocks.POLISHED_BLACKSTONE), 0.3, s(Blocks.DEEPSLATE_TILES), floor);
            case SIXTH -> Math.abs(x) <= 1 ? s(Blocks.SMOOTH_STONE) : floor;
            case TENTH -> Math.abs(x) <= 1 ? s(Blocks.PACKED_ICE) : pick(b, x, 0, z, 0.12, s(Blocks.SNOW_BLOCK), 0, floor, floor);
            case ELEVENTH -> {
                double n = b.noise(x, 0, z);
                yield n < 0.14 ? s(Blocks.COBBLESTONE) : n < 0.26 ? s(Blocks.GRAVEL) : n < 0.34 ? s(Blocks.CRACKED_STONE_BRICKS)
                        : n < 0.42 ? s(Blocks.COARSE_DIRT) : n < 0.46 ? SiteBlocks.mc("black_concrete") : floor;
            }
        };
    }

    /** What makes each yard its own: cherry trees, ice, scars, bareness, grandeur. */
    private static void yardCharacter(Builder b, Div div, int W, int D, int ringZ, int R, int hz1, BlockState lantern) {
        switch (div) {
            case SIXTH -> {
                for (int x : new int[] {-W + 5, W - 5})
                    for (int z : new int[] {-D + 5, hz1 - 3}) cherry(b, x, z);
                for (int z : new int[] {ringZ - 4, ringZ + 4}) {
                    toro(b, -R - 3, 1, z, lantern);
                    toro(b, R + 3, 1, z, lantern);
                }
            }
            case TENTH -> {
                for (int x = -W + 1; x <= W - 1; x++)
                    for (int z = -D + 1; z <= D - 1; z++) {
                        double dr = Math.sqrt(x * x + (z - ringZ) * (z - ringZ));
                        if (dr > R + 1 && Math.abs(x) > 1 && z < hz1 - 2 && b.chance(x, 1, z, 0.15)) b.setIfOpen(x, 1, z, s(Blocks.SNOW));
                    }
                for (int[] q : new int[][] {{-W + 3, -D + 3}, {W - 3, -D + 3}, {-W + 3, hz1 - 4}, {W - 3, hz1 - 4}}) {
                    int h = 3 + (int) (b.noise(q[0], 7, q[1]) * 3);
                    b.pillar(q[0], q[1], 1, h, s(Blocks.PACKED_ICE));
                    b.set(q[0], h + 1, q[1], s(Blocks.BLUE_ICE));
                }
                b.set(-4, 7, -D, SiteBlocks.mc("light_blue_concrete"));
                b.set(4, 7, -D, SiteBlocks.mc("light_blue_concrete"));
            }
            case ELEVENTH -> {
                for (int i = 0; i < 6; i++) {
                    int x = b.random.nextInt(2 * W - 4) - W + 2;
                    int z = b.random.nextInt(2 * D - 4) - D + 2;
                    if (Math.abs(x) <= R + 1 && Math.abs(z - ringZ) <= R + 1) continue;
                    if (z >= hz1 - 2) continue;
                    b.set(x, 1, z, s(Blocks.COBBLESTONE));
                    if (b.chance(x, 2, z, 0.5)) b.set(x, 2, z, SiteBlocks.slab(Blocks.COBBLESTONE_SLAB, false));
                }
                b.dummy(-W + 3, 1, -D + 6, SOUTH);
                b.dummy(W - 3, 1, -D + 8, SOUTH);
            }
            case SECOND -> {
                // spare: a single dark training post and nothing else
                b.pillar(-W + 4, -D + 4, 1, 3, s(Blocks.DARK_OAK_FENCE));
                b.set(-W + 4, 4, -D + 4, SiteBlocks.mc("black_carpet"));
            }
            case FIRST -> {
                for (int x : new int[] {-6, 6}) {
                    b.set(x, 1, hz1 - 3, s(Blocks.POLISHED_BLACKSTONE));
                    b.set(x, 2, hz1 - 3, s(Blocks.CAMPFIRE));
                }
                for (int x : new int[] {-W + 4, W - 4}) {
                    b.pillar(x, ringZ, 1, 2, s(Blocks.CHISELED_STONE_BRICKS));
                    b.set(x, 3, ringZ, s(Blocks.GOLD_BLOCK));
                    b.set(x, 4, ringZ, lantern);
                }
            }
        }
    }

    private static void cherry(Builder b, int x, int z) {
        b.blob(x, 6, z, 2.6, 1.8, 2.6, SiteBlocks.leaves(Blocks.CHERRY_LEAVES), null, 0.3);
        b.pillar(x, z, 1, 5, log(Blocks.CHERRY_LOG, Y));
        b.setIfOpen(x + 1, 1, z, SiteBlocks.mc("pink_petals"));
    }

    /** 3 x 5 digits, top row first. */
    private static final String[][] DIGITS = {
            {"###", "#.#", "#.#", "#.#", "###"}, {".#.", "##.", ".#.", ".#.", "###"}, {"###", "..#", "###", "#..", "###"},
            {"###", "..#", ".##", "..#", "###"}, {"#.#", "#.#", "###", "..#", "..#"}, {"###", "#..", "###", "..#", "###"},
            {"###", "#..", "###", "#.#", "###"}, {"###", "..#", "..#", "..#", "..#"}, {"###", "#.#", "###", "#.#", "###"},
            {"###", "#.#", "###", "..#", "###"}};

    /**
     * The division number in white on a black board framed in dark wood, set into the hall's front wall (z) over the
     * door, its top row at {@code yTop}. Read from the yard (looking +z), left to right runs towards -x.
     */
    private static void plaque(Builder b, int number, int z, int yTop) {
        String text = Integer.toString(number);
        int w = text.length() * 4 - 1;
        int left = (w + 1) / 2; // x of the board's left edge as seen from the yard
        BlockState board = SiteBlocks.mc("black_wool");
        BlockState ink = SiteBlocks.mc("white_wool");
        BlockState frame = s(Blocks.DARK_OAK_PLANKS);
        int y0 = yTop - 6;
        b.fill(-left, y0, z, left, yTop, z, frame);
        b.fill(-left + 1, y0 + 1, z, left - 1, yTop - 1, z, board);
        for (int c = 0; c < text.length(); c++) {
            String[] glyph = DIGITS[text.charAt(c) - '0'];
            for (int row = 0; row < 5; row++)
                for (int col = 0; col < 3; col++) {
                    if (glyph[row].charAt(col) != '#') continue;
                    int x = left - 1 - (c * 4 + col);
                    b.set(x, yTop - 1 - row, z, ink);
                }
        }
    }

    /** The Shin'o Academy annex in its own frame: a walled court, a classroom and an archive of books with 4-6 chests. */
    private static void academyAnnex(Builder b) {
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState roof = SiteBlocks.seireiteiRoof();
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.DARK_OAK_LOG, Y);
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);
        int W = 18;
        b.columns(-W + 1, -W + 1, W - 1, W - 1, (x, z) -> b.set(x, 0, z, Math.abs(x) <= 1 ? s(Blocks.SMOOTH_STONE)
                : z < -6 && Math.abs(x) > 4 ? pick(b, x, 0, z, 0.85, s(Blocks.GRAVEL), 0, floor, floor) : floor));
        SoulDetail.seireiteiWall(b, -W, -W, W, W, YARD_WALL_H, 0);
        SoulDetail.roofedGate(b, -W, 2, YARD_WALL_H);

        int x1 = -15;
        int x2 = 15;
        int z1 = -4;
        int z2 = 14;
        int fy = 2;
        int top = 9;
        b.fill(x1 - 2, 1, z1 - 1, x2 + 2, fy - 1, z2 + 2, SoulDetail.footing());
        SoulDetail.hall(b, x1, z1, x2, z2, fy, top, 2, 5, planks);
        SoulDetail.shojiBand(b, x1, z1, x2, z2, 5, fy + 2, fy + 4);
        for (int cx0 : new int[] {-8, 8}) {
            SoulDetail.doorway(b, cx0, 1, z1, fy + 1, fy + 3);
            SoulDetail.steps(b, cx0 - 1, cx0 + 1, z1 - 2, fy, Blocks.STONE_BRICK_STAIRS, SoulDetail.footing());
            b.set(cx0 - 2, top, z1 - 1, Detail.paperLantern(true));
            b.set(cx0 + 2, top, z1 - 1, Detail.paperLantern(true));
        }
        // the partition between classroom and archive, with a doorway through it
        b.fill(0, fy + 1, z1 + 2, 0, top, z2 - 2, wall);
        b.pillar(0, z1 + 2, fy + 1, top, SoulDetail.post());
        b.pillar(0, z2 - 2, fy + 1, top, SoulDetail.post());
        b.air(0, fy + 1, 4, 0, fy + 3, 5);

        // the classroom: low desks and cushions in rows, a blackboard, two practice dummies
        for (int z = 0; z <= 9; z += 3)
            for (int x = -12; x <= -3; x += 3) {
                b.set(x, fy + 1, z, Detail.teaTable());
                b.set(x, fy + 1, z - 1, Detail.zabuton());
            }
        b.fill(-11, fy + 2, z2 - 1, -4, fy + 4, z2 - 1, SiteBlocks.mc("black_concrete"));
        b.dummy(-13, fy + 1, 11, NORTH);
        b.dummy(-2, fy + 1, 11, NORTH);
        for (int x : new int[] {-12, -4})
            for (int z : new int[] {1, 9}) b.set(x, top, z, Detail.paperLantern(true));

        // the archive: rows of shelves with a cross aisle, lanterns on top, lecterns, 4-6 chests along the back
        for (int x : new int[] {3, 6, 9, 12})
            for (int z = -1; z <= 10; z++) {
                if (z == 4 || z == 5) continue;
                for (int y = fy + 1; y <= fy + 3; y++) b.set(x, y, z, b.chance(x, y, z, 0.2) ? s(Blocks.CHISELED_BOOKSHELF) : s(Blocks.BOOKSHELF));
                if (z == 0 || z == 9) b.set(x, fy + 4, z, lantern);
            }
        b.set(2, fy + 1, z1 + 2, s(Blocks.LECTERN));
        b.set(13, fy + 1, z1 + 2, s(Blocks.LECTERN));
        int chests = 4 + b.random.nextInt(3);
        int[] cx = {2, 4, 7, 10, 11, 13};
        for (int i = 0; i < chests; i++) b.chest(cx[i], fy + 1, z2 - 2, NORTH, "seireitei_archive");
        b.set(8, fy + 1, 4, lantern);
        b.set(8, top, 4, Detail.paperLantern(true));

        // the court: makiwara, stone lanterns, a pine in each front corner
        for (int x : new int[] {-12, -9, 9, 12}) SoulDetail.makiwara(b, x, -11);
        for (int x : new int[] {-W + 3, W - 3}) SoulDetail.tallToro(b, x, 1, z1 - 3);
        for (int x : new int[] {-3, 3}) SoulDetail.tallToro(b, x, 1, -W + 3);
        Detail.blackPine(b, -W + 3, -W + 4, 5, 1);
        Detail.blackPine(b, W - 3, -W + 4, 6, 3);
    }

    /**
     * A quiet garden south of the hill inside a low white wall: a pond with lily pads and an arched bridge, a tea
     * pavilion on the far bank reached by stepping stones, cherry trees, black pines, stone lanterns.
     */
    private static void garden(Builder b) {
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);
        SoulDetail.seireiteiWall(b, -18, -18, 18, 18, 2, 0);
        b.air(-2, 1, -19, 2, 5, -17);
        for (int sgn : new int[] {-1, 1}) b.air(sgn * 18 - 1, 1, -2, sgn * 18 + 1, 5, 2);
        b.columns(-18, -18, 18, 18, (x, z) -> {
            double d = Math.sqrt(x * x + z * z);
            if (d <= 7) {
                b.set(x, -2, z, s(Blocks.STONE));
                b.set(x, -1, z, s(Blocks.WATER));
                b.set(x, 0, z, s(Blocks.WATER));
                if (b.chance(x, 1, z, 0.08) && d < 6) b.set(x, 1, z, s(Blocks.LILY_PAD));
            } else if (d <= 8) {
                b.set(x, 0, z, s(Blocks.MOSSY_COBBLESTONE));
            } else if (d <= 16) {
                b.set(x, 0, z, pick(b, x, 0, z, 0.7, SiteBlocks.soulGrass(), 0.2, s(Blocks.MOSS_BLOCK), s(Blocks.GRAVEL)));
            }
        });
        // an arched bridge across the pond: half a block up at a time
        for (int x = -7; x <= 7; x++) {
            int ax = Math.abs(x);
            int y = ax >= 5 ? 1 : 2;
            boolean half = ax == 6 || ax == 4;
            BlockState deck = half ? SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false) : s(Blocks.DARK_OAK_PLANKS);
            b.fill(x, y, -1, x, y, 1, deck);
            b.set(x, y + 1, -2, s(Blocks.DARK_OAK_FENCE));
            b.set(x, y + 1, 2, s(Blocks.DARK_OAK_FENCE));
            if (ax == 7) b.fill(x, 1, -1, x, 1, 1, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));
        }
        for (int[] q : new int[][] {{-12, -12}, {12, -12}, {-12, 12}}) cherry(b, q[0], q[1]);
        Detail.blackPine(b, -15, 3, 5, 1);
        Detail.blackPine(b, 15, -4, 6, 3);
        for (int[] q : new int[][] {{-10, 0}, {10, 0}, {0, -11}}) toro(b, q[0], 1, q[1], lantern);
        // the tea pavilion and the stones to it
        SoulDetail.azumaya(b, 12, 12, 0);
        Detail.steppingStones(b, 8, 1, 11, 9, s(Blocks.SMOOTH_STONE));
        SoulDetail.tsukubai(b, 9, 14);
        Detail.garden(b, -18, -18, 18, 18, 0.12, 61, s(Blocks.SHORT_GRASS), s(Blocks.FERN), SiteBlocks.mc("pink_petals"));
    }

    // ================================================================ Shiba House

    /**
     * Kukaku Shiba's house: a low, wide house; two giant stone arms rising from the ground either side holding a banner
     * between their fists on a pole; behind it the tall barrel of the cannon. Under the barrel, reached by a stair from
     * the house, the cellar firing chamber with the Kakaku Cannon in its floor and open air above it up the barrel.
     */
    static void shibaHouse(Builder b) {
        BlockState stone = s(Blocks.STONE_BRICKS);
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.DARK_OAK_LOG, Y);
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);

        Detail.terrace(b, -18, -14, 18, 18, 12, s(Blocks.STONE), s(Blocks.STONE_BRICKS));
        b.columns(-18, -14, 18, 18, (x, z) -> b.set(x, 0, z, Math.abs(x) <= 1 && z < -6 ? s(Blocks.DIRT_PATH)
                : pick(b, x, 0, z, 0.12, SiteBlocks.soulDirt(), 0.05, s(Blocks.COARSE_DIRT), SiteBlocks.soulGrass())));

        // ---- the cellar, dug first: walls of stone brick, a dark floor, the stair down from the house
        int f = -8;
        b.fill(-7, f - 1, 5, 7, 0, 18, stone);
        b.air(-6, f + 1, 7, 6, -1, 17);
        b.fill(-6, f, 7, 6, f, 17, s(Blocks.POLISHED_ANDESITE));
        b.fill(3, f, -2, 6, -1, 6, stone);
        for (int k = 0; k < 7; k++) {
            int z = -1 + k;
            int y = -1 - k;
            for (int x = 4; x <= 5; x++) {
                b.set(x, y, z, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, NORTH, false));
                b.air(x, y + 1, z, x, y + 3, z);
            }
        }
        b.fill(4, f, 6, 5, f, 6, s(Blocks.POLISHED_ANDESITE));
        b.air(4, f + 1, 6, 5, f + 3, 6);
        // the cannon in the floor under the barrel's axis, a ring of chiseled stone round it
        int bz = 12;
        for (int x = -1; x <= 1; x++)
            for (int z = bz - 1; z <= bz + 1; z++) b.set(x, f, z, s(Blocks.CHISELED_STONE_BRICKS));
        b.set(0, f, bz, SiteBlocks.kakakuCannon());
        // the cellar's things: the chest, fireworks crates, lanterns
        b.chest(-5, f + 1, 16, EAST, "shiba_house");
        b.fill(-6, f + 1, 8, -6, f + 2, 10, SiteBlocks.mc("red_wool"));
        b.set(-5, f + 1, 8, SiteBlocks.mc("white_wool"));
        b.set(6, f + 1, 16, s(Blocks.BARREL));
        b.set(6, f + 1, 15, s(Blocks.BARREL));
        for (int[] q : new int[][] {{-4, 9}, {4, 15}, {-4, 15}}) b.set(q[0], -1, q[1], SiteBlocks.lantern(Blocks.LANTERN, true));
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
                b.set(x, 5, z, SiteBlocks.slab(Blocks.STONE_BRICK_SLAB, false));
                b.fill(x, barrelTop - 1, z, x, barrelTop, z, s(Blocks.POLISHED_BLACKSTONE_BRICKS));
                b.set(x, barrelTop - 2, z, s(Blocks.IRON_BLOCK));
            } else if (d <= outer + 2.2) {
                b.set(x, 1, z, pick(b, x, 1, z, 0.3, s(Blocks.MOSSY_STONE_BRICKS), 0, stone, stone));
            }
        });

        // ---- the house: low and wide on a stone sill, dark posts proud of plaster, shoji, a dark kawara hip roof
        int hx = SHIBA_HOUSE_X;
        int hz = SHIBA_HOUSE_Z;
        int top = SHIBA_HOUSE_TOP;
        b.fill(-hx - 1, 0, -hz - 1, hx + 1, 0, hz + 1, Detail.engawa());
        b.fill(-hx + 1, 0, -hz + 1, hx - 1, 0, hz - 1, planks);
        b.air(-hx + 1, 1, -hz + 1, hx - 1, top, hz - 1);
        Detail.frameWalls(b, -hx, -hz, hx, hz, 1, top, Detail.pineLog(Y), Detail.plaster(), Detail.pinePlanks(), 5, true);
        SoulDetail.shojiBand(b, -hx, -hz, hx, hz, 5, 2, 3);
        Detail.hipRoof(b, -hx, -hz, hx, hz, top + 1, 2, Detail.kawaraStairs(), Detail.kawaraSlab(), Detail.kawara(), Detail.pineStairs());
        SoulDetail.doorway(b, 0, 1, -hz, 1, 3);
        b.fill(-1, top - 1, -hz + 1, 1, top - 1, -hz + 1, SiteBlocks.mc("red_wool")); // the noren over the door
        for (int x : new int[] {-3, 3}) b.set(x, top, -hz - 1, Detail.paperLantern(true));
        // inside: mats, a low table, crates of fireworks, the stairwell with its rail
        b.fill(-8, 1, -3, -2, 1, 3, Detail.tatami());
        b.set(-5, 1, 0, Detail.teaTable());
        b.set(-6, 1, 0, Detail.zabuton());
        b.set(-4, 1, 0, Detail.zabuton());
        b.fill(7, 1, 2, 8, 1, 3, SiteBlocks.mc("red_wool"));
        b.set(8, 2, 3, SiteBlocks.mc("white_wool"));
        b.set(7, 1, -3, s(Blocks.BARREL));
        b.fill(3, 1, -2, 3, 1, 2, s(Blocks.DARK_OAK_FENCE));
        b.fill(6, 1, -2, 6, 1, 2, s(Blocks.DARK_OAK_FENCE));
        b.set(-8, 1, 3, lantern);
        b.set(0, 1, 3, s(Blocks.BARREL));
        b.set(0, 2, 3, lantern);
        b.set(-5, top, -1, Detail.paperLantern(true));
        b.set(5, top, 2, Detail.paperLantern(true));
        b.air(4, 0, -1, 5, 0, 1); // the stairwell through the house floor

        // ---- the yard: a stone walk between lanterns, a bamboo fence along the front, fireworks stacked to dry
        for (int z = -14; z <= -hz - 2; z++) b.fill(-1, 0, z, 1, 0, z, Math.abs(z) % 3 == 0 ? s(Blocks.STONE_BRICKS) : s(Blocks.GRAVEL));
        b.fill(-1, 0, -hz - 2, 1, 0, -hz - 2, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));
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
        Detail.blackPine(b, 16, -10, 5, 3);
        Detail.garden(b, -18, -14, 18, 18, 0.1, 51, s(Blocks.SHORT_GRASS), s(Blocks.FERN), s(Blocks.SHORT_GRASS));
        b.set(7, 2, -3, lantern);

        // ---- the two stone arms and the banner between their fists
        int pole = SHIBA_POLE;
        for (int sgn : new int[] {-1, 1}) arm(b, sgn * SHIBA_ARM_X, sgn, pole);
        b.fill(-SHIBA_ARM_X, pole, 0, SHIBA_ARM_X, pole, 0, log(Blocks.STRIPPED_DARK_OAK_LOG, Direction.Axis.X));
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
                    pick(b, x, 1, z, 0.3, s(Blocks.COBBLESTONE), 0.2, s(Blocks.MOSSY_COBBLESTONE), rock));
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
