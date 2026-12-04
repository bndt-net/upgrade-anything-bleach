package com.bleachmod.structure;

import static com.bleachmod.structure.OverworldLayouts.log;
import static com.bleachmod.structure.OverworldLayouts.s;
import static net.minecraft.core.Direction.EAST;
import static net.minecraft.core.Direction.NORTH;
import static net.minecraft.core.Direction.SOUTH;
import static net.minecraft.core.Direction.WEST;

import java.util.List;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The Soul King Palace (Design/Dimensions.md, "The Royal Palace and the Kakaku Cannon"): six floating islands over the
 * centre of a 1024-block region, each a lens of white stone with a patterned, gold-rimmed floor on top and a rough rock
 * underside trailing quartz spires and wisps of cloud. Local y 0 is the landing disc's floor at world Y 261 and local
 * (0, 0) is exactly the World lane's landing point, so arrivals stand on the landing disc at Y 262. One piece per disc;
 * each station piece also builds its bridge to the central disc. Floors are set with sea lanterns so nothing spawns.
 *
 * <p>Each disc carries its palace: the sealed gate of the Soul King's palace under a two-tier roof on the central disc,
 * a roofed hot spring among rocks on Kirinden, an open feast hall on Gatonden, Nimaiya's pavilion over the Reforging
 * Pool on a beach of planted swords on Hooden, and Shutara's weaving hall on Senjuden: white walls, white-and-gold
 * posts, orange kawara roofs with gold ridge ends.</p>
 */
final class PalaceLayouts {
    private PalaceLayouts() {
    }

    /** A disc: centre, floor height, radius. */
    private record Disc(int x, int y, int z, int r) {
    }

    private static final Disc LANDING = new Disc(0, 0, 0, 9);
    private static final Disc CENTRAL = new Disc(0, 2, 34, 20);
    private static final Disc KIRINDEN = new Disc(-40, 2, 34, 12);
    private static final Disc GATONDEN = new Disc(40, 2, 34, 12);
    private static final Disc HOODEN = new Disc(-26, 4, 72, 12);
    private static final Disc SENJUDEN = new Disc(26, 4, 72, 12);

    /** How deep a disc's underside hangs per block of radius, and the longest spire under it. */
    private static final double DEPTH_PER_R = 0.55;
    private static final int SPIRE_MAX = 5;

    static final List<Site.Part> PARTS = List.of(
            new Site.Part(-10, -8, -10, 10, 10, 15), // 0 landing disc and its bridge
            new Site.Part(-21, -14, 13, 21, 34, 55), // 1 central disc: the sealed door and the shrine
            new Site.Part(-53, -9, 21, -19, 20, 47), // 2 Kirinden
            new Site.Part(19, -9, 21, 53, 20, 47), // 3 Gatonden
            new Site.Part(-39, -7, 46, -9, 22, 85), // 4 Hooden
            new Site.Part(9, -7, 46, 39, 22, 85)); // 5 Senjuden

    static void build(Builder b, int part) {
        switch (part) {
            case 0 -> landing(b);
            case 1 -> central(b);
            case 2 -> kirinden(b);
            case 3 -> gatonden(b);
            case 4 -> hooden(b);
            case 5 -> senjuden(b);
            default -> {
            }
        }
    }

    // ---------------------------------------------------------------- shared shapes

