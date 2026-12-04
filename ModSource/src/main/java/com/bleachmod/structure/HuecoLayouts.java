package com.bleachmod.structure;

import static com.bleachmod.structure.OverworldLayouts.log;
import static com.bleachmod.structure.OverworldLayouts.pick;
import static com.bleachmod.structure.OverworldLayouts.s;
import static net.minecraft.core.Direction.EAST;
import static net.minecraft.core.Direction.NORTH;
import static net.minecraft.core.Direction.SOUTH;
import static net.minecraft.core.Direction.WEST;

import java.util.List;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The Hueco Mundo places of Design/Expansion.md 21.2: the Proving Pit, the three broken Privaron towers and the lost
 * expedition camps. Same rules as {@link Layouts}: local coordinates, y 0 the ground line at the centre, -z the front;
 * every random choice from {@code b.random} (called in the same order in every chunk) or {@code b.noise}/{@code b.chance}.
 */
final class HuecoLayouts {
    private HuecoLayouts() {
    }

    // ---------------------------------------------------------------- numbers

    /** Proving Pit: depth of the arena floor under the ground line, the flat floor's radius, the bowl's outer radius. */
    static final int PIT_DEPTH = 8;
    static final int PIT_FLOOR_R = 8;
    static final int PIT_R = 16;
    /** Width (in blocks of radius) and rise of each spectator tier: four tiers from the floor up to the ground line. */
    static final int PIT_TIER = 2;
    /** The gong's local position on the dais; the reward spot is two blocks north of it (the pit is never turned). */
    static final int GONG_Y = -PIT_DEPTH + 3;

    /** Radius the Privaron keep round their boss room (Design brief: about 12). */
    static final int PRIVARON_HOME = 12;
    static final String DORDONI = "bleachmod:privaron_dordoni";
    static final String CIRUCCI = "bleachmod:privaron_cirucci";
    static final String GANTENBAINNE = "bleachmod:privaron_gantenbainne";
    static final String SURVIVOR = "bleachmod:expedition_survivor";
    /** Chance a lost expedition camp still has its survivor. */
    static final double SURVIVOR_CHANCE = 0.5;

    private static BlockState light(int level) {
        return SiteBlocks.with(s(Blocks.LIGHT), "level", Integer.toString(level));
    }

    private static double angle(int x, int z) {
        double a = Math.toDegrees(Math.atan2(z, x));
        return a < 0 ? a + 360 : a;
    }

    /** Is angle {@code a} (degrees) within [from, from + width), wrapping round the circle? */
    private static boolean inSector(double a, double from, double width) {
        return Math.floorMod((long) Math.floor((a - from) * 1000), 360_000L) < width * 1000;
    }

    // ================================================================ Proving Pit

    /** Floor height of the bowl at horizontal distance d from the centre. */
    private static int pitFloor(double d) {
        if (d <= PIT_FLOOR_R) return -PIT_DEPTH;
        int tier = Math.min(PIT_DEPTH / PIT_TIER - 1, (int) ((d - PIT_FLOOR_R) / PIT_TIER));
        return -PIT_DEPTH + PIT_TIER * (tier + 1);
    }

