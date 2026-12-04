package com.bleachmod.structure;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Layout of the Menos Rift (Overworld); see Design/Structures.md, "Menos Rift". Local coordinates as in {@link Layouts}.
 *
 * <p>Where a Menos Grande tore through into the world of the living and fired a Cero: a scorched, glassy crater about
 * 22 across and 6 deep with a thrown-up rim, blast streaks running out over the land, charred stumps, blown-down trunks
 * and boulders round it, and above it the tear in the sky it came through. At the bottom, the last stand of the Soul
 * Reaper who met it: an empty sword stand, the division banner, a lantern still burning, a sunken supply crate and the
 * chest. A Gillian still stands in the crater; one or two lesser Hollows prowl the rim.</p>
 *
 * <p>The ground is shaped in one pass, column by column, each column reading only its own ground (so every chunk agrees
 * and no column depends on another's height). Everything whose height must be known without reading the ground (the last
 * stand, the Gillian) stands on flat pads whose height comes from the crater's formula alone. The rift is drawn last,
 * so its floating blocks never confuse a ground reading.</p>
 */
final class MenosRiftLayout {
    private MenosRiftLayout() {
    }

    // ---------------------------------------------------------------- numbers

    /** Mean crater radius, depth at the middle under the centre's ground line, and how far the plot reaches. */
    static final double CRATER_R = 11.0;
    static final double CRATER_DEPTH = 5.6;
    static final int PLOT = 16;
    /** Lowest the crater floor may go (the box reaches 10 under the centre; two layers of rock go under the floor). */
    static final int FLOOR_MIN = -8;
    /** Distance of the last stand and of the Gillian from the middle (on opposite sides), and their flat pads. */
    static final double STAND_D = 3.5;
    static final double STAND_PAD = 1.8;
    static final double GILLIAN_D = 3.5;
    static final double GILLIAN_PAD = 2.8;
    /** The tear in the sky: lowest and highest row (local y), and its greatest half width. */
    static final int RIFT_LOW = 9;
    static final int RIFT_HIGH = 20;
    static final double RIFT_HALF = 1.7;

    private static final double TAU = Math.PI * 2;

    /** Everything drawn from the seed, in a fixed order, before anything is built. */
    private static final class Plan {
        double blastA, brokenA, rimPhase, standA;
        double[] streaks;
        int division;
        // the rift
        int riftLow, riftHigh;
        boolean riftAlongX;
        double riftPhase, riftLean;
        // what lies round the rim: {x, z, height}, {x, z, dx, dz, length}, {x, z, radius*10, height}
        final List<int[]> stumps = new ArrayList<>();
        final List<int[]> trunks = new ArrayList<>();
        final List<int[]> boulders = new ArrayList<>();
        int sx, sz, gx, gz;
        int standY, gillianY;
        int hollows;
        double[] hollowA;
    }

    static void build(Builder b) {
        Plan p = plan(b);

        // the crater, the rim, the scorched land and everything lying on it
        b.columns(-PLOT, -PLOT, PLOT, PLOT, (x, z) -> column(b, p, x, z));

        lastStand(b, p);

        // the Gillian in the crater (a pad of four by four wide, ten tall under open sky), lesser Hollows on the rim
        b.guard(p.gx, p.gillianY + 1, p.gz, Site.GILLIAN);
        for (int i = 0; i < 2; i++) {
            double a = p.hollowA[i];
            int x = (int) Math.round(Math.cos(a) * (CRATER_R + 2.0));
            int z = (int) Math.round(Math.sin(a) * (CRATER_R + 2.0));
            if (i < p.hollows) {
                b.guardOnGround(x, z, Site.ORDINARY_HOLLOWS);
            } else {
                b.random.nextInt(Site.ORDINARY_HOLLOWS.size()); // keep the draws the same whatever the count
                b.random.nextFloat();
            }
        }

        rift(b, p);
    }

    // ================================================================ the seed's choices