    /**
     * A floating island: a patterned floor at the disc's height ringed in gold, a white rim course under it, then a
     * rough underside of calcite, diorite and stone tapering to a gold drop at the bottom, quartz spires hanging from
     * it and puffs of cloud clinging under the rim; lanterns hang under the edge.
     */
    private static void disc(Builder b, Disc d) {
        BlockState white = s(Blocks.SMOOTH_QUARTZ);
        BlockState bricks = s(Blocks.QUARTZ_BRICKS);
        BlockState chiseled = s(Blocks.CHISELED_QUARTZ_BLOCK);
        BlockState gold = s(Blocks.GOLD_BLOCK);
        BlockState light = s(Blocks.SEA_LANTERN);
        BlockState cloud = SiteBlocks.mc("white_wool");
        b.columns(d.x - d.r, d.z - d.r, d.x + d.r, d.z + d.r, (x, z) -> {
            double dist = Math.sqrt((x - d.x) * (x - d.x) + (z - d.z) * (z - d.z));
            if (dist > d.r + 0.4) return;
            int rx = x - d.x;
            int rz = z - d.z;
            BlockState top;
            if (dist > d.r - 0.6) top = gold;
            else if (dist > d.r - 1.6) top = chiseled;
            else if (Math.floorMod(rx, 4) == 2 && Math.floorMod(rz, 4) == 2) top = light;
            else if (Math.abs(dist - d.r * 0.5) < 0.5) top = chiseled;
            else top = (Math.floorMod(rx + rz, 2) == 0) ? white : bricks;
            b.set(x, d.y, z, top);
            int depth = 1 + (int) Math.round(Math.sqrt(Math.max(0, d.r * d.r - dist * dist)) * DEPTH_PER_R + (b.noise(x, 500, z) - 0.5) * 2);
            depth = Math.max(1, depth);
            for (int k = 1; k <= depth; k++) {
                BlockState st;
                if (k == depth && dist < 1.5) st = gold;
                else if (k <= 1) st = white;
                else {
                    double n = b.noise(x, d.y - k, z);
                    st = n < 0.35 ? s(Blocks.CALCITE) : n < 0.55 ? s(Blocks.DIORITE) : n < 0.62 ? s(Blocks.STONE) : n < 0.64 ? s(Blocks.GOLD_BLOCK) : white;
                }
                b.set(x, d.y - k, z, st);
            }
            // spires of quartz hanging under the island
            if (dist < d.r - 2 && dist > 1.5 && b.chance(x, 501, z, 0.06)) {
                int len = 1 + (int) (b.noise(x, 502, z) * SPIRE_MAX);
                for (int k = 1; k <= len; k++) b.set(x, d.y - depth - k, z, k == len ? s(Blocks.QUARTZ_PILLAR) : s(Blocks.CALCITE));
            }
            // cloud clinging under the rim
            if (dist > d.r - 3.5 && b.noise(x, 503, z) < 0.45) {
                int cy = d.y - 2 - (int) (b.noise(x, 504, z) * 3);
                b.setIfOpen(x, cy, z, cloud);
                if (b.chance(x, 505, z, 0.5)) b.setIfOpen(x, cy - 1, z, cloud);
            }
            for (int y = d.y + 1; y <= d.y + 3; y++) b.set(x, y, z, Builder.AIR);
            if (dist <= 0.5) b.set(x, d.y - depth - 1, z, SiteBlocks.lantern(Blocks.LANTERN, true));
        });
    }

    /** Quartz pillars with gold caps and lanterns round the edge of a disc, at angles 22.5 degrees off the bridge directions. */
    private static void rimPillars(Builder b, Disc d, int count) {
        for (int i = 0; i < count; i++) {
            double a = (i + 0.5) * Math.PI * 2 / count;
            int x = d.x + (int) Math.round(Math.sin(a) * (d.r - 1.5));
            int z = d.z + (int) Math.round(Math.cos(a) * (d.r - 1.5));
            b.set(x, d.y + 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
            b.pillar(x, z, d.y + 2, d.y + 3, log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y));
            b.set(x, d.y + 4, z, s(Blocks.GOLD_BLOCK));
            b.set(x, d.y + 5, z, SiteBlocks.lantern(Blocks.LANTERN, false));
        }
    }

