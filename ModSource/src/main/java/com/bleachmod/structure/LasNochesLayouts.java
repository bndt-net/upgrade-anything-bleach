package com.bleachmod.structure;

import static com.bleachmod.structure.OverworldLayouts.line;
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
 * Las Noches (Design/Factions.md, "Las Noches"): the white fortress of the Espada in the Hueco Mundo desert. A square
 * curtain wall with its main gate on the north (-z) and broken pillars half-buried in the sand outside; the great dome
 * in the middle, its ceiling painted as a false blue sky; four Espada halls in the corners joined to the dome by
 * pillared corridors; the throne room with its stepped dais south of the dome. Never turned. Built as {@link #PARTS},
 * one piece each, all within 8 chunks of the start (Research/ResearchLibrary.md). Local y 0 is the levelled floor.
 */
final class LasNochesLayouts {
    private LasNochesLayouts() {
    }

    /** Outer face of the curtain wall (it is three blocks thick). */
    static final int WALL = 100;
    static final int WALL_H = 18;
    /** The dome: horizontal radius and height of its outer face (Factions.md: about 40 across the radius, 28 high). */
    static final int DOME_R = 46;
    static final int DOME_H = 42;
    /** Ribs on the dome: how many meridians, and the course height of the sandstone rings between them. */
    static final int DOME_RIBS = 16;
    static final int DOME_RING = 7;
    /** The spire rising out of the dome's crown: radius of its drum and the top of its needle. */
    static final int SPIRE_R = 6;
    static final int SPIRE_TOP = 70;
    /** The round corner towers of the curtain wall: radius and height. */
    static final int CORNER_R = 8;
    static final int CORNER_H = 38;
    /** Pilasters on the outer face of the curtain wall: one every this many blocks. */
    static final int PILASTER_STEP = 10;
    /** Hall centres at (+-HALL_AT, +-HALL_AT). */
    static final int HALL_AT = 66;
    /** Half width of an Espada hall, walls included (two thick): 43 blocks clear inside. Starrk's is one wider. */
    static final int HALL = 23;
    static final int GRAND = 24;
    /** Radius the Espada keep round their spawn point (Design/Expansion.md brief: 20). */
    static final int ESPADA_HOME = 20;
    /** Centre of the throne room, south of the dome. */
    static final int THRONE_Z = 70;
    /** Half width of a corridor, walls included: 11 clear inside, 13 high: built for things far bigger than a man. */
    static final int CORRIDOR = 6;
    static final int CORRIDOR_H = 13;

    static final List<Site.Part> PARTS = List.of(
            new Site.Part(-130, -26, -130, 130, 48, 130), // 0 grounds: levelling, curtain wall, gate, outer pillars
            new Site.Part(-74, -2, -99, 74, 18, 49), // 1 corridors
            new Site.Part(-48, -3, -48, 48, 72, 48), // 2 the dome and its spire
            new Site.Part(-92, -4, -92, -40, 26, -40), // 3 Grimmjow (6), north-west
            new Site.Part(40, -4, -92, 92, 26, -40), // 4 Nnoitra (5), north-east
            new Site.Part(-92, -4, 40, -40, 64, 92), // 5 Ulquiorra (4), south-west tower
            new Site.Part(40, -4, 40, 92, 30, 92), // 6 Starrk (1), south-east
            new Site.Part(-20, -14, 44, 20, 48, 96)); // 7 throne room and the vault under it

    static final List<String> ARRANCAR = List.of("bleachmod:arrancar");

    static void build(Builder b, int part) {
        switch (part) {
            case 0 -> grounds(b);
            case 1 -> corridors(b);
            case 2 -> dome(b);
            case 3 -> grimmjow(b.sub(-HALL_AT, 0, -HALL_AT, Rotation.CLOCKWISE_180, 6));
            case 4 -> nnoitra(b.sub(HALL_AT, 0, -HALL_AT, Rotation.CLOCKWISE_180, 5));
            case 5 -> ulquiorra(b.sub(-HALL_AT, 0, HALL_AT, Rotation.NONE, 4));
            case 6 -> starrk(b.sub(HALL_AT, 0, HALL_AT, Rotation.NONE, 1));
            case 7 -> throneRoom(b.sub(0, 0, THRONE_Z, Rotation.NONE, 7));
            default -> {
            }
        }
    }

    private static BlockState light(int level) {
        return SiteBlocks.with(s(Blocks.LIGHT), "level", Integer.toString(level));
    }

    // ================================================================ grounds

    /** The levelled sand inside the wall, the curtain wall with corner bastions, the main gate and the ruins outside. */
    private static void grounds(Builder b) {
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState sand = SiteBlocks.huecoSand();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        int in = WALL - 3;

        b.clearAbove(-WALL - 5, -WALL - 5, WALL + 5, WALL + 5, 1);
        b.foundation(-WALL - 5, -WALL - 5, WALL + 5, WALL + 5, -1, 24, sandstone);
        b.columns(-in, -in, in, in, (x, z) -> b.set(x, 0, z, pick(b, x, 0, z, 0.08, sandstone, 0, sand, sand)));

        // the curtain wall: white faces, a sandstone band, a crenellated top
        int[][] strips = {{-WALL, -WALL, WALL, -in - 1}, {-WALL, in + 1, WALL, WALL}, {-WALL, -in, -in - 1, in}, {in + 1, -in, WALL, in}};
        for (int[] st : strips) {
            b.fill(st[0], 0, st[1], st[2], WALL_H, st[3], white);
            b.fill(st[0], 6, st[1], st[2], 6, st[3], sandstone);
            b.columns(st[0], st[1], st[2], st[3], (x, z) -> {
                boolean outer = Math.max(Math.abs(x), Math.abs(z)) == WALL;
                if (outer && Math.floorMod(x + z, 4) < 2) b.set(x, WALL_H + 1, z, white);
            });
        }
        // weathering: cracks and sand-scoured patches on the outer face
        b.columns(-WALL, -WALL, WALL, WALL, (x, z) -> {
            if (Math.max(Math.abs(x), Math.abs(z)) != WALL) return;
            for (int y = 1; y <= WALL_H; y++) if (b.chance(x, y, z, 0.07)) b.set(x, y, z, sandstone);
        });

        // pilasters down the outer face, each one block proud with a stair cap, and a corbelled cornice under the
        // crenellations (the gate and the corner towers cover their own stretches)
        BlockState trim = HuecoDetail.trim();
        HuecoDetail.ring(-WALL, -WALL, WALL, WALL, 1, (x, z, out) -> {
            int along = out.getAxis() == Direction.Axis.Z ? x : z;
            if (Math.abs(along) > WALL - CORNER_R) return;
            if (out == NORTH && Math.abs(x) <= 14) return;
            b.set(x, WALL_H, z, HuecoDetail.stair(out.getOpposite(), true));
            if (Math.floorMod(along, PILASTER_STEP) == 0) {
                b.fill(x, 0, z, x, WALL_H - 1, z, trim);
                b.set(x, 6, z, sandstone);
            }
        });

        // round corner towers: banded drums rising well over the wall, a corbelled ring and merlons, slit windows
        for (int cx : new int[] {-WALL + 1, WALL - 1})
            for (int cz : new int[] {-WALL + 1, WALL - 1}) {
                HuecoDetail.drum(b, cx, cz, CORNER_R, 0, CORNER_H, white, sandstone, 7);
                HuecoDetail.drum(b, cx, cz, CORNER_R - 2, CORNER_H, CORNER_H, sandstone, sandstone, 0);
                HuecoDetail.annulus(b, cx, cz, CORNER_R + 0.01, CORNER_R + 1.0, (x, z) -> {
                    Direction out = Math.abs(x - cx) >= Math.abs(z - cz) ? (x > cx ? EAST : WEST) : (z > cz ? SOUTH : NORTH);
                    b.set(x, CORNER_H - 1, z, HuecoDetail.stair(out.getOpposite(), true));
                    b.set(x, CORNER_H, z, white);
                    if (Math.floorMod(x + z, 2) == 0) b.set(x, CORNER_H + 1, z, white);
                });
                for (int y = 10; y < CORNER_H - 4; y += 7)
                    for (Direction d : new Direction[] {NORTH, SOUTH, EAST, WEST})
                        b.fill(cx + d.getStepX() * CORNER_R, y, cz + d.getStepZ() * CORNER_R, cx + d.getStepX() * CORNER_R, y + 3,
                                cz + d.getStepZ() * CORNER_R, HuecoDetail.slit());
                b.set(cx, CORNER_H + 1, cz, s(Blocks.CHISELED_QUARTZ_BLOCK));
                b.set(cx, CORNER_H + 2, cz, HuecoDetail.negacionLamp());
            }

        // the main gate in the north wall: two tall gate towers with a setback crown, a deep opening, a heavy lintel
        int gateTop = WALL_H + 14;
        for (int sx : new int[] {-1, 1}) {
            b.fill(sx * 7, 0, -WALL - 4, sx * 13, gateTop - 5, -in + 2, white);
            b.fill(sx * 8, gateTop - 4, -WALL - 3, sx * 12, gateTop, -in + 1, white);
            for (int y = 6; y < gateTop - 5; y += 7) b.fill(sx * 7, y, -WALL - 4, sx * 13, y, -in + 2, sandstone);
            HuecoDetail.cornice(b, Math.min(sx * 8, sx * 12), -WALL - 3, Math.max(sx * 8, sx * 12), -in + 1, gateTop - 5, false);
            HuecoDetail.merlons(b, Math.min(sx * 8, sx * 12), -WALL - 3, Math.max(sx * 8, sx * 12), -in + 1, 0, gateTop + 1, white);
            b.fill(sx * 10, 8, -WALL - 4, sx * 10, gateTop - 8, -WALL - 4, HuecoDetail.slit());
            for (int y = 2; y <= 7; y += 5) b.set(sx * 10, y, -WALL - 5, HuecoDetail.negacionLamp());
        }
        b.air(-6, 1, -WALL - 4, 6, 13, -in);
        b.fill(-6, 14, -WALL - 4, 6, 17, -in + 2, white);
        b.fill(-6, 14, -WALL - 4, 6, 14, -WALL - 4, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.fill(-6, 18, -WALL - 4, 6, 18, -in + 2, HuecoDetail.slab(false));
        b.columns(-6, -WALL - 4, 6, -in, (x, z) -> b.set(x, 0, z, pick(b, x, 0, z, 0.5, sand, 0, white, white)));
        for (int x = -6; x <= 6; x++) if (b.chance(x, 1, -WALL - 3, 0.35)) b.set(x, 1, -WALL - 3, sand);

        // sand drifted against the outside of the wall
        int drift = 6;
        b.columns(-WALL - drift, -WALL - drift, WALL + drift, WALL + drift, (x, z) -> {
            int m = Math.max(Math.abs(x), Math.abs(z));
            if (m <= WALL || !b.columnHere(x, z)) return;
            if (z < -WALL && Math.abs(x) <= 6) return; // the way to the gate stays clear
            int top = (int) Math.round(drift - (m - WALL) - 0.5 + b.noise(x, 0, z) * 1.5);
            for (int y = b.surface(x, z) + 1; y <= top; y++) if (b.inChunk(x, y, z)) b.setIfOpen(x, y, z, sand);
        });

        // broken pillars half-buried in the sand outside the wall
        for (int side = 0; side < 4; side++) {
            for (int i = -4; i <= 4; i++) {
                int along = i * 24 + b.random.nextInt(9) - 4;
                int out = 110 + b.random.nextInt(14);
                int h = 4 + b.random.nextInt(10);
                boolean fallen = b.random.nextInt(3) == 0;
                int px = switch (side) {
                    case 0, 1 -> along;
                    case 2 -> -out;
                    default -> out;
                };
                int pz = switch (side) {
                    case 0 -> -out;
                    case 1 -> out;
                    default -> along;
                };
                if (side == 0 && Math.abs(px) < 16) continue; // keep the approach to the gate open
                buriedPillar(b, px, pz, h, fallen, white, sand);
            }
        }

        // two Arrancar keep the gate
        b.guard(-3, 1, -in + 1, ARRANCAR);
        b.guard(3, 1, -in + 1, ARRANCAR);
    }

    /** A 3 by 3 white pillar sunk into its own sand mound, broken off unevenly; sometimes a fallen drum beside it. */
    private static void buriedPillar(Builder b, int px, int pz, int h, boolean fallen, BlockState white, BlockState sand) {
        b.columns(px - 5, pz - 5, px + 5, pz + 5, (x, z) -> {
            if (!b.columnHere(x, z)) return;
            double d = Math.hypot(x - px, z - pz);
            if (d > 5.0) return;
            int g = b.surface(x, z);
            int layers = (int) Math.round(3.5 - d * 0.7 + b.noise(x, 7, z));
            for (int y = g + 1; y <= g + layers; y++) if (b.inChunk(x, y, z)) b.setIfOpen(x, y, z, sand);
        });
        b.columns(px - 1, pz - 1, px + 1, pz + 1, (x, z) -> {
            if (!b.columnHere(x, z)) return;
            int g = b.surface(x, z);
            int top = g + h - (int) Math.round(b.noise(x, h, z) * 4);
            for (int y = g - 3; y <= top; y++) b.set(x, y, z, Math.floorMod(y, 6) == 0 ? SiteBlocks.huecoSandstone() : white);
        });
        if (!fallen) return;
        for (int k = 3; k <= 6; k++) {
            int x = px + k;
            if (!b.columnHere(x, pz)) continue;
            int g = b.surface(x, pz);
            b.set(x, g + 1, pz, log(Blocks.QUARTZ_PILLAR, Direction.Axis.X));
        }
    }

    // ================================================================ corridors

    /** A straight corridor along its centre line, axis aligned. */
    private record Run(int x1, int z1, int x2, int z2) {
        boolean alongX() {
            return z1 == z2;
        }

        int ax() {
            return Math.min(x1, x2) - (alongX() ? 0 : CORRIDOR);
        }

        int bx() {
            return Math.max(x1, x2) + (alongX() ? 0 : CORRIDOR);
        }

        int az() {
            return Math.min(z1, z2) - (alongX() ? CORRIDOR : 0);
        }

        int bz() {
            return Math.max(z1, z2) + (alongX() ? CORRIDOR : 0);
        }

        /** Is (x, z) in the corridor's clear inside, widened by {@code pad}? */
        boolean inside(int x, int z, int pad) {
            return x >= ax() + (alongX() ? 0 : 1) - pad && x <= bx() - (alongX() ? 0 : 1) + pad && z >= az() + (alongX() ? 1 : 0) - pad
                    && z <= bz() - (alongX() ? 1 : 0) + pad;
        }
    }

    private static final Run[] RUNS = {
            new Run(0, -WALL + 3, 0, -36), // gate avenue, from the gate to the dome
            new Run(36, 0, HALL_AT, 0), // east arm
            new Run(-HALL_AT, 0, -36, 0), // west arm
            new Run(HALL_AT, -45, HALL_AT, 45), // east gallery: Nnoitra to Starrk
            new Run(-HALL_AT, -45, -HALL_AT, 45), // west gallery: Grimmjow to Ulquiorra
            new Run(0, 36, 0, THRONE_Z - 23)}; // to the throne room

    /** White corridors: shells first, then every inside cleared (so the junctions open), then floors, pillars, lights. */
    private static void corridors(Builder b) {
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        BlockState sand = SiteBlocks.huecoSand();
        BlockState pillar = s(Blocks.QUARTZ_PILLAR);
        for (Run r : RUNS) {
            b.fill(r.ax(), 0, r.az(), r.bx(), CORRIDOR_H + 1, r.bz(), white);
            b.fill(r.ax(), 4, r.az(), r.bx(), 4, r.bz(), HuecoDetail.sekkisekiBricks());
            b.fill(r.ax(), CORRIDOR_H - 2, r.az(), r.bx(), CORRIDOR_H - 2, r.bz(), sandstone);
            b.fill(r.ax(), CORRIDOR_H + 2, r.az(), r.bx(), CORRIDOR_H + 2, r.bz(), SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
            // a raised clerestory ridge down the middle of the roof and a corbelled cornice along both sides
            int p = r.alongX() ? 0 : 2;
            int q = r.alongX() ? 2 : 0;
            b.fill(r.ax() + p, CORRIDOR_H + 2, r.az() + q, r.bx() - p, CORRIDOR_H + 3, r.bz() - q, white);
            b.fill(r.ax() + p, CORRIDOR_H + 4, r.az() + q, r.bx() - p, CORRIDOR_H + 4, r.bz() - q, SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
            if (r.alongX()) {
                b.fill(r.ax(), CORRIDOR_H + 1, r.az() - 1, r.bx(), CORRIDOR_H + 1, r.az() - 1, HuecoDetail.stair(SOUTH, true));
                b.fill(r.ax(), CORRIDOR_H + 1, r.bz() + 1, r.bx(), CORRIDOR_H + 1, r.bz() + 1, HuecoDetail.stair(NORTH, true));
            } else {
                b.fill(r.ax() - 1, CORRIDOR_H + 1, r.az(), r.ax() - 1, CORRIDOR_H + 1, r.bz(), HuecoDetail.stair(EAST, true));
                b.fill(r.bx() + 1, CORRIDOR_H + 1, r.az(), r.bx() + 1, CORRIDOR_H + 1, r.bz(), HuecoDetail.stair(WEST, true));
            }
        }
        for (Run r : RUNS) {
            int p = r.alongX() ? 0 : 1;
            int q = r.alongX() ? 1 : 0;
            b.air(r.ax() + p, 1, r.az() + q, r.bx() - p, CORRIDOR_H, r.bz() - q);
            b.columns(r.ax() + p, r.az() + q, r.bx() - p, r.bz() - q,
                    (x, z) -> b.set(x, 0, z, pick(b, x, 0, z, 0.18, sand, 0.1, sandstone, white)));
        }
        for (Run r : RUNS) {
            int from = r.alongX() ? Math.min(r.x1(), r.x2()) : Math.min(r.z1(), r.z2());
            int to = r.alongX() ? Math.max(r.x1(), r.x2()) : Math.max(r.z1(), r.z2());
            for (int t = from + 3; t <= to - 3; t += 6) {
                // engaged pillars on both walls with chiseled bases and capitals, left out where another corridor joins
                boolean arch = true;
                for (int side : new int[] {-(CORRIDOR - 1), CORRIDOR - 1}) {
                    int x = r.alongX() ? t : r.x1() + side;
                    int z = r.alongX() ? r.z1() + side : t;
                    if (joins(r, x, z)) {
                        arch = false;
                        continue;
                    }
                    b.set(x, 1, z, HuecoDetail.sekkisekiBricks());
                    b.pillar(x, z, 2, CORRIDOR_H - 2, pillar);
                    b.set(x, CORRIDOR_H - 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
                }
                // a transverse rib across the vault from capital to capital, haunched with upside-down stairs
                if (arch) {
                    int w = CORRIDOR - 2;
                    if (r.alongX()) {
                        b.fill(t, CORRIDOR_H, r.z1() - w, t, CORRIDOR_H, r.z1() + w, HuecoDetail.trim());
                        b.set(t, CORRIDOR_H - 1, r.z1() - w, HuecoDetail.stair(NORTH, true));
                        b.set(t, CORRIDOR_H - 1, r.z1() + w, HuecoDetail.stair(SOUTH, true));
                    } else {
                        b.fill(r.x1() - w, CORRIDOR_H, t, r.x1() + w, CORRIDOR_H, t, HuecoDetail.trim());
                        b.set(r.x1() - w, CORRIDOR_H - 1, t, HuecoDetail.stair(WEST, true));
                        b.set(r.x1() + w, CORRIDOR_H - 1, t, HuecoDetail.stair(EAST, true));
                    }
                }
                // a Negacion lamp set in the ceiling between each pair
                int lx = r.alongX() ? t + 3 : r.x1();
                int lz = r.alongX() ? r.z1() : t + 3;
                if (lx <= Math.max(r.x1(), r.x2()) && lz <= Math.max(r.z1(), r.z2())) b.set(lx, CORRIDOR_H + 1, lz, HuecoDetail.negacionLamp());
            }
        }

        // 2-4 Arrancar on patrol (with the two at the gate, 4-6 in all)
        int n = 2 + b.random.nextInt(3);
        int[][] spots = {{0, -70}, {HALL_AT, -22}, {-HALL_AT, 22}, {50, 0}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], ARRANCAR, i < n);
    }

    private static boolean joins(Run self, int x, int z) {
        for (Run o : RUNS) if (o != self && o.inside(x, z, 1)) return true;
        return false;
    }

    // ================================================================ the dome

    /**
     * The great dome: a two-block white shell over sand, and inside it a ceiling painted as a blue sky with white
     * clouds, lit by invisible light blocks (in canon it is always day under the dome). Doors on the four sides meet the
     * corridors and the gate avenue. Inside: paths, a ring of white columns, dead quartz trees round a raised plaza.
     */
    private static void dome(Builder b) {
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState sand = SiteBlocks.huecoSand();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        BlockState sky = SiteBlocks.mc("light_blue_concrete");
        BlockState cloud = SiteBlocks.mc("white_concrete");
        BlockState lamp = light(15);
        int R = DOME_R;
        int H = DOME_H;
        b.columns(-R, -R, R, R, (x, z) -> {
            double h2 = x * x + z * z;
            for (int y = 0; y <= H; y++) {
                double eo = h2 / (R * R) + (double) (y * y) / (H * H);
                if (eo > 1.0) break;
                if (y == 0) {
                    b.set(x, 0, z, pick(b, x, 0, z, 0.1, sandstone, 0, sand, sand));
                    continue;
                }
                double ei = h2 / ((R - 2) * (R - 2)) + (double) (y * y) / ((H - 2) * (H - 2));
                double ep = h2 / ((R - 3) * (R - 3)) + (double) (y * y) / ((H - 3) * (H - 3));
                if (ei > 1.0) {
                    b.set(x, y, z, white);
                } else if (ep > 1.0) {
                    b.set(x, y, z, cloudy(b, x, y, z) ? cloud : sky);
                } else if (ep > 0.86 && y >= 6 && Math.floorMod(x, 6) == 0 && Math.floorMod(z, 6) == 0) {
                    b.set(x, y, z, lamp); // hidden under the painted sky
                } else {
                    b.set(x, y, z, Builder.AIR);
                }
            }
            // more hidden lights low over the floor so the sand is bright as day
            if (Math.floorMod(x, 8) == 4 && Math.floorMod(z, 8) == 4 && h2 < (R - 4) * (R - 4)) b.set(x, 5, z, lamp);
        });

        // the outside: meridian ribs standing proud of the shell, sandstone rings between them, a plinth at the foot
        BlockState trim = HuecoDetail.trim();
        double ro = R + 1.0, ho = H + 1.0;
        b.columns(-R - 1, -R - 1, R + 1, R + 1, (x, z) -> {
            double h2 = x * x + z * z;
            double dh = Math.sqrt(h2);
            if (dh < 2 || dh > ro + 0.5) return;
            boolean rib = HuecoDetail.nearAngle(HuecoDetail.angle(x, z), 360.0 / DOME_RIBS / 2, 360.0 / DOME_RIBS,
                    Math.toDegrees(0.55 / dh));
            for (int y = 1; y <= H + 1; y++) {
                double eo = h2 / (R * R) + (double) (y * y) / (H * H);
                double er = h2 / (ro * ro) + (y * y) / (ho * ho);
                if (eo <= 1.0) {
                    // the shell's outer skin: a sandstone ring every few courses
                    double ei = h2 / ((R - 1) * (R - 1)) + (double) (y * y) / ((H - 1) * (H - 1));
                    if (ei > 1.0 && y % DOME_RING == 0) b.set(x, y, z, sandstone);
                } else if (er <= 1.0 && rib) {
                    b.set(x, y, z, trim);
                }
            }
        });
        HuecoDetail.annulus(b, 0, 0, R + 0.01, R + 1.2, (x, z) -> {
            Direction out = Math.abs(x) >= Math.abs(z) ? (x > 0 ? EAST : WEST) : (z > 0 ? SOUTH : NORTH);
            b.set(x, 1, z, sandstone);
            b.set(x, 2, z, HuecoDetail.stair(out.getOpposite(), false));
        });

        // the spire out of the crown: a banded drum, a corbelled gallery, a narrower lantern stage and a needle
        int base = H - 2;
        int gallery = base + 12;
        HuecoDetail.drum(b, 0, 0, SPIRE_R, base, gallery, white, sandstone, 6);
        HuecoDetail.annulus(b, 0, 0, SPIRE_R + 0.01, SPIRE_R + 1.2, (x, z) -> {
            Direction out = Math.abs(x) >= Math.abs(z) ? (x > 0 ? EAST : WEST) : (z > 0 ? SOUTH : NORTH);
            b.set(x, gallery, z, HuecoDetail.stair(out.getOpposite(), true));
            b.set(x, gallery + 1, z, white);
            if (Math.floorMod(x + z, 2) == 0) b.set(x, gallery + 2, z, white);
        });
        HuecoDetail.drum(b, 0, 0, SPIRE_R - 2.5, gallery + 1, SPIRE_TOP - 8, trim, white, 0);
        for (Direction d : new Direction[] {NORTH, SOUTH, EAST, WEST}) {
            b.fill(d.getStepX() * SPIRE_R, base + 3, d.getStepZ() * SPIRE_R, d.getStepX() * SPIRE_R, gallery - 3, d.getStepZ() * SPIRE_R,
                    HuecoDetail.slit());
            b.fill(d.getStepX() * (SPIRE_R - 3), gallery + 3, d.getStepZ() * (SPIRE_R - 3), d.getStepX() * (SPIRE_R - 3), SPIRE_TOP - 10,
                    d.getStepZ() * (SPIRE_R - 3), HuecoDetail.slit());
        }
        HuecoDetail.drum(b, 0, 0, 1.6, SPIRE_TOP - 7, SPIRE_TOP - 3, white, white, 0);
        b.pillar(0, 0, SPIRE_TOP - 2, SPIRE_TOP, s(Blocks.QUARTZ_PILLAR));
        b.set(0, SPIRE_TOP - 4, 0, HuecoDetail.ember());

        // doors on the four sides: corridors meet the dome here, as wide and tall as the corridors
        int dw = CORRIDOR - 1;
        b.air(-dw, 1, -R - 2, dw, CORRIDOR_H, -R + 5);
        b.air(-dw, 1, R - 5, dw, CORRIDOR_H, R + 2);
        b.air(R - 5, 1, -dw, R + 2, CORRIDOR_H, dw);
        b.air(-R - 2, 1, -dw, -R + 5, CORRIDOR_H, dw);
        for (int k = -1; k <= 1; k += 2) {
            b.pillar(CORRIDOR * k, -R + 3, 1, CORRIDOR_H + 1, s(Blocks.QUARTZ_PILLAR));
            b.pillar(CORRIDOR * k, R - 3, 1, CORRIDOR_H + 1, s(Blocks.QUARTZ_PILLAR));
            b.pillar(R - 3, CORRIDOR * k, 1, CORRIDOR_H + 1, s(Blocks.QUARTZ_PILLAR));
            b.pillar(-R + 3, CORRIDOR * k, 1, CORRIDOR_H + 1, s(Blocks.QUARTZ_PILLAR));
        }

        // white paths: a cross from the doors and a ring
        b.columns(-R + 3, -R + 3, R - 3, R - 3, (x, z) -> {
            double d = Math.hypot(x, z);
            boolean cross = (Math.abs(x) <= 2 || Math.abs(z) <= 2) && d > 7;
            boolean ring = d >= 17.5 && d <= 20.5;
            if (cross) b.set(x, 0, z, pick(b, x, 0, z, 0.08, sand, 0, white, white));
            else if (ring) b.set(x, 0, z, pick(b, x, 0, z, 0.08, sand, 0, white, HuecoDetail.sekkisekiBricks()));
        });

        // the raised plaza in the middle with the great dead tree
        b.columns(-7, -7, 7, 7, (x, z) -> {
            if (Math.hypot(x, z) > 7.5) return;
            b.set(x, 1, z, Math.hypot(x, z) > 6.5 ? sandstone : white);
        });
        for (Direction d : new Direction[] {NORTH, SOUTH, EAST, WEST}) {
            int sx = d.getStepX();
            int sz = d.getStepZ();
            for (int k = -1; k <= 1; k++) {
                int x = sx * 8 + (sx == 0 ? k : 0);
                int z = sz * 8 + (sz == 0 ? k : 0);
                b.set(x, 1, z, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, d.getOpposite(), false));
            }
        }
        Layouts.quartzTree(b.sub(0, 1, 0, Rotation.NONE, 40), 0, 0, 14, new int[] {0, 1, 2, 3, 1, 3});

        // a ring of white columns, a few broken
        for (int i = 0; i < 12; i++) {
            double a = (i + 0.5) * Math.PI * 2.0 / 12;
            int x = (int) Math.round(Math.sin(a) * (DOME_R - 12));
            int z = (int) Math.round(Math.cos(a) * (DOME_R - 12));
            int top = b.random.nextInt(4) == 0 ? 4 + b.random.nextInt(5) : 13;
            b.pillar(x, z, 1, 1, HuecoDetail.sekkisekiBricks());
            b.pillar(x, z, 2, top, s(Blocks.QUARTZ_PILLAR));
            if (top == 13) b.set(x, 14, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
            else b.set(x + 1, 1, z, white);
        }
        // dead quartz trees between the paths
        for (int i = 0; i < 8; i++) {
            double a = (i + 0.5) * Math.PI / 4 + (b.random.nextDouble() - 0.5) * 0.3;
            double r = 11 + b.random.nextDouble() * 4;
            int h = 6 + b.random.nextInt(5);
            int[] dirs = {b.random.nextInt(4), b.random.nextInt(4), b.random.nextInt(4)};
            Layouts.quartzTree(b, (int) Math.round(Math.sin(a) * r), (int) Math.round(Math.cos(a) * r), h, dirs);
        }
    }

    /** Patches of white cloud on the painted sky: coarse cells, with ragged edges. */
    private static boolean cloudy(Builder b, int x, int y, int z) {
        double cell = b.noise(Math.floorDiv(x, 6), 500 + Math.floorDiv(y, 3), Math.floorDiv(z, 6));
        double edge = b.noise(x, y + 900, z);
        return cell < 0.2 && edge > 0.15 || cell >= 0.2 && cell < 0.24 && edge < 0.4;
    }

    // ================================================================ Espada halls

    /**
     * The shell every hall shares, in the hall's own frame (door at -z): a floor, a two-thick wall (outer white,
     * {@code lining} inside), a roof unless {@code open}, a tall door with a quartz frame, hidden lights.
     */
    private static void hallShell(Builder b, int half, int top, BlockState lining, BlockState floor, boolean open, int lightLevel) {
        BlockState white = SiteBlocks.lasNochesStone();
        b.columns(-half, -half, half, half, (x, z) -> b.set(x, 0, z, floor));
        b.walls(-half, 1, -half, half, top, half, white);
        b.walls(-half + 1, 1, -half + 1, half - 1, top, half - 1, lining);
        b.air(-half + 2, 1, -half + 2, half - 2, top + (open ? 2 : 0), half - 2);
        if (!open) {
            b.fill(-half, top + 1, -half, half, top + 1, half, white);
            b.fill(-half - 1, top, -half - 1, half + 1, top, half + 1, white);
            b.air(-half + 2, top, -half + 2, half - 2, top, half - 2);
        }
        for (int k = -half; k <= half; k += 2) {
            b.set(k, top + (open ? 1 : 2), -half, white);
            b.set(k, top + (open ? 1 : 2), half, white);
            b.set(-half, top + (open ? 1 : 2), k, white);
            b.set(half, top + (open ? 1 : 2), k, white);
        }
        // the outside: a plinth course and tall pilasters on the three faces away from the door, a sandstone string
        HuecoDetail.ring(-half, -half, half, half, 1, (x, z, out) -> {
            if (out == NORTH) return;
            int along = out.getAxis() == Direction.Axis.Z ? x : z;
            b.set(x, 1, z, HuecoDetail.stair(out.getOpposite(), false));
            if (Math.floorMod(along, 6) == 3 && Math.abs(along) < half) {
                b.fill(x, 1, z, x, top - 1, z, HuecoDetail.trim());
                b.set(x, top - 1, z, HuecoDetail.stair(out.getOpposite(), true));
            }
        });
        b.walls(-half, 6, -half, half, 6, half, SiteBlocks.huecoSandstone());
        // the door, facing the corridor
        b.air(-3, 1, -half - 1, 3, 7, -half + 1);
        for (int x : new int[] {-4, 4}) b.pillar(x, -half - 1, 0, 8, s(Blocks.QUARTZ_PILLAR));
        b.fill(-4, 8, -half - 1, 4, 8, -half - 1, s(Blocks.CHISELED_QUARTZ_BLOCK));
        // hidden lights over the floor and under the ceiling
        int lo = Math.min(5, top - 2);
        for (int x = -half + 5; x <= half - 5; x += 7)
            for (int z = -half + 5; z <= half - 5; z += 7) {
                b.set(x, lo, z, light(lightLevel));
                if (!open) b.set(x, top - 1, z, light(lightLevel));
            }
    }

    /** The hall chest in the back corner and the Espada at the centre, kept within {@link #ESPADA_HOME} of it. */
    private static void espada(Builder b, int half, String id) {
        b.chest(half - 3, 1, half - 3, WEST, "las_noches_hall");
        b.guardHome(0, 1, 0, List.of("bleachmod:" + id), true, 0, 1, 0, ESPADA_HOME);
    }

    /** Grimmjow, 6: pale blue lining, broken pillars and rubble, the floor scored with five-line claw marks. */
    private static void grimmjow(Builder b) {
        BlockState white = SiteBlocks.lasNochesStone();
        int half = HALL;
        int top = 16;
        hallShell(b, half, top, white, white, false, 15);
        b.walls(-half + 1, 5, -half + 1, half - 1, 5, half - 1, SiteBlocks.mc("light_blue_concrete"));
        b.walls(-half + 1, top - 1, -half + 1, half - 1, top - 1, half - 1, SiteBlocks.mc("light_blue_concrete"));
        b.air(-3, 1, -half - 1, 3, 7, -half + 1); // the band crossed the door

        // the roof is broken through in places
        b.columns(-half + 2, -half + 2, half - 2, half - 2, (x, z) -> {
            if (b.noise(Math.floorDiv(x, 3), top + 1, Math.floorDiv(z, 3)) < 0.1) b.set(x, top + 1, z, Builder.AIR);
        });

        // claw scars: groups of five parallel gouges
        BlockState gouge = SiteBlocks.mc("gray_concrete");
        BlockState deep = SiteBlocks.mc("black_concrete");
        for (int g = 0; g < 7; g++) {
            double a = b.random.nextDouble() * Math.PI;
            double cx = b.random.nextInt(31) - 15;
            double cz = b.random.nextInt(31) - 15;
            double len = 6 + b.random.nextInt(5);
            double ux = Math.cos(a);
            double uz = Math.sin(a);
            for (int k = -2; k <= 2; k++) {
                double ox = cx - uz * k * 1.6;
                double oz = cz + ux * k * 1.6;
                double l = len - Math.abs(k) * 1.5;
                line(b, ox - ux * l, oz - uz * l, ox + ux * l, oz + uz * l, 0, k == 0 ? deep : gouge);
            }
        }

        // pillars: the corners of two squares, most broken, rubble at their feet
        int[][] spots = {{-15, -15}, {15, -15}, {-15, 15}, {15, 15}, {0, -17}, {0, 17}, {-17, 0}, {17, 0}};
        for (int[] p : spots) {
            boolean broken = b.random.nextInt(10) < 7;
            int h = broken ? 3 + b.random.nextInt(8) : top;
            b.columns(p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1, (x, z) -> {
                int t = broken ? h - (int) Math.round(b.noise(x, h, z) * 3) : top;
                b.fill(x, 1, z, x, Math.max(1, t), z, white);
            });
            if (broken) {
                for (int k = 0; k < 4; k++) {
                    int rx = p[0] + b.random.nextInt(7) - 3;
                    int rz = p[1] + b.random.nextInt(7) - 3;
                    if (Math.abs(rx - p[0]) > 1 || Math.abs(rz - p[1]) > 1) b.set(rx, 1, rz, k == 0 ? SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false) : white);
                }
            }
        }
        b.set(-half + 2, 3, 0, SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
        b.set(half - 2, 3, 0, SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
        // the mask he wore as an Adjuchas, hung on the back wall over the chest
        b.set(0, 8, half - 2, Detail.mask("adjuchas_grimmjow_mask", NORTH, true));
        espada(b, half, "espada_grimmjow");
    }

    /** Nnoitra, 5: a bare sand arena, a sandstone ring inlaid in it and black crescents round the centre; no pillars. */
    private static void nnoitra(Builder b) {
        BlockState sand = SiteBlocks.huecoSand();
        BlockState sandstone = SiteBlocks.huecoSandstone();
        BlockState black = SiteBlocks.mc("black_concrete");
        int half = HALL;
        int top = 15;
        hallShell(b, half, top, sandstone, sand, false, 15);

        // the arena ring and the crescents, inlaid in the sand
        b.columns(-half + 2, -half + 2, half - 2, half - 2, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d >= 18.5 && d <= 19.5) b.set(x, 0, z, sandstone);
            for (int i = 0; i < 4; i++) {
                double a = i * Math.PI / 2 + Math.PI / 4;
                if (crescent(x, z, Math.sin(a) * 12, Math.cos(a) * 12, a)) b.set(x, 0, z, black);
            }
            if (crescent(x, z, 0, 0, 0)) b.set(x, 0, z, black);
        });
        // plain sandstone pilasters along the side walls, the only pillars in the room
        for (int k = -half + 4; k <= half - 4; k += 8) {
            b.pillar(-half + 2, k, 1, top, sandstone);
            b.pillar(half - 2, k, 1, top, sandstone);
        }
        // crescents on the back wall, high up
        for (int x : new int[] {-12, 0, 12}) wallCrescent(b, x, half - 1, black);
        // old bones half sunk in the sand
        for (int i = 0; i < 6; i++) {
            int x = b.random.nextInt(37) - 18;
            int z = b.random.nextInt(37) - 18;
            if (Math.hypot(x, z) < 6) continue;
            b.set(x, 0, z, s(Blocks.BONE_BLOCK));
            if (b.random.nextBoolean()) b.set(x, 1, z, log(Blocks.BONE_BLOCK, Direction.Axis.X));
        }
        for (int[] p : new int[][] {{-half + 2, -10}, {-half + 2, 10}, {half - 2, -10}, {half - 2, 10}}) {
            b.set(p[0], 4, p[1], SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
        }
        espada(b, half, "espada_nnoitra");
    }

    /** Is (x, z) on a crescent of radius 5 centred at (cx, cz), its hollow side facing {@code a}? */
    private static boolean crescent(int x, int z, double cx, double cz, double a) {
        double d1 = Math.hypot(x - cx, z - cz);
        double d2 = Math.hypot(x - (cx + Math.sin(a) * 2.2), z - (cz + Math.cos(a) * 2.2));
        return d1 <= 5.2 && d2 > 4.2;
    }

    /** A black crescent set in the inner face of the back wall (local z {@code zWall}), centred at x, high up. */
    private static void wallCrescent(Builder b, int cx, int zWall, BlockState st) {
        for (int x = cx - 5; x <= cx + 5; x++)
            for (int y = 4; y <= 14; y++) {
                double d1 = Math.hypot(x - cx, y - 9);
                double d2 = Math.hypot(x - cx - 2.2, y - 9);
                if (d1 <= 5.2 && d2 > 4.2) b.set(x, y, zWall, st);
            }
    }

    /**
     * Ulquiorra, 4: the tall tower, white outside and dark within, rising far over the dome and open to the black sky.
     * Dim green light; tinted slit windows; four dark buttresses climb the inner corners.
     */
    private static void ulquiorra(Builder b) {
        BlockState dark = s(Blocks.POLISHED_BLACKSTONE_BRICKS);
        BlockState floor = s(Blocks.POLISHED_BLACKSTONE);
        BlockState green = s(Blocks.VERDANT_FROGLIGHT);
        int half = HALL;
        int top = 56;
        hallShell(b, half, top, dark, floor, true, 9);

        // the floor: dark tiles, a thin green ring at the edge of his ground
        b.columns(-half + 2, -half + 2, half - 2, half - 2, (x, z) -> {
            double d = Math.hypot(x, z);
            if (d >= 19.5 && d <= 20.4) b.set(x, 0, z, SiteBlocks.mc("green_concrete"));
            else if (Math.floorMod(x + z, 2) == 0) b.set(x, 0, z, SiteBlocks.mc("black_concrete"));
        });
        // buttresses in the inner corners, full height
        for (int sx : new int[] {-1, 1})
            for (int sz : new int[] {-1, 1}) {
                int x = sx * (half - 3);
                int z = sz * (half - 3);
                b.fill(x - 1, 1, z - 1, x + 1, top, z + 1, dark);
                for (int y = 12; y < top; y += 12) {
                    b.set(x - sx, y, z, green);
                    b.set(x, y, z - sz, green);
                }
            }
        // slit windows of tinted glass up the side walls, white bands outside every twelve blocks
        for (int k = -15; k <= 15; k += 6)
            for (int y = 20; y <= top - 6; y += 12) {
                b.fill(-half, y, k, -half + 1, y + 6, k, s(Blocks.TINTED_GLASS));
                b.fill(half - 1, y, k, half, y + 6, k, s(Blocks.TINTED_GLASS));
                b.fill(k, y, half - 1, k, y + 6, half, s(Blocks.TINTED_GLASS));
            }
        BlockState white = SiteBlocks.lasNochesStone();
        for (int y = 12; y <= top; y += 12) {
            for (int k = -half - 1; k <= half + 1; k++) {
                b.set(k, y, -half - 1, white);
                b.set(k, y, half + 1, white);
                b.set(-half - 1, y, k, white);
                b.set(half + 1, y, k, white);
            }
        }
        // low green lamps by the walls
        for (int k = -12; k <= 12; k += 12) {
            b.set(-half + 2, 1, k, green);
            b.set(half - 2, 1, k, green);
        }
        // four slender corner turrets rising past the parapet, each with a corbelled cap and a dark slit up its face
        for (int sx : new int[] {-1, 1})
            for (int sz : new int[] {-1, 1}) {
                int cx = sx * (half + 1), cz = sz * (half + 1);
                b.fill(cx - 2, 0, cz - 2, cx + 2, top + 6, cz + 2, white);
                for (int y = 12; y <= top; y += 12) b.fill(cx - 2, y, cz - 2, cx + 2, y, cz + 2, SiteBlocks.huecoSandstone());
                HuecoDetail.cornice(b, cx - 2, cz - 2, cx + 2, cz + 2, top + 6, false);
                b.fill(cx - 2, top + 7, cz - 2, cx + 2, top + 7, cz + 2, white);
                HuecoDetail.merlons(b, cx - 2, cz - 2, cx + 2, cz + 2, 0, top + 8, white);
                b.fill(cx + sx * 2, 16, cz, cx + sx * 2, top + 2, cz, s(Blocks.TINTED_GLASS));
                b.fill(cx, 16, cz + sz * 2, cx, top + 2, cz + sz * 2, s(Blocks.TINTED_GLASS));
            }
        // his Vasto Lorde mask on the back wall, between two Negacion lamps
        b.set(0, 8, half - 2, Detail.mask("vasto_ulquiorra_mask", NORTH, true));
        for (int x : new int[] {-3, 3}) b.set(x, 8, half - 1, HuecoDetail.negacionLamp());
        espada(b, half, "espada_ulquiorra");
    }

    /**
     * Starrk, 1: the grandest hall, a lounge. Two rows of tall columns with gold capitals, a great grey rug, low
     * cushioned couches along the walls and heaped cushions at the back, chandeliers on chains.
     */
    private static void starrk(Builder b) {
        BlockState lining = s(Blocks.QUARTZ_BRICKS);
        BlockState floor = SiteBlocks.mc("smooth_quartz");
        int half = GRAND;
        int top = 20;
        hallShell(b, half, top, lining, floor, false, 15);
        // a band of gold Negacion lamps studded along the lining, a stepped cornice under the ceiling
        for (int k = -half + 2; k <= half - 2; k += 3) {
            b.set(k, 10, half - 1, HuecoDetail.negacionLamp());
            b.set(-half + 1, 10, k, HuecoDetail.negacionLamp());
            b.set(half - 1, 10, k, HuecoDetail.negacionLamp());
        }
        b.walls(-half + 2, top - 1, -half + 2, half - 2, top - 1, half - 2, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, NORTH, true));
        b.fill(-half + 2, top - 1, -half + 2, half - 2, top - 1, -half + 2, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, true));
        b.fill(-half + 2, top - 1, half - 2, half - 2, top - 1, half - 2, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, NORTH, true));
        b.fill(-half + 2, top - 1, -half + 3, -half + 2, top - 1, half - 3, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, EAST, true));
        b.fill(half - 2, top - 1, -half + 3, half - 2, top - 1, half - 3, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, WEST, true));

        // the great rug, grey with a white border
        b.columns(-13, -13, 13, 13, (x, z) -> {
            boolean border = Math.abs(x) == 13 || Math.abs(z) == 13;
            b.set(x, 1, z, SiteBlocks.mc(border ? "white_carpet" : "light_gray_carpet"));
        });

        // two rows of columns: chiseled base, quartz shaft, gold capital
        for (int x : new int[] {-17, 17})
            for (int z = -16; z <= 16; z += 8) {
                b.set(x, 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
                b.pillar(x, z, 2, top - 3, s(Blocks.QUARTZ_PILLAR));
                b.set(x, top - 2, z, HuecoDetail.negacionLamp());
                b.set(x, top - 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
            }

        // couches along the side walls between the columns: quartz stair seats with cushions
        for (int sx : new int[] {-1, 1}) {
            int x = sx * (half - 2);
            Direction back = sx < 0 ? WEST : EAST;
            for (int z = -12; z <= 12; z += 8) {
                for (int k = z - 2; k <= z + 2; k++) {
                    b.set(x, 1, k, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, back, false));
                    b.set(x - sx, 1, k, SiteBlocks.mc(Math.floorMod(k, 2) == 0 ? "white_carpet" : "light_gray_carpet"));
                }
            }
        }
        // heaped cushions at the back, where he sleeps
        for (int x = -8; x <= 8; x++)
            for (int z = half - 6; z <= half - 3; z++) {
                double n = b.noise(x, 1, z);
                b.set(x, 1, z, SiteBlocks.mc(n < 0.4 ? "white_wool" : n < 0.75 ? "light_gray_wool" : "brown_wool"));
                if (b.chance(x, 2, z, 0.45)) b.set(x, 2, z, SiteBlocks.mc(n < 0.5 ? "white_carpet" : "light_gray_carpet"));
            }
        // chandeliers
        for (int[] p : new int[][] {{-8, -8}, {8, -8}, {-8, 8}, {8, 8}, {0, 0}}) {
            b.fill(p[0], top - 4, p[1], p[0], top, p[1], s(Blocks.IRON_CHAIN));
            b.set(p[0], top - 5, p[1], HuecoDetail.negacionLamp());
            for (Direction d : new Direction[] {NORTH, SOUTH, EAST, WEST}) {
                b.set(p[0] + d.getStepX(), top - 5, p[1] + d.getStepZ(), SiteBlocks.lantern(Blocks.LANTERN, false));
            }
        }
        // the grandest roof: a stepped attic over the hall, two setbacks under a corbelled cornice and a gold finial
        BlockState white = SiteBlocks.lasNochesStone();
        int a1 = half - 6, a2 = half - 11;
        b.fill(-a1, top + 2, -a1, a1, top + 4, a1, white);
        HuecoDetail.cornice(b, -a1, -a1, a1, a1, top + 4, true);
        b.fill(-a2, top + 5, -a2, a2, top + 7, a2, white);
        HuecoDetail.cornice(b, -a2, -a2, a2, a2, top + 7, true);
        b.set(0, top + 8, 0, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.set(0, top + 9, 0, HuecoDetail.negacionLamp());
        espada(b, half, "espada_starrk");
    }

    // ================================================================ throne room

    /**
     * The throne room, in its frame with the door at -z towards the dome: a long white hall with two rows of tall
     * columns and narrow windows, a grey runner to a tall stepped dais, the throne on top with the throne chest behind,
     * and a tower rising over the dais.
     */
    private static void throneRoom(Builder b) {
        BlockState white = SiteBlocks.lasNochesStone();
        BlockState pillar = s(Blocks.QUARTZ_PILLAR);
        int hw = 18;
        int hd = 24;
        int top = 24;
        b.columns(-hw, -hd, hw, hd, (x, z) -> b.set(x, 0, z, white));
        b.walls(-hw, 1, -hd, hw, top, hd, white);
        b.walls(-hw + 1, 1, -hd + 1, hw - 1, top, hd - 1, white);
        b.air(-hw + 2, 1, -hd + 2, hw - 2, top, hd - 2);
        b.fill(-hw, top + 1, -hd, hw, top + 1, hd, white);
        for (int k = -hw; k <= hw; k += 2) {
            b.set(k, top + 2, -hd, white);
            b.set(k, top + 2, hd, white);
        }
        for (int k = -hd; k <= hd; k += 2) {
            b.set(-hw, top + 2, k, white);
            b.set(hw, top + 2, k, white);
        }
        // the door from the dome corridor
        b.air(-3, 1, -hd - 1, 3, 7, -hd + 1);
        for (int x : new int[] {-4, 4}) b.pillar(x, -hd - 1, 0, 9, pillar);
        b.fill(-4, 9, -hd - 1, 4, 9, -hd - 1, s(Blocks.CHISELED_QUARTZ_BLOCK));
        // tall narrow windows
        for (int z = -16; z <= 8; z += 8) {
            b.fill(-hw, 6, z, -hw + 1, 18, z, SiteBlocks.whitePane());
            b.fill(hw - 1, 6, z, hw, 18, z, SiteBlocks.whitePane());
        }
        // columns and the runner
        for (int x : new int[] {-11, 11})
            for (int z = -18; z <= 6; z += 8) {
                b.set(x, 1, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
                b.pillar(x, z, 2, top - 1, pillar);
                b.set(x, top, z, s(Blocks.CHISELED_QUARTZ_BLOCK));
            }
        b.fill(-2, 1, -hd + 2, 2, 1, 5, SiteBlocks.mc("light_gray_carpet"));
        b.fill(-1, 1, -hd + 2, 1, 1, 5, SiteBlocks.mc("gray_carpet"));

        // the dais: six tiers, two blocks high each, narrowing as they rise; a stair up the middle
        int front = 6;
        for (int t = 0; t < 6; t++) {
            int w = 15 - 2 * t;
            int z1 = front + 2 * t;
            b.fill(-w, 2 * t + 1, z1, w, 2 * t + 2, hd - 2, white);
            b.fill(-w, 2 * t + 2, z1, w, 2 * t + 2, z1, s(Blocks.CHISELED_QUARTZ_BLOCK));
        }
        for (int y = 1; y <= 12; y++) {
            int z = front - 1 + y;
            b.fill(-2, 1, z, 2, y - 1, z, white);
            b.fill(-2, y, z, 2, y, z, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, false));
            b.air(-2, y + 1, z, 2, y + 4, z);
        }
        // the throne on top, its high back against a gold-lined panel
        int ty = 13;
        int tz = 19;
        b.set(0, ty, tz, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, false));
        b.set(-1, ty, tz, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, EAST, false));
        b.set(1, ty, tz, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, WEST, false));
        b.pillar(0, tz + 1, ty, ty + 5, pillar);
        b.pillar(-1, tz + 1, ty, ty + 3, white);
        b.pillar(1, tz + 1, ty, ty + 3, white);
        b.set(0, ty + 6, tz + 1, s(Blocks.CHISELED_QUARTZ_BLOCK));
        b.set(-1, ty + 4, tz + 1, HuecoDetail.negacionLamp());
        b.set(1, ty + 4, tz + 1, HuecoDetail.negacionLamp());
        b.chest(0, ty, tz + 2, NORTH, "las_noches_throne");
        for (int x : new int[] {-4, 4}) {
            b.set(x, ty, tz - 2, s(Blocks.QUARTZ_PILLAR));
            b.set(x, ty + 1, tz - 2, HuecoDetail.negacionLamp());
        }
        // the skull mask of the king Aizen threw down, hung on the throne's high back
        b.set(0, ty + 3, tz, Detail.mask("vasto_baraggan_mask", NORTH, true));

        // the fifth tower, rising over the dais
        b.fill(-6, top + 1, 12, 6, top + 14, 22, white);
        b.air(-5, top + 1, 13, 5, top + 13, 21); // open to the hall below: a lantern well over the throne
        b.fill(-6, top + 6, 12, 6, top + 6, 22, SiteBlocks.huecoSandstone());
        HuecoDetail.cornice(b, -6, 12, 6, 22, top + 14, false);
        // a narrower belfry stage over the well, with tall slits and a crown
        b.fill(-4, top + 15, 14, 4, top + 21, 20, white);
        b.air(-3, top + 15, 15, 3, top + 20, 19);
        for (int x : new int[] {-4, 4}) b.fill(x, top + 16, 17, x, top + 20, 17, HuecoDetail.slit());
        for (int z : new int[] {14, 20}) b.fill(0, top + 16, z, 0, top + 20, z, HuecoDetail.slit());
        HuecoDetail.cornice(b, -4, 14, 4, 20, top + 21, false);
        HuecoDetail.merlons(b, -4, 14, 4, 20, 0, top + 22, white);
        b.set(0, top + 20, 17, HuecoDetail.soulLantern(true));
        for (int k = -6; k <= 6; k += 2) {
            b.set(k, top + 15, 12, white);
            b.set(k, top + 15, 22, white);
        }
        for (int k = 12; k <= 22; k += 2) {
            b.set(-6, top + 15, k, white);
            b.set(6, top + 15, k, white);
        }

        // hidden lights
        for (int x = -12; x <= 12; x += 8)
            for (int z = -18; z <= 18; z += 8) {
                b.set(x, top - 1, z, light(15));
                if (z < front) b.set(x, 5, z, light(15));
            }
        b.set(0, ty + 3, tz - 3, light(15));

        vault(b);
    }

    // ================================================================ the vault

    /** Floor block line of the vault (its rooms stand on y VAULT_FLOOR, open from VAULT_FLOOR + 1). */
    static final int VAULT_FLOOR = -9;

    /**
     * The Hogyoku vault under the throne dais (Factions.md: "the fifth tower holds the throne room and the reward vault"),
     * in the throne room's frame. A stair drops from a hatch in the hall floor between the east columns and the wall to
     * an antechamber with five pedestals; a door of {@code vault_seal} (opened by the exile key or the four Espada sigils)
     * leads to the Hogyoku room, its chest on a pedestal. Every face is lined with unbreakable {@code vault_stone}.
     */
    private static void vault(Builder b) {
        BlockState wall = StructureBlocks.VAULT_STONE.get().defaultBlockState();
        BlockState seal = StructureBlocks.VAULT_SEAL.get().defaultBlockState();
        BlockState quartz = s(Blocks.SMOOTH_QUARTZ);
        BlockState chiseled = s(Blocks.CHISELED_QUARTZ_BLOCK);
        BlockState pillar = s(Blocks.QUARTZ_PILLAR);
        int f = VAULT_FLOOR;

        // shells: the stair shaft, the antechamber, the Hogyoku room
        b.fill(12, f - 1, -7, 16, -1, 3, wall);
        b.fill(-10, f - 1, 2, 16, f + 6, 12, wall);
        b.fill(-8, f - 1, 12, 8, f + 7, 22, wall);

        // the antechamber: x -9..15, z 3..11, five high
        b.air(-9, f + 1, 3, 15, f + 5, 11);
        b.columns(-9, 3, 15, 11, (x, z) -> b.set(x, f, z, Math.abs(x) <= 1 && z >= 4 ? s(Blocks.POLISHED_BLACKSTONE_BRICKS) : quartz));
        for (int[] p : new int[][] {{-6, 8}, {-3, 6}, {0, 5}, {3, 6}, {6, 8}}) {
            b.set(p[0], f + 1, p[1], chiseled);
            b.set(p[0], f + 2, p[1], SiteBlocks.with(SiteBlocks.of("minecraft:purple_candle", Blocks.CANDLE), "lit", "true"));
        }
        for (int x : new int[] {-3, 3}) b.pillar(x, 11, f + 1, f + 5, pillar);
        b.set(-8, f + 4, 7, light(12));
        b.set(8, f + 4, 7, light(12));

        // the stair: eight steps down from the hall floor (high side to the north), a three by three hatch above the first
        for (int i = 0; i < 8; i++) {
            int z = -5 + i;
            b.air(13, -i, z, 15, Math.min(-i + 3, -1), z);
            b.fill(13, -1 - i, z, 15, -1 - i, z, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, NORTH, false));
        }
        b.air(13, 0, -5, 15, 0, -3);

        // the sealed door in the antechamber's south wall
        b.fill(-2, f + 1, 12, 2, f + 4, 12, seal);

        // the Hogyoku room: x -7..7, z 13..21, six high; the chest on a pedestal ringed with soul lanterns
        b.air(-7, f + 1, 13, 7, f + 6, 21);
        b.columns(-7, 13, 7, 21, (x, z) -> {
            double d = Math.hypot(x, z - 17);
            b.set(x, f, z, d <= 2.5 ? SiteBlocks.of("minecraft:purple_stained_glass", Blocks.GLASS) : quartz);
        });
        for (int x : new int[] {-6, 6})
            for (int z : new int[] {14, 20}) b.pillar(x, z, f + 1, f + 6, pillar);
        b.set(0, f + 1, 17, chiseled);
        b.chest(0, f + 2, 17, NORTH, "las_noches_vault");
        for (int[] p : new int[][] {{-2, 17}, {2, 17}, {0, 15}, {0, 19}}) b.set(p[0], f + 1, p[1], SiteBlocks.lantern(Blocks.SOUL_LANTERN, false));
        b.set(-4, f + 5, 17, light(14));
        b.set(4, f + 5, 17, light(14));
    }
}