    private static Plan plan(Builder b) {
        RandomSource r = b.random;
        Plan p = new Plan();
        p.blastA = r.nextDouble() * TAU;
        p.brokenA = p.blastA + Math.PI * (0.6 + 0.8 * r.nextDouble()); // never on the blast side
        p.rimPhase = r.nextDouble() * TAU;
        p.standA = r.nextDouble() * TAU;
        p.division = 1 + r.nextInt(13);

        // blast streaks: most fan out on the blast side, two run anywhere
        int ns = 6 + r.nextInt(3);
        p.streaks = new double[ns];
        for (int i = 0; i < ns; i++) {
            double u = r.nextDouble();
            p.streaks[i] = i < ns - 2 ? p.blastA + (u - 0.5) * 2.2 : u * TAU;
        }

        p.riftLow = RIFT_LOW + r.nextInt(2);
        p.riftHigh = RIFT_HIGH + r.nextInt(2);
        p.riftAlongX = r.nextBoolean();
        p.riftPhase = r.nextDouble() * TAU;
        p.riftLean = (r.nextDouble() - 0.5) * 0.3;

        // charred stumps round the rim
        int nStumps = 6 + r.nextInt(3);
        for (int i = 0; i < nStumps; i++) {
            double a = r.nextDouble() * TAU;
            double d = 12.5 + r.nextDouble() * 3.0;
            int h = 1 + r.nextInt(3);
            p.stumps.add(new int[] {(int) Math.round(Math.cos(a) * d), (int) Math.round(Math.sin(a) * d), h});
        }
        // trunks blown down outwards, mostly on the blast side, each beside its broken stump
        int nTrunks = 3 + r.nextInt(2);
        for (int i = 0; i < nTrunks; i++) {
            double a = p.blastA + (r.nextDouble() - 0.5) * 2.6;
            double d = 12.0 + r.nextDouble() * 1.5;
            int len = 3 + r.nextInt(3);
            double cx = Math.cos(a);
            double cz = Math.sin(a);
            int dx = Math.abs(cx) >= Math.abs(cz) ? (int) Math.signum(cx) : 0;
            int dz = dx == 0 ? (int) Math.signum(cz) : 0;
            int tx = (int) Math.round(cx * d);
            int tz = (int) Math.round(cz * d);
            // the whole trunk lies inside the plot
            int room = dx != 0 ? PLOT - Math.abs(tx) : PLOT - Math.abs(tz);
            p.trunks.add(new int[] {tx, tz, dx, dz, Math.max(1, Math.min(len, room))});
        }
        // boulders thrown out of the crater
        int nBoulders = 5 + r.nextInt(3);
        for (int i = 0; i < nBoulders; i++) {
            double u = r.nextDouble();
            double a = u < 0.65 ? p.blastA + (r.nextDouble() - 0.5) * 2.4 : r.nextDouble() * TAU;
            double d = 12.5 + r.nextDouble() * 2.5;
            int rad = 11 + r.nextInt(9); // tenths of a block
            int h = 1 + r.nextInt(2);
            // kept whole inside the plot: a boulder cut off by the box edge would show a flat face
            int lim = PLOT - 1 - (int) Math.ceil(rad / 10.0);
            int bx = Math.max(-lim, Math.min(lim, (int) Math.round(Math.cos(a) * d)));
            int bz = Math.max(-lim, Math.min(lim, (int) Math.round(Math.sin(a) * d)));
            p.boulders.add(new int[] {bx, bz, rad, h});
        }

        p.sx = (int) Math.round(Math.cos(p.standA) * STAND_D);
        p.sz = (int) Math.round(Math.sin(p.standA) * STAND_D);
        p.gx = (int) Math.round(-Math.cos(p.standA) * GILLIAN_D);
        p.gz = (int) Math.round(-Math.sin(p.standA) * GILLIAN_D);
        p.standY = (int) Math.round(bowl(b, p, p.sx, p.sz));
        p.gillianY = (int) Math.round(bowl(b, p, p.gx, p.gz));

        p.hollows = 1 + r.nextInt(2);
        p.hollowA = new double[2];
        for (int i = 0; i < 2; i++) p.hollowA[i] = p.brokenA + Math.PI * (0.45 + 0.6 * i) + (r.nextDouble() - 0.5) * 0.5;
        return p;
    }