    /**
     * A narrow bridge between two discs, three wide, its walking surface rising at most half a block per block
     * (slabs between full blocks), gold rails at the sides. Drawn only outside both discs.
     */
    private static void bridge(Builder b, Disc from, Disc to) {
        double dx = to.x - from.x;
        double dz = to.z - from.z;
        double len = Math.sqrt(dx * dx + dz * dz);
        double sa = from.y + 1;
        double sb = to.y + 1;
        int steps = (int) Math.ceil(len * 3);
        boolean alongX = Math.abs(dx / len) > Math.abs(dz / len);
        for (int i = 0; i <= steps; i++) {
            double t = i / (double) steps;
            double px = from.x + dx * t;
            double pz = from.z + dz * t;
            double d1 = t * len;
            double d2 = (1 - t) * len;
            if (d1 < from.r - 0.5 || d2 < to.r - 0.5) continue;
            // surface height, rounded to half blocks, measured along the part outside the discs
            double span = len - from.r - to.r;
            double f = span <= 0 ? 0 : Math.clamp((d1 - from.r) / span, 0.0, 1.0);
            double surf = Math.round((sa + (sb - sa) * f) * 2) / 2.0;
            int cx = (int) Math.round(px);
            int cz = (int) Math.round(pz);
            for (int w = -2; w <= 2; w++) {
                int x = alongX ? cx : cx + w;
                int z = alongX ? cz + w : cz;
                boolean rail = Math.abs(w) == 2;
                int y = (int) Math.floor(surf - 0.5);
                if (surf == Math.floor(surf)) {
                    b.set(x, (int) surf - 1, z, rail ? s(Blocks.GOLD_BLOCK) : s(Blocks.SMOOTH_QUARTZ));
                    if (rail) b.set(x, (int) surf, z, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
                } else {
                    b.set(x, y, z, rail ? s(Blocks.GOLD_BLOCK) : SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
                    if (rail) b.set(x, y + 1, z, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
                }
                b.set(x, y - 1, z, s(Blocks.QUARTZ_BRICKS));
                if (rail && Math.floorMod(i, 18) == 9) b.set(x, y - 2, z, SiteBlocks.lantern(Blocks.LANTERN, true));
            }
        }
    }

    /**
     * A palace roof over the post rectangle x1..x2 / z1..z2 with its eaves at y: orange kawara with quartz rafter
     * ends, its ridge ends crowned with gold. Returns the ridge cap's y.
     */
    private static int palaceRoof(Builder b, int x1, int z1, int x2, int z2, int y, int over) {
        int ridge = Detail.hipRoof(b, x1, z1, x2, z2, y, over, Detail.orangeKawaraStairs(), Detail.orangeKawaraSlab(),
                Detail.orangeKawara(), Blocks.QUARTZ_STAIRS);
        int ax = x1 - over, bx = x2 + over, az = z1 - over, bz = z2 + over;
        int k = Math.min(bx - ax, bz - az) / 2;
        boolean alongX = (bx - ax) >= (bz - az);
        if (alongX) {
            b.set(ax + k, ridge, (az + bz) / 2, s(Blocks.GOLD_BLOCK));
            b.set(bx - k, ridge, (az + bz) / 2, s(Blocks.GOLD_BLOCK));
        } else {
            b.set((ax + bx) / 2, ridge, az + k, s(Blocks.GOLD_BLOCK));
            b.set((ax + bx) / 2, ridge, bz - k, s(Blocks.GOLD_BLOCK));
        }
        return ridge;
    }

    /**
     * A white palace hall on a disc: quartz pillars at the corners and every {@code bay}, a gold-capped beam course at
     * {@code top}, walls of smooth quartz between the pillars (or open when {@code open}), and an orange palace roof
     * overhanging by 2. Floor at y0 is left as the disc made it. Returns the ridge cap's y.
     */
    private static int palaceHall(Builder b, int x1, int z1, int x2, int z2, int y0, int top, int bay, boolean open) {
        BlockState pillar = log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y);
        if (!open) {
            BlockState wall = s(Blocks.SMOOTH_QUARTZ);
            b.walls(x1, y0 + 1, z1, x2, top - 1, z2, wall);
            // a band of shoji high in every bay, a gold sill under it
            for (int x = x1 + 1; x < x2; x++) {
                if (Math.floorMod(x - x1, bay) == 0) continue;
                for (int z : new int[] {z1, z2}) {
                    b.set(x, top - 3, z, Detail.shoji());
                    b.set(x, top - 2, z, Detail.shoji());
                }
            }
            for (int z = z1 + 1; z < z2; z++) {
                if (Math.floorMod(z - z1, bay) == 0) continue;
                for (int x : new int[] {x1, x2}) {
                    b.set(x, top - 3, z, Detail.shoji());
                    b.set(x, top - 2, z, Detail.shoji());
                }
            }
        }
        for (int x = x1; x <= x2; x++)
            for (int z = z1; z <= z2; z++) {
                boolean edgeX = x == x1 || x == x2;
                boolean edgeZ = z == z1 || z == z2;
                if (!edgeX && !edgeZ) continue;
                boolean postHere = (edgeX && edgeZ) || (edgeZ && Math.floorMod(x - x1, bay) == 0) || (edgeX && Math.floorMod(z - z1, bay) == 0);
                if (postHere) {
                    b.set(x, y0 + 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
                    b.pillar(x, z, y0 + 2, top - 1, pillar);
                    b.set(x, top, z, s(Blocks.GOLD_BLOCK));
                } else {
                    b.set(x, top, z, s(Blocks.QUARTZ_BRICKS));
                }
            }
        return palaceRoof(b, x1, z1, x2, z2, top + 1, 2);
    }

    // ---------------------------------------------------------------- the six discs

    /** The landing disc: floor at local y 0 (world Y 261) with the landing point at its centre kept clear. */
    private static void landing(Builder b) {
        disc(b, LANDING);
        rimPillars(b, LANDING, 6);
        bridge(b, LANDING, CENTRAL);
        b.set(0, 0, 0, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.air(0, 1, 0, 0, 3, 0);
        // a gold-and-white gate where the bridge leaves the landing, so arrivals see the way
        int gz = LANDING.r - 2;
        for (int x : new int[] {-3, 3}) {
            b.set(x, 1, gz, s(Blocks.CHISELED_QUARTZ_BLOCK));
            b.pillar(x, gz, 2, 6, log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y));
        }
        b.fill(-4, 6, gz, 4, 6, gz, s(Blocks.GOLD_BLOCK));
        b.fill(-5, 7, gz, 5, 7, gz, s(Blocks.SMOOTH_QUARTZ));
        b.set(-6, 7, gz, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, EAST, true));
        b.set(6, 7, gz, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, WEST, true));
        b.fill(-5, 8, gz, 5, 8, gz, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        b.set(0, 5, gz, SiteBlocks.lantern(Blocks.LANTERN, true));
    }

    /** The central disc: the sealed gate of the Soul King's palace under a two-tier roof, and the small Mimihagi shrine. */
    private static void central(Builder b) {
        Disc d = CENTRAL;
        disc(b, d);
        rimPillars(b, d, 8);
        int y = d.y;
        // a gold-and-white sun in the middle of the floor
        b.columns(-4, d.z - 4, 4, d.z + 4, (x, z) -> {
            double r = Math.sqrt(x * x + (z - d.z) * (z - d.z));
            if (r <= 4.3) b.set(x, y, z, r < 1.5 ? s(Blocks.GOLD_BLOCK) : r < 3 ? s(Blocks.CHISELED_QUARTZ_BLOCK) : s(Blocks.GOLD_BLOCK));
        });
        b.set(0, y, d.z, s(Blocks.SEA_LANTERN));
        // a processional way of white paving from the landing bridge to the gate, lanterns either side
        for (int z = d.z - d.r + 2; z <= d.z + 12; z++) {
            if (Math.abs(z - d.z) <= 4) continue;
            b.fill(-1, y, z, 1, y, z, s(Blocks.SMOOTH_QUARTZ));
            b.set(-2, y, z, s(Blocks.GOLD_BLOCK));
            b.set(2, y, z, s(Blocks.GOLD_BLOCK));
        }
        for (int z : new int[] {d.z - 12, d.z - 7, d.z + 7, d.z + 11}) {
            for (int x : new int[] {-4, 4}) {
                b.set(x, y + 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
                b.set(x, y + 2, z, s(Blocks.QUARTZ_PILLAR));
                b.set(x, y + 3, z, Detail.stoneLantern());
            }
        }

        // the palace door: a tall white wall section, gold frame, the door itself sealed with chains
        int wz = d.z + 13;
        b.fill(-9, y + 1, wz, 9, y + 18, wz + 2, s(Blocks.QUARTZ_BRICKS));
        b.fill(-4, y + 1, wz, 4, y + 12, wz, s(Blocks.GOLD_BLOCK));
        b.fill(-3, y + 1, wz - 1, 3, y + 11, wz - 1, s(Blocks.IRON_BLOCK));
        b.fill(-3, y + 6, wz - 2, 3, y + 6, wz - 2, SiteBlocks.with(SiteBlocks.mc("iron_chain"), "axis", "x"));
        b.fill(0, y + 1, wz - 2, 0, y + 11, wz - 2, SiteBlocks.mc("iron_chain"));
        b.set(0, y + 6, wz - 2, s(Blocks.CRYING_OBSIDIAN));
        for (int x : new int[] {-8, 8}) {
            b.pillar(x, wz - 1, y + 1, y + 17, log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y));
            b.set(x, y + 18, wz - 1, s(Blocks.GOLD_BLOCK));
            b.set(x, y + 1, wz - 2, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, false));
        }
        b.set(-6, y + 9, wz - 1, SiteBlocks.lantern(Blocks.LANTERN, false));
        b.set(6, y + 9, wz - 1, SiteBlocks.lantern(Blocks.LANTERN, false));
        // gold bands across the white wall, between the pillars, and pilasters and bands on its back face too
        for (int x = -9; x <= 9; x++) {
            if (Math.abs(x) > 4) b.set(x, y + 13, wz, s(Blocks.GOLD_BLOCK));
            b.set(x, y + 13, wz + 2, s(Blocks.GOLD_BLOCK));
            b.set(x, y + 6, wz + 2, s(Blocks.GOLD_BLOCK));
        }
        for (int x = -8; x <= 8; x += 4) {
            b.pillar(x, wz + 3, y + 1, y + 17, log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y));
            b.set(x, y + 18, wz + 3, s(Blocks.GOLD_BLOCK));
        }
        for (int x : new int[] {-6, 6}) {
            b.set(x, y + 1, wz + 4, s(Blocks.CHISELED_QUARTZ_BLOCK));
            b.set(x, y + 2, wz + 4, SiteBlocks.lantern(Blocks.LANTERN, false));
        }
        // the two-tier roof: a skirt roof over the door at y+13, the great hip roof over the wall's top
        Block tiles = Detail.orangeKawaraStairs();
        for (int x = -10; x <= 10; x++) if (Math.abs(x) != 8) b.set(x, y + 14, wz - 1, SiteBlocks.stair(tiles, SOUTH, false));
        b.fill(-10, y + 13, wz - 2, 10, y + 13, wz - 2, SiteBlocks.stair(tiles, SOUTH, false));
        b.fill(-10, y + 12, wz - 2, 10, y + 12, wz - 2, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, true));
        b.set(-11, y + 13, wz - 2, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        b.set(11, y + 13, wz - 2, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        b.fill(-9, y + 19, wz, 9, y + 19, wz + 2, s(Blocks.QUARTZ_BRICKS));
        for (int x : new int[] {-9, -3, 3, 9}) b.set(x, y + 19, wz, s(Blocks.GOLD_BLOCK));
        palaceRoof(b, -9, wz, 9, wz + 2, y + 20, 2);

        // the Mimihagi shrine: a white hokora with gold trim and its chest of books
        int sx = -11;
        int sz = d.z + 2;
        b.fill(sx - 1, y + 1, sz, sx + 1, y + 1, sz + 1, s(Blocks.QUARTZ_BRICKS));
        b.set(sx, y + 2, sz + 1, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.set(sx, y + 2, sz, SiteBlocks.shutter(Blocks.BIRCH_TRAPDOOR, NORTH));
        b.fill(sx - 1, y + 3, sz - 1, sx + 1, y + 3, sz - 1, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, false));
        b.fill(sx - 1, y + 3, sz + 2, sx + 1, y + 3, sz + 2, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, NORTH, false));
        b.fill(sx - 1, y + 3, sz, sx + 1, y + 3, sz + 1, s(Blocks.GOLD_BLOCK));
        b.fill(sx - 1, y + 4, sz, sx + 1, y + 4, sz + 1, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
        b.chest(sx, y + 1, sz - 1, NORTH, "royal_palace_shrine");
        b.set(sx - 2, y + 1, sz - 1, s(Blocks.CANDLE));
        b.set(sx + 2, y + 1, sz - 1, s(Blocks.CANDLE));
        b.set(sx - 2, y + 1, sz + 2, Detail.bonsai());
        b.set(sx + 2, y + 1, sz + 2, Detail.bonsai());
    }

    /** Kirinden: the White Bone Hell spring in a bone-white basin under an open roof, rocks round it, steam rising from vents. */
    private static void kirinden(Builder b) {
        Disc d = KIRINDEN;
        disc(b, d);
        rimPillars(b, d, 6);
        bridge(b, CENTRAL, d);
        int y = d.y;
        BlockState spring = SiteBlocks.healingSpring();
        b.columns(d.x - 7, d.z - 7, d.x + 7, d.z + 7, (x, z) -> {
            double r = Math.sqrt((x - d.x) * (x - d.x) + (z - d.z) * (z - d.z));
            if (r <= 5.0) {
                b.set(x, y - 1, z, s(Blocks.BONE_BLOCK));
                b.set(x, y, z, spring);
            } else if (r <= 6.2) {
                boolean step = Math.abs(z - d.z) <= 1 && x > d.x; // a way in from the bridge side
                b.set(x, y, z, s(Blocks.BONE_BLOCK));
                b.set(x, y + 1, z, step ? Builder.AIR : SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
            }
        });
        // rocks heaped on the far side of the spring
        int[][] rocks = {{-7, -3, 2}, {-6, 3, 1}, {-3, -7, 1}, {-4, 6, 2}};
        for (int[] q : rocks) {
            int rx = d.x + q[0];
            int rz = d.z + q[1];
            b.columns(rx - 2, rz - 2, rx + 2, rz + 2, (x, z) -> {
                double r = Math.hypot(x - rx, z - rz) + b.noise(x, 520, z) * 0.8;
                int h = r < 1.2 ? q[2] + 1 : r < 2.2 ? q[2] : 0;
                for (int k = 1; k <= h; k++) b.set(x, y + k, z, b.chance(x, y + k, z, 0.4) ? s(Blocks.ANDESITE) : s(Blocks.STONE));
                if (h > 0 && b.chance(x, 521, z, 0.4)) b.setIfOpen(x, y + h + 1, z, SiteBlocks.mc("moss_carpet"));
            });
        }
        // the open bath roof on four posts at the spring's edge
        palaceHall(b, d.x - 4, d.z - 4, d.x + 4, d.z + 4, y, y + 6, 8, true);
        b.set(d.x, y + 6, d.z, SiteBlocks.lantern(Blocks.LANTERN, true));
        // steam vents: campfires sunk in the floor behind iron grilles
        for (int[] q : new int[][] {{-8, 0}, {0, -8}, {0, 8}, {-6, 6}, {-6, -6}}) {
            int x = d.x + q[0];
            int z = d.z + q[1];
            b.set(x, y - 1, z, s(Blocks.HAY_BLOCK));
            b.set(x, y, z, s(Blocks.CAMPFIRE));
            b.set(x, y + 1, z, s(Blocks.IRON_BARS));
        }
    }

    /** Gatonden: Hikifune's long feast table in an open hall under a two-tier roof, the feast chest at its head. */
    private static void gatonden(Builder b) {
        Disc d = GATONDEN;
        disc(b, d);
        rimPillars(b, d, 6);
        bridge(b, CENTRAL, d);
        int y = d.y;
        int ridge = palaceHall(b, d.x - 7, d.z - 5, d.x + 7, d.z + 5, y, y + 6, 7, true);
        // the upper tier: a short white clerestory on the ridge and a small roof over it
        b.fill(d.x - 3, ridge - 1, d.z - 1, d.x + 3, ridge, d.z + 1, s(Blocks.SMOOTH_QUARTZ));
        palaceRoof(b, d.x - 3, d.z - 1, d.x + 3, d.z + 1, ridge + 1, 1);
        b.fill(d.x - 4, y + 1, d.z - 1, d.x + 4, y + 1, d.z + 1, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, true));
        for (int x = d.x - 4; x <= d.x + 4; x += 2) {
            b.set(x, y + 1, d.z - 2, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, NORTH, false));
            b.set(x, y + 1, d.z + 2, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, SOUTH, false));
        }
        for (int x = d.x - 3; x <= d.x + 3; x += 3) b.set(x, y + 2, d.z, s(Blocks.CAKE));
        for (int x = d.x - 4; x <= d.x + 4; x += 3) {
            b.set(x, y + 2, d.z - 1, s(Blocks.CANDLE));
            b.set(x + 1, y + 2, d.z + 1, s(Blocks.CANDLE));
        }
        b.set(d.x - 2, y + 2, d.z + 1, s(Blocks.MELON));
        b.set(d.x + 2, y + 2, d.z - 1, SiteBlocks.mc("pumpkin"));
        b.chest(d.x + 6, y + 1, d.z, WEST, "royal_palace_gatonden");
        b.set(d.x + 6, y + 1, d.z - 1, s(Blocks.BARREL));
        b.set(d.x + 6, y + 1, d.z + 1, s(Blocks.BARREL));
        b.set(d.x + 6, y + 2, d.z - 1, s(Blocks.BARREL));
        for (int x = d.x - 4; x <= d.x + 4; x += 4) b.set(x, y + 6, d.z, SiteBlocks.lantern(Blocks.LANTERN, true));
        // kitchen corner: a smoker, a furnace, a cauldron of soup
        b.set(d.x - 6, y + 1, d.z + 4, s(Blocks.SMOKER));
        b.set(d.x - 5, y + 1, d.z + 4, s(Blocks.FURNACE));
        b.set(d.x - 6, y + 1, d.z + 3, SiteBlocks.with(SiteBlocks.mc("water_cauldron"), "level", "3"));
    }

    /** Hooden: Nimaiya's Reforging Pool under a pavilion on a beach of planted swords, a forge corner, a rack with one chest. */
    private static void hooden(Builder b) {
        Disc d = HOODEN;
        disc(b, d);
        rimPillars(b, d, 6);
        bridge(b, CENTRAL, d);
        int y = d.y;
        // the beach: sand over the floor on the far side, swords planted in it
        b.columns(d.x - d.r + 2, d.z - d.r + 2, d.x + d.r - 2, d.z + d.r - 2, (x, z) -> {
            double r = Math.hypot(x - d.x, z - d.z);
            boolean forge = x - d.x <= -4 && z - d.z >= 2;
            boolean beach = r > 5.5 && r < d.r - 1.8 && (x - d.x) + (z - d.z) * 0.3 < -1 && !forge;
            if (!beach) return;
            b.set(x, y, z, b.chance(x, 530, z, 0.15) ? s(Blocks.SMOOTH_SANDSTONE) : s(Blocks.SAND));
            if (b.chance(x, 531, z, 0.22)) {
                b.set(x, y + 1, z, s(Blocks.IRON_BARS));
                b.set(x, y + 2, z, SiteBlocks.mc("black_carpet"));
            }
        });
        palaceHall(b, d.x - 4, d.z - 4, d.x + 4, d.z + 4, y, y + 5, 8, true);
        b.set(d.x, y + 5, d.z, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(d.x, y + 1, d.z, SiteBlocks.reforgingPool());
        for (int[] q : new int[][] {{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) b.set(d.x + q[0], y + 1, d.z + q[1], SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
        // the forge corner with its chimney
        b.set(d.x - 7, y + 1, d.z + 3, s(Blocks.BLAST_FURNACE));
        b.set(d.x - 7, y + 1, d.z + 4, SiteBlocks.mc("lava_cauldron"));
        b.set(d.x - 6, y + 1, d.z + 5, s(Blocks.ANVIL));
        b.set(d.x - 7, y + 1, d.z + 5, s(Blocks.SMITHING_TABLE));
        b.set(d.x - 5, y + 1, d.z + 6, s(Blocks.GRINDSTONE));
        b.pillar(d.x - 8, d.z + 4, y + 1, y + 7, s(Blocks.STONE_BRICKS));
        b.set(d.x - 8, y + 8, d.z + 4, s(Blocks.STONE_BRICK_WALL));
        // the sword rack and its chest
        for (int x = d.x + 4; x <= d.x + 8; x += 2) b.pillar(x, d.z + 5, y + 1, y + 2, s(Blocks.DARK_OAK_FENCE));
        b.fill(d.x + 4, y + 3, d.z + 5, d.x + 8, y + 3, d.z + 5, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));
        b.chest(d.x + 6, y + 1, d.z + 4, NORTH, "royal_palace_hooden");
    }

    /** Senjuden: Shutara's weaving hall, white walls and shoji under a palace roof: looms, bolts of cloth, the chest of robes. */
    private static void senjuden(Builder b) {
        Disc d = SENJUDEN;
        disc(b, d);
        rimPillars(b, d, 6);
        bridge(b, CENTRAL, d);
        int y = d.y;
        palaceHall(b, d.x - 8, d.z - 7, d.x + 8, d.z + 7, y, y + 7, 4, false);
        // doors on the front and the west side (towards the bridge)
        b.air(d.x - 1, y + 1, d.z - 7, d.x + 1, y + 3, d.z - 7);
        b.air(d.x - 8, y + 1, d.z - 2, d.x - 8, y + 3, d.z - 1);
        b.fill(d.x - 7, y + 1, d.z - 6, d.x + 7, y + 6, d.z + 6, Builder.AIR);
        for (int x = d.x - 3; x <= d.x + 3; x += 2) b.set(x, y + 1, d.z + 3, SiteBlocks.with(s(Blocks.LOOM), "facing", "north"));
        String[] cloth = {"white_wool", "black_wool", "white_wool", "yellow_wool"};
        for (int i = 0; i < cloth.length; i++) {
            b.set(d.x - 7, y + 1, d.z - 3 + 2 * i, SiteBlocks.mc(cloth[i]));
            if (i % 2 == 0) b.set(d.x - 7, y + 2, d.z - 3 + 2 * i, SiteBlocks.mc(cloth[i]));
        }
        b.chest(d.x, y + 1, d.z + 5, NORTH, "royal_palace_senjuden");
        b.set(d.x + 6, y + 1, d.z, SiteBlocks.mc("white_carpet"));
        b.set(d.x + 6, y + 1, d.z + 1, SiteBlocks.mc("white_carpet"));
        b.set(d.x + 7, y + 1, d.z - 1, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.set(d.x + 7, y + 2, d.z - 1, SiteBlocks.lantern(Blocks.LANTERN, false));
        b.set(d.x, y, d.z, s(Blocks.GOLD_BLOCK));
        b.dummy(d.x - 2, y + 1, d.z - 4, SOUTH);
        b.dummy(d.x + 2, y + 1, d.z - 4, SOUTH);
        // lanterns hung from the roof
        for (int x = d.x - 4; x <= d.x + 4; x += 4)
            for (int z = d.z - 3; z <= d.z + 3; z += 6) b.set(x, y + 7, z, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(d.x + 5, y + 1, d.z + 5, s(Blocks.BARREL));
        b.set(d.x - 5, y + 1, d.z + 5, SiteBlocks.mc("cyan_wool"));
    }
}
