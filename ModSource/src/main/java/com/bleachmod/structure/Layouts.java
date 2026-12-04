package com.bleachmod.structure;

import static net.minecraft.core.Direction.EAST;
import static net.minecraft.core.Direction.NORTH;
import static net.minecraft.core.Direction.SOUTH;
import static net.minecraft.core.Direction.WEST;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The six layouts of Design/Structures.md, in local coordinates (see {@link Builder}): y 0 is the ground (or cavern
 * floor) line at the centre, -z is the front. Each method describes the whole place; the builder keeps the slice of
 * the chunk being generated. Order inside a method matters: terrain first, then shells, then what stands inside.
 */
final class Layouts {
    private Layouts() {
    }

    private static BlockState log(BlockState s, Direction.Axis axis) {
        return s.hasProperty(RotatedPillarBlock.AXIS) ? s.setValue(RotatedPillarBlock.AXIS, axis) : s;
    }

    // ================================================================ Urahara Shop (Overworld)

    /** Floor, ceiling, half width and painted-horizon height of the training ground under the Urahara Shop. */
    static final int SHOP_CAVE_FLOOR = -22;
    static final int SHOP_CAVE_CEIL = -9;
    static final int SHOP_CAVE_R = 16;

    /**
     * A small old candy shop in a walled yard: a stone plinth, black pine posts standing proud of white plaster walls,
     * glazed display windows either side of an open sliding front, a tiled awning with the shop's sign board above it,
     * and a blue kawara hip roof with wide eaves. Inside, a packed-earth shop floor with shelves of stock, a counter,
     * a small tatami nook and, behind the counter, the hatch. Under it a long ladder drops into the vast training ground,
     * a rocky desert under a painted sky, with a hot spring in one corner.
     */
    static void uraharaShop(Builder b) {
        BlockState plinth = Blocks.STONE_BRICKS.defaultBlockState();
        BlockState post = Detail.pineLog(Direction.Axis.Y);
        BlockState plaster = Detail.plaster();
        BlockState planks = Detail.pinePlanks();
        BlockState doma = SiteBlocks.mc("packed_mud");
        BlockState stone = Blocks.STONE.defaultBlockState();
        Block tileStairs = Detail.kawaraStairs();

        // ---- ground: a level plot (garden, yard, the shop) with retaining walls where the hill stands higher
        Detail.terrace(b, -12, -15, 12, 11, 12, Blocks.COBBLESTONE.defaultBlockState(), plinth);
        b.fill(-12, 0, -15, 12, 0, 11, Blocks.GRASS_BLOCK.defaultBlockState());

        // ---- the training ground, dug before the shop so the shop floor and shaft come out on top of it
        int floor = SHOP_CAVE_FLOOR;
        int ceil = SHOP_CAVE_CEIL;
        int r = SHOP_CAVE_R;
        Detail.trainingGround(b, r, floor, ceil, 6);
        // rock spires and boulders, kept off the ladder's foot (3, 1) and the chest corner
        int[][] spires = {{-9, -8, 11}, {9, -10, 8}, {-11, 4, 7}, {10, 9, 9}, {-3, -12, 5}};
        for (int[] sp : spires) Detail.spire(b, sp[0], sp[1], floor, sp[2] - b.random.nextInt(3), 2.0 + b.random.nextDouble());
        for (int i = 0; i < 5; i++) {
            int bx = b.random.nextInt(25) - 12;
            int bz = b.random.nextInt(25) - 12;
            if (Math.abs(bx - 3) < 4 && Math.abs(bz - 1) < 4) continue;
            b.blob(bx, floor + 1, bz, 1.6, 1.2, 1.4, stone, null, 0.3);
        }
        // the hot spring in the far corner: a rock-rimmed pool, steam from a campfire under a grate
        for (int x = -14; x <= -8; x++)
            for (int z = 9; z <= 14; z++) {
                double e = Math.pow((x + 11) / 3.4, 2) + Math.pow((z - 11.5) / 2.8, 2);
                if (e <= 1.0) {
                    b.set(x, floor - 1, z, stone);
                    b.set(x, floor, z, Blocks.WATER.defaultBlockState());
                } else if (e <= 1.6) {
                    b.set(x, floor + 1, z, (b.chance(x, floor, z, 0.5) ? Blocks.MOSSY_COBBLESTONE : Blocks.COBBLESTONE).defaultBlockState());
                }
            }
        // the camp by the ladder's foot: meditation mats, a spirit lantern on a crate, a sword rack, the chest
        b.fill(-2, floor + 1, 12, 2, floor + 1, 14, Detail.meditationMat());
        b.chest(0, floor + 1, 15, NORTH, "urahara_shop_training");
        b.set(2, floor + 1, 15, Blocks.BARREL.defaultBlockState());
        b.set(2, floor + 2, 15, Detail.spiritLantern());
        b.set(-2, floor + 1, 15, Blocks.BARREL.defaultBlockState());
        b.set(-2, floor + 2, 15, Detail.kettle(NORTH));
        b.set(-3, floor + 1, 13, Detail.swordStand(EAST, false));

        // ---- the shaft under the hatch, a ladder down the whole way on a stone column
        b.fill(2, ceil, 0, 4, -1, 2, stone);
        b.pillar(3, 2, floor + 1, ceil, plinth);
        for (int y = floor + 1; y <= -1; y++) b.set(3, y, 1, SiteBlocks.ladder(NORTH));

        // ---- the yard in front: gravel, a flagstone walk, two stone lanterns, a hedge either side
        for (int x = -10; x <= 10; x++)
            for (int z = -15; z <= -7; z++) {
                double n = b.noise(x, 0, z);
                BlockState g = Math.abs(x) <= 1 ? (n < 0.2 ? Blocks.POLISHED_ANDESITE : Blocks.STONE_BRICKS).defaultBlockState()
                        : (n < 0.12 ? Blocks.COARSE_DIRT : n < 0.2 ? doma.getBlock() : Blocks.GRAVEL).defaultBlockState();
                b.set(x, 0, z, g);
            }
        for (int z = -14; z <= -7; z++)
            for (int x : new int[] {-11, 11}) {
                b.set(x, 1, z, Detail.pineLeaves());
                if (b.chance(x, 2, z, 0.6)) b.set(x, 2, z, Detail.pineLeaves());
            }
        Detail.toro(b, -4, 1, -14);
        Detail.toro(b, 4, 1, -14);
        // a bench against the shop front, barrels of stock, a broom-rack of fence posts, a potted bonsai
        b.set(-7, 1, -8, SiteBlocks.stair(Detail.pineStairs(), SOUTH, false));
        b.set(-6, 1, -8, SiteBlocks.stair(Detail.pineStairs(), SOUTH, false));
        b.fill(6, 1, -8, 7, 1, -8, Blocks.BARREL.defaultBlockState());
        b.set(7, 2, -8, Blocks.BARREL.defaultBlockState());
        b.set(8, 1, -9, Detail.bonsai());

        // ---- the shop: plinth, floor, the post-and-beam walls
        b.foundation(-8, -6, 8, 6, -1, 12, plinth);
        b.fill(-8, 0, -6, 8, 0, 6, plinth);
        b.fill(-6, 0, -4, 6, 0, -1, doma);          // the earth-floored shop
        b.fill(-6, 0, 0, 6, 0, 4, Detail.engawa()); // the boarded back
        b.air(-7, 1, -5, 7, 6, 5);
        Detail.frameWalls(b, -7, -5, 7, 5, 1, 6, post, plaster, planks, 100, true);
        for (int x : new int[] {-3, 3}) {
            b.pillar(x, -5, 1, 6, post);
            b.pillar(x, 5, 1, 6, post);
        }
        for (int x : new int[] {-7, 7}) b.pillar(x, 0, 1, 6, post);
        b.air(-5, 1, -3, 5, 6, 3);

        // the front: display windows, the sliding doors pushed open, a lintel over the doorway
        BlockState glass = SiteBlocks.mc("glass_pane");
        for (int[] seg : new int[][] {{-5, -3}, {3, 5}}) b.fill(seg[0], 2, -4, seg[1], 4, -4, glass);
        b.fill(-2, 1, -4, 2, 4, -4, Builder.AIR);
        b.fill(-2, 1, -4, -2, 4, -4, Detail.shoji());
        b.fill(2, 1, -4, 2, 4, -4, Detail.shoji());
        b.fill(-2, 5, -4, 2, 5, -4, Detail.strippedPine(Direction.Axis.X));
        // side and back windows: paper lattice
        for (int x : new int[] {-6, 6}) {
            b.fill(x, 2, -2, x, 4, -1, Detail.shoji());
            b.fill(x, 2, 1, x, 4, 2, Detail.shoji());
        }
        b.fill(-4, 2, 4, -2, 4, 4, Detail.shoji());

        // the tiled awning over the front, brackets under it, lanterns hung from it
        b.fill(-8, 4, -6, 8, 4, -6, SiteBlocks.stair(tileStairs, SOUTH, false));
        for (int x : new int[] {-7, -3, 3, 7}) b.set(x, 3, -6, SiteBlocks.stair(Detail.pineStairs(), SOUTH, true));
        b.set(-5, 3, -6, Detail.paperLantern(true));
        b.set(5, 3, -6, Detail.paperLantern(true));
        // the sign board over the awning: a pale board framed in pine with four dark characters
        b.fill(-5, 5, -6, 5, 6, -6, Blocks.BIRCH_PLANKS.defaultBlockState());
        b.pillar(-5, -6, 5, 6, planks);
        b.pillar(5, -6, 5, 6, planks);
        for (int x : new int[] {-3, -1, 1, 3}) b.pillar(x, -6, 5, 6, SiteBlocks.mc("black_terracotta"));

        // the hip roof of blue kawara, wide eaves on rafter ends
        Detail.hipRoof(b, -7, -5, 7, 5, 7, 2, tileStairs, Detail.kawaraSlab(), Detail.kawara(), Detail.pineStairs());

        // ---- inside: shelves of stock along the walls of the shop
        for (int z = -3; z <= -1; z++) {
            b.set(-5, 1, z, Blocks.BARREL.defaultBlockState());
            b.set(-5, 2, z, Blocks.CHISELED_BOOKSHELF.defaultBlockState());
            b.set(-5, 3, z, SiteBlocks.slab(Detail.pineSlab(), false));
            b.set(5, 1, z, SiteBlocks.slab(Detail.pineSlab(), true));
            b.set(5, 2, z, z == -2 ? Blocks.DECORATED_POT.defaultBlockState() : SiteBlocks.mc(z == -3 ? "pink_candle" : "lime_candle"));
            b.set(5, 3, z, SiteBlocks.slab(Detail.pineSlab(), true));
        }
        b.set(5, 4, -2, Detail.konPlush(WEST)); // Kon, left on the top shelf
        b.set(-5, 4, -2, Blocks.DECORATED_POT.defaultBlockState());
        // the counter (upside-down stairs as a top), what stands on it: a lamp, the shopkeeper's tea, a candle
        b.fill(-5, 1, 0, 0, 1, 0, SiteBlocks.stair(Detail.pineStairs(), SOUTH, true));
        b.set(-4, 2, 0, Detail.paperLantern(false));
        b.set(-1, 2, 0, Detail.teapot(NORTH));
        b.set(0, 2, 0, Detail.teaCup());
        b.set(-2, 2, 0, SiteBlocks.mc("brown_candle"));
        b.set(2, 2, 3, Detail.swordStand(NORTH, true)); // a rack hung on the back wall
        // the back room: the tatami nook with a low table and cushions, the shop chest, stock barrels
        b.fill(-5, 1, 2, -3, 1, 3, Detail.tatami());
        b.set(-4, 1, 3, Detail.teaTable());
        b.set(-5, 1, 2, Detail.zabuton());
        b.set(-3, 1, 2, Detail.zabuton());
        b.chest(0, 1, 3, NORTH, "urahara_shop");
        b.set(-1, 1, 3, Blocks.BOOKSHELF.defaultBlockState());
        b.set(5, 1, 3, Blocks.BARREL.defaultBlockState());
        b.set(5, 2, 3, Blocks.BARREL.defaultBlockState());
        b.set(5, 3, 3, Detail.paperLantern(false));
        b.set(5, 1, 2, Blocks.BARREL.defaultBlockState());
        b.set(3, 0, 1, SiteBlocks.floorHatch(Detail.pineTrapdoor(), NORTH));
        // light: paper lanterns hung from the ceiling
        for (int[] l : new int[][] {{-3, -2}, {3, -2}, {-2, 2}, {2, 2}}) b.set(l[0], 6, l[1], Detail.paperLantern(true));

        // ---- the garden round the sides and back: a black pine, a cherry, shrubs, stepping stones
        Detail.blackPine(b, -10, 8, 6, 3);
        Detail.roundTree(b, 11, 9, 4, Blocks.CHERRY_LOG.defaultBlockState(), SiteBlocks.leaves(Blocks.CHERRY_LEAVES), 2.2);
        Detail.garden(b, -12, -6, 12, 11, 0.22, 0, Blocks.SHORT_GRASS.defaultBlockState(), Blocks.FERN.defaultBlockState(),
                Blocks.AZALEA.defaultBlockState(), Blocks.LILY_OF_THE_VALLEY.defaultBlockState());
        Detail.steppingStones(b, 10, -6, 10, 6, Blocks.POLISHED_ANDESITE.defaultBlockState());

        // Kisuke Urahara behind the counter, facing the door (Design/Expansion.md, section 5)
        b.resident(-2, 1, 1, Site.URAHARA, NORTH, 2);
    }