    // ================================================================ the ground

    /** The crater's edge radius in the direction of (x, z): a wobbling, lumpy circle. */
    private static double rimRadius(Builder b, Plan p, int x, int z) {
        double a = Math.atan2(z, x);
        return CRATER_R + 0.9 * Math.sin(3 * a + p.rimPhase) + 0.6 * Math.sin(5 * a + p.rimPhase * 1.7)
                + (smooth(b, x, z, 41, 4) - 0.5) * 1.2;
    }

    /** Height of the bowl at (x, z) from the formula alone: deepest in the middle, ragged by a smooth noise. */
    private static double bowl(Builder b, Plan p, int x, int z) {
        double u = Math.hypot(x, z) / rimRadius(b, p, x, z);
        double f = -CRATER_DEPTH * (1.0 - Math.min(1.0, u * u)) + (smooth(b, x, z, 42, 3) - 0.5) * 1.6;
        return Math.max(FLOOR_MIN, f);
    }

    /** The crater floor of the column: the bowl, easing into the column's own ground towards the edge, flat on the pads. */
    private static int floorAt(Builder b, Plan p, int x, int z, double u, int g) {
        if (Math.hypot(x - p.sx, z - p.sz) <= STAND_PAD) return p.standY;
        if (Math.hypot(x - p.gx, z - p.gz) <= GILLIAN_PAD) return p.gillianY;
        double t = Math.max(0.0, Math.min(1.0, (u - 0.5) / 0.5));
        t = t * t * (3 - 2 * t);
        double f = bowl(b, p, x, z);
        return Math.max(FLOOR_MIN, (int) Math.round(f * (1 - t) + g * t));
    }

