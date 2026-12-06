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
 * The seven places of Design/Structures.md "More Overworld structures": where a Human finds a first Asauchi, a Quincy
 * Cross or a Memento. Same rules as {@link Layouts}: local coordinates, y 0 the ground line at the centre, -z the
 * front; terrain first, then shells, then what stands inside; every random choice from {@code b.random} (called in the
 * same order in every chunk) or {@code b.noise}/{@code b.chance} (fixed by position).
 */
final class OverworldLayouts {
    private OverworldLayouts() {
    }

    static BlockState s(Block block) {
        return block.defaultBlockState();
    }

    static BlockState log(Block block, Direction.Axis axis) {
        BlockState st = block.defaultBlockState();
        return st.hasProperty(RotatedPillarBlock.AXIS) ? st.setValue(RotatedPillarBlock.AXIS, axis) : st;
    }

    /** One of three blocks, picked by the position's noise: weathering that every chunk agrees on. */
    static BlockState pick(Builder b, int x, int y, int z, double p1, BlockState a, double p2, BlockState c, BlockState d) {
        double n = b.noise(x, y, z);
        return n < p1 ? a : n < p1 + p2 ? c : d;
    }

    /** Puts {@code st} on the ground surface of the column (replacing the top block), if the column is here. */
    static void onSurface(Builder b, int x, int z, BlockState st) {
        if (!b.columnHere(x, z)) return;
        int y = b.surface(x, z);
        if (b.inChunk(x, y, z)) b.setIfSolid(x, y, z, st);
    }

    /** A stone lantern (toro): a wall post, the lantern, a slab cap. */
    static void toro(Builder b, int x, int y, int z, BlockState lantern) {
        b.set(x, y, z, s(Blocks.STONE_BRICK_WALL));
        b.set(x, y + 1, z, lantern);
        b.set(x, y + 2, z, SiteBlocks.slab(Blocks.STONE_BRICK_SLAB, false));
    }

    // ================================================================ Roadside shrine (hokora)