    /**
     * A sunken bone-white arena (Design/Expansion.md 21.2): a flat floor 17 across, four spectator tiers rising to the
     * ground line (33 across), a low broken bone rim with eight bone pillars, four stair ramps down on the axes, and a
     * raised dais in the middle with the {@code pit_gong} between two bone posts and the reward spot north of it.
     */
    static void provingPit(Builder b) {
        BlockState sandstone = SiteBlocks.huecoSandstone();
        BlockState sand = SiteBlocks.huecoSand();
        BlockState bone = s(Blocks.BONE_BLOCK);
        BlockState calcite = s(Blocks.CALCITE);
        BlockState quartz = s(Blocks.SMOOTH_QUARTZ);
        int rim = PIT_R + 2;

        // the bowl, its tiers and the rim
        b.columns(-rim - 1, -rim - 1, rim + 1, rim + 1, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > rim + 0.5) return;
            b.clearAbove(x, z, x, z, 1);
            if (d <= PIT_R) {
                int floor = pitFloor(d);
                b.fill(x, -PIT_DEPTH - 4, z, x, floor - 1, z, sandstone);
                BlockState top = floor == -PIT_DEPTH ? pick(b, x, floor, z, 0.3, bone, 0.25, calcite, quartz)
                        : pick(b, x, floor, z, 0.12, sand, 0.35, bone, calcite);
                b.set(x, floor, z, top);
                if (floor < 0) b.air(x, floor + 1, z, x, 0, z);
            } else {
                b.foundation(x, z, x, z, -1, 8, sandstone);
                b.set(x, 0, z, calcite);
                if (d <= PIT_R + 1.5 && !b.chance(x, 1, z, 0.25)) b.set(x, 1, z, bone);
            }
        });

        // four stair ramps from the rim down to the floor, on the axes
        Direction[] outs = {EAST, WEST, SOUTH, NORTH};
        for (Direction out : outs) {
            for (int k = 1; k <= PIT_R - PIT_FLOOR_R + 2; k++) {
                for (int w = -1; w <= 1; w++) {
                    int along = PIT_FLOOR_R + k;
                    int x = out.getStepX() * along + (out.getStepX() == 0 ? w : 0);
                    int z = out.getStepZ() * along + (out.getStepZ() == 0 ? w : 0);
                    int y = Math.min(0, -PIT_DEPTH + k);
                    b.fill(x, -PIT_DEPTH - 4, z, x, y - 1, z, sandstone);
                    b.set(x, y, z, y < 0 ? SiteBlocks.stair(Blocks.SMOOTH_QUARTZ_STAIRS, out, false) : calcite);
                    b.air(x, y + 1, z, x, Math.max(y + 4, 2), z);
                }
            }
        }

        // eight bone pillars on the rim, between the ramps; soul lanterns on every second one
        for (int i = 0; i < 8; i++) {
            double a = Math.toRadians(i * 45 + 22.5);
            int px = (int) Math.round((PIT_R + 1.5) * Math.cos(a));
            int pz = (int) Math.round((PIT_R + 1.5) * Math.sin(a));
            int h = 6 + b.random.nextInt(6);
            b.fill(px - 1, 1, pz - 1, px + 1, 1, pz + 1, calcite);
            b.pillar(px, pz, -3, h, bone);
            if (i % 2 == 0) b.set(px, h + 1, pz, SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
            else if (b.chance(px, h, pz, 0.6)) b.set(px, h + 1, pz, SiteBlocks.slab(Blocks.QUARTZ_SLAB, false));
        }

        // the dais: two rings of smooth quartz, a chiseled marker at the reward spot, the gong between two bone posts
        int f = -PIT_DEPTH;
        b.columns(-4, -4, 4, 4, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d <= 3.5) b.set(x, f + 1, z, quartz);
            if (d <= 2.5) b.set(x, f + 2, z, d <= 1.5 ? s(Blocks.SMOOTH_QUARTZ) : s(Blocks.QUARTZ_BRICKS));
        });
        b.set(0, f + 2, -2, s(Blocks.CHISELED_QUARTZ_BLOCK)); // under the reward spot
        b.set(0, GONG_Y, 0, StructureBlocks.PIT_GONG.get().defaultBlockState());
        for (int x : new int[] {-1, 1}) b.pillar(x, 0, GONG_Y, GONG_Y + 2, bone);
        b.fill(-2, GONG_Y + 3, 0, 2, GONG_Y + 3, 0, log(Blocks.BONE_BLOCK, Direction.Axis.X));
        b.set(0, GONG_Y + 1, 0, SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "y"));
        b.set(0, GONG_Y + 2, 0, SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "y"));

        // hidden lights over the floor (Hueco Mundo is always night)
        for (int x = -6; x <= 6; x += 6)
            for (int z = -6; z <= 6; z += 6) if (x != 0 || z != 0) b.set(x, f + 4, z, light(13));
    }

    // ================================================================ Privaron towers

    /** Phase for the broken top of a round tower: drawn first, so every chunk agrees. */
    private static double phase(Builder b) {
        return b.random.nextDouble() * Math.PI * 2;
    }

    /**
     * A broken round tower of white Las Noches stone: wall {@code r} outer radius and two thick, standing from three
     * under the ground to a ragged top between {@code top - drop} and {@code top}, sandstone bands every nine, slit
     * windows on eight sides, the inside cleared to the sky, a doorway at the front (-z). Sand drifts and rubble outside.
     */
    private static void roundTower(Builder b, int r, int top, int drop, double phase) {
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        BlockState sand = SiteBlocks.huecoSand();
        double inner = r - 1.5;
        b.columns(-r - 6, -r - 6, r + 6, r + 6, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > r + 5.5) return;
            if (d <= r + 0.5) {
                b.clearAbove(x, z, x, z, 1);
                b.foundation(x, z, x, z, -1, 6, sandstone);
            }
            if (d <= inner) {
                b.set(x, 0, z, pick(b, x, 0, z, 0.15, sand, 0.1, sandstone, white));
                b.air(x, 1, z, x, top, z);
            } else if (d <= r + 0.5) {
                double a = Math.toRadians(angle(x, z));
                double ragged = (Math.sin(a * 3 + phase) + 1) / 2 * 0.7 + b.noise(x, 0, z) * 0.3;
                int h = top - (int) Math.round(ragged * drop);
                boolean slit = inSector(angle(x, z), 41, 8) || inSector(angle(x, z), 86, 8) || inSector(angle(x, z), 131, 8)
                        || inSector(angle(x, z), 176, 8) || inSector(angle(x, z), 221, 8) || inSector(angle(x, z), 266, 8)
                        || inSector(angle(x, z), 311, 8) || inSector(angle(x, z), 356, 8);
                for (int y = -3; y <= h; y++) {
                    int m = Math.floorMod(y, 9);
                    if (slit && (m == 5 || m == 6) && y > 1) {
                        b.set(x, y, z, Builder.AIR);
                    } else {
                        b.set(x, y, z, m == 0 || b.chance(x, y, z, 0.05) ? sandstone : white);
                    }
                }
                b.air(x, h + 1, z, x, top + 2, z);
            } else if (b.columnHere(x, z)) {
                // sand drifted against the foot of the wall, and fallen stones
                int g = b.surface(x, z);
                int drift = (int) Math.round(2.5 - (d - r) * 0.8 + b.noise(x, 3, z));
                for (int y = g + 1; y <= g + drift; y++) if (b.inChunk(x, y, z)) b.setIfOpen(x, y, z, sand);
                if (b.chance(x, 9, z, 0.07) && b.inChunk(x, g + 1, z)) b.setIfOpen(x, g + 1, z, b.chance(x, 8, z, 0.5) ? white : sandstone);
            }
        });
        // the doorway
        b.air(-1, 1, -r - 1, 1, 4, -r + 2);
        b.fill(-2, 5, -r, 2, 5, -r, s(Blocks.CHISELED_QUARTZ_BLOCK));
    }

    /** Pearlescent froglight lamps set into the inner face of a round wall at the given heights. */
    private static void wallLamps(Builder b, int r, int... ys) {
        for (int y : ys)
            for (int k = 0; k < 4; k++) {
                double a = Math.toRadians(k * 90 + 45 + y * 7);
                int x = (int) Math.round((r - 1) * Math.cos(a));
                int z = (int) Math.round((r - 1) * Math.sin(a));
                b.set(x, y, z, s(Blocks.PEARLESCENT_FROGLIGHT));
            }
    }

    /**
     * Dordoni's tower: round, a spiral of half-block steps round a central newel climbs to the arena floor near the top,
     * a round wind-swept arena behind a low ragged wall, four spurs holding fragments of a shattered roof.
     */
    static void dordoniTower(Builder b) {
        double ph = phase(b);
        int r = 9;
        int arena = 24;
        int top = 36;
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState sand = SiteBlocks.huecoSand();
        // the arena's wall is low and ragged (top - drop is just over the arena floor); spurs rise to the roof
        roundTower(b, r, arena + 8, 7, ph);
        b.columns(-r, -r, r, r, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d <= r - 1.5 || d > r + 0.5) return;
            double a = angle(x, z);
            if (inSector(a, 40, 10) || inSector(a, 130, 10) || inSector(a, 220, 10) || inSector(a, 310, 10)) {
                b.fill(x, arena + 1, z, x, top - (int) Math.round(b.noise(x, top, z) * 2), z, white);
            }
        });
        // the newel and the spiral: 47 half steps of 15 degrees, a full turn every 12 blocks
        b.fill(-1, 1, -1, 1, arena - 1, 1, s(Blocks.QUARTZ_PILLAR));
        int steps = 47;
        b.columns(-r, -r, r, r, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d <= 1.5 || d > r - 1.5) return;
            double a = angle(x, z);
            for (int h = 0; h < steps; h++) {
                if (!inSector(a, h * 15.0, 15.0)) continue;
                int y = 1 + h / 2;
                b.set(x, y, z, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, h % 2 == 1));
            }
        });
        // the arena floor, open over the last turn of the stair
        b.columns(-r, -r, r, r, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > r - 1.5) return;
            double a = angle(x, z);
            boolean hole = d > 1.5;
            if (hole) {
                hole = false;
                for (int h = steps - 8; h < steps; h++) if (inSector(a, h * 15.0, 15.0)) hole = true;
            }
            if (!hole) b.set(x, arena, z, pick(b, x, arena, z, 0.2, sand, 0.15, SiteBlocks.huecoSandstone(), white));
        });
        // the shattered roof: a broken ring on the spurs and four ribs reaching for the middle
        b.columns(-r, -r, r, r, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > r + 0.5) return;
            double a = angle(x, z);
            boolean ring = d > r - 2.5 && b.noise(x, top, z) < 0.45;
            boolean rib = (inSector(a, 42, 6) || inSector(a, 132, 6) || inSector(a, 222, 6) || inSector(a, 312, 6))
                    && d > 2.5 + b.noise(x, top + 1, z) * 4;
            if (ring || rib) b.set(x, top, z, white);
        });
        wallLamps(b, r, 5, 13, 21, arena + 2);
        b.set(0, arena + 4, 0, light(11));
        b.chest(0, arena + 1, 6, NORTH, "privaron_tower");
        b.guardHome(0, arena + 1, 0, List.of(DORDONI), true, 0, arena + 1, 0, PRIVARON_HOME);
    }

    /**
     * Cirucci's tower: a tall hollow shaft open to the sky. A narrow ledge spirals up the inside wall to a landing with the
     * chest; three platforms hang on chains from two beams across the top, and stone perches jut from the wall.
     */
    static void cirucciTower(Builder b) {
        double ph = phase(b);
        int r = 8;
        int top = 46;
        BlockState white = SiteBlocks.lasNochesStone();
        roundTower(b, r, top, 6, ph);
        // the ledge: 72 half steps of 15 degrees, two wide against the wall; a landing at its top
        int steps = 72;
        double inner = r - 1.5;
        b.columns(-r, -r, r, r, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d <= inner - 2 || d > inner) return;
            double a = angle(x, z);
            for (int h = 0; h < steps; h++) {
                if (!inSector(a, h * 15.0, 15.0)) continue;
                b.set(x, 1 + h / 2, z, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, h % 2 == 1));
            }
        });
        int landY = 1 + (steps - 1) / 2; // level with the last (upper-half) step
        double landFrom = steps * 15.0;
        b.columns(-r, -r, r, r, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d <= inner - 3 || d > inner) return;
            if (inSector(angle(x, z), landFrom, 50)) b.set(x, landY, z, white);
        });
        double mid = Math.toRadians(landFrom + 30);
        int cx = (int) Math.round((inner - 1.5) * Math.cos(mid));
        int cz = (int) Math.round((inner - 1.5) * Math.sin(mid));
        b.chest(cx, landY + 1, cz, NORTH, "privaron_tower");

        // perches: short stone beams out of the wall, kept clear of the ledge's headroom
        for (int i = 0; i < 6; i++) {
            double a = i * 60 + 20;
            int y = 8 + i * 6;
            boolean clear = true;
            for (int h = 0; h < steps; h++) {
                if (inSector(a, h * 15.0, 15.0) && Math.abs(1 + h / 2 - y) < 4) clear = false;
            }
            if (!clear) continue;
            for (double rr = inner - 1.5; rr <= inner; rr += 0.5) {
                int x = (int) Math.round(rr * Math.cos(Math.toRadians(a)));
                int z = (int) Math.round(rr * Math.sin(Math.toRadians(a)));
                b.set(x, y, z, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, true));
            }
        }
        // two beams across the top, three platforms hung from them
        int beam = top - 5;
        b.fill(-r + 1, beam, 0, r - 1, beam, 0, white);
        b.fill(0, beam + 1, -r + 1, 0, beam + 1, r - 1, white);
        int[][] platforms = {{-3, 15}, {3, 25}, {0, 33}};
        for (int[] p : platforms) {
            b.fill(p[0] - 1, p[1], -1, p[0] + 1, p[1], 1, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, true));
            b.fill(p[0], p[1] + 1, 0, p[0], beam - 1, 0, SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "y"));
        }
        wallLamps(b, r, 4, 12, 20, 28, 36);
        b.guardHome(0, 20, 0, List.of(CIRUCCI), true, 0, 20, 0, PRIVARON_HOME);
    }

    /**
     * Gantenbainne's tower: square and broken, its ground floor a pillared hall with a raised boxing ring in the middle
     * (quartz corner posts, chain ropes, a canvas floor); two half-collapsed storeys above.
     */
    static void gantenbainneTower(Builder b) {
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        BlockState sand = SiteBlocks.huecoSand();
        int hw = 10;
        int top = 34;
        int drop = 9;
        double ph = phase(b);
        b.columns(-hw - 5, -hw - 5, hw + 5, hw + 5, (x, z) -> {
            int m = Math.max(Math.abs(x), Math.abs(z));
            if (m <= hw) {
                b.clearAbove(x, z, x, z, 1);
                b.foundation(x, z, x, z, -1, 6, sandstone);
            }
            if (m <= hw - 2) {
                b.set(x, 0, z, pick(b, x, 0, z, 0.1, sand, 0.1, sandstone, white));
                b.air(x, 1, z, x, top, z);
            } else if (m <= hw) {
                double t = (x + z + 2 * hw) / (4.0 * hw) * Math.PI * 2;
                double ragged = (Math.sin(t * 2 + ph) + 1) / 2 * 0.7 + b.noise(x, 0, z) * 0.3;
                int h = top - (int) Math.round(ragged * drop);
                boolean slit = Math.abs(x) == 5 || Math.abs(z) == 5;
                for (int y = -3; y <= h; y++) {
                    int k = Math.floorMod(y, 10);
                    if (slit && y > 13 && (k == 6 || k == 7)) b.set(x, y, z, Builder.AIR);
                    else b.set(x, y, z, k == 0 || b.chance(x, y, z, 0.05) ? sandstone : white);
                }
            } else if (b.columnHere(x, z)) {
                int g = b.surface(x, z);
                int drift = (int) Math.round(2.5 - (m - hw) * 0.8 + b.noise(x, 3, z));
                for (int y = g + 1; y <= g + drift; y++) if (b.inChunk(x, y, z)) b.setIfOpen(x, y, z, sand);
                if (b.chance(x, 9, z, 0.07) && b.inChunk(x, g + 1, z)) b.setIfOpen(x, g + 1, z, white);
            }
        });
        // the doorway
        b.air(-2, 1, -hw - 1, 2, 5, -hw + 2);
        b.fill(-3, 6, -hw, 3, 6, -hw, s(Blocks.CHISELED_QUARTZ_BLOCK));
        // two broken storeys over the hall
        int in = hw - 2;
        for (int fy : new int[] {13, 24}) {
            b.columns(-in, -in, in, in, (x, z) -> {
                double hole = Math.hypot(x - 3, z + 2) - b.noise(x, fy, z) * 3;
                if (hole > 4 && !b.chance(x, fy + 1, z, 0.12)) b.set(x, fy, z, white);
            });
        }
        // pillars round the ring
        BlockState pillar = s(Blocks.QUARTZ_PILLAR);
        for (int[] p : new int[][] {{-6, -6}, {6, -6}, {-6, 6}, {6, 6}, {-6, 0}, {6, 0}}) {
            b.set(p[0], 1, p[1], s(Blocks.CHISELED_QUARTZ_BLOCK));
            b.pillar(p[0], p[1], 2, 11, pillar);
            b.set(p[0], 12, p[1], s(Blocks.CHISELED_QUARTZ_BLOCK));
        }
        // the ring: canvas floor one up, quartz corner posts, two ropes of chain (the front low rope left out for entry)
        b.fill(-4, 1, -4, 4, 1, 4, SiteBlocks.whiteWool());
        for (int x : new int[] {-4, 4})
            for (int z : new int[] {-4, 4}) {
                b.pillar(x, z, 2, 4, pillar);
                b.set(x, 5, z, SiteBlocks.slab(Blocks.QUARTZ_SLAB, false));
            }
        BlockState ropeX = SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "x");
        BlockState ropeZ = SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "z");
        for (int y : new int[] {3, 4}) {
            b.fill(-3, y, 4, 3, y, 4, ropeX);
            if (y == 4) b.fill(-3, y, -4, 3, y, -4, ropeX);
            b.fill(-4, y, -3, -4, y, 3, ropeZ);
            b.fill(4, y, -3, 4, y, 3, ropeZ);
        }
        b.fill(-1, 2, -5, 1, 2, -5, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, false));
        // lanterns hung from the hall ceiling
        for (int[] p : new int[][] {{-3, -7}, {3, -7}, {-3, 7}, {3, 7}, {0, 0}}) {
            b.set(p[0], 12, p[1], SiteBlocks.lantern(Blocks.SOUL_LANTERN, true));
        }
        b.set(-7, 6, 3, light(12));
        b.set(7, 6, -3, light(12));
        b.chest(7, 1, 7, WEST, "privaron_tower");
        b.guardHome(0, 2, 0, List.of(GANTENBAINNE), true, 0, 2, 0, PRIVARON_HOME);
    }

    // ================================================================ lost expedition camp

    private static final Rotation[] TURNS = {Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180, Rotation.COUNTERCLOCKWISE_90};

    /**
     * A Gotei expedition that never came home: 3-5 torn white tents half-buried in the sand round a dead campfire, supply
     * crates, a planted banner, a lectern and the expedition chest; half the time one survivor still waits there.
     */
    static void lostExpeditionCamp(Builder b) {
        BlockState sand = SiteBlocks.huecoSand();
        int n = 3 + b.random.nextInt(3);
        int[] order = {0, 1, 2, 3, 4, 5};
        for (int i = order.length - 1; i > 0; i--) {
            int j = b.random.nextInt(i + 1);
            int t = order[i];
            order[i] = order[j];
            order[j] = t;
        }
        // tents round the fire
        for (int k = 0; k < n; k++) {
            int slot = order[k];
            double a = Math.toRadians(slot * 60 + 15);
            int tx = (int) Math.round(8 * Math.cos(a));
            int tz = (int) Math.round(8 * Math.sin(a));
            int sunk = b.random.nextInt(2);
            Rotation turn = TURNS[b.random.nextInt(4)];
            tent(b.sub(tx, -sunk, tz, turn, 400 + slot));
        }

        // the dead campfire, log seats, crates
        b.foundation(-3, -3, 3, 3, 0, 4, sand);
        b.set(0, 1, 0, SiteBlocks.with(s(Blocks.CAMPFIRE), "lit", "false"));
        b.set(-2, 1, 0, log(Blocks.STRIPPED_SPRUCE_LOG, Direction.Axis.Z));
        b.set(2, 1, 0, log(Blocks.STRIPPED_SPRUCE_LOG, Direction.Axis.Z));
        for (int[] c : new int[][] {{2, -2}, {3, -2}, {2, -3}}) {
            b.foundation(c[0], c[1], c[0], c[1], 0, 4, sand);
            b.set(c[0], 1, c[1], b.chance(c[0], 1, c[1], 0.5) ? s(Blocks.BARREL) : s(Blocks.SPRUCE_PLANKS));
        }
        b.set(2, 2, -2, s(Blocks.SPRUCE_PLANKS));
        // the banner of the expedition, planted in the sand
        b.foundation(-2, -3, -2, -3, 0, 4, sand);
        b.set(-2, 1, -3, SiteBlocks.of("minecraft:white_banner", Blocks.SPRUCE_FENCE));
        // the expedition chest and a lectern by it
        b.foundation(-1, 3, 1, 3, 0, 4, sand);
        b.chest(-1, 1, 3, NORTH, "lost_expedition");
        b.set(1, 1, 3, SiteBlocks.with(s(Blocks.LECTERN), "facing", "north"));

        // drifted sand over the camp
        b.columns(-13, -13, 13, 13, (x, z) -> {
            if (Math.hypot(x, z) > 13 || !b.columnHere(x, z)) return;
            if (b.noise(x, 5, z) < 0.75) return;
            int g = b.surface(x, z);
            if (b.inChunk(x, g + 1, z)) b.setIfOpen(x, g + 1, z, sand);
        });

        boolean survivor = b.random.nextDouble() < SURVIVOR_CHANCE;
        if (survivor) b.resident(1, 1, -2, SURVIVOR, SOUTH, 8);
    }

    /** A torn A-frame tent of white canvas along x on fence poles, its back half drifted full of sand. */
    private static void tent(Builder b) {
        BlockState canvas = SiteBlocks.whiteWool();
        BlockState sand = SiteBlocks.huecoSand();
        b.foundation(-3, -2, 3, 2, 0, 5, sand);
        b.air(-2, 1, -1, 2, 3, 1);
        for (int x = -2; x <= 2; x++) {
            for (int z = -2; z <= 2; z++) {
                int y = 3 - Math.abs(z);
                if (b.chance(x, y, z, 0.2)) continue; // torn
                b.set(x, y, z, canvas);
            }
            if (b.chance(x, 1, 1, 0.6)) b.set(x, 1, 1, sand);
            else b.set(x, 1, 0, SiteBlocks.mc("white_carpet"));
        }
        for (int x : new int[] {-3, 3}) {
            int h = b.chance(x, 0, 0, 0.3) ? 1 : 3;
            b.pillar(x, 0, 1, h, s(Blocks.SPRUCE_FENCE));
        }
    }
}