    private static void column(Builder b, Plan p, int x, int z) {
        double d = Math.hypot(x, z);
        double a = Math.atan2(z, x);
        int s = b.surface(x, z);
        int g = ground(b, x, z, s);
        boolean sandy = isSand(b.get(x, g, z));
        double ra = rimRadius(b, p, x, z);
        double u = d / ra;
        boolean streak = streak(b, p, x, z, a, d, ra);
        int top;

        if (u <= 1.0) {
            // inside the crater: cut (or fill) to the bowl, a skin of blasted rock and glass
            int floor = floorAt(b, p, x, z, u, g);
            for (int y = Math.max(g + 1, floor - 8); y < floor; y++) b.set(x, y, z, under(b, x, y, z));
            b.set(x, floor, z, crater(b, x, z, u, streak, sandy));
            b.set(x, floor - 1, z, under(b, x, floor - 1, z));
            b.setIfOpen(x, floor - 2, z, under(b, x, floor - 2, z));
            int clearTo = Math.min(Math.max(s, g), b.ly2);
            if (clearTo > floor) b.air(x, floor + 1, z, x, clearTo, z);
            top = floor;
        } else {
            // outside: scorched land, trees gone within the plot, the rim of thrown-up rubble
            if (d <= PLOT + 0.5 && s > g) b.air(x, g + 1, z, x, Math.min(s, b.ly2), z);
            double near = 1.0 - (d - ra) * 0.2;
            double heat = streak ? 0.92 : Math.max(0.0, near);
            // fade out towards the box's edge so no streak ends on a straight line
            heat *= Math.max(0.0, Math.min(1.0, (PLOT + 0.5 - Math.max(Math.abs(x), Math.abs(z))) / 3.5));
            if (scorchable(b.get(x, g, z)) && b.chance(x, 44, z, heat)) b.set(x, g, z, scorched(b, x, z, d - ra, sandy));
            int h = rimHeight(b, p, x, z, a, d, ra);
            for (int k = 1; k <= h; k++) b.set(x, g + k, z, rubble(b, x, g + k, z, k == h));
            top = g + h;
        }

        // what lies on the ground here: boulders, then fallen trunks, then stumps
        for (int[] bo : p.boulders) {
            double dd = Math.hypot(x - bo[0], z - bo[1]);
            double br = bo[2] / 10.0;
            if (dd > br) continue;
            int hh = (int) Math.round(bo[3] * (1.0 - (dd / br) * (dd / br)) + b.noise(x, 45, z) * 0.8);
            if (dd <= br * 0.6) hh = Math.max(hh, 1);
            for (int k = 1; k <= hh; k++) b.set(x, top + k, z, boulder(b, x, top + k, z));
            top += Math.max(0, hh);
        }
        for (int[] t : p.trunks) {
            for (int k = -1; k < t[4]; k++) {
                if (x != t[0] + t[2] * k || z != t[1] + t[3] * k) continue;
                if (k < 0) {
                    // the snapped stump it fell from
                    b.set(x, top + 1, z, Blocks.DARK_OAK_WOOD.defaultBlockState());
                    top += 1;
                } else {
                    Direction.Axis axis = t[2] != 0 ? Direction.Axis.X : Direction.Axis.Z;
                    BlockState log = b.chance(x, 46, z, 0.2) ? Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState() : Blocks.DARK_OAK_LOG.defaultBlockState();
                    b.set(x, top + 1, z, SiteBlocks.with(log, "axis", axis.getSerializedName()));
                    top += 1;
                }
            }
        }
        for (int[] st : p.stumps) {
            if (x != st[0] || z != st[1]) continue;
            b.set(x, top + 1, z, Blocks.DARK_OAK_WOOD.defaultBlockState());
            for (int k = 2; k <= st[2]; k++) b.set(x, top + k, z, Blocks.DARK_OAK_LOG.defaultBlockState());
            if (st[2] >= 2 && b.chance(x, 47, z, 0.6)) b.set(x, top + st[2] + 1, z, Blocks.DARK_OAK_FENCE.defaultBlockState()); // a splinter
            top += st[2];
        }
    }

    /**
     * The real ground under a column: the heightmap counts leaves and trunks, so step down past them (and past plants
     * and snow) to the first solid block. Water counts as ground.
     */
    private static int ground(Builder b, int x, int z, int s) {
        int y = s;
        int floor = Math.max(b.ly1, s - 40);
        while (y > floor) {
            BlockState st = b.get(x, y, z);
            if (!st.getFluidState().isEmpty()) return y;
            if (!st.isAir() && !st.canBeReplaced() && !plantLike(st)) return y;
            y--;
        }
        return s;
    }

    private static boolean plantLike(BlockState st) {
        Block k = st.getBlock();
        if (k instanceof LeavesBlock) return true;
        String id = BuiltInRegistries.BLOCK.getKey(k).getPath();
        return id.endsWith("_log") || id.endsWith("_wood") || id.endsWith("_stem") || id.endsWith("_hyphae") || id.endsWith("mushroom_block")
                || id.equals("bamboo") || id.equals("cactus") || id.equals("sugar_cane") || id.equals("bee_nest") || id.equals("vine")
                || id.equals("cocoa") || id.endsWith("_roots") || id.equals("pumpkin") || id.equals("melon");
    }

    private static boolean isSand(BlockState st) {
        Block k = st.getBlock();
        return k == Blocks.SAND || k == Blocks.RED_SAND || k == Blocks.SANDSTONE || k == Blocks.RED_SANDSTONE;
    }

    /** Ground the blast would blacken: soil, sand, snow and bare stone (never water, paving or anything built). */
    private static boolean scorchable(BlockState st) {
        if (Detail.natural(st)) return true;
        Block k = st.getBlock();
        return k == Blocks.SNOW_BLOCK || k == Blocks.STONE || k == Blocks.GRAVEL || k == Blocks.ANDESITE || k == Blocks.DIORITE
                || k == Blocks.GRANITE || k == Blocks.SANDSTONE || k == Blocks.RED_SANDSTONE || k == Blocks.TERRACOTTA
                || k == Blocks.CALCITE || k == Blocks.TUFF || k == Blocks.DEEPSLATE;
    }