    /**
     * A wayside shrine, one of three kinds picked by the seed: a wooden hokora with little doors on a stone plinth under
     * a kawara roof; a roofed shelter over three stone jizo in red caps; or a stone hokora under a black pine behind a
     * small torii. Each has the offering box (the chest), a stone lantern and stepping stones down to the road.
     */
    static void roadsideShrine(Builder b) {
        int variant = b.random.nextInt(3);
        boolean lingering = b.random.nextFloat() < 0.6F;
        BlockState cobble = s(Blocks.COBBLESTONE);
        BlockState mossy = s(Blocks.MOSSY_COBBLESTONE);
        BlockState bricks = SiteBlocks.riverStone(); // the plinths: river stone
        Block tiles = Detail.kawaraStairs();

        Detail.terrace(b, -3, -2, 3, 4, 6, cobble, SiteBlocks.riverStone());
        // a little paved yard, mossy at the edges
        for (int x = -3; x <= 3; x++)
            for (int z = -2; z <= 4; z++) {
                boolean edge = Math.abs(x) == 3 || z == -2 || z == 4;
                b.set(x, 0, z, edge ? pick(b, x, 0, z, 0.35, s(Blocks.GRASS_BLOCK), 0.3, mossy, s(Blocks.COARSE_DIRT))
                        : pick(b, x, 0, z, 0.2, mossy, 0.25, s(Blocks.GRAVEL), SiteBlocks.ishidatami()));
            }

        switch (variant) {
            case 0 -> {
                // the wooden hokora: plinth, body, doors, candles, a kawara roof with kicked corners
                b.fill(-1, 1, 1, 1, 1, 3, bricks);
                for (int x = -1; x <= 1; x++) if (b.chance(x, 1, 2, 0.4)) b.set(x, 1, 2, s(Blocks.MOSSY_STONE_BRICKS));
                b.fill(0, 2, 2, 0, 2, 3, Detail.pinePlanks());
                b.set(0, 2, 1, SiteBlocks.shutter(Detail.pineTrapdoor(), NORTH));
                b.set(-1, 2, 1, SiteBlocks.incenseBurner(NORTH));
                b.set(1, 2, 1, s(Blocks.POTTED_WHITE_TULIP));
                b.set(1, 2, 2, Detail.teaCup());
                gableMini(b, -2, 2, 0, 4, 3, tiles, Detail.kawara(), Detail.kawaraSlab());
                b.fill(-1, 3, 1, 1, 3, 3, Detail.pinePlanks());
                b.set(-2, 2, 0, Detail.paperLantern(true));
                b.chest(0, 1, 0, NORTH, "roadside_shrine");
                Detail.toro(b, 2, 1, -1);
                b.set(-2, 1, 2, s(Blocks.FLOWERING_AZALEA));
            }
            case 1 -> {
                // the jizo shelter: four posts, a plank back, a kawara roof; three stone figures in red caps
                for (int x : new int[] {-2, 2})
                    for (int z : new int[] {1, 3}) b.pillar(x, z, 1, 3, Detail.pineLog(Direction.Axis.Y));
                b.fill(-1, 1, 3, 1, 3, 3, Detail.pinePlanks());
                b.fill(-2, 0, 1, 2, 0, 3, bricks);
                gableMini(b, -3, 3, 0, 4, 4, tiles, Detail.kawara(), Detail.kawaraSlab());
                b.fill(-2, 4, 1, 2, 4, 3, Detail.pinePlanks());
                for (int x = -1; x <= 1; x++) {
                    b.set(x, 1, 2, s(Blocks.POLISHED_ANDESITE));
                    b.set(x, 2, 2, s(Blocks.ANDESITE_WALL));
                    b.set(x, 3, 2, SiteBlocks.mc("red_carpet"));
                }
                b.set(-1, 1, 1, s(Blocks.POTTED_POPPY));
                b.set(1, 1, 1, SiteBlocks.incenseBurner(NORTH));
                b.set(2, 1, 2, Detail.teaCup()); // an offering of tea between the posts
                b.chest(0, 1, 1, NORTH, "roadside_shrine");
                Detail.toro(b, 3, 1, -1);
                b.set(-3, 1, -1, s(Blocks.FERN));
            }
            default -> {
                // the stone hokora under a black pine, a small vermilion torii before it
                Detail.blackPine(b, 2, 4, 5, 3);
                b.fill(-1, 1, 1, 1, 1, 2, bricks);
                b.set(0, 2, 2, s(Blocks.CHISELED_STONE_BRICKS));
                b.set(0, 3, 1, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));
                b.set(0, 3, 3, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, NORTH, false));
                b.set(0, 3, 2, bricks);
                b.set(0, 4, 2, SiteBlocks.slab(Blocks.STONE_BRICK_SLAB, false));
                b.set(-1, 2, 1, SiteBlocks.incenseBurner(NORTH));
                b.set(1, 2, 1, s(Blocks.POTTED_RED_TULIP));
                b.set(-1, 2, 2, Detail.teaCup());
                BlockState red = SiteBlocks.mc("mangrove_fence");
                b.pillar(-1, -2, 1, 2, red);
                b.pillar(1, -2, 1, 2, red);
                b.set(0, 2, -2, SiteBlocks.vermilionPlanks()); // the little torii's tie beam, vermilion
                b.fill(-2, 3, -2, 2, 3, -2, SiteBlocks.slab(Blocks.POLISHED_BLACKSTONE_SLAB, false));
                b.set(-2, 3, -2, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_STAIRS, WEST, false));
                b.set(2, 3, -2, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_STAIRS, EAST, false));
                b.chest(0, 1, 0, NORTH, "roadside_shrine");
                Detail.toro(b, -2, 1, 0);
            }
        }

        // stepping stones down to the road
        for (int z = -6; z <= -3; z++) {
            int x = b.noise(0, 7, z) < 0.6 ? 0 : (Math.floorMod(z, 2) == 0 ? 1 : -1);
            onSurface(b, x, z, b.chance(x, 9, z, 0.4) ? mossy : SiteBlocks.ishidatami());
        }
        Detail.garden(b, -5, -5, 5, 5, 0.25, 3, s(Blocks.SHORT_GRASS), s(Blocks.FERN), s(Blocks.DANDELION));

        // often a Plus soul lingers at the shrine
        b.guard(-1, 1, -1, Site.PLUS, lingering);
    }

    /**
     * A small gable roof with its ridge along x, from x1 to x2 and z1 to z2 (an odd depth of 3 or 5), its eave row at
     * {@code y}: stairs down both slopes, a full block and a slab along the ridge, slabs kicking up the four corners.
     */
    static void gableMini(Builder b, int x1, int x2, int z1, int z2, int y, Block stairs, BlockState full, Block slab) {
        int depth = z2 - z1;
        int k = 0;
        for (; z1 + k < z2 - k; k++) {
            b.fill(x1, y + k, z1 + k, x2, y + k, z1 + k, SiteBlocks.stair(stairs, SOUTH, false));
            b.fill(x1, y + k, z2 - k, x2, y + k, z2 - k, SiteBlocks.stair(stairs, NORTH, false));
        }
        if (depth % 2 == 0) {
            b.fill(x1, y + k, z1 + k, x2, y + k, z1 + k, SiteBlocks.slab(slab, false));
            b.fill(x1, y + k - 1, z1 + k, x2, y + k - 1, z1 + k, full);
        }
        for (int x : new int[] {x1, x2}) {
            b.set(x, y + 1, z1, SiteBlocks.slab(slab, false));
            b.set(x, y + 1, z2, SiteBlocks.slab(slab, false));
        }
    }

    // ================================================================ Torii shrine (jinja)

    /**
     * A gravel approach under three vermilion torii gates, stone lanterns between them, steps up to a stone terrace with
     * two guardian lion-dogs, a wooden hall with a bell and its rope over the offering box, an altar inside, and a sacred
     * tree bound with a straw rope.
     */
    static void toriiShrine(Builder b) {
        BlockState red = SiteBlocks.vermilionPillar(Direction.Axis.Y); // posts: vermilion
        BlockState beam = SiteBlocks.vermilionPlanks();
        BlockState black = s(Blocks.POLISHED_BLACKSTONE);
        BlockState bricks = SiteBlocks.riverStone(); // the terrace: river stone
        BlockState planks = Detail.engawa();
        BlockState wall = SiteBlocks.mc("white_terracotta");
        BlockState gravel = s(Blocks.GRAVEL);
        boolean copper = b.random.nextBoolean();
        int gates = 2 + b.random.nextInt(2);

        Detail.terrace(b, -12, -15, 12, 14, 10, s(Blocks.STONE), SiteBlocks.riverStone());

        // the approach: ground at y 0, a path of ishidatami flags edged with river stone
        BlockState flags = SiteBlocks.ishidatami();
        for (int x = -11; x <= 11; x++)
            for (int z = -15; z <= -3; z++) {
                boolean path = Math.abs(x) <= 1;
                boolean kerb = Math.abs(x) == 2;
                b.set(x, 0, z, path ? flags : kerb ? pick(b, x, 0, z, 0.3, s(Blocks.MOSSY_COBBLESTONE), 0, gravel, SiteBlocks.riverStone())
                        : pick(b, x, 0, z, 0.15, s(Blocks.COARSE_DIRT), 0.15, s(Blocks.PODZOL), s(Blocks.GRASS_BLOCK)));
            }

        // the terrace: stone, three high, steps at the front
        b.fill(-11, 0, -1, 11, 2, 14, bricks);
        for (int x = -11; x <= 11; x++)
            for (int z = -1; z <= 14; z++) {
                boolean rim = Math.abs(x) == 11 || z == -1 || z == 14;
                if (rim) {
                    for (int y = 0; y <= 2; y++) if (b.chance(x, y, z, 0.3)) b.set(x, y, z, s(Blocks.MOSSY_COBBLESTONE));
                } else {
                    b.set(x, 2, z, Math.abs(x) <= 1 && z < 3 ? flags
                            : pick(b, x, 2, z, 0.75, gravel, 0.1, s(Blocks.MOSS_BLOCK), s(Blocks.COARSE_DIRT)));
                }
            }
        b.fill(-1, 1, -3, 1, 1, -3, SiteBlocks.stair(SiteBlocks.ishidatamiStairs(), SOUTH, false));
        b.fill(-1, 1, -2, 1, 1, -2, bricks);
        b.fill(-1, 2, -2, 1, 2, -2, SiteBlocks.stair(SiteBlocks.ishidatamiStairs(), SOUTH, false));
        // the purification basin (chozuya) by the steps: a stone basin under a little roof on four posts
        b.set(-6, 3, 0, Detail.koiBasin());
        for (int x : new int[] {-7, -5})
            for (int z : new int[] {-1, 1}) b.pillar(x, z, 3, 4, Detail.pineFence());
        gableMini(b, -7, -5, -1, 1, 5, Detail.kawaraStairs(), Detail.kawara(), Detail.kawaraSlab());
        // a low wall round the terrace with a gap for the steps
        for (int x = -11; x <= 11; x++) {
            if (Math.abs(x) > 2) b.set(x, 3, -1, SiteBlocks.riverStoneWall());
            b.set(x, 3, 14, SiteBlocks.riverStoneWall());
        }
        for (int z = -1; z <= 14; z++) {
            b.set(-11, 3, z, SiteBlocks.riverStoneWall());
            b.set(11, 3, z, SiteBlocks.riverStoneWall());
        }

        // three torii along the approach
        for (int z : gates == 3 ? new int[] {-13, -9, -5} : new int[] {-12, -6}) torii(b, z, red, beam, black);
        // stone lanterns between the gates
        for (int z : new int[] {-11, -7})
            for (int x : new int[] {-3, 3}) toro(b, x, 1, z, Detail.stoneLantern());

        // two lion-dogs guarding the top of the steps, facing the approach
        for (int x : new int[] {-3, 3}) {
            b.set(x, 3, 1, s(Blocks.CHISELED_STONE_BRICKS));
            b.set(x, 4, 1, SiteBlocks.stair(Blocks.ANDESITE_STAIRS, SOUTH, false));
            b.set(x, 5, 2, s(Blocks.ANDESITE_WALL));
            b.set(x, 4, 2, s(Blocks.POLISHED_ANDESITE));
        }

        // the hall: raised plank floor with a veranda, vermilion posts, white walls, shoji panels either side of the door
        int top = 7;
        b.fill(-6, 3, 2, 6, 3, 12, planks);
        b.fill(-1, 3, 1, 1, 3, 1, SiteBlocks.stair(Detail.pineStairs(), SOUTH, false));
        b.walls(-5, 4, 4, 5, top, 11, wall);
        for (int x : new int[] {-5, -2, 2, 5}) {
            b.pillar(x, 4, 4, top, red);
            b.pillar(x, 11, 4, top, red);
        }
        for (int z : new int[] {7, 8}) {
            b.pillar(-5, z, 4, top, red);
            b.pillar(5, z, 4, top, red);
        }
        b.fill(-5, top, 4, 5, top, 4, Detail.strippedPine(Direction.Axis.X));
        b.fill(-5, top, 11, 5, top, 11, Detail.strippedPine(Direction.Axis.X));
        b.fill(-5, top, 5, -5, top, 10, Detail.strippedPine(Direction.Axis.Z));
        b.fill(5, top, 5, 5, top, 10, Detail.strippedPine(Direction.Axis.Z));
        b.fill(-4, 4, 4, -3, 6, 4, SiteBlocks.shojiDoor(Direction.Axis.X));
        b.fill(3, 4, 4, 4, 6, 4, SiteBlocks.shojiDoor(Direction.Axis.X));
        b.air(-1, 4, 4, 1, 6, 4);
        // paper-latticed side windows
        b.fill(-5, 5, 5, -5, 6, 6, Detail.shoji());
        b.fill(5, 5, 5, 5, 6, 6, Detail.shoji());
        b.fill(-5, 5, 9, -5, 6, 10, Detail.shoji());
        b.fill(5, 5, 9, 5, 6, 10, Detail.shoji());
        b.air(-4, 4, 5, 4, 13, 10);
        // the roof: a hipped roof with wide eaves on rafter ends, green weathered copper or blue kawara by the seed
        Block roofStairs = copper ? SiteBlocks.mc("waxed_oxidized_cut_copper_stairs").getBlock() : Detail.kawaraStairs();
        Block roofSlab = copper ? SiteBlocks.mc("waxed_oxidized_cut_copper_slab").getBlock() : Detail.kawaraSlab();
        BlockState roofFull = copper ? SiteBlocks.mc("waxed_oxidized_cut_copper") : Detail.kawara();
        Detail.hipRoof(b, -5, 4, 5, 11, top + 1, 2, roofStairs, roofSlab, roofFull, Detail.pineStairs());
        // the bell under the eave, its rope, the offering box under it
        b.set(0, 7, 3, SiteBlocks.with(s(Blocks.BELL), "attachment", "ceiling"));
        b.set(0, 6, 3, SiteBlocks.mc("iron_chain"));
        b.set(0, 5, 3, SiteBlocks.mc("iron_chain"));
        b.set(0, 4, 2, s(Blocks.BARREL));
        b.set(-4, 7, 3, Detail.paperLantern(true));
        b.set(4, 7, 3, Detail.paperLantern(true));

        // inside: a tatami floor with kneeling cushions, the altar with its mirror, candles, tea offered in cups, the
        // shrine chest
        b.fill(-3, 4, 5, 3, 4, 8, Detail.tatami());
        for (int x : new int[] {-2, 0, 2}) b.set(x, 4, 6, Detail.zabuton());
        b.fill(-3, 4, 10, 3, 4, 10, SiteBlocks.slab(Detail.pineSlab(), true));
        b.set(0, 5, 10, s(Blocks.LIGHT_WEIGHTED_PRESSURE_PLATE)); // the round mirror
        b.set(-2, 5, 10, SiteBlocks.incenseBurner(NORTH));
        b.set(2, 5, 10, SiteBlocks.incenseBurner(NORTH));
        b.set(-1, 5, 10, Detail.teaCup());
        b.set(1, 5, 10, Detail.teaCup());
        b.set(-3, 5, 10, Detail.bonsai());
        b.set(3, 5, 10, Detail.bonsai());
        b.chest(0, 4, 9, NORTH, "torii_shrine");
        b.set(-4, 4, 9, Detail.paperLantern(false));
        b.set(4, 4, 9, Detail.paperLantern(false));
        b.set(-4, 4, 5, Detail.paperLantern(false));
        b.set(4, 4, 5, Detail.paperLantern(false));

        // the sacred tree: a 2 x 2 trunk with a straw rope round it, a wide crown
        int tx = -8;
        int tz = 8;
        BlockState needles = Detail.pineLeaves();
        Detail.pad(b, tx, 13, tz, 4.2, needles);
        Detail.pad(b, tx - 4, 10, tz + 2, 2.6, needles);
        Detail.pad(b, tx + 3, 11, tz - 2, 2.8, needles);
        Detail.pad(b, tx - 1, 8, tz - 3, 2.0, needles);
        b.fill(tx - 1, 3, tz, tx, 12, tz + 1, Detail.pineLog(Direction.Axis.Y));
        b.fill(tx - 3, 10, tz + 1, tx - 2, 10, tz + 1, Detail.pineLog(Direction.Axis.X));
        b.fill(tx + 1, 11, tz - 1, tx + 2, 11, tz - 1, Detail.pineLog(Direction.Axis.X));
        b.fill(tx - 1, 6, tz, tx, 6, tz + 1, log(Blocks.HAY_BLOCK, Direction.Axis.Y));
        for (int x = tx - 2; x <= tx + 1; x++)
            for (int z = tz - 1; z <= tz + 2; z++)
                if (b.chance(x, 3, z, 0.5)) b.setIfOpen(x, 3, z, s(Blocks.MOSS_CARPET));
        // a second, smaller tree on the far side: a momiji maple
        SoulDetail.mapleTree(b.sub(0, 2, 0, net.minecraft.world.level.block.Rotation.NONE, 7), 9, 0, 6);
        for (int x : new int[] {-9, 9}) Detail.toro(b, x, 3, 3);

        // residents: 1-2 Plus souls by day; at night one ordinary Hollow stalks them
        int souls = 1 + b.random.nextInt(2);
        b.guard(-2, 3, 0, Site.PLUS, true);
        b.guard(5, 3, 2, Site.PLUS, souls > 1);
        b.guard(7, 3, 12, Site.ORDINARY_HOLLOWS, b.night());
    }

    /** A vermilion torii across the path at {@code z}: two posts on black feet, a tie beam, a dark curved top. */
    private static void torii(Builder b, int z, BlockState red, BlockState beam, BlockState black) {
        for (int x : new int[] {-2, 2}) {
            b.set(x, 1, z, black);
            b.pillar(x, z, 2, 6, red);
        }
        b.fill(-3, 4, z, 3, 4, z, beam);
        b.set(0, 5, z, Detail.pinePlanks()); // the name plaque between the beams
        b.fill(-3, 6, z, 3, 6, z, beam);
        b.fill(-4, 7, z, 4, 7, z, black);
        b.set(-5, 7, z, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_STAIRS, WEST, false));
        b.set(5, 7, z, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_STAIRS, EAST, false));
        b.set(-4, 6, z, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_STAIRS, EAST, true));
        b.set(4, 6, z, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_STAIRS, WEST, true));
    }

    // ================================================================ Soul burial ground

    /**
     * An old graveyard in a broken stone wall: rows of grave markers with wooden sotoba boards behind them, flowers and
     * candles left in front, a memorial stone at the end of the path, a dead tree and a caretaker's hut. Something has
     * made a den under the graves.
     */
    static void soulBurialGround(Builder b) {
        boolean roofedGate = b.random.nextBoolean();

        Detail.terrace(b, -11, -10, 11, 11, 8, s(Blocks.COBBLESTONE), SiteBlocks.riverStone());
        for (int x = -10; x <= 10; x++)
            for (int z = -9; z <= 10; z++) {
                boolean path = Math.abs(x) <= 1 && z < 6;
                b.set(x, 0, z, path ? pick(b, x, 0, z, 0.45, SiteBlocks.ishidatami(), 0.35, s(Blocks.GRAVEL), s(Blocks.COARSE_DIRT))
                        : pick(b, x, 0, z, 0.2, s(Blocks.COARSE_DIRT), 0.12, s(Blocks.PODZOL), s(Blocks.GRASS_BLOCK)));
            }

        // the underground den (dug first so nothing above is lost): a sealed pocket of soul soil and bone
        b.blob(3, -8, -2, 3.2, 2.2, 3.2, Builder.AIR, s(Blocks.STONE), 0.25);
        for (int x = 0; x <= 6; x++)
            for (int z = -5; z <= 1; z++) {
                if ((x - 3) * (x - 3) + (z + 2) * (z + 2) > 9) continue;
                b.set(x, -10, z, b.chance(x, -10, z, 0.3) ? s(Blocks.BONE_BLOCK) : s(Blocks.SOUL_SOIL));
            }
        b.set(3, -9, 0, s(Blocks.COBWEB));
        // the ground over it has gone sour
        for (int x = 1; x <= 5; x++)
            for (int z = -4; z <= 0; z++) if (b.chance(x, 1, z, 0.35)) b.set(x, 0, z, s(Blocks.SOUL_SOIL));

        // the boundary wall, broken in places, a gate with two lantern posts
        for (int x = -10; x <= 10; x++)
            for (int z : new int[] {-9, 10}) {
                if (z == -9 && Math.abs(x) <= 1) continue;
                graveWall(b, x, z);
            }
        for (int z = -8; z <= 9; z++) {
            graveWall(b, -10, z);
            graveWall(b, 10, z);
        }
        if (roofedGate) {
            // a temple-style gate: two pine posts, a tie beam, a small kawara roof
            for (int x : new int[] {-2, 2}) b.pillar(x, -9, 1, 4, Detail.pineLog(Direction.Axis.Y));
            b.fill(-2, 4, -9, 2, 4, -9, Detail.pineLog(Direction.Axis.X));
            OverworldLayouts.gableMini(b, -3, 3, -10, -8, 5, Detail.kawaraStairs(), Detail.kawara(), Detail.kawaraSlab());
            b.set(0, 3, -9, Detail.paperLantern(true));
        } else {
            for (int x : new int[] {-2, 2}) {
                b.pillar(x, -9, 1, 2, SiteBlocks.riverStone());
                b.set(x, 3, -9, Detail.stoneLantern());
            }
        }
        // stone lanterns along the path
        for (int z : new int[] {-5, 2})
            for (int x : new int[] {-2, 2}) Detail.toro(b, x, 1, z);

        // rows of graves either side of the path
        for (int z : new int[] {-6, -3, 0, 3})
            for (int x = -8; x <= 8; x += 2) {
                if (Math.abs(x) <= 2) continue;
                grave(b, x, z);
            }

        // the memorial stone at the end of the path
        b.fill(-1, 1, 7, 1, 1, 7, SiteBlocks.riverStone());
        b.pillar(0, 7, 2, 3, s(Blocks.CHISELED_STONE_BRICKS));
        b.set(0, 4, 7, SiteBlocks.slab(Blocks.STONE_BRICK_SLAB, false));
        b.set(-1, 2, 7, SiteBlocks.incenseBurner(NORTH));
        b.set(1, 2, 7, s(Blocks.POTTED_WHITE_TULIP));
        b.set(0, 1, 6, SiteBlocks.slab(Blocks.STONE_SLAB, false));

        // the dead tree in the far corner
        deadTree(b, 7, 7, 5 + b.random.nextInt(3), b.random.nextInt(4));

        // the caretaker's hut
        int hx1 = -9;
        int hx2 = -4;
        int hz1 = 5;
        int hz2 = 9;
        b.fill(hx1, 0, hz1, hx2, 0, hz2, SiteBlocks.riverStone());
        b.fill(hx1 + 1, 0, hz1 + 1, hx2 - 1, 0, hz2 - 1, Detail.engawa());
        // old weathered plaster between the posts, a river stone sill
        Detail.frameWalls(b, hx1, hz1, hx2, hz2, 1, 4, Detail.pineLog(Direction.Axis.Y), SiteBlocks.weatheredPlaster(), SiteBlocks.riverStone(), 100, false);
        b.air(-6, 1, hz1, -6, 2, hz1); // the door gap, facing the graves
        b.set(-7, 2, hz1, Detail.shoji());
        b.set(hx1, 2, 7, Detail.shoji());
        b.set(hx2, 2, 7, Detail.shoji());
        b.air(hx1 + 1, 1, hz1 + 1, hx2 - 1, 4, hz2 - 1);
        Detail.hipRoof(b, hx1, hz1, hx2, hz2, 5, 1, Detail.kawaraStairs(), Detail.kawaraSlab(), Detail.kawara(), null);
        // the caretaker's room: two tatami for a bed, a cushion, a kettle, a cup on the bench
        b.set(-7, 1, 8, Detail.tatami());
        b.set(-6, 1, 8, Detail.tatami());
        b.set(-6, 1, 7, Detail.zabuton());
        b.set(-5, 1, 8, s(Blocks.BARREL));
        b.set(-5, 2, 8, Detail.paperLantern(false));
        b.set(-5, 1, 6, Detail.kettle(WEST));
        b.set(-8, 1, 6, s(Blocks.CRAFTING_TABLE));
        b.set(-8, 2, 6, Detail.teaCup());
        b.chest(-8, 1, 8, EAST, "soul_burial_ground");
        b.set(-7, 4, 7, Detail.paperLantern(true));
        b.set(-5, 1, 4, Detail.paperLantern(false));
        // persimmons drying on a rack by the hut wall
        b.set(-3, 1, 7, Detail.dryingRack(EAST));
        // age: cracked and mossy stone, grass and ferns grown up between the graves
        Detail.weather(b, -11, 0, -10, 11, 4, 11, 0.3, false);
        Detail.garden(b, -10, -9, 10, 10, 0.12, 5, s(Blocks.SHORT_GRASS), s(Blocks.FERN), s(Blocks.SHORT_GRASS));

        // 3-5 Plus souls among the graves; one Hollow waits underneath
        int souls = 3 + b.random.nextInt(3);
        int[][] spots = {{-4, -4}, {5, -1}, {-6, 2}, {4, 5}, {0, -6}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], Site.PLUS, i < souls);
        b.guard(3, -9, -2, Site.ORDINARY_HOLLOWS);
    }

    /** One stretch of the graveyard's dry-stone wall: mostly whole, sometimes low or gone. */
    private static void graveWall(Builder b, int x, int z) {
        double n = b.noise(x, 50, z);
        if (n < 0.12) return;
        BlockState st = b.chance(x, 51, z, 0.4) ? s(Blocks.MOSSY_COBBLESTONE_WALL) : SiteBlocks.riverStoneWall();
        b.set(x, 1, z, st);
        if (n > 0.35) b.set(x, 2, z, st);
    }

    /** A grave: a stone marker of one of three kinds, wooden boards behind, maybe flowers or a candle in front. */
    private static void grave(Builder b, int x, int z) {
        double kind = b.noise(x, 60, z);
        BlockState base = b.chance(x, 61, z, 0.35) ? s(Blocks.MOSSY_STONE_BRICKS) : s(Blocks.STONE_BRICKS);
        if (kind < 0.12) {
            // a toppled marker
            b.set(x, 1, z, SiteBlocks.slab(Blocks.MOSSY_STONE_BRICK_SLAB, false));
            b.set(x + 1, 1, z, SiteBlocks.slab(Blocks.STONE_BRICK_SLAB, false));
            return;
        }
        b.set(x, 1, z, base);
        if (kind < 0.55) {
            b.set(x, 2, z, s(Blocks.ANDESITE_WALL));
            b.set(x, 3, z, SiteBlocks.slab(Blocks.ANDESITE_SLAB, false));
        } else if (kind < 0.85) {
            b.set(x, 2, z, s(Blocks.POLISHED_ANDESITE));
            b.set(x, 3, z, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, NORTH, false));
        } else {
            b.set(x, 2, z, s(Blocks.CHISELED_STONE_BRICKS));
        }
        // sotoba boards
        int boards = 1 + (int) (b.noise(x, 62, z) * 3);
        for (int i = 0; i < boards; i++) {
            int bx = x - 1 + i;
            int h = 2 + (int) (b.noise(bx, 63, z) * 2);
            b.pillar(bx, z + 1, 1, h, s(Blocks.BIRCH_FENCE));
        }
        double offer = b.noise(x, 64, z);
        if (offer < 0.25) b.set(x, 1, z - 1, s(Blocks.POTTED_POPPY));
        else if (offer < 0.4) b.set(x, 1, z - 1, SiteBlocks.incenseBurner(NORTH)); // incense for the dead
        else if (offer < 0.5) b.set(x, 1, z - 1, s(Blocks.POTTED_LILY_OF_THE_VALLEY));
        else if (offer < 0.62) b.set(x, 1, z - 1, Detail.teaCup()); // tea left for the dead
    }

    /** A dead tree: a bare dark trunk and a few crooked bare branches. */
    private static void deadTree(Builder b, int x, int z, int h, int turn) {
        BlockState trunk = log(Blocks.DARK_OAK_LOG, Direction.Axis.Y);
        b.pillar(x, z, 1, h, trunk);
        Direction[] around = {NORTH, EAST, SOUTH, WEST};
        for (int k = 0; k < 3; k++) {
            Direction d = around[(turn + k) % 4];
            int y = h - 2 + k % 2;
            int bx = x + d.getStepX();
            int bz = z + d.getStepZ();
            b.set(bx, y, bz, log(Blocks.DARK_OAK_LOG, d.getAxis()));
            b.set(bx + d.getStepX(), y + 1, bz + d.getStepZ(), s(Blocks.DARK_OAK_FENCE));
        }
        b.set(x, h + 1, z, s(Blocks.DARK_OAK_FENCE));
    }

    // ================================================================ Abandoned clinic

    /**
     * A two-storey town house with a small clinic on the ground floor: a waiting room with benches and a reception
     * counter, an examination room with two curtained beds and the medicine chest; stairs up to the family's kitchen and
     * living room. Left for years: broken panes, cobwebs, vines.
     */
    static void abandonedClinic(Builder b) {
        BlockState white = SiteBlocks.mc("white_concrete");
        BlockState trim = SiteBlocks.mc("light_gray_concrete");
        BlockState tile = s(Blocks.POLISHED_DIORITE);
        BlockState planks = Detail.pinePlanks();
        BlockState pane = s(Blocks.GLASS_PANE);

        Detail.terrace(b, -8, -8, 8, 8, 8, s(Blocks.COBBLESTONE), SiteBlocks.riverStone());
        // the yard: a concrete path to the door, a low hedge, grass
        for (int x = -7; x <= 7; x++)
            for (int z = -7; z <= 7; z++) b.set(x, 0, z, pick(b, x, 0, z, 0.2, s(Blocks.COARSE_DIRT), 0, s(Blocks.DIRT), s(Blocks.GRASS_BLOCK)));
        b.fill(-1, 0, -7, 0, 0, -5, s(Blocks.SMOOTH_STONE));
        for (int x = -7; x <= 7; x++) if (Math.abs(x + 0.5) > 2 && !b.chance(x, 1, -7, 0.25)) b.set(x, 1, -7, SiteBlocks.leaves(Blocks.AZALEA_LEAVES));
        b.fill(-7, 1, -7, -7, 1, 7, s(Blocks.COBBLESTONE_WALL));
        b.fill(7, 1, -7, 7, 1, 7, s(Blocks.COBBLESTONE_WALL));

        // the house shell: two floors, a grey band between them
        b.fill(-6, 0, -4, 6, 0, 6, tile);
        b.walls(-6, 1, -4, 6, 8, 6, white);
        b.walls(-6, 4, -4, 6, 4, 6, trim);
        for (int x : new int[] {-6, 6})
            for (int z : new int[] {-4, 6}) b.pillar(x, z, 1, 8, trim);
        b.air(-5, 1, -3, 5, 7, 5);
        b.fill(-5, 4, -3, 5, 4, 5, planks);
        b.fill(-5, 8, -3, 5, 8, 5, planks); // the upstairs ceiling, an attic above it
        Detail.hipRoof(b, -6, -4, 6, 6, 9, 1, Detail.kawaraStairs(), Detail.kawaraSlab(), Detail.kawara(), Detail.pineStairs());
        // a balcony rail across the upper front, a sign board by the door
        b.fill(-5, 5, -5, -2, 5, -5, s(Blocks.IRON_BARS));
        b.fill(-5, 4, -5, -2, 4, -5, SiteBlocks.slab(Blocks.SMOOTH_STONE_SLAB, true));
        b.fill(-3, 1, -5, -3, 3, -5, Blocks.BIRCH_PLANKS.defaultBlockState());
        b.set(-3, 2, -5, SiteBlocks.mc("black_terracotta"));

        // the front: a glazed double door under a canopy, display windows, a red cross on the wall
        b.air(-1, 1, -4, 0, 2, -4);
        b.fill(-2, 3, -4, 1, 3, -4, trim);
        b.fill(-3, 4, -5, 2, 4, -5, SiteBlocks.slab(Blocks.SMOOTH_STONE_SLAB, false));
        b.fill(-5, 2, -4, -3, 2, -4, pane);
        b.fill(3, 2, -4, 5, 2, -4, pane);
        BlockState cross = SiteBlocks.mc("red_concrete");
        b.fill(4, 5, -4, 4, 7, -4, cross);
        b.fill(3, 6, -4, 5, 6, -4, cross);
        // upper windows all round, some panes broken
        for (int x : new int[] {-4, -3, -1, 0, 1})
            if (!b.chance(x, 6, -4, 0.25)) b.fill(x, 6, -4, x, 6, -4, pane);
            else b.set(x, 6, -4, Builder.AIR);
        for (int z : new int[] {-2, -1, 2, 3}) {
            for (int x : new int[] {-6, 6}) {
                b.set(x, 2, z, b.chance(x, 2, z, 0.2) ? Builder.AIR : pane);
                b.set(x, 6, z, b.chance(x, 6, z, 0.25) ? Builder.AIR : pane);
            }
        }
        for (int x : new int[] {-3, -2, 2, 3}) b.set(x, 6, 6, b.chance(x, 6, 6, 0.25) ? Builder.AIR : pane);

        // ground floor, waiting room: benches along the walls, a reception counter, a potted plant
        b.fill(-5, 1, -2, -5, 1, 0, SiteBlocks.stair(Detail.pineStairs(), WEST, false));
        b.fill(-4, 1, 0, -2, 1, 0, SiteBlocks.stair(Detail.pineStairs(), SOUTH, false));
        b.set(-5, 1, -3, s(Blocks.POTTED_FERN));
        b.fill(2, 1, -1, 5, 1, -1, s(Blocks.SMOOTH_QUARTZ));
        b.fill(2, 2, -1, 5, 2, -1, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
        b.set(5, 1, -3, s(Blocks.POTTED_AZALEA));
        // the partition with its doorway, curtained with glass
        b.fill(-5, 1, 1, 5, 3, 1, white);
        b.air(-1, 1, 1, 0, 2, 1);

        // the examination room: two beds behind a white curtain, the medicine chest, a cauldron basin
        bed(b, -5, 1, 3, SOUTH, "white_bed");
        bed(b, -3, 1, 3, SOUTH, "white_bed");
        b.fill(-4, 1, 3, -4, 2, 4, SiteBlocks.mc("white_stained_glass_pane"));
        b.set(-2, 1, 5, s(Blocks.BREWING_STAND));
        b.chest(5, 1, 3, WEST, "abandoned_clinic");
        b.set(5, 1, 2, s(Blocks.CAULDRON));
        b.set(5, 1, 4, s(Blocks.BARREL));
        b.set(5, 2, 4, SiteBlocks.mc("white_candle"));

        // stairs up along the back wall, a hole in the floor over them
        for (int k = 0; k < 3; k++) b.set(1 + k, 1 + k, 5, SiteBlocks.stair(Blocks.OAK_STAIRS, EAST, false));
        b.air(1, 4, 5, 3, 4, 5);
        b.fill(1, 5, 4, 3, 5, 4, s(Blocks.OAK_FENCE));

        // upstairs: the family kitchen (counters, stove, sink), a table with chairs, a living corner
        b.fill(1, 5, -3, 5, 5, -3, s(Blocks.SMOOTH_STONE));
        b.set(3, 5, -3, s(Blocks.SMOKER));
        b.set(5, 5, -3, s(Blocks.CAULDRON));
        b.set(4, 6, -3, Detail.kettle(NORTH));
        b.set(5, 6, -2, Detail.teapot(WEST)); // on the barrel
        b.set(5, 5, -2, s(Blocks.BARREL));
        b.fill(1, 6, -3, 2, 6, -3, s(Blocks.SPRUCE_TRAPDOOR));
        b.set(2, 5, 1, s(Blocks.OAK_FENCE));
        b.set(2, 6, 1, s(Blocks.OAK_PRESSURE_PLATE));
        b.set(1, 5, 1, SiteBlocks.stair(Blocks.OAK_STAIRS, WEST, false));
        b.set(3, 5, 1, SiteBlocks.stair(Blocks.OAK_STAIRS, EAST, false));
        // the living corner: tatami, a low table and cushions; the boy's bed, and on the floor by it a stuffed lion
        b.fill(-5, 5, -3, -1, 5, 0, Detail.tatami());
        b.set(-3, 5, -2, Detail.teaTable());
        b.set(-4, 5, -2, Detail.zabuton());
        b.set(-2, 5, -2, Detail.zabuton());
        b.fill(-5, 5, 5, -2, 6, 5, s(Blocks.BOOKSHELF));
        b.set(-5, 5, 2, s(Blocks.JUKEBOX));
        b.set(-5, 6, 2, SiteBlocks.mc("orange_candle"));
        bed(b, -4, 5, 2, NORTH, "light_blue_bed");
        b.set(-3, 5, 2, Detail.konPlush(WEST));
        b.set(0, 7, 0, Detail.paperLantern(true));
        b.set(0, 3, -2, Detail.paperLantern(true));
        b.set(0, 3, 3, Detail.paperLantern(true));

        // neglect: weeds over the yard, a rotten ceiling, cracked and mossy stone
        Detail.garden(b, -7, -7, 7, 7, 0.35, 9, s(Blocks.SHORT_GRASS), s(Blocks.FERN), s(Blocks.SHORT_GRASS), s(Blocks.DANDELION));
        Detail.weather(b, -7, 0, -7, 7, 8, 7, 0.08, true);
        // cobwebs in the corners, vines up the walls outside
        int[][] corners = {{-5, -3}, {5, -3}, {-5, 5}, {5, 5}};
        for (int[] c : corners) {
            if (b.chance(c[0], 3, c[1], 0.6)) b.setIfOpen(c[0], 3, c[1], s(Blocks.COBWEB));
            if (b.chance(c[0], 7, c[1], 0.6)) b.setIfOpen(c[0], 7, c[1], s(Blocks.COBWEB));
        }
        for (int z = -3; z <= 5; z++)
            for (int y = 1; y <= 7; y++) {
                if (b.noise(-7, y, z) < 0.18) b.setIfOpen(-7, y, z, SiteBlocks.with(s(Blocks.VINE), "east", "true"));
                if (b.noise(7, y, z) < 0.18) b.setIfOpen(7, y, z, SiteBlocks.with(s(Blocks.VINE), "west", "true"));
            }
        // half the time a Plus soul still waits in the waiting room (drawn last)
        boolean ghost = b.random.nextFloat() < Site.CLINIC_GHOST_CHANCE;
        b.guardHome(-1, 1, -2, Site.PLUS, ghost, -1, 1, -2, Site.LINGER_RADIUS);
        // the old doctor, who sees souls, still tends the clinic for them (after the ghost, so its draw is unchanged)
        int[] doc = Site.DOCTOR_SPOT;
        b.guardHome(doc[0], doc[1], doc[2], Site.DOCTOR, true, doc[0], doc[1], doc[2], Site.DOCTOR_RADIUS);
    }

    /** A bed whose foot is at (x, y, z) and whose head lies one block towards {@code facing}. */
    private static void bed(Builder b, int x, int y, int z, Direction facing, String id) {
        BlockState bed = SiteBlocks.with(SiteBlocks.mc(id), "facing", facing.getSerializedName());
        b.set(x, y, z, SiteBlocks.with(bed, "part", "foot"));
        b.set(x + facing.getStepX(), y, z + facing.getStepZ(), SiteBlocks.with(bed, "part", "head"));
    }

    // ================================================================ Visored warehouse

    /** Floor and ceiling of the training cavern under the warehouse. */
    private static final int CAVE_FLOOR = -26;
    private static final int CAVE_CEIL = -8;
    private static final int CAVE_R = 21;

    /**
     * A big rusted warehouse of weathered copper on a concrete slab, high barred windows and a wide door; inside crates,
     * scaffolding and a stair going down, under the floor, to a vast bare training cavern lit from a painted sky, with
     * rock spires standing on its floor.
     */
    static void visoredWarehouse(Builder b) {
        BlockState slab = s(Blocks.SMOOTH_STONE);
        BlockState rock = s(Blocks.STONE);

        Detail.terrace(b, -14, -11, 14, 11, 10, s(Blocks.COBBLESTONE), SiteBlocks.riverStone());

        // ---- the cavern, dug first: a stone shell, a painted sky, a sandy floor
        b.fill(-CAVE_R, CAVE_FLOOR - 1, -CAVE_R, CAVE_R, CAVE_CEIL, CAVE_R, rock);
        b.air(-CAVE_R + 1, CAVE_FLOOR + 1, -CAVE_R + 1, CAVE_R - 1, CAVE_CEIL - 1, CAVE_R - 1);
        BlockState sky = SiteBlocks.mc("light_blue_concrete");
        BlockState cloud = SiteBlocks.mc("white_concrete");
        for (int x = -CAVE_R + 1; x <= CAVE_R - 1; x++)
            for (int z = -CAVE_R + 1; z <= CAVE_R - 1; z++) {
                boolean light = Math.floorMod(x, 6) == 3 && Math.floorMod(z, 6) == 3;
                double c = cloudiness(b, x, z);
                b.set(x, CAVE_CEIL, z, light ? s(Blocks.SEA_LANTERN) : c > 0.55 ? cloud : sky);
                b.set(x, CAVE_FLOOR, z, pick(b, x, CAVE_FLOOR, z, 0.45, s(Blocks.SAND), 0.25, s(Blocks.COARSE_DIRT), s(Blocks.GRAVEL)));
            }
        // walls: sky above a horizon line, rock below, faced with spirit-stone courses (sekkiseki smothers spiritual
        // pressure: with Hachigen's barrier it keeps the Visored's reiatsu from being felt up top)
        BlockState spirit = Detail.sekkisekiBricks();
        for (int k = -CAVE_R; k <= CAVE_R; k++)
            for (int y = CAVE_FLOOR + 1; y < CAVE_CEIL; y++) {
                BlockState w = y > CAVE_FLOOR + 8 ? (b.noise(k, y, 77) < 0.12 && y > CAVE_FLOOR + 11 ? cloud : sky)
                        : y == CAVE_FLOOR + 8 || y == CAVE_FLOOR + 1 ? spirit
                        : pick(b, k, y, 0, 0.3, spirit, 0.15, s(Blocks.ANDESITE), rock);
                b.set(k, y, -CAVE_R, w);
                b.set(k, y, CAVE_R, w);
                b.set(-CAVE_R, y, k, w);
                b.set(CAVE_R, y, k, w);
            }
        // the painted sky glows: invisible light hung on a 6 grid a third of the way up (spires may take some)
        for (int x = -CAVE_R + 3; x <= CAVE_R - 3; x += 6)
            for (int z = -CAVE_R + 3; z <= CAVE_R - 3; z += 6) b.set(x, CAVE_FLOOR + 7, z, Detail.lightBlock(15));
        // rock spires
        int spires = 6 + b.random.nextInt(3);
        for (int i = 0; i < spires; i++) {
            int sx = b.random.nextInt(33) - 16;
            int sz = b.random.nextInt(33) - 16;
            int h = 6 + b.random.nextInt(9);
            double r = 1.6 + b.random.nextDouble() * 1.4;
            if (sz >= 1 && sz <= 10 && sx >= -12) continue; // keep the stair and its foot clear
            if (sx >= 6 && sz <= -7) continue; // and the camp
            spire(b, sx, sz, h, r);
        }

        // ---- the warehouse
        b.fill(-12, 0, -9, 12, 0, 9, slab);
        for (int x = -11; x <= 11; x++)
            for (int z = -8; z <= 8; z++) if (b.chance(x, 0, z, 0.08)) b.set(x, 0, z, s(Blocks.COBBLESTONE));
        int top = 8;
        for (int x = -12; x <= 12; x++)
            for (int z = -9; z <= 9; z++) {
                if (Math.abs(x) != 12 && Math.abs(z) != 9) continue;
                for (int y = 1; y <= top; y++) b.set(x, y, z, rust(b, x, y, z));
            }
        // posts and a concrete plinth row
        for (int x = -12; x <= 12; x += 4) {
            b.pillar(x, -9, 1, top, s(Blocks.IRON_BLOCK));
            b.pillar(x, 9, 1, top, s(Blocks.IRON_BLOCK));
        }
        b.walls(-12, 1, -9, 12, 1, 9, SiteBlocks.mc("gray_concrete"));
        // high barred windows
        for (int x = -10; x <= 10; x += 4) {
            b.fill(x, 6, -9, x + 1, 6, -9, s(Blocks.IRON_BARS));
            b.fill(x, 6, 9, x + 1, 6, 9, s(Blocks.IRON_BARS));
        }
        for (int z = -6; z <= 6; z += 4) {
            b.fill(-12, 6, z, -12, 6, z + 1, s(Blocks.IRON_BARS));
            b.fill(12, 6, z, 12, 6, z + 1, s(Blocks.IRON_BARS));
        }
        // the wide door, half rolled up
        b.air(-3, 1, -9, 3, 5, -9);
        b.fill(-3, 5, -9, 3, 5, -9, s(Blocks.IRON_BARS));
        b.fill(-4, 6, -9, 4, 6, -9, s(Blocks.IRON_BLOCK));
        b.air(-11, 1, -8, 11, 20, 8);
        // a shallow roof of copper slabs rising half a block a row to a ridge along x, the gables closed with rust
        for (int z = -10; z <= 10; z++) {
            int i = 10 - Math.abs(z);
            int y = top + 1 + i / 2;
            boolean upper = i % 2 == 1;
            String id = b.noise(0, y, z) < 0.5 ? "waxed_weathered_cut_copper_slab" : "waxed_exposed_cut_copper_slab";
            BlockState roof = SiteBlocks.slab(SiteBlocks.mc(id), upper);
            for (int x = -13; x <= 13; x++) {
                if (b.chance(x, y, z, 0.03)) continue; // a hole rusted through
                b.set(x, y, z, roof);
            }
            if (Math.abs(z) <= 9)
                for (int x : new int[] {-12, 12})
                    for (int yy = top + 1; yy < y + (upper ? 1 : 0); yy++) b.set(x, yy, z, rust(b, x, yy, z));
        }
        for (int x = -8; x <= 8; x += 8) b.set(x, top + 5, 0, SiteBlocks.lantern(Blocks.LANTERN, true));
        // a sloping canopy of copper over the door on two iron posts, a lamp under it
        b.fill(-5, 7, -10, 5, 7, -10, SiteBlocks.slab(SiteBlocks.mc("waxed_weathered_cut_copper_slab"), true));
        b.fill(-5, 7, -11, 5, 7, -11, SiteBlocks.slab(SiteBlocks.mc("waxed_weathered_cut_copper_slab"), false));
        for (int x : new int[] {-5, 5}) b.pillar(x, -11, 1, 6, s(Blocks.IRON_BARS));
        b.set(0, 6, -10, SiteBlocks.lantern(Blocks.LANTERN, true));
        // a rusty water tank on iron legs beside the east wall, its feet on concrete pads
        b.clearAbove(15, -4, 19, 0, 1);
        for (int x : new int[] {16, 18})
            for (int z : new int[] {-3, -1}) {
                b.foundation(x, z, x, z, 0, 8, s(Blocks.SMOOTH_STONE));
                b.pillar(x, z, 1, 5, s(Blocks.IRON_BARS));
            }
        b.fill(15, 6, -4, 19, 8, 0, SiteBlocks.mc("waxed_exposed_cut_copper"));
        for (int[] c : new int[][] {{15, -4}, {19, -4}, {15, 0}, {19, 0}}) b.pillar(c[0], c[1], 6, 8, Builder.AIR);
        b.fill(16, 9, -3, 18, 9, -1, SiteBlocks.slab(SiteBlocks.mc("waxed_weathered_cut_copper_slab"), false));
        // weeds and rubble round the slab
        Detail.garden(b, -14, -11, 14, 11, 0.18, 11, s(Blocks.SHORT_GRASS), s(Blocks.DEAD_BUSH), s(Blocks.SHORT_GRASS));

        // clutter: crates, pallets, scaffolding, oil drums
        crates(b, 6, -6);
        crates(b, -8, -5);
        crates(b, 8, 5);
        b.pillar(10, 7, 1, 5, s(Blocks.SCAFFOLDING));
        b.pillar(10, 6, 1, 5, s(Blocks.SCAFFOLDING));
        // where the Visored lounge: tatami thrown on the concrete, cushions round a low table
        b.fill(-4, 1, 1, -1, 1, 3, Detail.tatami());
        b.set(-3, 1, 2, Detail.teaTable());
        b.set(-4, 1, 3, Detail.zabuton());
        b.set(-1, 1, 1, Detail.zabuton());
        b.set(-1, 1, 3, Detail.zabuton());
        b.set(3, 1, -2, s(Blocks.CAULDRON));
        b.set(4, 1, -2, s(Blocks.CAULDRON));

        // the stair down: two blocks wide at z 5..6, from x -9 down towards +x until it reaches the cavern floor
        b.fill(-10, CAVE_CEIL, 4, 0, -1, 7, rock);
        int steps = -1 - (CAVE_FLOOR + 1) + 1;
        for (int k = 0; k < steps; k++) {
            int x = -9 + k;
            int y = -1 - k;
            for (int z = 5; z <= 6; z++) {
                b.set(x, y, z, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, WEST, false));
                b.air(x, y + 1, z, x, y + 3, z);
            }
            if (y < CAVE_CEIL) b.fill(x, CAVE_FLOOR + 1, 4, x, y - 1, 7, spirit);
            if (y < CAVE_CEIL - 1) {
                b.set(x, y + 1, 4, Detail.sekkisekiBars());
                b.set(x, y + 1, 7, Detail.sekkisekiBars());
            }
        }
        // railings round the opening in the floor, and a lantern at the top
        for (int x = -9; x <= -6; x++) {
            b.set(x, 1, 4, s(Blocks.IRON_BARS));
            b.set(x, 1, 7, s(Blocks.IRON_BARS));
        }
        b.fill(-6, 1, 5, -6, 1, 6, s(Blocks.IRON_BARS));
        b.set(-10, 1, 4, s(Blocks.BARREL));
        b.set(-10, 2, 4, SiteBlocks.lantern(Blocks.LANTERN, false));

        // the camp at the far end of the cavern: a mat, a lantern, the chest
        int cy = CAVE_FLOOR + 1;
        b.fill(12, cy, -14, 15, cy, -12, Detail.meditationMat());
        b.chest(14, cy, -15, NORTH, "visored_warehouse");
        b.set(12, cy, -15, s(Blocks.BARREL));
        b.set(12, cy + 1, -15, Detail.paperLantern(false));
        b.set(16, cy, -13, s(Blocks.CAMPFIRE));
        b.set(16, cy + 1, -13, Detail.kettle(WEST));
        // two empty sword racks, and the banner of the Fifth Division its captain never gave back
        b.set(11, cy, -15, SiteBlocks.swordRack(SOUTH));
        b.set(15, cy, -15, SiteBlocks.swordRack(SOUTH));
        b.set(13, cy, -16, Detail.divisionBanner(SOUTH, 5));
        b.dummy(8, cy, -10, NORTH);
        // Shinji Hirako by the dummy, waiting for someone to spar with (drawn last)
        int[] s = Site.SHINJI_SPOT;
        b.guardHome(s[0], s[1], s[2], Site.SHINJI, true, s[0], s[1], s[2], Site.SHINJI_RADIUS);
    }

    /** How cloudy the painted sky is here: smooth blobs from a coarse grid of the position noise. */
    private static double cloudiness(Builder b, int x, int z) {
        int gx = Math.floorDiv(x, 4);
        int gz = Math.floorDiv(z, 4);
        double fx = (Math.floorMod(x, 4)) / 4.0;
        double fz = (Math.floorMod(z, 4)) / 4.0;
        double a = b.noise(gx, 300, gz);
        double c = b.noise(gx + 1, 300, gz);
        double d = b.noise(gx, 300, gz + 1);
        double e = b.noise(gx + 1, 300, gz + 1);
        double top = a + (c - a) * fx;
        double bottom = d + (e - d) * fx;
        return top + (bottom - top) * fz + (b.noise(x, 301, z) - 0.5) * 0.15;
    }

    /** A rusted wall block: mostly brown-orange weathered copper, green in patches, dark streaks. */
    private static BlockState rust(Builder b, int x, int y, int z) {
        double n = b.noise(x, y, z);
        if (n < 0.45) return SiteBlocks.mc("waxed_exposed_cut_copper");
        if (n < 0.75) return SiteBlocks.mc("waxed_weathered_cut_copper");
        if (n < 0.88) return SiteBlocks.mc("waxed_oxidized_cut_copper");
        return SiteBlocks.mc("brown_terracotta");
    }

    private static void crates(Builder b, int x, int z) {
        b.fill(x, 1, z, x + 1, 1, z + 1, s(Blocks.BARREL));
        b.set(x, 2, z, s(Blocks.BARREL));
        b.set(x + 1, 2, z + 1, SiteBlocks.slab(Blocks.SPRUCE_SLAB, false));
    }

    /** A rock spire: a rough cone of stone, andesite and tuff standing on the cavern floor. */
    private static void spire(Builder b, int sx, int sz, int h, double r) {
        int ri = (int) Math.ceil(r);
        for (int x = sx - ri; x <= sx + ri; x++)
            for (int z = sz - ri; z <= sz + ri; z++) {
                if (!b.columnHere(x, z)) continue;
                double d = Math.sqrt((x - sx) * (x - sx) + (z - sz) * (z - sz)) + b.noise(x, 400, z) * 0.6;
                int colTop = (int) Math.round(h * (1.0 - d / (r + 0.6)));
                for (int y = 1; y <= colTop; y++) {
                    int wy = CAVE_FLOOR + y;
                    b.set(x, wy, z, pick(b, x, wy, z, 0.2, s(Blocks.ANDESITE), 0.1, s(Blocks.TUFF), s(Blocks.STONE)));
                }
            }
    }

    // ================================================================ Quincy ruins

    /**
     * A pentagon courtyard paved in white stone with a five-pointed cross inlaid in blue, ringed by broken white walls
     * and five toppled pillars; behind it a half-buried archive of bookshelves under a broken roof, entered down a
     * sunken stair at its side.
     */
    static void quincyRuins(Builder b) {
        BlockState white = s(Blocks.SMOOTH_QUARTZ);
        BlockState blue = SiteBlocks.mc("light_blue_concrete");
        // dressed spirit stone: sekkiseki smothers spiritual pressure, so walls of it kept the archive hidden from the
        // Soul Reapers' senses
        BlockState stone = Detail.sekkisekiBricks();

        b.clearAbove(-12, -12, 12, 19, 2);
        b.foundation(-12, -12, 12, 19, -1, 9, s(Blocks.STONE));

        // the courtyard: a pentagon of radius 10, a point at the back (+z), a flat edge at the front
        double R = 10.0;
        double[] vx = new double[5];
        double[] vz = new double[5];
        for (int k = 0; k < 5; k++) {
            double a = Math.PI / 2 + k * 2 * Math.PI / 5;
            vx[k] = Math.cos(a) * R;
            vz[k] = Math.sin(a) * R;
        }
        for (int x = -11; x <= 11; x++)
            for (int z = -11; z <= 11; z++) {
                if (!insidePentagon(vx, vz, x, z)) continue;
                b.set(x, 0, z, pick(b, x, 0, z, 0.15, s(Blocks.CALCITE), 0.1, s(Blocks.DIORITE), white));
                b.air(x, 1, z, x, 1, z);
            }
        // the star, inlaid: each point joined to the point two along, at radius 7
        double r = 7.0;
        for (int k = 0; k < 5; k++) {
            double a1 = Math.PI / 2 + k * 2 * Math.PI / 5;
            double a2 = Math.PI / 2 + (k + 2) * 2 * Math.PI / 5;
            line(b, Math.cos(a1) * r, Math.sin(a1) * r, Math.cos(a2) * r, Math.sin(a2) * r, 0, blue);
        }
        b.set(0, 0, 0, Detail.soulSilver()); // a boss of soul silver at the heart of the cross
        // a Reishi lamp standing on each point of the star
        for (int k = 0; k < 5; k++) {
            double a = Math.PI / 2 + k * 2 * Math.PI / 5;
            b.set((int) Math.round(Math.cos(a) * r), 1, (int) Math.round(Math.sin(a) * r), Detail.reishiLamp());
        }
        // the broken walls along the edges (a gap in the front edge), toppled pillars at the corners
        for (int k = 0; k < 5; k++) {
            int k2 = (k + 1) % 5;
            double len = Math.hypot(vx[k2] - vx[k], vz[k2] - vz[k]);
            int n = (int) Math.ceil(len * 2);
            for (int i = 0; i <= n; i++) {
                double t = i / (double) n;
                int x = (int) Math.round(vx[k] + (vx[k2] - vx[k]) * t);
                int z = (int) Math.round(vz[k] + (vz[k2] - vz[k]) * t);
                if (z < -6 && Math.abs(x) <= 2) continue; // the way in
                int h = (int) (b.noise(x, 90, z) * 5) - 1;
                for (int y = 1; y <= h; y++)
                    b.set(x, y, z, y == 1 ? stone : pick(b, x, y, z, 0.35, stone, 0.15, s(Blocks.CALCITE), white));
                if (h >= 1 && b.chance(x, 91, z, 0.3)) b.set(x, h + 1, z, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
            }
        }
        for (int k = 0; k < 5; k++) {
            int px = (int) Math.round(vx[k]);
            int pz = (int) Math.round(vz[k]);
            int h = 2 + b.random.nextInt(5);
            b.pillar(px, pz, 1, h, log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y));
            // the fallen top lies beside it
            int len = b.random.nextInt(3) + 1;
            Direction d = new Direction[] {NORTH, EAST, SOUTH, WEST}[b.random.nextInt(4)];
            for (int i = 1; i <= len; i++) {
                int fx = px + d.getStepX() * (i + 1);
                int fz = pz + d.getStepZ() * (i + 1);
                if (!b.columnHere(fx, fz)) continue;
                int g = b.surface(fx, fz);
                if (b.inChunk(fx, g + 1, fz)) b.setIfOpen(fx, g + 1, fz, log(Blocks.QUARTZ_PILLAR, d.getAxis()));
            }
        }
        // rubble scattered over the paving
        for (int x = -9; x <= 9; x++)
            for (int z = -9; z <= 9; z++)
                if (insidePentagon(vx, vz, x, z) && b.chance(x, 92, z, 0.05)) b.setIfOpen(x, 1, z, SiteBlocks.slab(Blocks.QUARTZ_SLAB, false));
        // the archive behind the courtyard: floor y -4, room y -3..0, roof y 1, walls x +-5, z 11..17; its walls of the
        // spirit stone with white courses
        int f = -4;
        b.fill(-5, f, 11, 5, 1, 17, white);
        b.air(-4, f + 1, 12, 4, 0, 16);
        for (int x = -5; x <= 5; x++)
            for (int z = 11; z <= 17; z++) {
                boolean edge = Math.abs(x) == 5 || z == 11 || z == 17;
                if (edge) {
                    for (int y = f + 1; y <= 1; y++) if (Math.floorMod(y, 3) != 0 || b.chance(x, y, z, 0.25)) b.set(x, y, z, stone);
                } else {
                    if (b.chance(x, 1, z, 0.18)) {
                        b.set(x, 1, z, Builder.AIR); // the roof has fallen in here
                        b.set(x, f + 1, z, b.chance(x, f + 1, z, 0.5) ? s(Blocks.GRAVEL) : SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
                    }
                    b.set(x, f, z, (x + z) % 2 == 0 ? white : s(Blocks.POLISHED_DIORITE));
                }
            }
        // bookshelves along the long walls, some fallen or cobwebbed; a blue runner; lecterns
        for (int z = 12; z <= 16; z++)
            for (int x : new int[] {-4, 4})
                for (int y = f + 1; y <= f + 3; y++) {
                    double n = b.noise(x, y, z);
                    b.set(x, y, z, n < 0.15 ? s(Blocks.COBWEB) : n < 0.25 ? Builder.AIR
                            : n < 0.4 ? s(Blocks.CHISELED_BOOKSHELF) : s(Blocks.BOOKSHELF));
                }
        b.fill(0, f + 1, 12, 0, f + 1, 15, SiteBlocks.mc("light_blue_carpet"));
        b.set(-2, f + 1, 14, s(Blocks.LECTERN));
        b.set(2, f + 1, 14, s(Blocks.LECTERN));
        b.chest(0, f + 1, 16, NORTH, "quincy_ruins");
        b.set(-2, f + 1, 16, Detail.reishiLamp());
        b.set(2, f + 1, 16, Detail.reishiLamp());
        // the sunken way in on the east side: steps down from the ground to a door in the wall
        b.fill(6, f, 12, 9, 0, 15, white);
        b.air(6, f + 1, 13, 9, 3, 14);
        for (int k = 0; k < 4; k++)
            for (int z = 13; z <= 14; z++) b.set(9 - k, -k, z, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, EAST, false));
        b.air(5, f + 1, 13, 5, f + 3, 14);
        b.fill(6, 1, 12, 9, 1, 12, s(Blocks.DIORITE_WALL));
        b.fill(6, 1, 15, 9, 1, 15, s(Blocks.DIORITE_WALL));

        // the gateway over the way in: two tall white pillars under a pointed arch, one side fallen
        boolean leftFallen = b.random.nextBoolean();
        BlockState pil = log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y);
        for (int x : new int[] {-3, 3}) {
            boolean fallen = (x < 0) == leftFallen;
            b.fill(x - 1, 0, -9, x + 1, 0, -7, stone);
            b.pillar(x, -8, 1, fallen ? 3 : 8, pil);
            b.set(x, fallen ? 4 : 9, -8, SiteBlocks.slab(Blocks.QUARTZ_SLAB, false));
        }
        int keep = leftFallen ? 1 : -1; // the arch survives only over the standing pillar's half
        for (int x = -2; x <= 2; x++) {
            if (Integer.signum(x) == -keep) continue;
            int y = 9 + (2 - Math.abs(x)) / 1;
            b.set(x, Math.min(y, 10), -8, x == 0 ? Detail.soulSilver() : stone);
            b.set(x, 8, -8, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, x < 0 ? EAST : x > 0 ? WEST : SOUTH, true));
        }
        // the fallen pieces lie on the path's far side
        for (int i = 0; i < 3; i++) {
            int fx = -keep * (5 + i);
            int fz = -10 + (i % 2);
            if (!b.columnHere(fx, fz)) continue;
            int g = b.surface(fx, fz);
            if (b.inChunk(fx, g + 1, fz)) b.setIfOpen(fx, g + 1, fz, i == 1 ? s(Blocks.CHISELED_QUARTZ_BLOCK) : log(Blocks.QUARTZ_PILLAR, Direction.Axis.X));
        }
        // the years: moss over the paving's edges, ferns and grass in the cracks and round the walls
        for (int x = -10; x <= 10; x++)
            for (int z = -10; z <= 10; z++)
                if (insidePentagon(vx, vz, x, z) && b.chance(x, 93, z, 0.07)) b.setIfOpen(x, 1, z, s(Blocks.MOSS_CARPET));
        Detail.garden(b, -13, -13, 13, 19, 0.2, 13, s(Blocks.FERN), s(Blocks.SHORT_GRASS), s(Blocks.SHORT_GRASS), s(Blocks.FERN));
        // a wandering Quincy keeps watch over the courtyard (drawn last)
        int[] q = Site.QUINCY_SPOT;
        b.guardHome(q[0], q[1], q[2], Site.QUINCY, true, q[0], q[1], q[2], Site.QUINCY_RADIUS);
    }

    private static boolean insidePentagon(double[] vx, double[] vz, int x, int z) {
        // the vertices go round anticlockwise in x/z; inside means on the same side of every edge
        boolean pos = false;
        boolean neg = false;
        for (int k = 0; k < 5; k++) {
            int k2 = (k + 1) % 5;
            double c = (vx[k2] - vx[k]) * (z - vz[k]) - (vz[k2] - vz[k]) * (x - vx[k]);
            if (c > 0.5) pos = true;
            if (c < -0.5) neg = true;
        }
        return !(pos && neg);
    }

    /** A line of {@code st} at height {@code y} from (x1, z1) to (x2, z2). */
    static void line(Builder b, double x1, double z1, double x2, double z2, int y, BlockState st) {
        int n = (int) Math.ceil(Math.hypot(x2 - x1, z2 - z1) * 2);
        for (int i = 0; i <= n; i++) {
            double t = i / (double) n;
            b.set((int) Math.round(x1 + (x2 - x1) * t), y, (int) Math.round(z1 + (z2 - z1) * t), st);
        }
    }

    // ================================================================ Xcution hideout

    private static final int LOUNGE_FLOOR = -12;

    /**
     * A dull grey concrete box with a steel door; inside, a stair turns twice down to a stylish lounge: dark stone, a
     * floor of black pine and persimmon boards, red sofas round a sunken pit with a low tea table, a bar with stools and a
     * tea service, a jukebox, paper lanterns; through a doorway a room with a long fish tank along its back wall.
     */
    static void xcutionHideout(Builder b) {
        BlockState grey = SiteBlocks.mc("gray_concrete");
        BlockState light = SiteBlocks.mc("light_gray_concrete");
        BlockState dark = s(Blocks.POLISHED_BLACKSTONE_BRICKS);
        BlockState oak = Detail.pinePlanks();
        int fl = LOUNGE_FLOOR;

        Detail.terrace(b, -5, -6, 5, 5, 8, s(Blocks.COBBLESTONE), SiteBlocks.riverStone());

        // ---- below: the lounge shell (x -4..11, z -11..10), carved
        b.fill(-4, fl - 1, -11, 11, -6, 10, dark);
        b.air(-3, fl + 1, -10, 10, -7, 9);
        for (int x = -3; x <= 10; x++)
            for (int z = -10; z <= 9; z++) b.set(x, fl, z, Math.floorMod(x + z, 2) == 0 ? oak : Detail.persimmonPlanks());
        // the partition between lounge and tank room, with a doorway
        b.fill(-3, fl + 1, -2, 10, -7, -2, dark);
        b.air(6, fl + 1, -2, 7, fl + 3, -2);
        // hanging lights: paper lanterns over the lounge
        for (int x = 3; x <= 9; x += 3)
            for (int z = 1; z <= 7; z += 3) b.set(x, -7, z, Detail.paperLantern(true));

        // the sofa pit: one block down, red sofas on three sides, a low table
        b.fill(4, fl - 1, 1, 8, fl - 1, 5, dark);
        b.air(4, fl, 1, 8, fl, 5);
        BlockState sofa = SiteBlocks.mc("red_wool_stairs");
        b.fill(4, fl, 2, 4, fl, 5, SiteBlocks.stair(sofa, WEST, false));
        b.fill(8, fl, 2, 8, fl, 5, SiteBlocks.stair(sofa, EAST, false));
        b.fill(5, fl, 5, 7, fl, 5, SiteBlocks.stair(sofa, SOUTH, false));
        b.fill(5, fl, 2, 7, fl, 4, SiteBlocks.mc("black_carpet"));
        b.set(6, fl, 3, Detail.teaTable());
        b.set(5, fl, 4, Detail.zabuton());
        b.set(7, fl, 4, Detail.zabuton());

        // the bar along the back wall, stools, shelves of bottles behind; a tea service by the chest
        b.fill(0, fl + 1, 8, 8, fl + 1, 8, dark);
        b.fill(0, fl + 2, 8, 8, fl + 2, 8, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
        for (int x : new int[] {1, 3, 5, 7}) b.set(x, fl + 1, 7, Detail.pineFence());
        b.fill(0, fl + 1, 9, 3, fl + 1, 9, s(Blocks.BARREL));
        b.fill(7, fl + 1, 9, 9, fl + 1, 9, s(Blocks.BARREL));
        b.set(1, fl + 2, 9, s(Blocks.BREWING_STAND));
        b.set(8, fl + 2, 9, s(Blocks.BREWING_STAND));
        b.set(3, fl + 2, 9, s(Blocks.DECORATED_POT));
        b.set(0, fl + 2, 9, Detail.teapot(NORTH));
        b.set(2, fl + 2, 9, Detail.teaCup());
        b.set(9, fl + 2, 9, Detail.kettle(NORTH));
        b.chest(5, fl + 1, 9, NORTH, "xcution_hideout");
        b.set(-3, fl + 1, 9, s(Blocks.JUKEBOX));
        b.set(-3, fl + 1, 1, Detail.bonsai());
        b.set(10, fl + 1, 0, s(Blocks.POTTED_FERN));
        b.fill(-3, fl + 1, 4, -3, fl + 2, 7, s(Blocks.BOOKSHELF));
        b.set(-3, fl + 3, 6, Detail.konPlush(EAST)); // a Kon plush left on the shelf
        b.set(-1, -7, 6, Detail.paperLantern(true));

        // the tank room: a long glass-fronted tank of water along the back, sand and coral in it, lights above
        b.fill(-3, fl, -10, 10, fl, -9, s(Blocks.SAND));
        b.fill(-3, fl + 1, -10, 10, -7, -9, s(Blocks.WATER));
        b.fill(-3, fl + 1, -8, 10, -7, -8, s(Blocks.GLASS));
        for (int x = -3; x <= 10; x++) {
            double n = b.noise(x, fl + 1, -10);
            if (n < 0.2) b.set(x, fl + 1, -10, s(Blocks.BRAIN_CORAL_BLOCK));
            else if (n < 0.35) b.set(x, fl + 1, -10, s(Blocks.TUBE_CORAL_BLOCK));
            else if (n < 0.6) b.set(x, fl + 1, -9, s(Blocks.SEAGRASS));
        }
        for (int x = -2; x <= 10; x += 4) b.set(x, -6, -9, s(Blocks.SEA_LANTERN));
        b.fill(-1, fl + 1, -6, 8, fl + 1, -4, SiteBlocks.mc("light_gray_carpet"));
        b.dummy(4, fl + 1, -5, SOUTH);

        // ---- above: the dull box (x -3..3, z -3..3, y 0..4) with a steel door and a button
        b.fill(-3, 0, -3, 3, 0, 3, light);
        b.walls(-3, 1, -3, 3, 3, 3, grey);
        b.fill(-3, 4, -3, 3, 4, 3, grey);
        b.fill(-4, 4, -4, 4, 4, -4, SiteBlocks.slab(SiteBlocks.mc("light_gray_concrete_slab"), false));
        b.air(-2, 1, -2, 2, 3, 2);
        BlockState door = SiteBlocks.with(s(Blocks.IRON_DOOR), "facing", "north");
        b.set(1, 1, -3, SiteBlocks.with(door, "half", "lower"));
        b.set(1, 2, -3, SiteBlocks.with(door, "half", "upper"));
        BlockState button = SiteBlocks.with(s(Blocks.STONE_BUTTON), "face", "wall");
        b.set(2, 2, -4, SiteBlocks.with(button, "facing", "north"));
        b.set(2, 2, -2, SiteBlocks.with(button, "facing", "south"));
        b.set(-2, 1, 2, s(Blocks.BARREL));
        b.set(-1, 1, 2, s(Blocks.BARREL));
        b.set(-2, 2, 2, s(Blocks.BARREL));
        b.set(0, 3, 0, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(-3, 2, 0, s(Blocks.IRON_BARS));
        b.fill(3, 2, -1, 3, 2, 0, s(Blocks.IRON_BARS));
        b.fill(-1, 2, 3, 1, 2, 3, s(Blocks.IRON_BARS));
        // a parapet round the flat roof, the plant on it: two air-conditioning boxes, a vent, an aerial
        b.walls(-3, 5, -3, 3, 5, 3, SiteBlocks.slab(Blocks.SMOOTH_STONE_SLAB, false));
        b.fill(0, 5, 1, 1, 5, 1, s(Blocks.IRON_BLOCK));
        b.fill(0, 6, 1, 1, 6, 1, SiteBlocks.floorHatch(Blocks.IRON_TRAPDOOR, NORTH));
        b.set(-2, 5, -1, s(Blocks.SMOKER));
        b.set(-2, 5, 2, SiteBlocks.mc("waxed_lightning_rod"));
        // a drainpipe down the front corner, a concrete apron, a street lamp by the door
        b.pillar(-4, -3, 1, 4, SiteBlocks.mc("iron_chain"));
        b.fill(-3, 0, -7, 3, 0, -4, s(Blocks.SMOOTH_STONE));
        b.pillar(4, -6, 1, 4, s(Blocks.IRON_BARS));
        b.set(4, 5, -6, SiteBlocks.slab(Blocks.SMOOTH_STONE_SLAB, false));
        b.set(3, 5, -6, SiteBlocks.slab(Blocks.SMOOTH_STONE_SLAB, false));
        b.set(3, 4, -6, SiteBlocks.lantern(Blocks.LANTERN, true));
        Detail.garden(b, -6, -7, 6, 6, 0.15, 17, s(Blocks.SHORT_GRASS), s(Blocks.DANDELION));

        // the stair: flight one down along +z (x -2..-1), a landing, flight two back along -z (x 0..1) into the lounge
        b.fill(-3, -6, -3, 2, -1, 6, grey);
        for (int k = 0; k < 6; k++) {
            int z = -2 + k;
            int y = -1 - k;
            for (int x = -2; x <= -1; x++) {
                b.set(x, y, z, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_BRICK_STAIRS, NORTH, false));
                b.air(x, y + 1, z, x, y + 3, z);
            }
        }
        b.fill(-2, -7, 4, 1, -7, 5, dark);
        b.air(-2, -6, 4, 1, -4, 5);
        for (int k = 0; k < 4; k++) {
            int z = 3 - k;
            int y = -8 - k;
            for (int x = 0; x <= 1; x++) {
                b.set(x, y, z, SiteBlocks.stair(Blocks.POLISHED_BLACKSTONE_BRICK_STAIRS, SOUTH, false));
                b.air(x, y + 1, z, x, y + 3, z);
                b.fill(x, fl + 1, z, x, y - 1, z, dark);
            }
        }
        // a rail at the top of the stairwell
        b.fill(0, 1, -2, 0, 1, 0, s(Blocks.IRON_BARS));
        b.set(0, -7, 4, Detail.paperLantern(false));

        // a couple of fish in the tank
        b.guard(1, fl + 3, -10, Site.TANK_FISH);
        b.guard(7, fl + 3, -9, Site.TANK_FISH);
        // Kugo Ginjo lounging by the sofa pit (after the fish, so their draws are unchanged)
        int[] g = Site.GINJO_SPOT;
        b.guardHome(g[0], g[1], g[2], Site.GINJO, true, g[0], g[1], g[2], Site.GINJO_RADIUS);
    }
}
