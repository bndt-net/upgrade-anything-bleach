package com.bleachmod.structure;

import static net.minecraft.core.Direction.EAST;
import static net.minecraft.core.Direction.NORTH;
import static net.minecraft.core.Direction.SOUTH;
import static net.minecraft.core.Direction.WEST;

import net.minecraft.core.Direction;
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

    /**
     * A small old shop on a stone plinth: dark posts, spruce and paper walls, display windows either side of an open
     * front, a counter, a dark tiled gable roof. A hatch behind the counter drops by ladder into a large bare training
     * room lit from its ceiling like a false sky.
     */
    static void uraharaShop(Builder b) {
        BlockState planks = Blocks.SPRUCE_PLANKS.defaultBlockState();
        BlockState post = Blocks.DARK_OAK_LOG.defaultBlockState();
        BlockState beamX = log(Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState(), Direction.Axis.X);
        BlockState beamZ = log(Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState(), Direction.Axis.Z);
        BlockState paper = SiteBlocks.whiteWool();
        BlockState plinth = Blocks.STONE_BRICKS.defaultBlockState();
        BlockState stone = Blocks.STONE.defaultBlockState();

        // ground: clear the plot, fill under it, lay the plinth
        b.clearAbove(-7, -7, 7, 7, 1);
        b.foundation(-6, -6, 6, 5, -1, 10, Blocks.COBBLESTONE.defaultBlockState());
        b.fill(-6, 0, -5, 6, 0, 5, plinth);
        b.fill(-2, 0, -6, 2, 0, -6, SiteBlocks.slab(Blocks.STONE_BRICK_SLAB, true));

        // training room, dug before the shop so the shop floor and shaft come out on top of it
        int floor = -18;
        int ceil = -9;
        b.fill(-11, floor, -11, 11, ceil, 11, stone);
        b.air(-10, floor + 1, -10, 10, ceil - 1, 10);
        for (int x = -10; x <= 10; x++)
            for (int z = -10; z <= 10; z++) {
                double n = b.noise(x, floor, z);
                b.set(x, floor, z, (n < 0.2 ? Blocks.COARSE_DIRT : n < 0.35 ? Blocks.GRAVEL : Blocks.SMOOTH_SANDSTONE).defaultBlockState());
                if (Math.floorMod(x, 4) == 2 && Math.floorMod(z, 4) == 2) b.set(x, ceil, z, Blocks.GLOWSTONE.defaultBlockState());
                if (Math.abs(x) == 10 || Math.abs(z) == 10) {
                    // rough walls: andesite and tuff streaks in the stone
                    for (int y = floor + 1; y < ceil; y++) {
                        int wx = Math.abs(x) == 10 ? Integer.signum(x) * 11 : x;
                        int wz = Math.abs(z) == 10 ? Integer.signum(z) * 11 : z;
                        double m = b.noise(wx, y, wz);
                        if (m < 0.25) b.set(wx, y, wz, Blocks.ANDESITE.defaultBlockState());
                        else if (m < 0.35) b.set(wx, y, wz, Blocks.TUFF.defaultBlockState());
                    }
                }
            }
        // a few boulders on the training ground
        for (int i = 0; i < 4; i++) {
            int bx = b.random.nextInt(15) - 7;
            int bz = b.random.nextInt(15) - 7;
            if (Math.abs(bx - 3) < 3 && Math.abs(bz - 1) < 3) continue; // keep the ladder foot free
            b.blob(bx, floor + 1, bz, 1.8, 1.4, 1.6, Blocks.STONE.defaultBlockState(), null, 0.3);
        }
        b.chest(0, floor + 1, 10, NORTH, "urahara_shop_training");

        // shaft from under the hatch down to the room, ladder on its back side
        b.fill(2, ceil, 0, 4, -1, 2, stone);
        b.pillar(3, 2, floor + 1, ceil, Blocks.STONE_BRICKS.defaultBlockState());
        for (int y = floor + 1; y <= -1; y++) b.set(3, y, 1, SiteBlocks.ladder(NORTH));

        // floor and corner posts
        b.fill(-4, 0, -3, 4, 0, 3, planks);
        for (int x : new int[] {-5, 5})
            for (int z : new int[] {-4, 4}) b.pillar(x, z, 1, 4, post);
        b.pillar(-2, -4, 1, 4, post);
        b.pillar(2, -4, 1, 4, post);

        // back and side walls: a spruce skirting row, paper panels, a beam on top
        b.fill(-4, 1, 4, 4, 1, 4, planks);
        b.fill(-4, 2, 4, 4, 3, 4, paper);
        b.pillar(0, 4, 1, 4, post);
        for (int x : new int[] {-5, 5}) {
            b.fill(x, 1, -3, x, 1, 3, planks);
            b.fill(x, 2, -3, x, 3, 3, paper);
            b.pillar(x, 0, 1, 4, post);
            b.fill(x, 4, -3, x, 4, 3, beamZ);
        }
        b.fill(-4, 4, 4, 4, 4, 4, beamX);

        // the shop front: display windows (sliding glazed panels) either side of a wide open doorway
        for (int[] seg : new int[][] {{-4, -3}, {3, 4}}) {
            b.fill(seg[0], 1, -4, seg[1], 1, -4, planks);
            b.fill(seg[0], 2, -4, seg[1], 3, -4, SiteBlocks.whitePane());
        }
        b.fill(-1, 1, -4, 1, 3, -4, Builder.AIR);
        b.set(-1, 3, -4, SiteBlocks.stair(Blocks.SPRUCE_STAIRS, EAST, true));
        b.set(1, 3, -4, SiteBlocks.stair(Blocks.SPRUCE_STAIRS, WEST, true));
        b.fill(-4, 4, -4, 4, 4, -4, beamX);
        b.air(-4, 1, -3, 4, 8, 3); // clear the room under the roof

        // tiled roof with a ridge cap; paper-and-plank gables
        b.gableRoof(-5, -4, 5, 4, 4, 1, Blocks.DEEPSLATE_TILE_STAIRS, Blocks.DEEPSLATE_TILES.defaultBlockState(), planks);
        b.fill(-6, 10, 0, 6, 10, 0, SiteBlocks.slab(Blocks.DEEPSLATE_TILE_SLAB, false));
        b.set(-2, 8, 0, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(2, 8, 0, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(-3, 3, -5, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(3, 3, -5, SiteBlocks.lantern(Blocks.LANTERN, true));

        // the counter, the stock behind it, the shop chest and the hatch
        b.fill(-4, 1, -1, 0, 1, -1, SiteBlocks.stair(Blocks.SPRUCE_STAIRS, SOUTH, true));
        b.set(-3, 2, -1, SiteBlocks.lantern(Blocks.LANTERN, false));
        b.set(-1, 2, -1, Blocks.FLOWER_POT.defaultBlockState());
        b.fill(-4, 1, 3, -2, 1, 3, Blocks.BARREL.defaultBlockState());
        b.fill(-4, 2, 3, -2, 2, 3, Blocks.BOOKSHELF.defaultBlockState());
        b.set(-4, 1, 2, Blocks.BARREL.defaultBlockState());
        b.chest(0, 1, 3, NORTH, "urahara_shop");
        b.set(3, 0, 1, SiteBlocks.floorHatch(Blocks.SPRUCE_TRAPDOOR, NORTH));
        b.set(4, 1, 3, Blocks.BARREL.defaultBlockState());

        // Kisuke Urahara behind the counter, facing the door (Design/Expansion.md, section 5)
        b.resident(-2, 1, 1, Site.URAHARA, NORTH, 2);
    }

    // ================================================================ Hollow den (Overworld)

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
                BlockState s = n < 0.25 ? Blocks.SOUL_SAND.defaultBlockState()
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
                }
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