    /** Is (x, z) on one of the blast streaks? They start inside the bowl and thin out as they run over the land. */
    private static boolean streak(Builder b, Plan p, int x, int z, double a, double d, double ra) {
        if (d < ra * 0.55) return false;
        for (int i = 0; i < p.streaks.length; i++) {
            double da = Math.abs(angleDiff(a, p.streaks[i]));
            double half = (1.6 + b.noise(x, 48 + i, z) * 0.9) * Math.max(0.0, 1.0 - (d - ra) / (i < p.streaks.length - 2 ? 10.0 : 6.0));
            if (da * d < half) return true;
        }
        return false;
    }

    private static double angleDiff(double a, double c) {
        double v = Math.IEEEremainder(a - c, TAU);
        return v;
    }

    /** Height of the thrown-up rim, 0 to 2, highest on the blast side, gone where the rim broke open. */
    private static int rimHeight(Builder b, Plan p, int x, int z, double a, double d, double ra) {
        double bump = 1.0 - Math.abs(d - (ra + 1.3)) / 2.2;
        if (bump <= 0) return 0;
        double broken = Math.abs(angleDiff(a, p.brokenA));
        if (broken < 0.5) return 0;
        double h = bump * (1.2 + 1.0 * b.noise(x, 43, z));
        if (Math.cos(a - p.blastA) > 0.3) h += 0.5 * bump;
        if (broken < 0.8) h *= (broken - 0.5) / 0.3; // the rim slumps into the breach
        return Math.min(2, (int) Math.round(h));
    }

    // ================================================================ materials

    /** A smooth value noise in [0, 1): the position's noise on a grid of {@code cell} blocks, blended. */
    private static double smooth(Builder b, int x, int z, int salt, int cell) {
        int gx = Math.floorDiv(x, cell);
        int gz = Math.floorDiv(z, cell);
        double fx = Math.floorMod(x, cell) / (double) cell;
        double fz = Math.floorMod(z, cell) / (double) cell;
        double a = b.noise(gx, salt, gz);
        double c = b.noise(gx + 1, salt, gz);
        double e = b.noise(gx, salt, gz + 1);
        double f = b.noise(gx + 1, salt, gz + 1);
        double top = a + (c - a) * fx;
        double bot = e + (f - e) * fx;
        return top + (bot - top) * fz;
    }

    /** The crater's skin: glassy and black at the heart, blasted rock and ash further out, a few hot cracks. */
    private static BlockState crater(Builder b, int x, int z, double u, boolean streak, boolean sandy) {
        double n = 0.55 * b.noise(x, 50, z) + 0.45 * smooth(b, x, z, 51, 2);
        if (u < 0.32) {
            if (n < 0.3) return Blocks.TINTED_GLASS.defaultBlockState();
            if (n < 0.4) return SiteBlocks.mc("black_stained_glass");
            if (n < 0.47) return Blocks.OBSIDIAN.defaultBlockState();
            if (n < 0.68) return Blocks.SMOOTH_BASALT.defaultBlockState();
            if (b.chance(x, 52, z, 0.08)) return Blocks.MAGMA_BLOCK.defaultBlockState();
            return Blocks.BLACKSTONE.defaultBlockState();
        }
        if (sandy && n < 0.55) return Blocks.TINTED_GLASS.defaultBlockState(); // the sand ran to glass
        if (u < 0.85 && b.chance(x, 53, z, 0.035)) return Blocks.MAGMA_BLOCK.defaultBlockState();
        if (streak) n *= 0.6;
        if (n < 0.24) return Blocks.BLACKSTONE.defaultBlockState();
        if (n < 0.38) return Blocks.BASALT.defaultBlockState();
        if (n < 0.52) return Blocks.SMOOTH_BASALT.defaultBlockState();
        if (n < 0.7) return Blocks.COARSE_DIRT.defaultBlockState();
        if (n < 0.86) return Blocks.TUFF.defaultBlockState();
        return Blocks.TINTED_GLASS.defaultBlockState();
    }

