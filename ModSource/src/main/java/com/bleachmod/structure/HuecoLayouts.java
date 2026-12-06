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
    /** Hidden lights round the edge of the Menos pit cavern. */
    static final int MENOS_EDGE_LIGHTS = 12;
    /** How far the rim tusks curve in over the bowl. */
    static final double PIT_TUSK_REACH = 5;

    /** Radius the Privaron keep round their boss room (Design brief: about 12). */
    static final int PRIVARON_HOME = 12;
    /** Dordoni's tower: blocks between feather notches, the wing's span, degrees the wind spiral turns per block up. */
    static final int DORDONI_FEATHER = 3;
    static final double DORDONI_WING = 15;
    static final double DORDONI_TWIST = 15;
    /** Cirucci's tower: the blades' greatest width out from the wall, and how far their points rise over the top. */
    static final int CIRUCCI_BLADE = 5;
    static final int CIRUCCI_TIP = 7;
    /** Gantenbainne's tower: courses of the battered talus at the foot, the corner bastions' half width, armour band step. */
    static final int GANT_TALUS = 3;
    static final int GANT_BASTION = 2;
    static final int GANT_BAND = 7;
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
        BlockState quartz = HuecoDetail.white();
        BlockState lip = HuecoDetail.sekkisekiBricks();
        int rim = PIT_R + 2;

        // the bowl, its tiers and the rim
        b.columns(-rim - 1, -rim - 1, rim + 1, rim + 1, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > rim + 0.5) return;
            b.clearAbove(x, z, x, z, 1);
            if (d <= PIT_R) {
                int floor = pitFloor(d);
                b.fill(x, -PIT_DEPTH - 4, z, x, floor - 1, z, sandstone);
                BlockState top;
                if (floor == -PIT_DEPTH) {
                    // the arena floor: a bone ring at its edge, a sandstone ring halfway, pale quartz worn in patches
                    top = d > PIT_FLOOR_R - 1.0 ? bone : Math.abs(d - PIT_FLOOR_R / 2.0 - 0.5) < 0.5 ? sandstone
                            : b.chance(x, floor, z, 0.2) ? calcite : quartz;
                } else {
                    // each tier: a quartz-brick lip on its front edge, calcite seating behind, sand blown into the backs
                    double into = (d - PIT_FLOOR_R) % PIT_TIER;
                    top = into < 1.0 ? lip : b.chance(x, floor, z, 0.12) ? sand : calcite;
                }
                b.set(x, floor, z, top);
                if (floor < 0) b.air(x, floor + 1, z, x, 0, z);
            } else {
                b.foundation(x, z, x, z, -1, 8, sandstone);
                b.set(x, 0, z, d <= PIT_R + 1.5 ? lip : calcite);
                // a low parapet of bone teeth and slabs on the rim
                if (d <= PIT_R + 1.5) {
                    boolean tooth = HuecoDetail.nearAngle(angle(x, z), 0, 15, 2.5);
                    b.set(x, 1, z, tooth ? bone : SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
                    if (tooth && !b.chance(x, 2, z, 0.3)) b.set(x, 2, z, bone);
                }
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

        // eight great bone tusks on the rim between the ramps, curving in over the bowl like the ribs of some vast
        // carcass; a soul lantern hangs from the tip of every second one
        for (int i = 0; i < 8; i++) {
            double a = Math.toRadians(i * 45 + 22.5);
            double r0 = PIT_R + 2.0;
            int h = 9 + b.random.nextInt(5);
            int px = (int) Math.round(r0 * Math.cos(a));
            int pz = (int) Math.round(r0 * Math.sin(a));
            b.fill(px - 1, 1, pz - 1, px + 1, 1, pz + 1, calcite);
            b.fill(px - 1, 2, pz - 1, px + 1, 2, pz + 1, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
            b.pillar(px, pz, -3, 1, bone);
            int tx = px, tz = pz, ty = 2;
            for (int k = 0; k <= h; k++) {
                double t = k / (double) h;
                double r = r0 - PIT_TUSK_REACH * t * t;
                int nx = (int) Math.round(r * Math.cos(a));
                int nz = (int) Math.round(r * Math.sin(a));
                if (nx != tx || nz != tz) b.set(nx, ty, nz, bone); // keep the curve joined face to face
                tx = nx;
                tz = nz;
                ty = 2 + k;
                b.set(tx, ty, tz, bone);
            }
            b.set(tx, ty + 1, tz, s(Blocks.CALCITE));
            if (i % 2 == 0) {
                BlockState chain = SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "y");
                b.set(tx, ty - 1, tz, chain);
                b.set(tx, ty - 2, tz, SiteBlocks.lantern(Blocks.SOUL_LANTERN, true));
            }
        }

        // the dais: two rings of smooth quartz, a chiseled marker at the reward spot, the gong between two bone posts
        int f = -PIT_DEPTH;
        b.columns(-4, -4, 4, 4, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d <= 3.5) b.set(x, f + 1, z, HuecoDetail.sekkisekiBricks());
            if (d <= 2.5) b.set(x, f + 2, z, d <= 1.5 ? quartz : lip);
        });
        b.set(0, f + 2, -2, HuecoDetail.negacionCrystal()); // the gold mark under the reward spot
        b.set(0, GONG_Y, 0, StructureBlocks.PIT_GONG.get().defaultBlockState());
        for (int x : new int[] {-1, 1}) b.pillar(x, 0, GONG_Y, GONG_Y + 2, bone);
        b.fill(-2, GONG_Y + 3, 0, 2, GONG_Y + 3, 0, log(Blocks.BONE_BLOCK, Direction.Axis.X));
        b.set(0, GONG_Y + 1, 0, SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "y"));
        b.set(0, GONG_Y + 2, 0, SiteBlocks.with(SiteBlocks.of("minecraft:iron_chain", Blocks.IRON_BARS), "axis", "y"));

        // hidden lights over the floor (Hueco Mundo is always night)
        for (int x = -6; x <= 6; x += 6)
            for (int z = -6; z <= 6; z += 6) if (x != 0 || z != 0) b.set(x, f + 4, z, light(13));

        // Negacion lamps on spirit-stone posts either side of each ramp's head
        for (Direction out : outs)
            for (int w = -2; w <= 2; w += 4) {
                int x = out.getStepX() * (PIT_R + 1) + (out.getStepX() == 0 ? w : 0);
                int z = out.getStepZ() * (PIT_R + 1) + (out.getStepZ() == 0 ? w : 0);
                b.set(x, 1, z, HuecoDetail.sekkisekiBricks());
                b.set(x, 2, z, HuecoDetail.negacionLamp());
            }
        // the masks of past champions on the rim between the tusks, looking down into the bowl
        for (int k = 0; k < 4; k++) {
            double a = Math.toRadians(45 + k * 90);
            int x = (int) Math.round((PIT_R + 1) * Math.cos(a));
            int z = (int) Math.round((PIT_R + 1) * Math.sin(a));
            Direction in = Math.abs(x) >= Math.abs(z) ? (x > 0 ? WEST : EAST) : (z > 0 ? NORTH : SOUTH);
            b.set(x, 1, z, HuecoDetail.sekkisekiBricks());
            b.set(x, 2, z, Detail.mask(PIT_TROPHIES[k], in, false));
        }
        // the pit master watches from the top tier (drawn last)
        int[] m = Site.PIT_MASTER_SPOT;
        b.guardHome(m[0], m[1], m[2], Site.PIT_MASTER, true, m[0], m[1], m[2], Site.PIT_MASTER_RADIUS);
    }

    /** The champions' masks on the Proving Pit's rim (Entity lane's mask blocks). */
    static final String[] PIT_TROPHIES = {"grand_fisher_mask", "runuganga_mask", "hooleer_mask", "adjuchas_grimmjow_mask"};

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
        b.set(0, 5, -r, HuecoDetail.negacionCrystal()); // the keystone: gold, where the tower's number once hung
        b.fill(-1, 0, -r - 1, 1, 0, -r + 1, HuecoDetail.sekkisekiBricks()); // a worn spirit-stone threshold
    }

    /** Negacion lamps set into the inner face of a round wall at the given heights. */
    private static void wallLamps(Builder b, int r, int... ys) {
        for (int y : ys)
            for (int k = 0; k < 4; k++) {
                double a = Math.toRadians(k * 90 + 45 + y * 7);
                int x = (int) Math.round((r - 1) * Math.cos(a));
                int z = (int) Math.round((r - 1) * Math.sin(a));
                b.set(x, y, z, HuecoDetail.negacionLamp());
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
        // the wind: two spiral ridges of trim stone winding up the outside of the shaft
        BlockState trim = HuecoDetail.trim();
        b.columns(-r - 2, -r - 2, r + 2, r + 2, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d <= r + 0.5 || d > r + 1.5) return;
            double a = angle(x, z);
            for (int y = 2; y <= arena; y++) {
                if (Math.abs(x) <= 2 && z < 0 && y <= 6) continue; // over the door
                double m = Math.floorMod((long) Math.round(a + y * DORDONI_TWIST), 180L);
                if (m < 24) b.set(x, y, z, trim);
            }
        });
        // the wings: on each side a raised white wing spread from the top of the shaft, its arm a thick curved leading
        // edge of trim stone, its trailing edge cut into long feathers, tapering to a point far out over the sand
        for (int sx : new int[] {-1, 1}) {
            for (int u = 0; u <= (int) DORDONI_WING + 1; u++) {
                double hi = arena + 2 + 0.95 * u - 0.022 * u * u;
                double lo = arena - 4 + u - (u > 2 && u % DORDONI_FEATHER == 0 ? 2 : 0);
                int upper = (int) Math.round(hi);
                int lower = (int) Math.round(lo);
                if (lower > upper) break;
                int x = sx * (r + 1 + u);
                int sweep = u / 5; // swept back a little
                for (int y = lower; y <= upper; y++) {
                    boolean arm = y >= upper - 1;
                    b.set(x, y, sweep, arm ? trim : white);
                    if (arm && upper - lower > 2) b.set(x, y, sweep + 1, trim);
                }
                if (upper == lower) b.set(x, upper + 1, sweep, HuecoDetail.slab(false));
            }
        }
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
        // the blades: four fins on the axes, thin at the foot, widening as they climb, ending in points high over the
        // broken top (the front one starts over the door); edged in trim stone
        BlockState trim = HuecoDetail.trim();
        for (Direction out : new Direction[] {NORTH, SOUTH, EAST, WEST}) {
            int from = out == NORTH ? 9 : -2;
            for (int y = from; y <= top + CIRUCCI_TIP; y++) {
                double t = Math.min(1.0, (double) y / top);
                int w = y <= top ? 1 + (int) Math.round(CIRUCCI_BLADE * t * t)
                        : (int) Math.round((CIRUCCI_BLADE + 1) * (1.0 - (y - top) / (double) (CIRUCCI_TIP + 1)));
                int in = y > top - 6 ? r - 1 : r + 1; // the fins grow out of the wall head where it breaks
                for (int k = in; k <= r + w; k++) {
                    BlockState st = k == r + w ? trim : white;
                    b.set(out.getStepX() * k, y, out.getStepZ() * k, st);
                }
            }
        }
        // a crown of four curved blades on the diagonals, sweeping up and out like folded wings
        for (int q = 0; q < 4; q++) {
            int dx = q == 0 || q == 3 ? 1 : -1;
            int dz = q < 2 ? 1 : -1;
            int start = (int) Math.round((r - 1) / Math.sqrt(2));
            int prev = top - 6;
            for (int k = 0; k <= CIRUCCI_TIP - 2; k++) {
                int x = dx * (start + k), z = dz * (start + k);
                int y = top - 5 + (int) Math.round(k * k * 0.35);
                // two blocks wide (the diagonal joined face to face), filled down to the last step
                for (int yy = Math.min(prev, y); yy <= y; yy++) {
                    b.set(x, yy, z, trim);
                    b.set(x - dx, yy, z, white);
                }
                prev = y; // the next step starts level with this one, so the blade stays joined
                if (k == CIRUCCI_TIP - 2) b.set(x, y + 1, z, HuecoDetail.slab(false));
            }
        }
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
        int drop = 5;
        int bc = hw + 1; // the corner bastions' centres
        double ph = phase(b);
        BlockState rivet = s(Blocks.CHISELED_QUARTZ_BLOCK);
        b.columns(-hw - 5, -hw - 5, hw + 5, hw + 5, (x, z) -> {
            int m = Math.max(Math.abs(x), Math.abs(z));
            boolean bastion = Math.abs(Math.abs(x) - bc) <= GANT_BASTION && Math.abs(Math.abs(z) - bc) <= GANT_BASTION;
            boolean gate = Math.abs(x) <= 4 && z < 0;
            if (m <= hw + GANT_TALUS) {
                b.clearAbove(x, z, x, z, 1);
                b.foundation(x, z, x, z, -1, 8, sandstone);
            }
            if (m <= hw - 2) {
                b.set(x, 0, z, pick(b, x, 0, z, 0.1, sand, 0.1, sandstone, white));
                b.air(x, 1, z, x, top, z);
            } else if (bastion) {
                // a heavy square bastion, whole to the top, banded like armour plate, a corbelled crown
                for (int y = -3; y <= top + 3; y++) {
                    int k = Math.floorMod(y, GANT_BAND);
                    boolean edge = Math.abs(Math.abs(x) - bc) == GANT_BASTION || Math.abs(Math.abs(z) - bc) == GANT_BASTION;
                    b.set(x, y, z, k <= 1 ? (edge && k == 1 && Math.floorMod(x + z, 2) == 0 ? rivet : sandstone) : white);
                }
                boolean rim = Math.abs(Math.abs(x) - bc) == GANT_BASTION || Math.abs(Math.abs(z) - bc) == GANT_BASTION;
                if (rim && Math.floorMod(x + z, 2) == 0) b.set(x, top + 4, z, white);
            } else if (m <= hw) {
                double t = (x + z + 2 * hw) / (4.0 * hw) * Math.PI * 2;
                double ragged = (Math.sin(t * 2 + ph) + 1) / 2 * 0.7 + b.noise(x, 0, z) * 0.3;
                int h = top - (int) Math.round(ragged * drop);
                boolean slit = Math.abs(x) == 5 || Math.abs(z) == 5;
                for (int y = -3; y <= h; y++) {
                    int k = Math.floorMod(y, GANT_BAND);
                    if (slit && y > 13 && (k == 4 || k == 5)) b.set(x, y, z, HuecoDetail.slit());
                    else if (k <= 1) b.set(x, y, z, m == hw && k == 1 && Math.floorMod(x + z, 3) == 0 ? rivet : sandstone);
                    else b.set(x, y, z, b.chance(x, y, z, 0.05) ? sandstone : white);
                }
            } else if (m <= hw + GANT_TALUS && !gate) {
                // the battered talus: three stepped courses thickening the foot of the wall
                int step = m - hw;
                int h = (GANT_TALUS + 1 - step) * 3;
                Direction out = Math.abs(x) >= Math.abs(z) ? (x > 0 ? EAST : WEST) : (z > 0 ? SOUTH : NORTH);
                for (int y = -3; y < h; y++) b.set(x, y, z, Math.floorMod(y, GANT_BAND) <= 1 ? sandstone : white);
                b.set(x, h, z, HuecoDetail.stair(out.getOpposite(), false));
            } else if (b.columnHere(x, z) && m > hw + GANT_TALUS) {
                int g = b.surface(x, z);
                int drift = (int) Math.round(2.5 - (m - hw - GANT_TALUS) * 0.8 + b.noise(x, 3, z));
                for (int y = g + 1; y <= g + drift; y++) if (b.inChunk(x, y, z)) b.setIfOpen(x, y, z, sand);
                if (b.chance(x, 9, z, 0.07) && b.inChunk(x, g + 1, z)) b.setIfOpen(x, g + 1, z, white);
            }
        });
        // corbelled crowns on the bastions
        for (int sx : new int[] {-1, 1})
            for (int sz : new int[] {-1, 1}) {
                int cx = sx * bc, cz = sz * bc;
                HuecoDetail.cornice(b, cx - GANT_BASTION, cz - GANT_BASTION, cx + GANT_BASTION, cz + GANT_BASTION, top + 2, false);
                HuecoDetail.ring(cx - GANT_BASTION, cz - GANT_BASTION, cx + GANT_BASTION, cz + GANT_BASTION, 1, (x, z, o) -> {
                    b.set(x, top + 3, z, white);
                    if (Math.floorMod(x + z, 2) == 1) b.set(x, top + 4, z, white);
                });
            }
        // the gate: a deep armoured portal of two massive piers and a double lintel, the portcullis half raised
        b.air(-2, 1, -hw - GANT_TALUS, 2, 5, -hw + 2);
        for (int sx : new int[] {-1, 1}) {
            b.fill(sx * 3, -3, -hw - GANT_TALUS, sx * 4, 9, -hw - 1, white);
            b.fill(sx * 3, 0, -hw - GANT_TALUS, sx * 4, 1, -hw - 1, sandstone);
            b.set(sx * 4, 10, -hw - GANT_TALUS, HuecoDetail.stair(SOUTH, false));
        }
        b.fill(-4, 6, -hw - GANT_TALUS, 4, 7, -hw, white);
        b.fill(-3, 6, -hw - GANT_TALUS, 3, 6, -hw - GANT_TALUS, rivet);
        b.fill(-4, 8, -hw - GANT_TALUS, 4, 8, -hw - GANT_TALUS, HuecoDetail.slab(false));
        b.fill(-2, 4, -hw - 1, 2, 5, -hw - 1, Detail.sekkisekiBars());
        b.columns(-2, -hw - GANT_TALUS, 2, -hw - 1, (x, z) -> b.set(x, 0, z, white));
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
            b.set(p[0], 1, p[1], HuecoDetail.sekkisekiBricks());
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
        for (int[] p : new int[][] {{-7, -7}, {7, -7}, {-7, 7}, {7, 7}, {0, -8}, {0, 8}}) b.set(p[0], 3, p[1], light(11));
        b.chest(7, 1, 7, WEST, "privaron_tower");
        b.guardHome(0, 2, 0, List.of(GANTENBAINNE), true, 0, 2, 0, PRIVARON_HOME);
    }

    // ================================================================ Las Noches outpost

    /** Half width of the outpost's wall circuit (outer face). */
    static final int OUTPOST_WALL = 12;
    /** The half-buried domed chamber: centre z, floor y, horizontal and vertical outer radius. */
    static final int CHAMBER_Z = 4;
    static final int CHAMBER_FLOOR = -2;
    /** Height of the outpost wall where a stretch still stands whole. */
    static final int WALL_FULL = 8;
    /** Mask trophies the outpost's garrison keeps (Adjuchas kinds; Entity lane's mask blocks). */
    static final String[] OUTPOST_MASKS = {"adjuchas_grimmjow_mask", "adjuchas_shawlong_mask", "adjuchas_yylfordt_mask",
            "adjuchas_apacci_mask", "adjuchas_sung_sun_mask"};

    /**
     * A ruined Arrancar outpost (Design/Structures.md): a square circuit of white walls two thick, broken into ragged
     * stretches and breaches, with four stumps of corner towers, buttresses on the outside and a gate of two tall piers on
     * the front (-z). Inside, a paved courtyard with a broken colonnade, fallen drums, and at the back a half-buried domed
     * chamber, its doorway facing the gate and the chest inside. Sand drifts against every face: the whole place is half
     * sunk in the desert. Two Adjuchas hold the courtyard.
     */
    static void lasNochesOutpost(Builder b) {
        BlockState white = HuecoDetail.white();
        BlockState sand = HuecoDetail.sand();
        BlockState sandstone = HuecoDetail.sandstone();
        BlockState trim = HuecoDetail.trim();
        BlockState course = HuecoDetail.sekkisekiBricks();
        int w = OUTPOST_WALL;
        int in = w - 2;

        // the courtyard: levelled, paved in patches, partly drifted over; the way to the chamber in dressed spirit stone
        b.clearAbove(-in, -in, in, in, 1);
        b.foundation(-w - 1, -w - 1, w + 1, w + 1, -1, 8, sandstone);
        b.columns(-in, -in, in, in, (x, z) -> {
            boolean path = Math.abs(x) <= 1 && z < CHAMBER_Z - 4;
            double n = b.noise(x, 0, z);
            BlockState top = path ? (n < 0.15 ? sand : n < 0.75 ? course : white) : n < 0.35 ? sand : n < 0.55 ? sandstone : n < 0.85 ? white : trim;
            b.set(x, 0, z, top);
        });

        // the wall circuit: ragged tops, breaches, a sandstone string course, merlons where it still stands full height
        // stretches of five: some still stand full height with merlons, some are broken down, a few are breaches
        b.columns(-w, -w, w, w, (x, z) -> {
            int m = Math.max(Math.abs(x), Math.abs(z));
            if (m < in + 1) return;
            if (z < 0 && Math.abs(x) <= 2 && m == Math.abs(z)) return; // the gate
            boolean ns = Math.abs(z) >= Math.abs(x);
            int along = ns ? x : z;
            int side = ns ? (z < 0 ? 0 : 1) : (x < 0 ? 2 : 3);
            int seg = Math.floorDiv(along + 2, 5);
            double sn = b.noise(seg, 40, side);
            boolean full = sn < 0.45;
            int h = full ? WALL_FULL : sn < 0.85 ? 3 + (int) ((sn - 0.45) * 10) : 1;
            if (!full) h -= (int) Math.round(b.noise(along, 41, side) * 1.6); // ragged top
            b.foundation(x, z, x, z, -4, 8, sandstone);
            for (int y = -3; y <= h; y++) b.set(x, y, z, y == 3 ? course : b.chance(x, y, z, 0.06) ? sandstone : white);
            if (full && m == w) {
                if (Math.floorMod(along, 2) == 0) b.set(x, h + 1, z, white);
                if (Math.floorMod(along, 5) == 2) b.set(x, 5, z, HuecoDetail.slit());
            }
        });
        // buttresses down the outer faces
        for (int k = -8; k <= 8; k += 8) {
            if (b.chance(k, 50, 0, 0.8)) HuecoDetail.buttress(b, w + 1, k, Direction.EAST, -3, 6, 2, 1, white);
            if (b.chance(k, 51, 0, 0.8)) HuecoDetail.buttress(b, -w - 1, k, Direction.WEST, -3, 6, 2, 1, white);
            if (b.chance(k, 52, 0, 0.8)) HuecoDetail.buttress(b, k, w + 1, Direction.SOUTH, -3, 6, 2, 1, white);
            if (k != 0) HuecoDetail.buttress(b, k, -w - 1, Direction.NORTH, -3, 6, 2, 1, white);
        }

        // corner tower stumps: 5 by 5, broken off at different heights, slit windows
        for (int sx : new int[] {-1, 1})
            for (int sz : new int[] {-1, 1}) {
                int cx = sx * w, cz = sz * w;
                int h = 6 + b.random.nextInt(6);
                b.columns(cx - 2, cz - 2, cx + 2, cz + 2, (x, z) -> {
                    int top = h - (int) Math.round(b.noise(x, h, z) * 3);
                    b.foundation(x, z, x, z, -4, 8, sandstone);
                    for (int y = -3; y <= top; y++) b.set(x, y, z, y == 3 || y == 8 ? course : white);
                });
                b.set(cx, 5, cz - 2 * sz, HuecoDetail.slit());
                b.set(cx - 2 * sx, 5, cz, HuecoDetail.slit());
            }

        // the gate: two tall piers with plinths, cornices and soul lanterns; the lintel has fallen in front of it
        for (int sx : new int[] {-1, 1}) {
            int px = sx * 4;
            b.fill(px - 1, -3, -w - 1, px + 1, 9, -w + 1, white);
            b.fill(px - 1, 3, -w - 1, px + 1, 3, -w + 1, course);
            HuecoDetail.plinth(b, px - 1, -w - 1, px + 1, -w + 1, -3, 0, HuecoDetail.sekkisekiBricks());
            HuecoDetail.cornice(b, px - 1, -w - 1, px + 1, -w + 1, 9, true);
            b.set(px, 10, -w, s(Blocks.CHISELED_QUARTZ_BLOCK));
            b.set(px, 11, -w, HuecoDetail.negacionLamp());
            b.set(px, 6, -w - 1, HuecoDetail.slit());
        }
        // the broken lintel: a stub on the left pier, its other half lying in the sand
        b.fill(-3, 9, -w, -1, 9, -w, white);
        b.air(-2, 1, -w - 1, 2, 8, -w + 1);
        b.columns(-2, -w - 1, 2, -w + 1, (x, z) -> b.set(x, 0, z, b.chance(x, 0, z, 0.4) ? sand : white));
        b.clearAbove(-2, -w - 6, 2, -w - 2, 2); // the way to the gate stays open on a slope
        HuecoDetail.fallenDrum(b, -1, -w - 4, Direction.EAST, 4);

        // the broken colonnade round the courtyard
        for (int i = 0; i < 12; i++) {
            int along = -6 + (i % 4) * 4;
            int side = i / 4; // 0 west, 1 east, 2 north (front, split by the path)
            int x = side == 0 ? -7 : side == 1 ? 7 : along + (along >= 0 ? 2 : -2);
            int z = side == 2 ? -7 : along;
            if (side == 2 && Math.abs(x) <= 3) continue;
            boolean whole = b.random.nextInt(4) == 0;
            int top = whole ? 6 : 1 + b.random.nextInt(5);
            HuecoDetail.column(b, x, z, 0, top, 6, HuecoDetail.sekkisekiBricks());
            if (!whole && b.random.nextBoolean()) HuecoDetail.fallenDrum(b, x + 2, z, b.random.nextBoolean() ? Direction.EAST : Direction.SOUTH, 2 + b.random.nextInt(2));
        }

        // the half-buried domed chamber: an ellipsoid shell sunk to its waist, a ring at the ground line, a crown
        int cz = CHAMBER_Z;
        int f = CHAMBER_FLOOR;
        double rh = 6.0, rv = 7.0;
        b.columns(-7, cz - 7, 7, cz + 7, (x, z) -> {
            double dh = Math.hypot(x, z - cz);
            if (dh > rh + 0.5) return;
            b.foundation(x, z, x, z, f - 1, 6, sandstone);
            // a gold Negacion seal set in the floor under the crown
            b.set(x, f, z, dh < 0.5 ? HuecoDetail.negacionCrystal() : dh < 1.5 ? s(Blocks.CHISELED_QUARTZ_BLOCK) : white);
            for (int y = f + 1; y <= f + 8; y++) {
                double e = Math.hypot(dh / rh, (y - f) / rv);
                double ei = Math.hypot(dh / (rh - 1.2), (y - f) / (rv - 1.2));
                if (e > 1.0) {
                    if (y <= 0) b.set(x, y, z, sandstone); // the sand-filled skirt the dome sank into
                    else b.air(x, y, z, x, y, z);
                } else if (ei > 1.0) {
                    double n = b.noise(x, y, z);
                    boolean ribbed = HuecoDetail.nearAngle(HuecoDetail.angle(x, z - cz), 0, 45, 6);
                    b.set(x, y, z, y > 2 && n < 0.08 ? Builder.AIR : y == 1 ? trim : ribbed && y > 1 ? trim : n < 0.15 ? sandstone : white);
                } else {
                    b.set(x, y, z, Builder.AIR);
                }
            }
        });
        b.set(0, f + 7, cz, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.set(0, f + 8, cz, HuecoDetail.slab(false));
        // the doorway: a passage down through the front of the dome, quartz jambs and a lintel
        for (int z = cz - 7; z <= cz - 4; z++) {
            int fy = z <= cz - 6 ? 0 : z == cz - 5 ? -1 : f;
            b.fill(-1, fy, z, 1, fy, z, trim);
            b.air(-1, fy + 1, z, 1, 2, z);
            if (fy < 0) b.fill(-1, fy + 1, z, 1, fy + 1, z, HuecoDetail.stair(NORTH, false));
        }
        for (int x : new int[] {-2, 2}) b.pillar(x, cz - 7, 0, 3, s(Blocks.QUARTZ_PILLAR));
        b.fill(-2, 4, cz - 7, 2, 4, cz - 7, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.fill(-1, 3, cz - 7, 1, 3, cz - 7, HuecoDetail.stair(Direction.SOUTH, true));
        // inside: drifted sand, two soul lanterns, a broken pillar, the chest at the back
        b.columns(-3, cz - 3, 3, cz + 3, (x, z) -> {
            if (Math.hypot(x, z - cz) < 3.6 && b.chance(x, f + 1, z, 0.14)) b.set(x, f + 1, z, SiteBlocks.slab(sand.getBlock(), false));
        });
        b.set(-2, f + 1, cz + 2, HuecoDetail.soulLantern(false));
        b.set(2, f + 1, cz + 2, HuecoDetail.soulLantern(false));
        b.pillar(-3, cz, f + 1, f + 2, s(Blocks.QUARTZ_PILLAR));
        b.chest(0, f + 1, cz + 4, NORTH, "las_noches_outpost");
        // the garrison's trophies either side of the chest: two Adjuchas masks on their stands, looking at the door
        for (int sx : new int[] {-1, 1}) {
            String mask = OUTPOST_MASKS[(int) (b.noise(sx, f, cz) * OUTPOST_MASKS.length) % OUTPOST_MASKS.length];
            b.set(sx * 2, f + 1, cz + 4, Detail.mask(mask, NORTH, false));
        }

        // sand: drifts against the walls outside, in the courtyard corners, and over the chamber's flanks
        HuecoDetail.drift(b, -w - 6, -w - 6, w + 6, w + 6, 3, (x, z) -> {
            int m = Math.max(Math.abs(x), Math.abs(z));
            if (m <= w) return 0;
            if (z < -w && Math.abs(x) <= 2) return 0; // the way in
            return 1.0 - (m - w - 1) / 4.0;
        });
        HuecoDetail.drift(b, -in, -in, in, in, 2, (x, z) -> {
            int m = Math.max(Math.abs(x), Math.abs(z));
            if (Math.abs(x) <= 2 && z < CHAMBER_Z - 3) return 0;
            double dc = Math.hypot(x, z - CHAMBER_Z);
            if (dc < 7.5) return dc < 5.8 || Math.abs(x) <= 2 && z < CHAMBER_Z ? 0 : 0.7;
            return m >= in ? 0.9 : m >= in - 1 ? 0.4 : 0;
        });
        HuecoDetail.rubble(b, 0, 0, w + 5, 0.05, 1, white, sandstone);
        HuecoDetail.lilies(b, -w - 6, -w - 6, w + 6, w + 6, 0.03, 1);

        // two Adjuchas hold the courtyard
        b.guard(-4, 1, -4, Site.ADJUCHAS);
        b.guard(4, 1, -4, Site.ADJUCHAS);
        // and an Arrancar keeps the domed chamber, before the chest (added 2026-12-05, drawn last)
        b.guardHome(0, f + 1, cz + 2, Site.ARRANCAR, true, 0, f + 1, cz, Site.OUTPOST_RADIUS);
    }

    // ================================================================ Menos pit (Hueco Mundo caverns)

    /**
     * A tall cavern under the desert (room for Gillians) round a deep pit (Design/Structures.md): a ring of dead quartz
     * trees with glowing Menos Ember knots in their trunks, the pit's rim set with bone teeth and its walls seamed with
     * ember, a bed of bones and smouldering ember at its foot, four giant ribs rising out of the floor, rock fangs hanging
     * from the roof. The chest sits on a ledge framed by bone posts and an ember-lit niche, a ladder beside it. Dim and
     * orange: light enough to fight in, dark at the edges.
     */
    static void menosPit(Builder b) {
        BlockState rock = SiteBlocks.huecoRock();
        BlockState sand = HuecoDetail.sand();
        BlockState bone = s(Blocks.BONE_BLOCK);
        BlockState ember = HuecoDetail.ember();
        double rad = 18.0;
        int ch = Site.CAVERN_HEIGHT;

        // the cavern: a sandy floor under a jagged dome
        b.foundation(-18, -18, 18, 18, -1, 6, rock);
        b.columns(-18, -18, 18, 18, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > rad) return;
            int h = (int) (ch * Math.sqrt(1.0 - (d / rad) * (d / rad)) + b.noise(x, 99, z) * 2.0);
            double n = b.noise(x, 0, z);
            b.set(x, 0, z, n < 0.15 ? rock : n < 0.2 ? bone : sand);
            b.air(x, 1, z, x, h, z);
            // rock fangs hanging from the roof, away from the Gillians' heads
            if (d > 12.5 && b.chance(x, 98, z, 0.12)) {
                int len = 1 + (int) (b.noise(x, 97, z) * 4);
                b.fill(x, h - len + 1, z, x, h, z, rock);
            }
        });

        // the pit: rock walls seamed with ember, a floor of soul soil, bones and smouldering ember ten blocks down
        int depth = -10;
        b.columns(-6, -6, 6, 6, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > 6.0) return;
            if (d > 4.5) {
                // ember seams, and the grey Hierro ore the Menos' bones grow from
                for (int y = depth; y <= -1; y++) {
                    double n = b.noise(x, y + 70, z);
                    b.set(x, y, z, n < 0.05 ? ember : n < 0.13 ? HuecoDetail.hierroOre() : rock);
                }
            } else {
                b.set(x, depth - 1, z, rock);
                double n = b.noise(x, depth, z);
                b.set(x, depth, z, n < 0.08 ? ember : n < 0.38 ? bone : s(Blocks.SOUL_SOIL));
                b.air(x, depth + 1, z, x, 0, z);
                if (n >= 0.38 && n < 0.45) b.set(x, depth + 1, z, SiteBlocks.with(s(Blocks.BONE_BLOCK), "axis", "x"));
            }
        });

        // the rim: a lip of rock with bone teeth leaning in, gaps for the ladder and where the Gillians stand
        b.columns(-8, -8, 8, 8, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d < 5.6 || d > 7.4) return;
            double a = HuecoDetail.angle(x, z);
            boolean gap = Math.abs(a - 180) < 22 || Math.abs(a - 90) < 25 || Math.abs(a - 270) < 25;
            b.set(x, 0, z, rock);
            if (gap || !HuecoDetail.nearAngle(a, 10, 24, 5)) return;
            int h = 1 + (int) (b.noise(x, 1, z) * 3);
            b.fill(x, 1, z, x, h, z, bone);
        });

        // the ledge: a niche cut into the pit wall beside the ladder, a lip of rock, bone posts and lintel, an ember lamp
        b.fill(-8, -7, 0, -4, -2, 4, rock);
        b.air(-7, -5, 1, -4, -3, 3);
        b.fill(-7, -6, 1, -3, -6, 3, rock);
        b.pillar(-4, 4, -6, -3, bone);
        b.fill(-4, -2, 1, -4, -2, 4, SiteBlocks.with(s(Blocks.BONE_BLOCK), "axis", "z"));
        b.set(-8, -4, 2, ember);
        b.set(-3, -7, 2, HuecoDetail.stair(Direction.WEST, true));
        b.chest(-6, -5, 2, EAST, "menos_pit");
        for (int y = depth + 1; y <= 0; y++) b.set(-4, y, 0, SiteBlocks.ladder(EAST));
        // what the pit is for: a Gillian's cast-off mask propped up in the bone bed, staring up at the ladder
        b.set(2, depth + 1, 1, Detail.mask("gillian_mask", WEST, false));

        // four giant ribs curving up out of the floor and in towards the pit
        for (int i = 0; i < 4; i++) {
            double a = Math.toRadians(45 + i * 90 + (b.random.nextDouble() - 0.5) * 20);
            int r0 = 15 + b.random.nextInt(2);
            for (int k = 0; k <= 20; k++) {
                double t = k / 20.0;
                double r = r0 - 4 * Math.sin(t * Math.PI / 2) * Math.sin(t * Math.PI / 2);
                int y = (int) Math.round(10 * Math.sin(t * Math.PI / 2));
                int x = (int) Math.round(Math.cos(a) * r);
                int z = (int) Math.round(Math.sin(a) * r);
                b.set(x, Math.max(1, y), z, bone);
                if (k < 6) b.set(x, Math.max(1, y - 1), z, bone);
            }
        }

        // the ring of dead quartz trees, an ember knot glowing in each trunk
        int trees = 8;
        for (int i = 0; i < trees; i++) {
            double a = i * Math.PI * 2.0 / trees + (b.random.nextDouble() - 0.5) * 0.4;
            double r = 10.0 + b.random.nextDouble() * 2.0;
            int h = 5 + b.random.nextInt(4);
            int branches = 2 + b.random.nextInt(3);
            int[] dirs = new int[branches];
            for (int k = 0; k < branches; k++) dirs[k] = b.random.nextInt(4);
            int tx = (int) Math.round(Math.cos(a) * r);
            int tz = (int) Math.round(Math.sin(a) * r);
            Layouts.quartzTree(b, tx, tz, h, dirs);
            b.set(tx, 2 + (i % 2), tz, ember);
        }

        // ember glow seeping from the cavern wall: dim hidden lights round the edge so the floor is never pitch black
        for (int i = 0; i < MENOS_EDGE_LIGHTS; i++) {
            double a = i * Math.PI * 2 / MENOS_EDGE_LIGHTS;
            b.set((int) Math.round(Math.cos(a) * 15.5), 2, (int) Math.round(Math.sin(a) * 15.5), light(8));
        }

        // two Gillians stand guard on either side of the pit
        b.guard(0, 1, 8, Site.GILLIAN);
        b.guard(0, 1, -8, Site.GILLIAN);
    }

    // ================================================================ lost expedition camp

    private static final Rotation[] TURNS = {Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180, Rotation.COUNTERCLOCKWISE_90};

    /** Lost expedition camp: radius of the tent ring, half length and half width of a tent, the ridge height. */
    static final int CAMP_RING = 10;
    static final int TENT_HALF_LEN = 3;
    static final int TENT_HALF_W = 3;
    static final int TENT_RIDGE = 4;
    static final int TENT_LIGHT = 7;

    /**
     * A Gotei expedition that never came home: 3-5 torn white A-frame tents round a dead campfire, each sunk in the sand
     * and drifted full on its windward side; a ring of stones and log seats round the cold fire; the expedition chest and
     * a lectern under a torn awning; heaps of supply crates half swallowed by the dunes; the squad banner on a tall pole;
     * a skull in the sand and dead crystal trees at the edge. Half the time one survivor still waits there.
     */
    static void lostExpeditionCamp(Builder b) {
        BlockState sand = SiteBlocks.huecoSand();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        int n = 3 + b.random.nextInt(3);
        int[] order = {0, 1, 2, 3, 4, 5};
        for (int i = order.length - 1; i > 0; i--) {
            int j = b.random.nextInt(i + 1);
            int t = order[i];
            order[i] = order[j];
            order[j] = t;
        }
        // where the tents stand (drawn first, in the old order, so the grading below knows every plot)
        int[][] tents = new int[n][];
        for (int k = 0; k < n; k++) {
            int slot = order[k];
            double a = Math.toRadians(slot * 60 + 15);
            int sunk = b.random.nextInt(2);
            b.random.nextInt(4); // kept: the old layout drew a turn here
            tents[k] = new int[] {slot, (int) Math.round(CAMP_RING * Math.cos(a)), (int) Math.round(CAMP_RING * Math.sin(a)), sunk};
        }
        // on a slope the dunes above the camp are cut back in a sand slope, one block up per block out from the nearest
        // levelled plot (fire ring, awning, crates, tents), never a cliff of bare rock
        List<int[]> plots = new java.util.ArrayList<>();
        plots.add(new int[] {-5, -5, 5, 5});
        plots.add(new int[] {-2, 3, 2, 5});
        plots.add(new int[] {3, -2, 5, 0});
        plots.add(new int[] {-5, 0, -3, 2});
        for (int[] t : tents) plots.add(new int[] {t[1] - TENT_HALF_W - 1, t[2] - TENT_HALF_LEN - 1, t[1] + TENT_HALF_W + 1, t[2] + TENT_HALF_LEN + 1});
        HuecoDetail.gradeCuts(b, -14, -14, 14, 14, (x, z) -> {
            int best = Integer.MAX_VALUE;
            for (int[] p : plots) {
                int d = Math.max(Math.max(p[0] - x, x - p[2]), Math.max(p[1] - z, z - p[3]));
                best = Math.min(best, Math.max(0, d));
            }
            return best;
        });

        // the camp ground: the dunes cut back and filled to one level round the fire
        b.clearAbove(-5, -5, 5, 5, 1);
        b.foundation(-5, -5, 5, 5, 0, 5, sand);

        // tents round the fire, their doors facing it
        for (int[] t : tents) {
            double a = Math.toRadians(t[0] * 60 + 15);
            // the tent's -z door turned to face the fire: the quarter nearest to the inward direction
            int q = Math.floorMod((int) Math.round((Math.toDegrees(a) - 90) / 90.0), 4);
            tent(b.sub(t[1], -t[3], t[2], TURNS[q], 400 + t[0]));
        }

        // the dead campfire: a ring of stones, a cold fire, three log seats
        b.columns(-2, -2, 2, 2, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d >= 1.2 && d <= 1.9) b.set(x, 1, z, SiteBlocks.slab(Blocks.SMOOTH_SANDSTONE_SLAB, false));
            else if (d < 1.2) b.set(x, 0, z, s(Blocks.SOUL_SOIL));
        });
        b.set(0, 1, 0, SiteBlocks.with(s(Blocks.CAMPFIRE), "lit", "false"));
        b.fill(-1, 1, -4, 1, 1, -4, Detail.strippedPine(Direction.Axis.X));
        b.fill(3, 1, 1, 3, 1, 2, Detail.strippedPine(Direction.Axis.Z));
        b.set(-3, 1, -2, SiteBlocks.slab(Detail.pineSlab(), false));
        // the last tea: a cold kettle by the ring, a cup left on a seat
        b.set(2, 1, -2, Detail.kettle(WEST));
        b.set(3, 2, 2, Detail.teaCup());

        // the awning over the chest: four poles, a torn canvas roof, the chest and a lectern under it
        b.foundation(-2, 3, 2, 5, 0, 5, sand);
        b.clearAbove(-2, 3, 2, 5, 1);
        for (int x : new int[] {-2, 2})
            for (int z : new int[] {3, 5}) b.pillar(x, z, 1, z == 5 ? 3 : 2, Detail.pineFence());
        b.columns(-2, 3, 2, 5, (x, z) -> {
            if (b.noise(Math.floorDiv(x + 8, 2), 70, z) < 0.25) return; // torn
            b.set(x, z == 5 ? 4 : 3, z, z == 4 ? SiteBlocks.whiteWool() : SiteBlocks.mc("white_carpet"));
        });
        b.fill(-2, 4, 5, 2, 4, 5, SiteBlocks.whiteWool());
        b.chest(-1, 1, 4, NORTH, "lost_expedition");
        b.set(1, 1, 4, SiteBlocks.with(s(Blocks.LECTERN), "facing", "north"));
        b.set(-1, 1, 5, s(Blocks.BARREL));
        b.set(-1, 2, 5, Detail.spiritLantern()); // the expedition's lantern, still burning
        b.set(1, 1, 5, SiteBlocks.with(Detail.pineTrapdoor().defaultBlockState(), "half", "bottom"));

        // the banner of the expedition: the Fourth Division's banner (the relief squad) planted by a tall pole, and
        // beside it an empty sword rack: someone's Zanpakuto did not come back
        b.foundation(-4, -4, -4, -4, 0, 5, sandstone);
        b.pillar(-4, -4, 1, 5, Detail.strippedPine(Direction.Axis.Y));
        b.set(-4, 1, -5, Detail.divisionBanner(NORTH, 4));
        b.set(-3, 1, -4, Detail.swordStand(NORTH, false));

        // supply crates, half swallowed by the dunes
        crates(b, 4, -1, 3);
        crates(b, -4, 1, 2);

        // sand: on a slope the levelled camp falls away to lower ground in a dune, never a cliff; then dunes over the
        // camp's edge, heaped against the crates, kept off the fire ring and the awning
        HuecoDetail.apron(b, 0, 0, CAMP_RING, 14, 0);
        HuecoDetail.drift(b, -14, -14, 14, 14, 3, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d > 14 || d < 4.5 || (z >= 2 && z <= 6 && Math.abs(x) <= 4)) return 0;
            BlockState top = b.get(x, b.surface(x, z), z);
            if (!top.is(sand.getBlock()) && !top.is(sandstone.getBlock()) && !top.is(Blocks.SAND)) return 0; // not on canvas or crates
            double dune = b.noise(Math.floorDiv(x + 40, 5), 71, Math.floorDiv(z + 40, 5));
            return Math.max(0, dune - 0.35) * Math.min(1.0, (d - 4.5) / 4.0);
        });

        // the dead: a skull in the sand; crystal trees at the edge of the camp
        b.random.nextInt(2); // kept: the old layout drew a side here
        if (b.columnHere(2, -5)) b.setIfOpen(2, b.surface(2, -5) + 1, -5, SiteBlocks.with(s(Blocks.SKELETON_SKULL), "rotation", "5"));
        int gap = b.random.nextInt(6);
        for (int i = 0; i < 2; i++) {
            double a = Math.toRadians(45 + 60 * ((gap + 3 * i) % 6));
            int h = 4 + b.random.nextInt(3);
            HuecoDetail.deadTreeOnGround(b, (int) Math.round(12 * Math.cos(a)), (int) Math.round(12 * Math.sin(a)), h, 90 + i * 20);
        }
        // Moon Lilies opening on the open sand round the camp
        HuecoDetail.lilies(b, -14, -14, 14, 14, 0.035, 3);

        boolean survivor = b.random.nextDouble() < SURVIVOR_CHANCE;
        if (survivor) b.resident(1, 1, -2, SURVIVOR, SOUTH, 8);
    }

    /** A heap of supply crates at (x, z): barrels and plank crates two high, a lid knocked off, sand piled round it. */
    private static void crates(Builder b, int x, int z, int size) {
        BlockState sand = SiteBlocks.huecoSand();
        b.foundation(x - 1, z - 1, x + 1, z + 1, 0, 5, sand);
        b.clearAbove(x - 1, z - 1, x + 1, z + 1, 1);
        int[][] spots = {{0, 0}, {1, 0}, {0, 1}, {-1, 0}, {1, 1}};
        for (int i = 0; i < Math.min(size + 1, spots.length); i++) {
            int cx = x + spots[i][0], cz = z + spots[i][1];
            boolean barrel = b.chance(cx, 61, cz, 0.45);
            b.set(cx, 1, cz, barrel ? s(Blocks.BARREL) : Detail.pinePlanks());
            if (i == 0) b.set(cx, 2, cz, Detail.pinePlanks());
            if (i == 0 && size > 2) b.set(cx, 3, cz, SiteBlocks.with(Detail.pineTrapdoor().defaultBlockState(), "half", "bottom"));
        }
        // the sand heaped against the low side
        for (int[] p : new int[][] {{-1, -1}, {0, -1}, {1, -1}, {-1, 1}}) b.setIfOpen(x + p[0], 1, z + p[1], SiteBlocks.slab(Blocks.SANDSTONE_SLAB, false));
    }

    /**
     * A torn A-frame tent of white canvas, its door at -z: a ridge pole on two end poles, canvas in steps down to the
     * sand, holes torn in whole patches, the back end slumped, the inside half filled with drifted sand, a bedroll.
     */
    private static void tent(Builder b) {
        BlockState canvas = SiteBlocks.whiteWool();
        BlockState sand = SiteBlocks.huecoSand();
        int l = TENT_HALF_LEN, w = TENT_HALF_W;
        b.clearAbove(-w - 1, -l - 1, w + 1, l + 1, 1);
        b.foundation(-w - 1, -l - 1, w + 1, l + 1, 0, 6, sand);
        b.air(-w, 1, -l, w, TENT_RIDGE, l);
        boolean slumped = b.chance(0, 80, 0, 0.5);
        // the ridge pole along z, on two posts
        for (int z = -l; z <= l; z++) {
            int top = TENT_RIDGE - (slumped && z == l ? 1 : 0);
            b.set(0, top, z, Detail.strippedPine(Direction.Axis.Z));
        }
        b.set(0, TENT_RIDGE - 1, 0, light(TENT_LIGHT)); // the last glow of a spirit lamp: the inside is never pitch dark
        b.pillar(0, -l, 1, TENT_RIDGE - 1, Detail.pineFence());
        if (!slumped) b.pillar(0, l, 1, TENT_RIDGE - 1, Detail.pineFence());
        // the canvas: down each side in steps, the door end open, torn in patches
        for (int z = -l; z <= l; z++)
            for (int x = -w; x <= w; x++) {
                if (x == 0) continue;
                int y = TENT_RIDGE - Math.abs(x); // the outermost row lies on the sand as a pegged skirt
                if (slumped && z >= l - 1) y = Math.max(1, y - 1);
                if (b.noise(Math.floorDiv(x + 9, 2), 81, Math.floorDiv(z + 9, 2)) < 0.22) continue; // torn
                b.set(x, y, z, Math.abs(x) == w ? SiteBlocks.mc("white_carpet") : canvas);
            }
        // the back wall, the open door front
        for (int x = -w + 1; x <= w - 1; x++)
            for (int y = 1; y < TENT_RIDGE - Math.abs(x); y++) if (!b.chance(x, y, l, 0.3)) b.set(x, y, l, canvas);
        // drifted sand inside, deepest at the back; a bedroll and a pack at the front
        for (int z = -l + 1; z <= l - 1; z++)
            for (int x = -w + 1; x <= w - 1; x++) {
                int depth = (int) Math.round((z + l) / (2.0 * l) * 2.2 + b.noise(x, 82, z) * 0.8 - 0.6);
                for (int y = 1; y <= Math.min(depth, TENT_RIDGE - 1 - Math.abs(x)); y++) b.set(x, y, z, sand);
            }
        // a sleeping mat, and in half the tents an empty sword rack beside it
        b.set(-1, 1, -l + 1, Detail.meditationMat());
        b.set(-1, 1, -l + 2, Detail.meditationMat());
        if (b.chance(0, 83, 0, 0.5)) b.set(1, 1, -l + 1, Detail.swordStand(WEST, false));
        // sand drifted up the windward (+x) side and round the back
        for (int z = -l - 1; z <= l + 1; z++) {
            b.setIfOpen(w + 1, 1, z, sand);
            if (b.chance(w + 1, 2, z, 0.5)) b.setIfOpen(w + 1, 2, z, SiteBlocks.slab(Blocks.SANDSTONE_SLAB, false));
        }
        for (int x = -w; x <= w; x++) b.setIfOpen(x, 1, l + 1, sand);
    }
}
