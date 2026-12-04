package com.bleachmod.structure;

import static net.minecraft.core.Direction.EAST;
import static net.minecraft.core.Direction.NORTH;
import static net.minecraft.core.Direction.SOUTH;
import static net.minecraft.core.Direction.WEST;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Building parts for the Hueco Mundo sites (Design/Structures.md, "How a structure should look"): the white Arrancar
 * architecture of plinths, setbacks, cornices, buttresses, slit windows and crowns, and the ruin and sand that bury it.
 * Same rules as {@link Detail}: the {@link Builder}'s local frame, random choices only from {@link Builder#noise} or
 * {@link Builder#chance} unless a method says otherwise. Every block here is vanilla or the World lane's Hueco set
 * (all in {@code blocks_motion_no_leaves}), looked up through {@link SiteBlocks}.
 */
final class HuecoDetail {
    private HuecoDetail() {
    }

    // ================================================================ materials

    static BlockState s(Block b) {
        return b.defaultBlockState();
    }

    static BlockState white() {
        return SiteBlocks.lasNochesStone();
    }

    static BlockState sand() {
        return SiteBlocks.huecoSand();
    }

    static BlockState sandstone() {
        return SiteBlocks.huecoSandstone();
    }

    /** The trim stone: smooth quartz reads a shade brighter than the Las Noches stone. */
    static BlockState trim() {
        return s(Blocks.SMOOTH_QUARTZ);
    }

    static BlockState stair(Direction high, boolean upsideDown) {
        return SiteBlocks.stair(Blocks.SMOOTH_QUARTZ_STAIRS, high, upsideDown);
    }

    static BlockState slab(boolean top) {
        return SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, top);
    }

    /** The glowing knot of the Menos Forest's quartz trunks (World lane), a sea lantern if it is missing. */
    static BlockState ember() {
        return SiteBlocks.of("bleachmod:menos_ember", Blocks.SEA_LANTERN);
    }

    static BlockState soulLantern(boolean hanging) {
        return SiteBlocks.lantern(Blocks.SOUL_LANTERN, hanging);
    }

    static BlockState light(int level) {
        return SiteBlocks.with(s(Blocks.LIGHT), "level", Integer.toString(level));
    }

    /** The Arrancar's lamp: a gold Negacion crystal in a frame (light 15), a froglight if it is missing. */
    static BlockState negacionLamp() {
        return SiteBlocks.of("bleachmod:negacion_lamp", Blocks.PEARLESCENT_FROGLIGHT);
    }

    /** Raw Negacion crystal (light 8): the gold of a Negacion beam, set as an inlay. */
    static BlockState negacionCrystal() {
        return SiteBlocks.of("bleachmod:negacion_crystal_block", Blocks.GLOWSTONE);
    }

    /**
     * Dressed spirit stone (pale lavender white) for courses, plinths and bases. The bricks, never raw sekkiseki: raw
     * blocks break down into Sekkiseki shards, and a ruin must not be a quarry of them.
     */
    static BlockState sekkisekiBricks() {
        return Detail.sekkisekiBricks();
    }

    static BlockState hierroOre() {
        return SiteBlocks.of("bleachmod:hierro_ore", Blocks.TUFF);
    }

    /**
     * A full-grown Moon Lily (light 5) on the open ground of the column, only where the top block is Hueco sand (the
     * only ground it lives on) and the spot above it is free. Outdoors only: it withers under a roof.
     */
    static void moonLily(Builder b, int x, int z) {
        if (!b.columnHere(x, z)) return;
        int g = b.surface(x, z);
        if (!b.inChunk(x, g + 1, z) || !b.get(x, g, z).is(sand().getBlock()) || !b.open(x, g + 1, z)) return;
        BlockState lily = SiteBlocks.of("bleachmod:moon_lily", Blocks.AIR);
        if (lily.isAir()) return;
        b.set(x, g + 1, z, SiteBlocks.with(lily, "age", "2"));
    }

    /** Moon Lilies scattered over a share {@code p} of the open sand columns of the rectangle. */
    static void lilies(Builder b, int x1, int z1, int x2, int z2, double p, int salt) {
        b.columns(x1, z1, x2, z2, (x, z) -> {
            if (b.chance(x, 640 + salt, z, p)) moonLily(b, x, z);
        });
    }

    /**
     * Grades cuts in the dunes: every column of the rectangle whose ground stands higher than {@code allowed} says is cut
     * down to that height, and the new top is laid in Hueco sand, so a levelled plot meets higher ground in a 45 degree
     * sand slope instead of a cliff. {@code allowed} returns the highest local y the ground may keep there (or a large
     * number to leave the column alone). Reads each column's own ground only.
     */
    interface Height {
        int at(int x, int z);
    }

    static void gradeCuts(Builder b, int x1, int z1, int x2, int z2, Height allowed) {
        BlockState sand = sand();
        b.columns(x1, z1, x2, z2, (x, z) -> {
            int top = allowed.at(x, z);
            int g = b.surface(x, z);
            if (g <= top) return;
            for (int y = top + 1; y <= g; y++) if (b.inChunk(x, y, z)) b.set(x, y, z, Builder.AIR);
            if (b.inChunk(x, top, z) && !b.open(x, top, z)) b.set(x, top, z, sand);
        });
    }

    /** A dark slit: tinted glass reads black from the outside and keeps the wall solid. */
    static BlockState slit() {
        return s(Blocks.TINTED_GLASS);
    }

    // ================================================================ rectangles

    /**
     * Runs {@code op} on each block of the ring {@code out} blocks outside the rectangle x1..x2 / z1..z2 with the side it
     * faces outward. Corners get the side of the longer edge.
     */
    interface RingOp {
        void at(int x, int z, Direction outward);
    }

    static void ring(int x1, int z1, int x2, int z2, int out, RingOp op) {
        int ax = x1 - out, bx = x2 + out, az = z1 - out, bz = z2 + out;
        for (int x = ax; x <= bx; x++) {
            op.at(x, az, NORTH);
            op.at(x, bz, SOUTH);
        }
        for (int z = az + 1; z < bz; z++) {
            op.at(ax, z, WEST);
            op.at(bx, z, EAST);
        }
    }

    /**
     * A moulded plinth round the foot of a block x1..x2 / z1..z2: a course of {@code base} one block out from {@code y1}
     * to {@code y2}, then a stair capping it, its high side against the wall.
     */
    static void plinth(Builder b, int x1, int z1, int x2, int z2, int y1, int y2, BlockState base) {
        ring(x1, z1, x2, z2, 1, (x, z, out) -> {
            b.fill(x, y1, z, x, y2, z, base);
            b.set(x, y2 + 1, z, stair(out.getOpposite(), false));
        });
    }

    /**
     * A cornice round the top of a block: upside-down stairs one block out at {@code y} (a corbel, its foot against the
     * wall), and a slab course over it when {@code capped}.
     */
    static void cornice(Builder b, int x1, int z1, int x2, int z2, int y, boolean capped) {
        ring(x1, z1, x2, z2, 1, (x, z, out) -> {
            b.set(x, y, z, stair(out.getOpposite(), true));
            if (capped) b.set(x, y + 1, z, slab(false));
        });
    }

    /** Merlons on the line {@code out} blocks outside the rectangle, every second block, at y. */
    static void merlons(Builder b, int x1, int z1, int x2, int z2, int out, int y, BlockState st) {
        ring(x1, z1, x2, z2, out, (x, z, o) -> {
            if (Math.floorMod(x + z, 2) == 0) b.set(x, y, z, st);
        });
    }

    /**
     * A stepped buttress standing against a wall: its foot at (x, z) just outside the wall, reaching {@code depth}
     * blocks out along {@code out}, each step {@code h / depth} lower, every step capped with a stair. {@code wide} 1 or 3.
     */
    static void buttress(Builder b, int x, int z, Direction out, int y0, int h, int depth, int wide, BlockState st) {
        Direction side = out.getClockWise();
        int half = wide / 2;
        for (int k = 0; k < depth; k++) {
            int top = y0 + h - (h * k) / depth;
            for (int w = -half; w <= half; w++) {
                int bx = x + out.getStepX() * k + side.getStepX() * w;
                int bz = z + out.getStepZ() * k + side.getStepZ() * w;
                b.fill(bx, y0, bz, bx, top - 1, bz, st);
                b.set(bx, top, bz, stair(out.getOpposite(), false));
            }
        }
    }

    /** Tall slits in a wall face along {@code alongX} at {@code fixed}, every {@code step} from a to c, y1..y2. */
    static void slits(Builder b, boolean alongX, int fixed, int a, int c, int step, int y1, int y2, BlockState st) {
        for (int k = Math.min(a, c); k <= Math.max(a, c); k += step) {
            for (int y = y1; y <= y2; y++) {
                if (alongX) b.set(k, y, fixed, st);
                else b.set(fixed, y, k, st);
            }
        }
    }

    // ================================================================ round things

    /** Calls {@code op} for each column of a ring between radii r1 and r2 (horizontal) round (cx, cz). */
    static void annulus(Builder b, int cx, int cz, double r1, double r2, Builder.ColumnOp op) {
        int ri = (int) Math.ceil(r2);
        b.columns(cx - ri, cz - ri, cx + ri, cz + ri, (x, z) -> {
            double d = Math.hypot(x - cx, z - cz);
            if (d >= r1 && d <= r2) op.at(x, z);
        });
    }

    /** Angle of (x, z) round the origin, degrees 0..360. */
    static double angle(double x, double z) {
        double a = Math.toDegrees(Math.atan2(z, x));
        return a < 0 ? a + 360 : a;
    }

    /** Is {@code a} within {@code half} degrees of a multiple of {@code every} (offset by {@code from})? */
    static boolean nearAngle(double a, double from, double every, double half) {
        double m = Math.floorMod((long) Math.round((a - from) * 100), (long) Math.round(every * 100)) / 100.0;
        return m <= half || every - m <= half;
    }

    // ================================================================ columns and ruin

    /**
     * A white column: a 3 by 3 plinth of {@code base}, a quartz shaft to {@code top}, a chiseled capital with a slab
     * abacus. Broken ({@code top} under {@code full}) it ends raggedly, no capital, and its drum lies beside it.
     */
    static void column(Builder b, int x, int z, int y0, int top, int full, BlockState base) {
        b.fill(x - 1, y0, z - 1, x + 1, y0, z + 1, base);
        b.set(x, y0 + 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.pillar(x, z, y0 + 2, top, s(Blocks.QUARTZ_PILLAR));
        if (top >= full) {
            b.set(x, top + 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
            for (Direction d : new Direction[] {NORTH, SOUTH, EAST, WEST}) {
                b.set(x + d.getStepX(), top + 1, z + d.getStepZ(), stair(d.getOpposite(), true));
            }
            b.fill(x - 1, top + 2, z - 1, x + 1, top + 2, z + 1, slab(false));
        } else if (b.chance(x, top, z, 0.7)) {
            b.set(x, top + 1, z, slab(false));
        }
    }

    /**
     * Sand piled against walls: over the rectangle, on each open column, a drift of up to {@code max} blocks that is
     * deepest where {@code depth} says (0..1) and ragged by the position's noise. Writes only into open space.
     */
    interface Depth {
        double at(int x, int z);
    }

    static void drift(Builder b, int x1, int z1, int x2, int z2, int max, Depth depth) {
        BlockState sand = sand();
        b.columns(x1, z1, x2, z2, (x, z) -> {
            double d = depth.at(x, z);
            if (d <= 0) return;
            double n = 0.35 * b.noise(x, 31, z) + 0.65 * b.noise(Math.floorDiv(x, 3), 32, Math.floorDiv(z, 3));
            int h = (int) Math.round(d * max + n * 1.2 - 0.6);
            if (h <= 0) return;
            int g = b.surface(x, z);
            for (int y = g + 1; y <= g + h; y++) if (b.inChunk(x, y, z)) b.setIfOpen(x, y, z, sand);
        });
    }

    /**
     * A dune apron round a levelled plot: every column within {@code rMax} of (cx, cz) whose ground lies lower is filled
     * with sand up to {@code top} inside {@code rFlat}, falling one block per block beyond it, so the plot meets lower
     * ground in a sand slope instead of a cliff. Writes only into open space.
     */
    static void apron(Builder b, int cx, int cz, double rFlat, double rMax, int top) {
        BlockState sand = sand();
        int ri = (int) Math.ceil(rMax);
        b.columns(cx - ri, cz - ri, cx + ri, cz + ri, (x, z) -> {
            double d = Math.hypot(x - cx, z - cz);
            if (d > rMax || !b.columnHere(x, z)) return;
            int target = top - (int) Math.max(0, Math.ceil(d - rFlat));
            for (int y = b.surface(x, z) + 1; y <= target; y++) if (b.inChunk(x, y, z)) b.setIfOpen(x, y, z, sand);
        });
    }

    /** Fallen blocks of {@code a} and {@code c} on the ground round (cx, cz) within r, a share p of the columns. */
    static void rubble(Builder b, int cx, int cz, double r, double p, int salt, BlockState a, BlockState c) {
        int ri = (int) Math.ceil(r);
        b.columns(cx - ri, cz - ri, cx + ri, cz + ri, (x, z) -> {
            if (Math.hypot(x - cx, z - cz) > r || !b.chance(x, 600 + salt, z, p)) return;
            int g = b.surface(x, z);
            if (!b.inChunk(x, g + 1, z)) return;
            double n = b.noise(x, 601 + salt, z);
            BlockState st = n < 0.45 ? a : n < 0.8 ? c : slab(false);
            b.setIfOpen(x, g + 1, z, st);
            if (n < 0.12 && b.inChunk(x, g + 2, z)) b.setIfOpen(x, g + 2, z, slab(false));
        });
    }

    // ================================================================ dead crystal trees

    /**
     * A dead crystalline tree of the Hueco Mundo dunes standing on {@code y0} (its root block): a quartz trunk
     * {@code h} tall with a flared root, two to four limbs of quartz log leaning out and up from its upper half, each
     * ending in a crystal branch tip. The shape is fixed by the position's noise ({@code salt} varies it).
     */
    static void deadTree(Builder b, int x, int y0, int z, int h, int salt) {
        BlockState log = SiteBlocks.quartzLog();
        BlockState tip = SiteBlocks.quartzBranch();
        b.pillar(x, z, y0 + 1, y0 + h, log);
        for (Direction d : new Direction[] {NORTH, SOUTH, EAST, WEST}) {
            if (b.chance(x + d.getStepX(), y0 + salt, z + d.getStepZ(), 0.55)) {
                b.set(x + d.getStepX(), y0 + 1, z + d.getStepZ(), SiteBlocks.with(log, "axis", d.getAxis().getSerializedName()));
            }
        }
        int limbs = 2 + (int) (b.noise(x, salt + 1, z) * 3);
        double turn = b.noise(z, salt + 2, x) * Math.PI * 2;
        for (int k = 0; k < limbs; k++) {
            double a = turn + k * Math.PI * 2 / limbs + (b.noise(x, salt + 3 + k, z) - 0.5) * 0.8;
            int from = y0 + h - 1 - (int) (b.noise(x, salt + 8 + k, z) * (h / 2.0));
            int len = 2 + (int) (b.noise(z, salt + 13 + k, x) * 3);
            int lx = x, lz = z, ly = from;
            BlockState limb = SiteBlocks.with(log, "axis", Math.abs(Math.cos(a)) > Math.abs(Math.sin(a)) ? "x" : "z");
            for (int i = 1; i <= len; i++) {
                lx = x + (int) Math.round(Math.cos(a) * i);
                lz = z + (int) Math.round(Math.sin(a) * i);
                ly = from + i / 2 + (i == len ? 1 : 0);
                b.set(lx, ly, lz, i == len ? log : limb);
            }
            b.set(lx, ly + 1, lz, tip);
        }
        b.set(x, y0 + h + 1, z, tip);
    }

    /** As {@link #deadTree}, standing on the ground of the column (only where the column is in this chunk). */
    static void deadTreeOnGround(Builder b, int x, int z, int h, int salt) {
        if (!b.columnHere(x, z)) return;
        deadTree(b, x, b.surface(x, z), z, h, salt);
    }

    /**
     * A round, solid shaft of {@code st} of radius r round (cx, cz) from y1 to y2, a band of {@code band} every
     * {@code every} blocks (0 for none). Columns only (no hollow): a turret, a drum, a spire's core.
     */
    static void drum(Builder b, int cx, int cz, double r, int y1, int y2, BlockState st, BlockState band, int every) {
        int ri = (int) Math.ceil(r);
        b.columns(cx - ri, cz - ri, cx + ri, cz + ri, (x, z) -> {
            if (Math.hypot(x - cx, z - cz) > r) return;
            for (int y = y1; y <= y2; y++) b.set(x, y, z, every > 0 && Math.floorMod(y - y1, every) == every - 1 ? band : st);
        });
    }

    /** A crown on a round top at y: a ring of merlons at radius r, every second block of the rim. */
    static void roundMerlons(Builder b, int cx, int cz, double r, int y, BlockState st) {
        int ri = (int) Math.ceil(r);
        b.columns(cx - ri, cz - ri, cx + ri, cz + ri, (x, z) -> {
            double d = Math.hypot(x - cx, z - cz);
            if (d > r || d <= r - 1.0) return;
            if (Math.floorMod(x + z, 2) == 0) b.set(x, y, z, st);
        });
    }

    /** A fallen column drum lying on the ground along {@code axis} from (x, z), {@code len} long. */
    static void fallenDrum(Builder b, int x, int z, Direction along, int len) {
        BlockState log = SiteBlocks.with(s(Blocks.QUARTZ_PILLAR), "axis", along.getAxis().getSerializedName());
        for (int k = 0; k < len; k++) {
            int px = x + along.getStepX() * k;
            int pz = z + along.getStepZ() * k;
            if (!b.columnHere(px, pz)) continue;
            int g = b.surface(px, pz);
            if (b.inChunk(px, g + 1, pz)) b.setIfOpen(px, g + 1, pz, log);
        }
    }
}