    /** Rock under the crater's skin. */
    private static BlockState under(Builder b, int x, int y, int z) {
        double n = b.noise(x, y + 60, z);
        return n < 0.4 ? Blocks.TUFF.defaultBlockState() : n < 0.7 ? Blocks.BLACKSTONE.defaultBlockState() : Blocks.COBBLED_DEEPSLATE.defaultBlockState();
    }

    /** Scorched ground outside the bowl, darker the nearer the rim ({@code out} blocks past it). */
    private static BlockState scorched(Builder b, int x, int z, double out, boolean sandy) {
        double n = b.noise(x, 54, z);
        if (sandy) return n < 0.45 ? Blocks.TINTED_GLASS.defaultBlockState() : n < 0.7 ? Blocks.SMOOTH_BASALT.defaultBlockState() : Blocks.COARSE_DIRT.defaultBlockState();
        double dark = Math.max(0.0, 0.55 - out * 0.08);
        if (n < dark * 0.5) return Blocks.BLACKSTONE.defaultBlockState();
        if (n < dark) return Blocks.SMOOTH_BASALT.defaultBlockState();
        if (n < 0.82) return Blocks.COARSE_DIRT.defaultBlockState();
        return Blocks.TUFF.defaultBlockState();
    }

    /** Thrown-up rubble on the rim; the top block is sometimes a slab so the rim reads ragged. */
    private static BlockState rubble(Builder b, int x, int y, int z, boolean top) {
        double n = b.noise(x, y + 70, z);
        if (top && n < 0.18) return SiteBlocks.slab(Blocks.BLACKSTONE_SLAB, false);
        if (top && n < 0.26) return SiteBlocks.slab(Blocks.COBBLESTONE_SLAB, false);
        if (n < 0.45) return Blocks.COARSE_DIRT.defaultBlockState();
        if (n < 0.6) return Blocks.TUFF.defaultBlockState();
        if (n < 0.75) return Blocks.COBBLESTONE.defaultBlockState();
        if (n < 0.88) return Blocks.BLACKSTONE.defaultBlockState();
        return Blocks.STONE.defaultBlockState();
    }

    private static BlockState boulder(Builder b, int x, int y, int z) {
        double n = b.noise(x, y + 80, z);
        return n < 0.35 ? Blocks.STONE.defaultBlockState() : n < 0.6 ? Blocks.TUFF.defaultBlockState()
                : n < 0.8 ? Blocks.COBBLESTONE.defaultBlockState() : Blocks.BLACKSTONE.defaultBlockState();
    }

    // ================================================================ the last stand

