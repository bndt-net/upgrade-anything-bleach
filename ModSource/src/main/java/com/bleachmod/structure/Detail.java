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
 * Reusable building parts for every layout (Design/Structures.md, "How a structure should look"): Japanese roofs with
 * curved eaves, post-and-beam walls, lattice windows, lantern rows, garden scatter, paths, small trees, weathering.
 * Everything works in a {@link Builder}'s local frame (-z the front) and is safe to call in every chunk: random choices
 * come from {@link Builder#noise} or {@link Builder#chance} (fixed by position) unless a method says otherwise.
 *
 * <p>Materials: the mod's own building set first (World lane's black pine, kawara tiles, shoji, engawa, stone lanterns;
 * Goods lane's paper lanterns and tatami), looked up by id with a vanilla look-alike as fallback, so this lane never
 * imports another lane's classes.</p>
 */
final class Detail {
    private Detail() {
    }

    // ================================================================ materials

    static BlockState of(String id, Block fallback) {
        return SiteBlocks.of(id, fallback);
    }

    static BlockState s(Block b) {
        return b.defaultBlockState();
    }

    static BlockState axis(BlockState st, Direction.Axis a) {
        return st.hasProperty(RotatedPillarBlock.AXIS) ? st.setValue(RotatedPillarBlock.AXIS, a) : st;
    }

    /** Blue-grey kawara roof tiles (the Overworld's town roofs). */
    static BlockState kawara() {
        return of("bleachmod:blue_kawara_tiles", Blocks.DEEPSLATE_TILES);
    }

    static Block kawaraStairs() {
        return of("bleachmod:blue_kawara_tile_stairs", Blocks.DEEPSLATE_TILE_STAIRS).getBlock();
    }

    static Block kawaraSlab() {
        return of("bleachmod:blue_kawara_tile_slab", Blocks.DEEPSLATE_TILE_SLAB).getBlock();
    }

    /** Orange kawara (Soul Society roofs). */
    static BlockState orangeKawara() {
        return of("bleachmod:orange_kawara_tiles", Blocks.TERRACOTTA);
    }

    static Block orangeKawaraStairs() {
        return of("bleachmod:orange_kawara_tile_stairs", Blocks.GRANITE_STAIRS).getBlock();
    }

    static Block orangeKawaraSlab() {
        return of("bleachmod:orange_kawara_tile_slab", Blocks.GRANITE_SLAB).getBlock();
    }

    static BlockState pinePlanks() {
        return of("bleachmod:pine_planks", Blocks.DARK_OAK_PLANKS);
    }

    static BlockState pineLog(Direction.Axis a) {
        return axis(of("bleachmod:pine_log", Blocks.DARK_OAK_LOG), a);
    }

    static BlockState strippedPine(Direction.Axis a) {
        return axis(of("bleachmod:stripped_pine_log", Blocks.STRIPPED_DARK_OAK_LOG), a);
    }

    static Block pineStairs() {
        return of("bleachmod:pine_stairs", Blocks.DARK_OAK_STAIRS).getBlock();
    }

    static Block pineSlab() {
        return of("bleachmod:pine_slab", Blocks.DARK_OAK_SLAB).getBlock();
    }

    static BlockState pineFence() {
        return of("bleachmod:pine_fence", Blocks.DARK_OAK_FENCE);
    }

    static Block pineTrapdoor() {
        return of("bleachmod:pine_trapdoor", Blocks.DARK_OAK_TRAPDOOR).getBlock();
    }

    static BlockState pineLeaves() {
        return SiteBlocks.with(of("bleachmod:pine_leaves", Blocks.SPRUCE_LEAVES), "persistent", "true");
    }

    /** Polished veranda boards. */
    static BlockState engawa() {
        return of("bleachmod:engawa_planks", Blocks.SPRUCE_PLANKS);
    }

    /** A paper wall panel on a lattice (joins like a pane). */
    static BlockState shoji() {
        return SiteBlocks.of("bleachmod:shoji_screen", SiteBlocks.mc("white_stained_glass_pane").getBlock());
    }

    /** Lime plaster between the posts. */
    static BlockState plaster() {
        return SiteBlocks.mc("white_terracotta");
    }

    static BlockState stoneLantern() {
        return of("bleachmod:stone_lantern", Blocks.LANTERN);
    }

    static BlockState paperLantern(boolean hanging) {
        BlockState st = of("bleachmod:paper_lantern", Blocks.LANTERN);
        return SiteBlocks.with(st, "hanging", Boolean.toString(hanging));
    }

    static BlockState tatami() {
        return SiteBlocks.of("bleachmod:tatami", SiteBlocks.mc("lime_carpet").getBlock());
    }

    static BlockState zabuton() {
        return SiteBlocks.of("bleachmod:zabuton", SiteBlocks.mc("purple_carpet").getBlock());
    }

    static BlockState teaTable() {
        return of("bleachmod:tea_table", Blocks.SPRUCE_SLAB);
    }

    static BlockState bonsai() {
        return SiteBlocks.of("bleachmod:bonsai", Blocks.POTTED_AZALEA);
    }

    // ---- the mod's furnishings and stone (other lanes' blocks, by id; states set by name, see their blockstates)

    /** A block facing {@code facing} (local), by id; the fallback keeps its own state when it has no such property. */
    static BlockState facing(String id, Block fallback, Direction facing) {
        return SiteBlocks.with(of(id, fallback), "facing", facing.getSerializedName());
    }

    static BlockState pineWood(Direction.Axis a) {
        return axis(of("bleachmod:pine_wood", Blocks.DARK_OAK_WOOD), a);
    }

    static BlockState persimmonPlanks() {
        return of("bleachmod:persimmon_planks", Blocks.BIRCH_PLANKS);
    }

    static BlockState rukonPlanks() {
        return SiteBlocks.rukonPlanks();
    }

    /** A sliding fusuma door half; {@code facing} is the side it opens towards, as for a vanilla door. */
    static BlockState fusuma(Direction facing, boolean upper) {
        BlockState st = facing("bleachmod:fusuma_door", Blocks.BIRCH_DOOR, facing);
        return SiteBlocks.with(st, "half", upper ? "upper" : "lower");
    }

    static BlockState spiritLantern() {
        return SiteBlocks.spiritLantern();
    }

    /** A Reishi lamp (light 15; keeps Hollows from spawning near it). */
    static BlockState reishiLamp() {
        return of("bleachmod:reishi_lamp", Blocks.SEA_LANTERN);
    }

    static BlockState meditationMat() {
        return SiteBlocks.of("bleachmod:meditation_mat", SiteBlocks.mc("white_carpet").getBlock());
    }

    static BlockState teaCup() {
        return of("bleachmod:tea_cup", Blocks.FLOWER_POT);
    }

    static BlockState teapot(Direction facing) {
        return facing("bleachmod:teapot", Blocks.DECORATED_POT, facing);
    }

    /** An empty, cold iron kettle (tetsubin). */
    static BlockState kettle(Direction facing) {
        return facing("bleachmod:iron_kettle", Blocks.DECORATED_POT, facing);
    }

    static BlockState konPlush(Direction facing) {
        return facing("bleachmod:kon_plush", SiteBlocks.mc("yellow_wool").getBlock(), facing);
    }

    /** An empty katana rack facing {@code facing}: on the floor, or hung on the wall behind it when {@code wall}. */
    static BlockState swordStand(Direction facing, boolean wall) {
        return SiteBlocks.with(facing("bleachmod:zanpakuto_stand", Blocks.SPRUCE_FENCE, facing), "wall", Boolean.toString(wall));
    }

    /** A Gotei division banner (1 to 13) facing {@code facing}. */
    static BlockState divisionBanner(Direction facing, int division) {
        return SiteBlocks.with(facing("bleachmod:division_banner", SiteBlocks.mc("white_wall_banner").getBlock(), facing), "division", Integer.toString(division));
    }

    static BlockState dryingRack(Direction facing) {
        return facing("bleachmod:drying_rack", Blocks.SPRUCE_FENCE, facing);
    }

    static BlockState koiBasin() {
        return of("bleachmod:koi_pond_basin", Blocks.WATER_CAULDRON);
    }

    /** A Hollow's mask trophy facing {@code facing}: on its stand, or hung on the wall behind it when {@code wall}. */
    static BlockState mask(String id, Direction facing, boolean wall) {
        return SiteBlocks.with(facing("bleachmod:" + id, Blocks.SKELETON_SKULL, facing), "wall", Boolean.toString(wall));
    }

    /*
     * Stone and metal. Only blocks that are building material in their own right: raw sekkiseki and the storage
     * blocks (soul silver, spirit steel, Reishi and Negacion crystal) break down into 4 or 9 of a material, so a site
     * uses them one at a time, as a keystone or an inlay, never by the wall.
     */

    /** Dressed spirit stone (pale lavender white). */
    static BlockState sekkisekiBricks() {
        return of("bleachmod:sekkiseki_bricks", Blocks.POLISHED_DIORITE);
    }

    /** Spirit-stone bars (join like iron bars). */
    static BlockState sekkisekiBars() {
        return of("bleachmod:sekkiseki_bars", Blocks.IRON_BARS);
    }

    /** One soul silver block: a keystone or a boss in an inlay. */
    static BlockState soulSilver() {
        return of("bleachmod:soul_silver_block", Blocks.IRON_BLOCK);
    }

    /** One pale blue Reishi crystal block (light 6): the heart of an inlay. */
    static BlockState reishiCrystal() {
        return of("bleachmod:reishi_crystal_block", SiteBlocks.mc("light_blue_stained_glass").getBlock());
    }

    /**
     * A two-block bed-like piece (a bed, the hide bedroll): the foot at (x, y, z), the head one block towards
     * {@code facing} (local).
     */
    static void twoPart(Builder b, int x, int y, int z, Direction facing, BlockState st) {
        BlockState f = SiteBlocks.with(st, "facing", facing.getSerializedName());
        b.set(x, y, z, SiteBlocks.with(f, "part", "foot"));
        b.set(x + facing.getStepX(), y, z + facing.getStepZ(), SiteBlocks.with(f, "part", "head"));
    }

    static BlockState lightBlock(int level) {
        return SiteBlocks.with(s(Blocks.LIGHT), "level", Integer.toString(level));
    }

    static BlockState stair(Block b, Direction facing, boolean top) {
        return SiteBlocks.stair(b, facing, top);
    }

    static BlockState slab(Block b, boolean top) {
        return SiteBlocks.slab(b, top);
    }

    // ================================================================ roofs

    /**
     * A hipped roof (yosemune) over the wall rectangle x1..x2 / z1..z2. The eave course sits at {@code y} (usually the
     * row above the wall tops) and overhangs the walls by {@code over}; every course steps in one and up one until the
     * short side closes, then a ridge of {@code full} with a slab cap and raised end tiles (onigawara). Under the eave
     * overhang a soffit of upside-down {@code soffit} stairs (rafter ends) gives the eave its depth, and the four eave
     * corners are kicked up by a tile for the curved Japanese corner. Returns the y of the ridge cap.
     */
    static int hipRoof(Builder b, int x1, int z1, int x2, int z2, int y, int over, Block stairs, Block slab, BlockState full,
            Block soffit) {
        int ax = x1 - over, bx = x2 + over, az = z1 - over, bz = z2 + over;
        int i = 0;
        while (bx - ax >= 2 && bz - az >= 2) {
            int yy = y + i;
            for (int x = ax; x <= bx; x++) {
                b.set(x, yy, az, stair(stairs, SOUTH, false));
                b.set(x, yy, bz, stair(stairs, NORTH, false));
            }
            for (int z = az + 1; z < bz; z++) {
                b.set(ax, yy, z, stair(stairs, EAST, false));
                b.set(bx, yy, z, stair(stairs, WEST, false));
            }
            // the inside of the course, so the roof reads solid from the attic and nothing peeks through
            if (bx - ax >= 2 && bz - az >= 2) b.fill(ax + 1, yy, az + 1, bx - 1, yy, bz - 1, full);
            ax++;
            bx--;
            az++;
            bz--;
            i++;
            if (bx - ax < 2 || bz - az < 2) break;
        }
        int top = y + i;
        // the ridge: what is left of the rectangle, a line along the long axis
        if (ax <= bx && az <= bz) {
            b.fill(ax, top, az, bx, top, bz, full);
            b.fill(ax, top + 1, az, bx, top + 1, bz, slab(slab, false));
            boolean alongX = (bx - ax) >= (bz - az);
            // the ridge ends turn up and out (onigawara)
            if (alongX) {
                b.set(ax, top + 1, az, stair(stairs, WEST, false));
                b.set(bx, top + 1, bz, stair(stairs, EAST, false));
            } else {
                b.set(ax, top + 1, az, stair(stairs, NORTH, false));
                b.set(bx, top + 1, bz, stair(stairs, SOUTH, false));
            }
        }
        // the soffit: rafter ends under the overhang
        if (soffit != null && over > 0) {
            int sx1 = x1 - over, sx2 = x2 + over, sz1 = z1 - over, sz2 = z2 + over;
            for (int x = sx1; x <= sx2; x++) {
                b.set(x, y - 1, sz1, stair(soffit, SOUTH, true));
                b.set(x, y - 1, sz2, stair(soffit, NORTH, true));
            }
            for (int z = sz1 + 1; z < sz2; z++) {
                b.set(sx1, y - 1, z, stair(soffit, EAST, true));
                b.set(sx2, y - 1, z, stair(soffit, WEST, true));
            }
        }
        // kicked-up corners
        for (int[] c : new int[][] {{x1 - over, z1 - over}, {x2 + over, z1 - over}, {x1 - over, z2 + over}, {x2 + over, z2 + over}}) {
            b.set(c[0], y + 1, c[1], slab(slab, false));
        }
        return top + 1;
    }

    /**
     * Raised tile ends on a gabled roof made by {@link Builder#gableRoof} (ridge along x over walls x1..x2, z1..z2,
     * wall tops at {@code top}, eaves {@code over}): the barge boards get a slab on each eave corner, and the ridge
     * ends a stair pointing out, so the gable reads curved.
     */
    static void gableEnds(Builder b, int x1, int z1, int x2, int z2, int top, int over, Block stairs, Block slab) {
        int y = top + 1 - over;
        for (int x : new int[] {x1 - over, x2 + over})
            for (int z : new int[] {z1 - over, z2 + over}) b.set(x, y + 1, z, slab(slab, false));
        int ridgeY = y + (z2 - z1 + 2 * over) / 2;
        int rz1 = z1 - over + (z2 - z1 + 2 * over) / 2;
        int rz2 = z2 + over - (z2 - z1 + 2 * over) / 2;
        b.set(x1 - over, ridgeY + 1, rz1, stair(stairs, EAST, false));
        b.set(x2 + over, ridgeY + 1, rz2, stair(stairs, WEST, false));
    }

    // ================================================================ walls

    /**
     * Post-and-beam walls round the rectangle: {@code infill} panels from y1 to y2-1, posts at the corners and every
     * {@code bay} blocks, a beam course at y2 (beams run along their wall), a sill course of {@code sill} at y1 (null
     * to keep the infill). The posts stand one block proud of the panels when {@code proud} (panels set back one block
     * inside the post line), which is what gives a timber wall its depth.
     */
    static void frameWalls(Builder b, int x1, int z1, int x2, int z2, int y1, int y2, BlockState post, BlockState infill,
            BlockState sill, int bay, boolean proud) {
        int in = proud ? 1 : 0;
        // panels
        b.fill(x1 + in, y1, z1 + in, x2 - in, y2 - 1, z1 + in, infill);
        b.fill(x1 + in, y1, z2 - in, x2 - in, y2 - 1, z2 - in, infill);
        b.fill(x1 + in, y1, z1 + in, x1 + in, y2 - 1, z2 - in, infill);
        b.fill(x2 - in, y1, z1 + in, x2 - in, y2 - 1, z2 - in, infill);
        if (sill != null) {
            b.fill(x1 + in, y1, z1 + in, x2 - in, y1, z1 + in, sill);
            b.fill(x1 + in, y1, z2 - in, x2 - in, y1, z2 - in, sill);
            b.fill(x1 + in, y1, z1 + in, x1 + in, y1, z2 - in, sill);
            b.fill(x2 - in, y1, z1 + in, x2 - in, y1, z2 - in, sill);
        }
        // posts on the outer line
        for (int x = x1; x <= x2; x++) {
            if (x == x1 || x == x2 || Math.floorMod(x - x1, bay) == 0) {
                b.pillar(x, z1, y1, y2, post);
                b.pillar(x, z2, y1, y2, post);
            }
        }
        for (int z = z1; z <= z2; z++) {
            if (z == z1 || z == z2 || Math.floorMod(z - z1, bay) == 0) {
                b.pillar(x1, z, y1, y2, post);
                b.pillar(x2, z, y1, y2, post);
            }
        }
        // beams, their ends showing past the corners
        BlockState bx = axis(post, Direction.Axis.X);
        BlockState bz = axis(post, Direction.Axis.Z);
        b.fill(x1 - 1, y2, z1, x2 + 1, y2, z1, bx);
        b.fill(x1 - 1, y2, z2, x2 + 1, y2, z2, bx);
        b.fill(x1, y2, z1 + 1, x1, y2, z2 - 1, bz);
        b.fill(x2, y2, z1 + 1, x2, y2, z2 - 1, bz);
    }

    /** A window in a wall that runs along {@code alongX}: a lattice of {@code pane} from (a, y1) to (c, y2), a sill under it. */
    static void window(Builder b, boolean alongX, int fixed, int a, int c, int y1, int y2, BlockState pane, BlockState sillSlab) {
        for (int k = Math.min(a, c); k <= Math.max(a, c); k++) {
            for (int y = y1; y <= y2; y++) {
                if (alongX) b.set(k, y, fixed, pane);
                else b.set(fixed, y, k, pane);
            }
        }
    }

    // ================================================================ light, plants, paths

    /** Hanging paper lanterns along a line every {@code step} blocks, hung from the block above y. */
    static void lanternRow(Builder b, int x1, int z1, int x2, int z2, int y, int step, BlockState lantern) {
        int n = Math.max(Math.abs(x2 - x1), Math.abs(z2 - z1));
        for (int k = 0; k <= n; k += step) {
            int x = n == 0 ? x1 : x1 + (x2 - x1) * k / n;
            int z = n == 0 ? z1 : z1 + (z2 - z1) * k / n;
            b.set(x, y, z, lantern);
        }
    }

    /**
     * Natural ground a plant may grow on. Checked by block, not by tag, so it works the same in the offline preview
     * (where tags are not bound) and in the game.
     */
    static boolean natural(BlockState st) {
        Block k = st.getBlock();
        if (k == Blocks.GRASS_BLOCK || k == Blocks.DIRT || k == Blocks.COARSE_DIRT || k == Blocks.PODZOL || k == Blocks.ROOTED_DIRT
                || k == Blocks.MOSS_BLOCK || k == Blocks.MYCELIUM || k == Blocks.MUD || k == Blocks.SAND || k == Blocks.RED_SAND) {
            return true;
        }
        String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(k).getPath();
        return id.equals("soul_grass") || id.equals("soul_dirt");
    }

    /** Is the block at the top of this column natural ground a plant may stand on? Only valid where the column is here. */
    static boolean soil(Builder b, int x, int y, int z) {
        if (!b.inChunk(x, y, z)) return false;
        BlockState st = b.get(x, y, z);
        return natural(st);
    }

    /**
     * Scatters {@code plants} over open natural ground in the rectangle (never over paving or inside buildings), a
     * share {@code density} of the columns; the pick and the spot come from the position's noise with {@code salt}.
     */
    static void garden(Builder b, int x1, int z1, int x2, int z2, double density, int salt, BlockState... plants) {
        b.columns(x1, z1, x2, z2, (x, z) -> {
            if (!b.chance(x, 700 + salt, z, density)) return;
            int g = b.surface(x, z);
            if (!soil(b, x, g, z) || !b.inChunk(x, g + 1, z) || !b.open(x, g + 1, z)) return;
            BlockState p = plants[(int) (b.noise(x, 701 + salt, z) * plants.length) % plants.length];
            b.set(x, g + 1, z, p);
        });
    }

    /** Lays {@code top} over the ground surface of each column of the rectangle (a path, a yard), where the ground is natural. */
    static void pave(Builder b, int x1, int z1, int x2, int z2, double p, int salt, BlockState top) {
        b.columns(x1, z1, x2, z2, (x, z) -> {
            if (p < 1.0 && !b.chance(x, 720 + salt, z, p)) return;
            int g = b.surface(x, z);
            if (soil(b, x, g, z)) b.set(x, g, z, top);
        });
    }

    /** A stepping-stone path from (x1, z1) to (x2, z2) on the ground: one stone in two, slightly wobbling. */
    static void steppingStones(Builder b, int x1, int z1, int x2, int z2, BlockState stone) {
        int n = Math.max(Math.abs(x2 - x1), Math.abs(z2 - z1));
        for (int k = 0; k <= n; k += 2) {
            int x = n == 0 ? x1 : x1 + (x2 - x1) * k / n;
            int z = n == 0 ? z1 : z1 + (z2 - z1) * k / n;
            if (b.noise(k, 730, n) < 0.3) x += (Math.abs(z2 - z1) >= Math.abs(x2 - x1)) ? 1 : 0;
            if (!b.columnHere(x, z)) continue;
            int g = b.surface(x, z);
            if (soil(b, x, g, z)) b.set(x, g, z, stone);
        }
    }

    /**
     * A Japanese black pine: a leaning trunk of {@code h} blocks from the ground at (x, z) and flat cloud pads of
     * needles at its branches. {@code lean} 0-3 picks the direction it leans.
     */
    static void blackPine(Builder b, int x, int z, int h, int lean) {
        Direction d = new Direction[] {NORTH, EAST, SOUTH, WEST}[Math.floorMod(lean, 4)];
        BlockState log = pineLog(Direction.Axis.Y);
        BlockState leaves = pineLeaves();
        int cx = x, cz = z;
        for (int y = 1; y <= h; y++) {
            b.set(cx, y, cz, log);
            if (y == h / 2 || y == h - 1) {
                cx += d.getStepX();
                cz += d.getStepZ();
                b.set(cx, y, cz, axis(log, d.getAxis()));
            }
        }
        // pads: a wide one at the top, two smaller lower down on either side
        pad(b, cx, h + 1, cz, 2.6, leaves);
        Direction side = d.getClockWise();
        pad(b, x + side.getStepX() * 2, h - 2, z + side.getStepZ() * 2, 1.8, leaves);
        pad(b, x - side.getStepX() * 2 + d.getStepX(), h - 1, z - side.getStepZ() * 2 + d.getStepZ(), 1.6, leaves);
        b.set(x + side.getStepX(), h - 2, z + side.getStepZ(), axis(log, side.getAxis()));
        b.set(x - side.getStepX(), h - 1, z - side.getStepZ(), axis(log, side.getAxis()));
    }

    /** A flat ellipse of leaves one block thick with a smaller layer on top. */
    static void pad(Builder b, int cx, int y, int cz, double r, BlockState leaves) {
        int ri = (int) Math.ceil(r);
        for (int x = cx - ri; x <= cx + ri; x++)
            for (int z = cz - ri; z <= cz + ri; z++) {
                double d = Math.hypot(x - cx, z - cz) + b.noise(x, y, z) * 0.5;
                if (d <= r) leaf(b, x, y, z, leaves);
                if (d <= r * 0.55) leaf(b, x, y + 1, z, leaves);
            }
    }

    /** Places leaves only into open space or over other leaves, never into a wall or roof. */
    static void leaf(Builder b, int x, int y, int z, BlockState leaves) {
        if (!b.inChunk(x, y, z)) return;
        if (b.open(x, y, z) || b.get(x, y, z).getBlock() instanceof net.minecraft.world.level.block.LeavesBlock) b.set(x, y, z, leaves);
    }

    /** A flowering tree (sakura or maple): a short trunk splitting in two, a round crown of {@code leaves}. */
    static void roundTree(Builder b, int x, int z, int h, BlockState log, BlockState leaves, double r) {
        for (int y = 1; y <= h; y++) b.set(x, y, z, log);
        b.set(x + 1, h, z, axis(log, Direction.Axis.X));
        b.set(x - 1, h - 1, z, axis(log, Direction.Axis.X));
        b.blob(x, h + 2, z, r, r * 0.7, r, leaves, null, 0.3);
        b.blob(x + 1, h + 1, z + 1, r * 0.6, r * 0.5, r * 0.6, leaves, null, 0.3);
    }

    /** A stone lantern (toro) standing on the block at y-1: a stone post, then the lantern. */
    static void toro(Builder b, int x, int y, int z) {
        b.set(x, y, z, s(Blocks.STONE_BRICK_WALL));
        b.set(x, y + 1, z, stoneLantern());
    }

    // ================================================================ terrain

    /**
     * Levels a plot to y 0: cuts away what rises above it, fills under it with {@code fill} (at most {@code depth}
     * blocks; a stone fill shows on a slope as a terrace wall), and where the ground just outside the plot stands
     * higher, faces the cut with a retaining wall of {@code retain} up to 3 blocks, so no bare dirt cliff is left.
     */
    static void terrace(Builder b, int x1, int z1, int x2, int z2, int depth, BlockState fill, BlockState retain) {
        b.clearAbove(x1, z1, x2, z2, 1);
        b.foundation(x1, z1, x2, z2, 0, depth, fill);
        b.columns(x1 - 1, z1 - 1, x2 + 1, z2 + 1, (x, z) -> {
            boolean ring = x == x1 - 1 || x == x2 + 1 || z == z1 - 1 || z == z2 + 1;
            if (!ring) return;
            int g = b.surface(x, z);
            if (g < 1) return; // level or lower: nothing to hold back
            for (int y = 0; y <= Math.min(g, 3); y++) {
                BlockState w = b.chance(x, y + 960, z, 0.3) ? s(Blocks.MOSSY_COBBLESTONE) : retain;
                b.set(x, y, z, w);
            }
        });
    }

    // ================================================================ painted skies (training grounds)

    /** How cloudy a painted sky is here: smooth blobs from a coarse grid of the position noise, 0..1. */
    static double clouds(Builder b, int x, int z) {
        int gx = Math.floorDiv(x, 4);
        int gz = Math.floorDiv(z, 4);
        double fx = Math.floorMod(x, 4) / 4.0;
        double fz = Math.floorMod(z, 4) / 4.0;
        double a = b.noise(gx, 300, gz);
        double c = b.noise(gx + 1, 300, gz);
        double d = b.noise(gx, 300, gz + 1);
        double e = b.noise(gx + 1, 300, gz + 1);
        double top = a + (c - a) * fx;
        double bottom = d + (e - d) * fx;
        return top + (bottom - top) * fz + (b.noise(x, 301, z) - 0.5) * 0.15;
    }

    /**
     * A square underground training ground in the style of Urahara's: the box -r..r round (0, 0) from {@code floor} to
     * {@code ceil} is closed in rock, its ceiling and upper walls painted blue sky with white clouds, the lower walls rough
     * rock, the floor dry sand and gravel. The sky glows: invisible light blocks hang one under the ceiling on a 5 grid, and a second offset grid 4 over the floor.
     */
    static void trainingGround(Builder b, int r, int floor, int ceil, int horizon) {
        BlockState rock = s(Blocks.STONE);
        BlockState sky = SiteBlocks.mc("light_blue_concrete");
        BlockState cloud = SiteBlocks.mc("white_concrete");
        b.fill(-r, floor - 1, -r, r, ceil, r, rock);
        b.air(-r + 1, floor + 1, -r + 1, r - 1, ceil - 1, r - 1);
        BlockState light = lightBlock(15);
        b.columns(-r + 1, -r + 1, r - 1, r - 1, (x, z) -> {
            b.set(x, ceil, z, clouds(b, x, z) > 0.58 ? cloud : sky);
            double n = b.noise(x, floor, z);
            b.set(x, floor, z, s(n < 0.45 ? Blocks.SAND : n < 0.62 ? Blocks.SMOOTH_SANDSTONE : n < 0.82 ? Blocks.COARSE_DIRT : Blocks.GRAVEL));
            if (Math.floorMod(x, 5) == 0 && Math.floorMod(z, 5) == 0) b.set(x, ceil - 1, z, light);
            // and a lower grid, offset, so the floor is as bright as an open field (a ceiling this high lights little)
            if (Math.floorMod(x, 5) == 2 && Math.floorMod(z, 5) == 2) b.set(x, floor + 4, z, light);
        });
        for (int k = -r; k <= r; k++)
            for (int y = floor + 1; y < ceil; y++) {
                BlockState w;
                if (y > floor + horizon) w = b.noise(k, y, 77) < 0.1 && y > floor + horizon + 2 ? cloud : sky;
                else {
                    double n = b.noise(k, y, 78);
                    w = n < 0.25 ? s(Blocks.ANDESITE) : n < 0.35 ? s(Blocks.TUFF) : n < 0.45 ? s(Blocks.SMOOTH_SANDSTONE) : rock;
                }
                b.set(k, y, -r, w);
                b.set(k, y, r, w);
                b.set(-r, y, k, w);
                b.set(r, y, k, w);
            }
    }

    /** A rock spire on a floor at {@code floor}: a rough cone of stone, andesite and sandstone. */
    static void spire(Builder b, int sx, int sz, int floor, int h, double r) {
        int ri = (int) Math.ceil(r);
        b.columns(sx - ri, sz - ri, sx + ri, sz + ri, (x, z) -> {
            double d = Math.hypot(x - sx, z - sz) + b.noise(x, 400, z) * 0.6;
            int top = (int) Math.round(h * (1.0 - d / (r + 0.6)));
            for (int y = 1; y <= top; y++) {
                double n = b.noise(x, floor + y, z);
                Block k = (floor + y) % 3 == 0 && n < 0.5 ? Blocks.SMOOTH_SANDSTONE : n < 0.2 ? Blocks.ANDESITE : n < 0.3 ? Blocks.TUFF : Blocks.STONE;
                b.set(x, floor + y, z, s(k));
            }
        });
    }

    // ================================================================ weathering

    /**
     * Ages the stone and wood in the box: a share {@code p} of stone bricks crack or grow moss, cobblestone grows moss,
     * planks rot away (only when {@code holes}). Reads the blocks already placed, so call it after building.
     */
    static void weather(Builder b, int x1, int y1, int z1, int x2, int y2, int z2, double p, boolean holes) {
        b.columns(x1, z1, x2, z2, (x, z) -> {
            for (int y = Math.max(Math.min(y1, y2), b.ly1); y <= Math.min(Math.max(y1, y2), b.ly2); y++) {
                if (!b.chance(x, y + 900, z, p)) continue;
                BlockState st = b.get(x, y, z);
                boolean moss = b.chance(x, y + 901, z, 0.5);
                if (st.is(Blocks.STONE_BRICKS)) b.set(x, y, z, s(moss ? Blocks.MOSSY_STONE_BRICKS : Blocks.CRACKED_STONE_BRICKS));
                else if (st.is(Blocks.COBBLESTONE)) b.set(x, y, z, s(Blocks.MOSSY_COBBLESTONE));
                else if (st.is(Blocks.STONE_BRICK_WALL)) b.set(x, y, z, s(Blocks.MOSSY_STONE_BRICK_WALL));
                else if (st.is(Blocks.COBBLESTONE_WALL)) b.set(x, y, z, s(Blocks.MOSSY_COBBLESTONE_WALL));
                else if (holes && b.chance(x, y + 902, z, 0.5) && net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getPath().endsWith("_planks")) b.set(x, y, z, Builder.AIR);
            }
        });
    }

    /** Vines hanging down the outside of a wall face from y2 to y1 where the position's noise says so. */
    static void vines(Builder b, boolean alongX, int fixed, int a, int c, int y1, int y2, Direction outward, double p) {
        String side = outward.getOpposite().getSerializedName();
        BlockState vine = SiteBlocks.with(s(Blocks.VINE), side, "true");
        for (int k = Math.min(a, c); k <= Math.max(a, c); k++) {
            int x = alongX ? k : fixed + outward.getStepX();
            int z = alongX ? fixed + outward.getStepZ() : k;
            if (!b.chance(x, 950, z, p)) continue;
            int len = 1 + (int) (b.noise(x, 951, z) * (y2 - y1));
            for (int y = y2; y > y2 - len && y >= y1; y--) b.setIfOpen(x, y, z, vine);
        }
    }
}