    // ================================================================ Hollow den (Overworld)

    /** Ordinary Hollow masks (decor blocks) that lie among the den's bones. */
    private static final String[] DEN_MASKS = {"fishbone_d_mask", "hexapodus_mask", "acidwire_mask", "shrieker_mask"};

    /**
     * A rough pocket dug into the rock, its floor strewn with bone and soul sand, cobwebs in the roof, a black cracked
     * rift scar on the back wall, and a tunnel climbing out towards the front.
     */
    static void hollowDen(Builder b) {
        BlockState rock = Blocks.STONE.defaultBlockState();
        double rx = 7;
        double rz = 6;
        int cz = 1;

        // the pocket: a rough dome with a stone skin where it would open into water or another cave
        b.blob(0, 2, cz, rx, 3.6, rz, Builder.AIR, rock, 0.25);

        // the way out: a 3 wide tunnel climbing one block every two towards the front until it breaks the surface
        for (int k = 0; k < 40; k++) {
            int z = -4 - k;
            int y = k / 2;
            if (z < -b.piece.getXSpan() / 2 + 1) break;
            for (int x = -1; x <= 1; x++) {
                if (!b.columnHere(x, z)) continue;
                if (y > b.surface(x, z)) continue; // out in the open: nothing to dig
                if (y > 0 && b.inChunk(x, y, z) && b.open(x, y, z)) continue; // broke out under trees or into a cave
                b.set(x, y, z, rock);
                b.air(x, y + 1, z, x, y + 3, z);
            }
        }

        // the floor: flat, bone, soul sand and soil over stone
        for (int x = -7; x <= 7; x++)
            for (int z = cz - 6; z <= cz + 6; z++) {
                double e = (x * x) / (rx * rx) + ((z - cz) * (z - cz)) / (rz * rz);
                if (e > 1.0) continue;
                double n = b.noise(x, 0, z);
                // Hueco Mundo bleeds through round the foot of the rift: white sand and its grey rock
                double rift = Math.sqrt(x * x + (z - cz - 4) * (z - cz - 4)) + n * 1.5;
                BlockState s = rift < 3.0 ? (n < 0.3 ? SiteBlocks.huecoRock() : SiteBlocks.huecoSand())
                        : n < 0.25 ? Blocks.SOUL_SAND.defaultBlockState()
                        : n < 0.42 ? Blocks.BONE_BLOCK.defaultBlockState()
                        : n < 0.55 ? Blocks.SOUL_SOIL.defaultBlockState()
                        : n < 0.7 ? Blocks.COARSE_DIRT.defaultBlockState() : rock;
                b.fill(x, -1, z, x, -1, z, rock);
                b.set(x, 0, z, s);
                b.air(x, 1, z, x, 1, z);
            }

        // cobwebs where the roof comes down, a few bone heaps and skulls on the floor
        for (int x = -7; x <= 7; x++)
            for (int z = cz - 6; z <= cz + 6; z++) {
                if (!b.columnHere(x, z)) continue;
                for (int y = 2; y <= 6; y++) {
                    if (b.inChunk(x, y, z) && b.inChunk(x, y + 1, z) && b.open(x, y, z) && !b.open(x, y + 1, z)
                            && b.chance(x, y, z, 0.3)) {
                        b.set(x, y, z, Blocks.COBWEB.defaultBlockState());
                    }
                }
                if (b.inChunk(x, 1, z) && b.open(x, 1, z) && b.chance(x, 1, z, 0.04)) {
                    b.set(x, 1, z, (b.chance(x, 2, z, 0.5) ? Blocks.SKELETON_SKULL : Blocks.BONE_BLOCK).defaultBlockState());
                } else if (b.inChunk(x, 1, z) && b.open(x, 1, z) && !b.open(x, 0, z) && b.chance(x, 3, z, 0.03)) {
                    // the masks of Hollows that did not come back out, fallen face up among the bones
                    int pick = (int) (b.noise(x, 5, z) * DEN_MASKS.length) % DEN_MASKS.length;
                    Direction face = Direction.from2DDataValue((int) (b.noise(x, 6, z) * 4) & 3);
                    b.set(x, 1, z, Detail.mask(DEN_MASKS[pick], face, false));
                }
            }

        // the rock round the scar has turned to Hueco Mundo's grey rock
        for (int x = -3; x <= 3; x++)
            for (int y = 1; y <= 7; y++)
                for (int z = cz + 3; z <= cz + 9; z++) {
                    if (!b.inChunk(x, y, z) || b.open(x, y, z)) continue;
                    if (b.chance(x, y, z, 0.6 - Math.abs(x) * 0.12)) b.set(x, y, z, SiteBlocks.huecoRock());
                    break;
                }

        // the rift scar: a jagged black crack up the back wall, glowing purple at its heart
        int[] zig = {0, 1, 1, 0, -1, -1, 0};
        for (int k = 0; k < zig.length; k++) {
            int x = zig[k];
            int y = 1 + k;
            for (int z = cz + 3; z <= cz + 9; z++) {
                if (!b.inChunk(x, y, z) || b.open(x, y, z)) continue;
                b.set(x, y, z, (k == 3 ? Blocks.CRYING_OBSIDIAN : k % 2 == 0 ? Blocks.OBSIDIAN : SiteBlocks.blackConcrete().getBlock())
                        .defaultBlockState());
                break;
            }
        }

        b.chest(0, 1, cz + 4, NORTH, "hollow_den");
        b.set(-2, 1, cz + 4, SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
        b.set(2, 1, cz + 4, Detail.mask("fishbone_d_mask", NORTH, false)); // the den's last tenant, by its hoard

        int guards = 2 + b.random.nextInt(2);
        int[][] spots = {{-3, 1}, {3, 2}, {0, -2}};
        for (int i = 0; i < guards; i++) b.guard(spots[i][0], 1, spots[i][1], Site.ORDINARY_HOLLOWS);
    }

    // ================================================================ Shin'o Academy dojo (Soul Society)

    /**
     * A white-walled training hall on a raised stone plinth: dark posts and beams, latticed windows, an orange stepped
     * gable roof, wooden floor, practice dummies down the middle, weapon racks along the sides and a dais at the back.
     */
    static void academyDojo(Builder b) {
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState roof = SiteBlocks.seireiteiRoof();
        BlockState stoneFloor = SiteBlocks.seireiteiFloor();
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = Blocks.DARK_OAK_LOG.defaultBlockState();
        BlockState beamX = log(Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState(), Direction.Axis.X);
        BlockState beamZ = log(Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState(), Direction.Axis.Z);
        BlockState fence = Blocks.DARK_OAK_FENCE.defaultBlockState();

        b.clearAbove(-11, -10, 11, 9, 1);
        b.foundation(-10, -9, 10, 8, -1, 12, SiteBlocks.sekkiseki());
        // plinth, two blocks high, with steps up at the front
        b.fill(-9, 0, -7, 9, 1, 7, stoneFloor);
        b.fill(-2, 0, -8, 2, 0, -8, SiteBlocks.sekkiseki());
        b.fill(-2, 1, -8, 2, 1, -8, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));
        b.fill(-7, 1, -5, 7, 1, 5, planks);

        // walls: white, dark wooden posts, beam along the top
        int top = 6;
        b.walls(-8, 2, -6, 8, top - 1, 6, wall);
        for (int x : new int[] {-8, -5, -2, 2, 5, 8}) b.pillar(x, -6, 2, top, post);
        for (int x : new int[] {-8, -4, 0, 4, 8}) b.pillar(x, 6, 2, top, post);
        for (int x : new int[] {-8, 8})
            for (int z : new int[] {-2, 2}) b.pillar(x, z, 2, top, post);
        b.fill(-7, top, -6, 7, top, -6, beamX);
        b.fill(-7, top, 6, 7, top, 6, beamX);
        b.fill(-8, top, -5, -8, top, 5, beamZ);
        b.fill(8, top, -5, 8, top, 5, beamZ);
        // latticed windows
        for (int x : new int[] {-8, 8}) {
            b.fill(x, 3, -5, x, 4, -3, fence);
            b.fill(x, 3, 3, x, 4, 5, fence);
        }
        b.fill(-7, 3, 6, -5, 4, 6, fence);
        b.fill(5, 3, 6, 7, 4, 6, fence);
        b.fill(-4, 3, -6, -3, 4, -6, fence);
        b.fill(3, 3, -6, 4, 4, -6, fence);
        // doorway
        b.air(-1, 2, -6, 1, 4, -6);
        b.air(-7, 2, -5, 7, 12, 5);

        // orange stepped roof, white gables, dark ridge cap
        b.steppedRoof(-8, -6, 8, 6, top, 1, roof, wall);
        b.fill(-9, top + 8, 0, 9, top + 8, 0, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));
        b.set(-3, top - 1, -7, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(3, top - 1, -7, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(-4, top + 5, 0, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(4, top + 5, 0, SiteBlocks.lantern(Blocks.LANTERN, true));

        // weapon racks along both side walls, lanterns on their shelves
        for (int x : new int[] {-7, 7}) {
            for (int z = -4; z <= 4; z += 2) b.pillar(x, z, 2, 3, fence);
            b.fill(x, 4, -4, x, 4, 4, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, true));
            b.set(x, 5, -3, SiteBlocks.lantern(Blocks.LANTERN, false));
            b.set(x, 5, 3, SiteBlocks.lantern(Blocks.LANTERN, false));
        }

        // the dais with the academy chest
        b.fill(-3, 2, 4, 3, 2, 5, SiteBlocks.slab(Blocks.SPRUCE_SLAB, false));
        b.set(-2, 2, 5, Blocks.BARREL.defaultBlockState());
        b.set(2, 2, 5, Blocks.BARREL.defaultBlockState());
        b.set(-2, 3, 5, SiteBlocks.lantern(Blocks.LANTERN, false));
        b.set(2, 3, 5, SiteBlocks.lantern(Blocks.LANTERN, false));
        b.chest(0, 2, 5, NORTH, "academy_dojo");

        // practice dummies facing the door
        for (int x : new int[] {-5, -2, 2, 5}) b.dummy(x, 2, 0, NORTH);
    }

    // ================================================================ Senkaimon shrine (Soul Society)

    /**
     * A raised stone platform with steps at the front, a complete closed Senkaimon (inside 2 wide and 3 tall, Shoji Doors,
     * two Spirit Lanterns: it only needs a Hell Butterfly) under a dark crossbeam, two lantern pillars beside it and an
     * offering chest behind it.
     */
    static void senkaimonShrine(Builder b) {
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState stone = SiteBlocks.sekkiseki();
        BlockState frame = SiteBlocks.senkaimonFrame();

        b.clearAbove(-8, -9, 8, 8, 1);
        b.foundation(-7, -7, 7, 7, -1, 12, stone);
        b.fill(-6, 0, -5, 6, 0, 6, stone);
        b.fill(-5, 1, -4, 5, 1, 5, floor);
        b.fill(-1, 1, -5, 1, 1, -5, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));

        // the gate (World lane's SenkaimonShape): threshold row y 2, pillars x -2 and x 1 for y 3..5, lintel row y 6,
        // a 2 x 3 inside of closed Shoji Doors, and two Spirit Lanterns within reach. The gate plane runs along local x;
        // Builder.set turns the doors' axis and the lintel's facing with the building.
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

        // lantern pillars either side
        for (int x : new int[] {-5, 4}) {
            b.pillar(x, fz, 2, 4, Blocks.STONE_BRICK_WALL.defaultBlockState());
            b.set(x, 5, fz, Blocks.CHISELED_STONE_BRICKS.defaultBlockState());
            b.set(x, 6, fz, SiteBlocks.lantern(Blocks.LANTERN, false));
        }

        // offerings behind the gate
        b.chest(-1, 2, 4, NORTH, "senkaimon_shrine");
        b.set(-3, 2, 4, Blocks.CANDLE.defaultBlockState());
        b.set(2, 2, 4, Blocks.CANDLE.defaultBlockState());

        // a gravel path leading up to the steps
        for (int z = -9; z <= -6; z++)
            for (int x = -1; x <= 1; x++) {
                if (!b.columnHere(x, z)) continue;
                int y = b.surface(x, z);
                if (b.inChunk(x, y, z)) b.setIfSolid(x, y, z, Blocks.GRAVEL.defaultBlockState());
            }
    }