    /**
     * On a flat pad at the bottom of the crater: the chest, an empty sword stand beside it, the division banner, a
     * supply crate sunk into the glassy floor with its lid knocked askew, a spirit lantern still burning and the torn
     * white of a haori.
     */
    private static void lastStand(Builder b, Plan p) {
        int x = p.sx;
        int z = p.sz;
        int y = p.standY;
        Direction in = Math.abs(x) >= Math.abs(z) ? (x > 0 ? Direction.WEST : Direction.EAST) : (z > 0 ? Direction.NORTH : Direction.SOUTH);
        if (x == 0 && z == 0) in = Direction.NORTH;
        Direction side = in.getClockWise();
        Direction back = in.getOpposite();
        int fx = in.getStepX(), fz = in.getStepZ();
        int sx = side.getStepX(), sz = side.getStepZ();
        int bx = back.getStepX(), bz = back.getStepZ();

        // where he stood the ground held: plain rock, not glass
        b.columns(x - 1, z - 1, x + 1, z + 1, (cx, cz) -> b.set(cx, y, cz, b.chance(cx, 90, cz, 0.5) ? Blocks.TUFF.defaultBlockState() : Blocks.SMOOTH_BASALT.defaultBlockState()));

        b.chest(x, y + 1, z, in, "menos_rift");
        b.set(x + sx, y + 1, z + sz, Detail.swordStand(in, false));
        b.set(x - sx, y + 1, z - sz, Detail.divisionBanner(in, p.division));
        // the supply crate, sunk to its lid in the floor, the lid knocked half off
        b.set(x + bx, y, z + bz, SiteBlocks.with(Blocks.BARREL.defaultBlockState(), "facing", "up"));
        b.set(x + bx, y + 1, z + bz, SiteBlocks.with(SiteBlocks.with(Blocks.SPRUCE_TRAPDOOR.defaultBlockState(), "facing", side.getSerializedName()), "half", "bottom"));
        // a second crate tipped on its side behind the banner
        b.set(x + bx - sx, y + 1, z + bz - sz, SiteBlocks.with(Blocks.BARREL.defaultBlockState(), "facing", side.getSerializedName()));
        b.set(x + bx + sx, y + 1, z + bz + sz, Detail.spiritLantern()); // still burning
        // the torn white of a haori on the floor in front
        if (b.chance(x, 91, z, 0.7)) b.set(x + fx, y + 1, z + fz, SiteBlocks.mc("white_carpet"));
        b.set(x + fx + sx, y + 1, z + fz + sz, SiteBlocks.mc("white_carpet"));
    }

    // ================================================================ the tear in the sky