    // ================================================================ Las Noches outpost (Hueco Mundo)

    /**
     * A half-buried white dome with sand drifted against it and a broken doorway leading down into its chamber,
     * surrounded by a ring of broken white pillars.
     */
    static void lasNochesOutpost(Builder b) {
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState sand = SiteBlocks.huecoSand();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        int cz = 4;
        int cy = -2;
        double outer = 8.0;
        double inner = 6.8;

        // the dome: floor at cy, shell above, cracked and gapped where it shows
        b.foundation(-9, cz - 9, 9, cz + 9, cy - 1, 10, sandstone);
        for (int x = -9; x <= 9; x++)
            for (int z = cz - 9; z <= cz + 9; z++) {
                if (!b.columnHere(x, z)) continue;
                for (int y = cy; y <= cy + 9; y++) {
                    double d = Math.sqrt(x * x + (y - cy) * (y - cy) + (z - cz) * (z - cz));
                    if (y == cy && d <= outer) b.set(x, y, z, white);
                    else if (d <= inner) b.set(x, y, z, Builder.AIR);
                    else if (d <= outer) {
                        double n = b.noise(x, y, z);
                        if (y > 1 && n < 0.1) b.set(x, y, z, Builder.AIR); // broken through
                        else b.set(x, y, z, n < 0.25 ? sandstone : white);
                    }
                }
            }
        // sand drifted against the dome
        for (int x = -12; x <= 12; x++)
            for (int z = cz - 12; z <= cz + 12; z++) {
                if (!b.columnHere(x, z)) continue;
                double d = Math.sqrt(x * x + (z - cz) * (z - cz));
                if (d <= outer || d > outer + 3.5) continue;
                int h = (int) Math.round(3.0 - (d - outer) + b.noise(x, 0, z));
                for (int y = 1; y <= h; y++) b.setIfOpen(x, y, z, sand);
            }

        // the doorway: a sunken passage through the front of the dome, framed in white
        for (int z = -7; z <= -1; z++) {
            int floorY = z <= -6 ? 0 : z == -5 ? -1 : cy;
            for (int x = -1; x <= 1; x++) {
                b.set(x, floorY, z, z <= -5 ? sand : white);
                b.air(x, floorY + 1, z, x, 2, z);
            }
            if (z >= -5 && z <= -3) {
                b.fill(-2, floorY + 1, z, -2, 2, z, white);
                b.fill(2, floorY + 1, z, 2, 2, z, white);
                b.fill(-2, 3, z, 2, 3, z, white);
            }
        }

        // inside: drifted sand, two soul lanterns, a broken pillar, the chest at the back
        for (int x = -5; x <= 5; x++)
            for (int z = cz - 5; z <= cz + 5; z++)
                if (b.chance(x, cy + 1, z, 0.12)) b.setIfOpen(x, cy + 1, z, sand);
        b.set(-3, cy + 1, cz + 4, SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
        b.set(3, cy + 1, cz + 4, SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
        b.pillar(-4, cz, cy + 1, cy + 3, Blocks.QUARTZ_PILLAR.defaultBlockState());
        b.pillar(4, cz - 1, cy + 1, cy + 2, Blocks.QUARTZ_PILLAR.defaultBlockState());
        b.chest(0, cy + 1, cz + 5, NORTH, "las_noches_outpost");

        // the ring of broken pillars around the dome
        int count = 7;
        for (int i = 0; i < count; i++) {
            double a = (i + 0.5) * Math.PI * 2.0 / count + (b.random.nextDouble() - 0.5) * 0.5;
            double r = 11.5 + b.random.nextDouble() * 1.5;
            int h = 3 + b.random.nextInt(7);
            int px = (int) Math.round(Math.sin(a) * r);
            int pz = cz + (int) Math.round(-Math.cos(a) * r);
            if (pz < -4 && Math.abs(px) < 5) continue; // keep the way to the door open
            brokenPillar(b, px, pz, h, white);
        }

        // two Adjuchas lurk in front of the doorway
        b.guardOnGround(-5, -10, Site.ADJUCHAS);
        b.guardOnGround(5, -10, Site.ADJUCHAS);
    }

    /** A plus-shaped white pillar standing on solid ground, its top broken off unevenly, rubble at its foot. */
    static void brokenPillar(Builder b, int px, int pz, int h, BlockState white) {
        int[][] cross = {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        for (int[] c : cross) {
            int x = px + c[0];
            int z = pz + c[1];
            if (!b.columnHere(x, z)) continue;
            int g = b.surface(x, z);
            int top = g + h - (int) Math.round(b.noise(x, h, z) * 3);
            for (int y = g + 1; y <= top; y++) b.set(x, y, z, white);
        }
        for (int[] c : new int[][] {{2, 1}, {-2, -1}, {1, -2}}) {
            int x = px + c[0];
            int z = pz + c[1];
            if (!b.columnHere(x, z) || !b.chance(x, 0, z, 0.6)) continue;
            int g = b.surface(x, z);
            if (b.inChunk(x, g + 1, z)) b.setIfOpen(x, g + 1, z, white);
        }
    }

    // ================================================================ Menos pit (Hueco Mundo caverns)

    /**
     * A tall cavern (room for Gillians) with a ring of dead quartz trees around a deep pit; a ladder leads down the pit
     * wall and the chest waits on a ledge cut into the far side.
     */
    static void menosPit(Builder b) {
        BlockState rock = SiteBlocks.huecoRock();
        BlockState sand = SiteBlocks.huecoSand();
        double rad = 18.0;

        // the cavern: a sandy floor under a jagged dome
        b.foundation(-18, -18, 18, 18, -1, 6, rock);
        for (int x = -18; x <= 18; x++)
            for (int z = -18; z <= 18; z++) {
                if (!b.columnHere(x, z)) continue;
                double d = Math.sqrt(x * x + z * z);
                if (d > rad) continue;
                int h = (int) (Site.CAVERN_HEIGHT * Math.sqrt(1.0 - (d / rad) * (d / rad)) + b.noise(x, 99, z) * 2.0);
                b.set(x, 0, z, b.chance(x, 0, z, 0.15) ? rock : sand);
                b.air(x, 1, z, x, h, z);
            }

        // the pit: rock walls, a floor of soul soil and bones ten blocks down
        int depth = -10;
        for (int x = -6; x <= 6; x++)
            for (int z = -6; z <= 6; z++) {
                double d = Math.sqrt(x * x + z * z);
                if (d > 6.0) continue;
                if (d > 4.5) {
                    b.fill(x, depth, z, x, -1, z, rock);
                } else {
                    b.set(x, depth - 1, z, rock);
                    b.set(x, depth, z, (b.chance(x, depth, z, 0.3) ? Blocks.BONE_BLOCK : Blocks.SOUL_SOIL).defaultBlockState());
                    b.air(x, depth + 1, z, x, 0, z);
                }
            }

        // the ledge: a niche cut into the pit wall beside the ladder, a lip of rock and the chest
        b.fill(-8, -7, 0, -4, -2, 4, rock);
        b.air(-7, -5, 1, -4, -3, 3);
        b.fill(-7, -6, 1, -3, -6, 3, rock);
        b.chest(-6, -5, 2, EAST, "menos_pit");
        for (int y = depth + 1; y <= 0; y++) b.set(-4, y, 0, SiteBlocks.ladder(EAST));

        // the ring of dead quartz trees
        int trees = 8;
        for (int i = 0; i < trees; i++) {
            double a = i * Math.PI * 2.0 / trees + (b.random.nextDouble() - 0.5) * 0.4;
            double r = 10.0 + b.random.nextDouble() * 2.0;
            int h = 5 + b.random.nextInt(4);
            int branches = 2 + b.random.nextInt(3);
            int[] dirs = new int[branches];
            for (int k = 0; k < branches; k++) dirs[k] = b.random.nextInt(4);
            quartzTree(b, (int) Math.round(Math.cos(a) * r), (int) Math.round(Math.sin(a) * r), h, dirs);
        }

        // two Gillians stand guard on either side of the pit
        b.guard(0, 1, 8, Site.GILLIAN);
        b.guard(0, 1, -8, Site.GILLIAN);
    }

    /** A dead quartz tree: a bare trunk with a few crooked branches near the top. */
    static void quartzTree(Builder b, int x, int z, int h, int[] dirs) {
        BlockState log = SiteBlocks.quartzLog();
        BlockState branch = SiteBlocks.quartzBranch();
        b.pillar(x, z, 1, h, log);
        Direction[] around = {NORTH, EAST, SOUTH, WEST};
        for (int k = 0; k < dirs.length; k++) {
            Direction d = around[dirs[k]];
            int y = h - 1 - k % 3;
            int bx = x + d.getStepX();
            int bz = z + d.getStepZ();
            b.set(bx, y, bz, branch);
            b.set(bx + d.getStepX(), y + 1, bz + d.getStepZ(), branch);
        }
    }
}