    /**
     * A jagged vertical slit hanging over the crater: black at the core, a cracked purple and white glowing edge, teeth
     * along both sides, a few cracks branching off and broken shards hanging free of it. Thin like a wound: at most five
     * blocks across, a lens two to three blocks deep only at its widest.
     */
    private static void rift(Builder b, Plan p) {
        BlockState core = SiteBlocks.blackConcrete();
        int lo = p.riftLow;
        int hi = p.riftHigh;
        int span = hi - lo;
        int[] cl = new int[span + 1];
        int[] left = new int[span + 1];
        int[] right = new int[span + 1];
        for (int y = lo; y <= hi; y++) {
            int i = y - lo;
            double t = i / (double) span;
            // a lens, fuller just below the middle, ragged on each side
            double w = RIFT_HALF * Math.pow(Math.sin(Math.PI * Math.min(1.0, t * 1.1)), 0.75);
            double c = Math.sin(t * Math.PI * 1.7 + p.riftPhase) * 1.4 + p.riftLean * i;
            int ci = (int) Math.round(c + (b.noise(i, 100, 0) < 0.3 ? 1 : 0));
            double wl = w * (0.75 + 0.5 * b.noise(i, 101, 0));
            double wr = w * (0.75 + 0.5 * b.noise(i, 102, 0));
            cl[i] = ci;
            left[i] = ci - (int) Math.round(wl);
            right[i] = ci + (int) Math.round(wr);
            if (right[i] - left[i] < 1 && i > 0 && i < span) right[i] = left[i] + 1;
        }
        for (int i = 0; i <= span; i++) {
            int y = lo + i;
            int l = left[i];
            int r = right[i];
            if (r - l <= 0) {
                rift(b, p, l, y, 0, i == 0 || i == span ? Blocks.OBSIDIAN.defaultBlockState() : core);
                continue;
            }
            for (int u = l + 1; u <= r - 1; u++) {
                rift(b, p, u, y, 0, core);
                // depth only where it is widest
                if (r - l >= 4 && u > l + 1 && u < r - 1) {
                    rift(b, p, u, y, -1, core);
                    rift(b, p, u, y, 1, core);
                }
            }
            rift(b, p, l, y, 0, edge(b, l, y));
            rift(b, p, r, y, 0, edge(b, r, y));
            // teeth: the edge breaks outward a block here and there
            if (b.noise(l, y, 103) < 0.25) rift(b, p, l - 1, y, 0, tooth(b, l - 1, y));
            if (b.noise(r, y, 104) < 0.25) rift(b, p, r + 1, y, 0, tooth(b, r + 1, y));
        }
        // the tips: a hairline crack running on past each end
        int ct = cl[span];
        rift(b, p, ct, hi + 1, 0, Blocks.OBSIDIAN.defaultBlockState());
        rift(b, p, ct + (p.riftLean >= 0 ? 1 : -1), hi + 2, 0, Blocks.CRYING_OBSIDIAN.defaultBlockState());
        int cb = cl[0];
        rift(b, p, cb, lo - 1, 0, Blocks.CRYING_OBSIDIAN.defaultBlockState());
        rift(b, p, cb - 1, lo - 2, 0, Blocks.OBSIDIAN.defaultBlockState());

        // cracks branching off the sides, out and away from the middle
        for (int k = 0; k < 2; k++) {
            int i = 2 + (int) (b.noise(k, 105, 0) * (span - 4));
            boolean toLeft = (k % 2 == 0) == (b.noise(k, 106, 0) < 0.5);
            int u = toLeft ? left[i] - 1 : right[i] + 1;
            int dir = toLeft ? -1 : 1;
            int dy = i < span / 2 ? -1 : 1;
            int len = 2 + (int) (b.noise(k, 107, 0) * 3);
            int y = lo + i;
            for (int s = 0; s < len; s++) {
                rift(b, p, u, y, 0, s == len - 1 ? SiteBlocks.of("bleachmod:menos_ember", Blocks.SEA_LANTERN)
                        : s % 2 == 0 ? Blocks.CRYING_OBSIDIAN.defaultBlockState() : Blocks.OBSIDIAN.defaultBlockState());
                u += dir;
                if (b.noise(k, 108 + s, 0) < 0.6) y += dy;
            }
        }

        // broken shards hanging free beside it and under its foot
        for (int k = 0; k < 5; k++) {
            int i = (int) (b.noise(k, 110, 0) * span);
            boolean toLeft = b.noise(k, 111, 0) < 0.5;
            int gap = 2 + (int) (b.noise(k, 112, 0) * 2);
            int u = toLeft ? left[i] - gap : right[i] + gap;
            int y = lo + i;
            int len = 1 + (int) (b.noise(k, 113, 0) * 2);
            int depth = b.noise(k, 114, 0) < 0.5 ? 0 : (b.noise(k, 115, 0) < 0.5 ? -1 : 1);
            for (int s = 0; s < len; s++) rift(b, p, u, y - s, depth, s == 0 ? Blocks.OBSIDIAN.defaultBlockState() : Blocks.TINTED_GLASS.defaultBlockState());
        }
        rift(b, p, cb + 1, lo - 4, 0, Blocks.TINTED_GLASS.defaultBlockState());
        rift(b, p, cb + 1, lo - 5, 0, Blocks.OBSIDIAN.defaultBlockState());
    }

    /** One block of the rift: (u, y) in its plane, {@code w} across it; the plane runs along x or z by the seed. */
    private static void rift(Builder b, Plan p, int u, int y, int w, BlockState st) {
        if (p.riftAlongX) b.set(u, y, w, st);
        else b.set(w, y, u, st);
    }

    private static BlockState edge(Builder b, int u, int y) {
        double n = b.noise(u, y, 120);
        return n < 0.55 ? Blocks.CRYING_OBSIDIAN.defaultBlockState() : n < 0.8 ? Blocks.OBSIDIAN.defaultBlockState()
                : SiteBlocks.of("bleachmod:menos_ember", Blocks.SEA_LANTERN);
    }

    private static BlockState tooth(Builder b, int u, int y) {
        return b.noise(u, y, 121) < 0.5 ? Blocks.CRYING_OBSIDIAN.defaultBlockState() : Blocks.OBSIDIAN.defaultBlockState();
    }
}
