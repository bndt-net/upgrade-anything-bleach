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
 * Seireitei, the walled court of the Gotei 13 (Design/Structures.md, "Seireitei"), built as one piece per district
 * (see {@link #SEIREITEI_PARTS}). The plan is a 5 x 5 grid of 41-block cells with 6-block streets between them, inside
 * a 14-high white wall 241 blocks across with a gate in each side:
 *
 * <pre>
 *            x -94        -47         0          47         94
 *  z -94   2nd Div    Senzaikyu   Sokyoku     Central 46  12th Div      (north, gate behind the hill)
 *  z -47   3rd Div    5th Div     Hill        9th Div     7th Div
 *  z   0   shops      nobles      1st Div     shops       shops         (west avenue from the White Road Gate,
 *  z  47   10th Div   8th Div     garden      6th Div     13th Div       east avenue)
 *  z  94   4th Div    Academy     shops       Kuchiki     11th Div      (south avenue)
 * </pre>
 *
 * Local frames as in {@link Layouts}; districts are built through {@link Builder#sub} frames whose -z front faces their
 * street. Sekkiseki (which seals spirit power within 4 blocks) is used only in the outer wall's core, the Senzaikyu and
 * the Central 46 chamber.
 */
final class SeireiteiLayouts {
    private SeireiteiLayouts() {
    }

    private static final Direction.Axis Y = Direction.Axis.Y;

    /** The districts of Seireitei, one piece each. Order matters: the grounds are laid before the buildings. */
    static final List<Site.Part> SEIREITEI_PARTS = List.of(
            new Site.Part(-124, -26, -124, 124, 64, 124), // 0 grounds: terrain, paving, streets, outer wall, four gates
            new Site.Part(-21, -2, -112, 21, 56, -28), // 1 Sokyoku Hill
            new Site.Part(-21, -4, -21, 21, 34, 21), // 2 First Division, the centre
            new Site.Part(-115, -4, -115, -73, 30, -73), // 3 Second Division
            new Site.Part(-115, -4, -68, -73, 30, -26), // 4 Third Division
            new Site.Part(-115, -4, 73, -73, 30, 115), // 5 Fourth Division, the relief station
            new Site.Part(-68, -4, -68, -26, 30, -26), // 6 Fifth Division
            new Site.Part(26, -4, 26, 68, 30, 68), // 7 Sixth Division
            new Site.Part(73, -4, -68, 115, 30, -26), // 8 Seventh Division
            new Site.Part(-68, -4, 26, -26, 30, 68), // 9 Eighth Division
            new Site.Part(26, -4, -68, 68, 30, -26), // 10 Ninth Division
            new Site.Part(-115, -4, 26, -73, 30, 68), // 11 Tenth Division
            new Site.Part(73, -4, 73, 115, 30, 115), // 12 Eleventh Division
            new Site.Part(73, -4, -115, 115, 30, -73), // 13 Twelfth Division, the research institute
            new Site.Part(73, -4, 26, 115, 30, 68), // 14 Thirteenth Division
            new Site.Part(-68, -4, -115, -3, 56, -73), // 15 Senzaikyu and its bridge to the hill
            new Site.Part(26, -4, -115, 68, 30, -73), // 16 Central 46
            new Site.Part(-68, -4, 73, -26, 30, 115), // 17 Shin'o Academy annex
            new Site.Part(26, -4, 73, 68, 30, 115), // 18 Kuchiki manor
            new Site.Part(-21, -4, 26, 21, 30, 68), // 19 garden
            new Site.Part(-118, -4, -21, -26, 30, 21), // 20 west avenue: shops by the gate, two noble houses
            new Site.Part(26, -4, -21, 118, 30, 21), // 21 east avenue: shops and canals
            new Site.Part(-21, -4, 73, 21, 30, 118)); // 22 south avenue: shops and canals

    /** Middle line and height of the outer wall; half width and height of a gate's opening; the grounds' reach. */
    static final int OUTER_WALL = 120, OUTER_WALL_H = 14, GATE_HALF = 4, GATE_H = 11, EDGE = 124;
    /** Cell centres (both axes) and a cell's half width: the streets run between cells, 6 wide. */
    static final int[] CELLS = {-94, -47, 0, 47, 94};
    static final int CELL = 20;
    /** Half width of a walled compound (barracks, Central 46, manor): wall at +-19, its cap at +-20. */
    static final int YARD = 19, YARD_WALL_H = 4;

    /** A Gotei division: its number, its captain (none for most), the loot table of its hall chest, its colour. */
    enum Div {
        FIRST(1, "bleachmod:captain_yamamoto", "seireitei_first_division", "red"),
        SECOND(2, "bleachmod:captain_soi_fon", "seireitei_barracks", "black"),
        THIRD(3, null, "seireitei_barracks", "light_gray"),
        FOURTH(4, null, "seireitei_barracks", "yellow"),
        FIFTH(5, null, "seireitei_barracks", "purple"),
        SIXTH(6, "bleachmod:captain_byakuya", "seireitei_barracks", "pink"),
        SEVENTH(7, null, "seireitei_barracks", "orange"),
        EIGHTH(8, null, "seireitei_barracks", "magenta"),
        NINTH(9, null, "seireitei_barracks", "green"),
        TENTH(10, "bleachmod:captain_hitsugaya", "seireitei_barracks", "light_blue"),
        ELEVENTH(11, "bleachmod:captain_kenpachi", "seireitei_barracks", "brown"),
        TWELFTH(12, null, "seireitei_barracks", "cyan"),
        THIRTEENTH(13, null, "seireitei_barracks", "blue");

        final int number;
        final List<String> captain;
        final String table;
        final String colour;

        Div(int number, String captain, String table, String colour) {
            this.number = number;
            this.captain = captain == null ? List.of() : List.of(captain);
            this.table = table;
            this.colour = colour;
        }
    }

    /** Where a division's barracks stand: cell centre and the turn that points its gate at its street. */
    private record Cell(Div div, int x, int z, Rotation turn) {
    }

    /** Parts 3 to 14, in order. */
    private static final Cell[] BARRACKS = {
            new Cell(Div.SECOND, -94, -94, Rotation.CLOCKWISE_180), new Cell(Div.THIRD, -94, -47, Rotation.CLOCKWISE_180),
            new Cell(Div.FOURTH, -94, 94, Rotation.NONE), new Cell(Div.FIFTH, -47, -47, Rotation.CLOCKWISE_180),
            new Cell(Div.SIXTH, 47, 47, Rotation.NONE), new Cell(Div.SEVENTH, 94, -47, Rotation.CLOCKWISE_180),
            new Cell(Div.EIGHTH, -47, 47, Rotation.NONE), new Cell(Div.NINTH, 47, -47, Rotation.CLOCKWISE_180),
            new Cell(Div.TENTH, -94, 47, Rotation.NONE), new Cell(Div.ELEVENTH, 94, 94, Rotation.NONE),
            new Cell(Div.TWELFTH, 94, -94, Rotation.CLOCKWISE_180), new Cell(Div.THIRTEENTH, 94, 47, Rotation.NONE)};

    static void seireitei(Builder b, int part) {
        switch (part) {
            case 0 -> grounds(b);
            case 1 -> sokyokuHill(hill(b));
            case 2 -> barracks(b.sub(0, 0, 0, Rotation.COUNTERCLOCKWISE_90, 1), Div.FIRST);
            case 15 -> senzaikyu(b);
            case 16 -> central46(b.sub(47, 0, -94, Rotation.CLOCKWISE_180, 46));
            case 17 -> academyAnnex(b.sub(-47, 0, 94, Rotation.NONE, 7));
            case 18 -> kuchikiManor(b.sub(47, 0, 94, Rotation.NONE, 18));
            case 19 -> garden(b.sub(0, 0, 47, Rotation.CLOCKWISE_90, 8));
            case 20 -> {
                shopStreet(b.sub(-94, 0, 0, Rotation.CLOCKWISE_90, 71));
                compound(b.sub(-47, 0, -13, Rotation.CLOCKWISE_180, 31), 31);
                compound(b.sub(-47, 0, 13, Rotation.NONE, 32), 32);
            }
            case 21 -> {
                shopStreet(b.sub(47, 0, 0, Rotation.CLOCKWISE_90, 72));
                shopStreet(b.sub(94, 0, 0, Rotation.CLOCKWISE_90, 74));
            }
            case 22 -> shopStreet(b.sub(0, 0, 94, Rotation.NONE, 73));
            default -> {
                if (part >= 3 && part < 3 + BARRACKS.length) {
                    Cell c = BARRACKS[part - 3];
                    barracks(b.sub(c.x(), 0, c.z(), c.turn(), c.div().number + 100), c.div());
                }
            }
        }
    }

    // ================================================================ grounds, wall and gates

    /** Terrain, paving and streets, the 14-high outer wall with its Sekkiseki core, the four gates and Jidanbo. */
    private static void grounds(Builder b) {
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState kerb = SoulDetail.kerb();
        BlockState wall = SiteBlocks.seireiteiWall();
        int e = EDGE;
        int m = OUTER_WALL;

        b.clearAbove(-e, -e, e, e, 1);
        b.foundation(-e, -e, e, e, -1, 24, s(Blocks.STONE));
        b.columns(-e, -e, e, e, (x, z) -> b.set(x, 0, z, paving(x, z, floor, kerb)));

        // the outer wall: three thick on a pale footing, white faces round a Sekkiseki core, an orange tiled ridge
        SoulDetail.seireiteiWall(b, -m, -m, m, m, OUTER_WALL_H, 1);
        b.walls(-m, 2, -m, m, OUTER_WALL_H, m, SiteBlocks.sekkiseki());
        // buttress piers every 16 blocks on the inner face, none beside the gates
        for (int k = -112; k <= 112; k += 16) {
            if (Math.abs(k) <= 12) continue;
            for (int[] p : new int[][] {{k, -m + 2}, {k, m - 2}, {m - 2, k}, {-m + 2, k}}) {
                b.pillar(p[0], p[1], 1, OUTER_WALL_H - 1, wall);
                b.set(p[0], 1, p[1], SiteBlocks.riverStone());
            }
        }

        // the four gates: the White Road Gate (west, Jidanbo's), then north, east and south
        Rotation[] sides = {Rotation.COUNTERCLOCKWISE_90, Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180};
        for (int i = 0; i < sides.length; i++) gate(b.sub(0, 0, 0, sides[i], 60 + i), i == 0);

        // stone lanterns in the alley inside the wall, and at every street corner
        for (int k = -104; k <= 104; k += 16) {
            if (Math.abs(k) <= 12) continue;
            for (int[] p : new int[][] {{k, -m + 4}, {k, m - 4}, {m - 4, k}, {-m + 4, k}}) SoulDetail.tallToro(b, p[0], 1, p[1]);
        }
        for (int cx : CELLS)
            for (int cz : CELLS)
                for (int[] q : new int[][] {{-1, -1}, {1, -1}, {-1, 1}, {1, 1}}) {
                    int x = cx + q[0] * (CELL + 1);
                    int z = cz + q[1] * (CELL + 1);
                    if (Math.abs(x) < m - 4 && Math.abs(z) < m - 4) SoulDetail.tallToro(b, x, 1, z);
                }
    }

    /**
     * The ground's top block: pale floor in the wards, ishidatami flagstones on the avenues, the streets and the alley
     * inside the wall, kerbs along the avenues and the streets.
     */
    private static BlockState paving(int x, int z, BlockState floor, BlockState kerb) {
        int ax = Math.abs(x);
        int az = Math.abs(z);
        boolean ew = az <= 5 && ax > CELL;
        boolean south = ax <= 5 && z > CELL;
        if ((ew && az == 5) || (south && ax == 5)) return kerb;
        boolean sx = street(ax);
        boolean sz = street(az);
        if (sx && !sz && (ax == CELL + 1 || ax == CELL + 6 || ax == 47 + CELL + 1 || ax == 47 + CELL + 6)) return kerb;
        if (sz && !sx && (az == CELL + 1 || az == CELL + 6 || az == 47 + CELL + 1 || az == 47 + CELL + 6)) return kerb;
        if (ew || south || sx || sz || Math.max(ax, az) > 94 + CELL) return SiteBlocks.ishidatami();
        return floor;
    }

    /** Is this distance from the centre one of the streets between the cells? */
    private static boolean street(int a) {
        return (a > CELL && a <= CELL + 6) || (a > 47 + CELL && a <= 47 + CELL + 6);
    }

    /**
     * One gate in its own frame: the wall runs along x at z = -OUTER_WALL, outside at -z. A deep opening between
     * double dark posts, a beam, the wall carried over it to a tiled gatehouse roof, paper lanterns on both faces, the
     * two great doors folded back inside, stone lanterns before and behind. {@code keeper}: Jidanbo stands in it.
     */
    private static void gate(Builder g, boolean keeper) {
        int m = OUTER_WALL;
        int gw = GATE_HALF;
        int gh = GATE_H;
        int h = OUTER_WALL_H;
        g.air(-gw, 1, -m - 2, gw, h + 4, -m + 2);
        for (int x : new int[] {-gw - 2, -gw - 1, gw + 1, gw + 2}) g.fill(x, 1, -m - 1, x, gh + 2, -m + 1, SiteBlocks.vermilionPillar(Y));
        g.fill(-gw - 2, gh + 1, -m - 2, gw + 2, gh + 2, -m + 2, Detail.strippedPine(Direction.Axis.X));
        g.fill(-gw - 2, gh + 3, -m - 1, gw + 2, h + 1, -m + 1, SiteBlocks.seireiteiWall());
        SoulDetail.orangeRoof(g, -gw - 3, -m - 1, gw + 3, -m + 1, h + 2, 1);
        for (int x : new int[] {-gw + 1, gw - 1}) {
            g.set(x, gh, -m - 2, SoulDetail.hangingLamp());
            g.set(x, gh, -m + 2, SoulDetail.hangingLamp());
        }
        for (int sgn : new int[] {-1, 1}) g.fill(sgn * (gw + 3), 1, -m + 2, sgn * (2 * gw + 3), gh, -m + 2, Detail.pinePlanks());
        g.fill(-gw, 0, -m - 2, gw, 0, -m + 2, SiteBlocks.ishidatami());
        for (int x : new int[] {-gw - 4, gw + 4}) {
            SoulDetail.tallToro(g, x, 1, -m - 3);
            SoulDetail.tallToro(g, x, 1, -m + 4);
        }
        if (keeper) g.guard(0, 1, -m, Site.JIDANBO);
    }

    // ================================================================ streets

    /**
     * A shopping street cell in its own frame, the avenue running along z through x = 0: a canal on each side of it
     * with footbridges, four town houses on each side facing the avenue (shops or homes), black pines between them and
     * stone lanterns on the banks.
     */
    private static void shopStreet(Builder a) {
        int[] doors = {-15, -5, 5, 15};
        SoulDetail.canal(a, 7, -CELL, CELL, doors);
        SoulDetail.canal(a, -8, -CELL, CELL, doors);
        for (int sgn : new int[] {-1, 1}) {
            for (int zc : doors) {
                Builder h = a.sub(sgn * 15, 0, zc, sgn > 0 ? Rotation.COUNTERCLOCKWISE_90 : Rotation.CLOCKWISE_90, 400 + sgn * 10 + zc);
                SoulDetail.machiya(h, 3, 4, a.chance(sgn, 9, zc, 0.6));
            }
            for (int z : new int[] {-10, 0, 10}) {
                if (z == 0) SoulDetail.ginkgoTree(a, sgn * 14, z, 9);
                else Detail.blackPine(a, sgn * 14, z, 4 + Math.floorMod(z, 2), sgn > 0 ? 3 : 1);
                SoulDetail.tallToro(a, sgn * 5, 1, z);
            }
        }
    }

    /**
     * A noble house in its own frame, gate at -z: a white wall with an orange cap round a gravel court, a roofed gate,
     * a hall with an engawa and shoji under an orange hip roof (tatami, a low table and cushions inside), a white kura
     * storehouse, a black pine, stone lanterns and a water basin.
     */
    private static void compound(Builder b, int salt) {
        int hw = 18, z1 = -8, z2 = 7;
        b.columns(-hw + 1, z1 + 1, hw - 1, z2 - 1, (x, z) -> b.set(x, 0, z,
                pick(b, x, 0, z, 0.75, s(Blocks.GRAVEL), 0.12, s(Blocks.MOSS_BLOCK), SiteBlocks.soulGrass())));
        SoulDetail.seireiteiWall(b, -hw, z1, hw, z2, 4, 0);
        SoulDetail.roofedGate(b, z1, 2, 4);
        // the hall
        int hx1 = -14, hx2 = 4, hz1 = -3, hz2 = 4, cx = -5;
        SoulDetail.hall(b, hx1, hz1, hx2, hz2, 1, 6, 2, 4, SiteBlocks.blackLacquer());
        SoulDetail.shojiBand(b, hx1, hz1, hx2, hz2, 4, 3, 4);
        SoulDetail.doorway(b, cx, 1, hz1, 2, 4);
        b.fill(hx1 + 2, 2, hz1 + 2, hx2 - 2, 2, hz2 - 2, Detail.tatami());
        b.set(cx, 2, 1, Detail.teaTable());
        b.set(cx - 1, 2, 1, Detail.zabuton());
        b.set(cx + 1, 2, 1, Detail.zabuton());
        b.set(cx, 2, 2, SoulDetail.teapot(SOUTH));
        b.set(hx1 + 2, 2, hz2 - 2, Detail.bonsai());
        b.set(hx1 + 3, 2, hz2 - 2, SiteBlocks.byobu(NORTH));
        b.set(hx1 + 4, 2, hz2 - 2, SiteBlocks.byobu(NORTH));
        b.set(hx2 - 2, 2, hz2 - 2, SoulDetail.swordStand(NORTH));
        for (int x : new int[] {hx1 + 4, hx2 - 4}) b.set(x, 6, 1, SoulDetail.hangingLamp());
        // the walk from the gate, the kura, the garden
        line(b, 0, z1, cx, hz1 - 2, 0, SiteBlocks.ishidatami());
        line(b, 1, z1, cx + 1, hz1 - 2, 0, SiteBlocks.ishidatami());
        SoulDetail.kura(b.sub(12, 0, 2, Rotation.NONE, salt), 2, 2, 5);
        SoulDetail.mapleTree(b, 14, -5, 6);
        Detail.toro(b, 3, 1, -6);
        Detail.toro(b, -3, 1, -6);
        SoulDetail.tsukubai(b, 8, -5);
        Detail.toro(b, -16, 1, -6);
    }

    // ================================================================ Sokyoku Hill

    /** Sokyoku Hill: centre z, plateau height, plateau and foot radius across x; along z everything is twice as long. */
    static final int HILL_Z = -70, HILL_TOP = 24, HILL_PLATEAU = 7, HILL_FOOT = 20, HILL_STRETCH = 2;
    /** Salt of the hill's frame: the Senzaikyu piece opens the same frame to read the hill's height under its bridge. */
    private static final long HILL_SALT = 40;
    /** Top of the Sokyoku scaffold; end of the execution pier (east of the hill's centre). */
    static final int SOKYOKU_TOP = 45, SOKYOKU_PIER = 17;

    private static Builder hill(Builder b) {
        return b.sub(0, 0, HILL_Z, Rotation.NONE, HILL_SALT);
    }

    /** Distance from the hill's centre in plateau units (z counts half). */
    private static double hillD(int x, int z) {
        double zz = z / (double) HILL_STRETCH;
        return Math.sqrt(x * x + zz * zz);
    }

    /** Height of the hill's ground at a column of its frame: a plateau, a rough rocky slope, 0 at the streets. */
    private static int hillHeight(Builder b, int x, int z) {
        double d = hillD(x, z);
        if (d <= HILL_PLATEAU) return HILL_TOP;
        double f = (HILL_FOOT - d) / (HILL_FOOT - HILL_PLATEAU);
        if (f <= 0) return 0;
        double h = HILL_TOP * Math.pow(f, 0.8) + (Detail.clouds(b, x, z) - 0.5) * 5.0;
        return (int) Math.max(1, Math.min(HILL_TOP - 1, Math.round(h)));
    }

    /**
     * Sokyoku Hill in its own frame: a long craggy hill of grey rock filling the north of the court, grass and pines on
     * its ledges, a paved plateau on top. Stone stairs cut straight through it north (to the north gate) and south (to
     * the First Division). On the plateau the Sokyoku: a towering wooden scaffold with the great halberd hanging
     * point-down inside it, and the execution pier running out east over the cliff to the binding post.
     */
    private static void sokyokuHill(Builder b) {
        BlockState floor = SiteBlocks.ishidatami();
        BlockState grass = SiteBlocks.soulGrass();
        BlockState earth = SiteBlocks.soulDirt();
        BlockState core = SoulDetail.footing();
        int R = HILL_FOOT;
        int RZ = HILL_FOOT * HILL_STRETCH;
        b.columns(-R, -RZ, R, RZ, (x, z) -> {
            int h = hillHeight(b, x, z);
            if (h <= 0) return;
            int steep = 0;
            for (int[] q : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) steep = Math.max(steep, h - hillHeight(b, x + q[0], z + q[1]));
            double d = hillD(x, z);
            for (int y = 1; y <= h; y++) {
                double n = b.noise(x, y, z);
                BlockState rock = y % 4 == 0 && n < 0.4 ? s(Blocks.ANDESITE) : n < 0.15 ? s(Blocks.TUFF) : n < 0.25 ? s(Blocks.COBBLESTONE) : s(Blocks.STONE);
                b.set(x, y, z, y >= h - 1 && steep <= 1 ? earth : rock);
            }
            if (d <= HILL_PLATEAU) b.set(x, h, z, d > HILL_PLATEAU - 1 ? SoulDetail.kerb() : floor);
            else if (steep <= 1) b.set(x, h, z, b.chance(x, h, z, 0.15) ? s(Blocks.MOSS_BLOCK) : grass);
            else if (steep <= 2 && b.chance(x, h, z, 0.4)) b.set(x, h, z, s(Blocks.MOSSY_COBBLESTONE));
        });
        b.columns(-R, -RZ, R, RZ, (x, z) -> {
            int h = hillHeight(b, x, z);
            double d = hillD(x, z);
            if (h <= 0 || d <= HILL_PLATEAU + 1 || Math.abs(x) <= 3) return;
            if (b.get(x, h, z).getBlock() == grass.getBlock() && b.chance(x, 650, z, 0.25)) b.setIfOpen(x, h + 1, z, b.chance(x, 651, z, 0.5) ? s(Blocks.FERN) : s(Blocks.SHORT_GRASS));
        });
        int[][] pines = {{-12, -28, 0}, {13, 22, 2}, {-15, 18, 1}, {10, -32, 3}, {-9, 30, 2}, {16, -6, 0}, {-14, -4, 1}, {12, 8, 3}};
        for (int[] p : pines) {
            if (!b.touches(p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3)) continue;
            Builder t = b.sub(p[0], hillHeight(b, p[0], p[1]), p[1], Rotation.NONE, 40 + p[2]);
            // every third tree a tall cedar among the pines
            if (Math.floorMod(p[0] + p[1], 3) == 0) SoulDetail.cedarTree(t, 0, 0, 12 + p[2]);
            else Detail.blackPine(t, 0, 0, 4 + p[2] % 2, p[2]);
        }

        // the stairs: straight flights north and south from the plateau down to the streets, cut through the rock
        int start = HILL_PLATEAU * HILL_STRETCH - 1;
        for (int sgn : new int[] {1, -1}) {
            Direction up = sgn > 0 ? NORTH : SOUTH;
            for (int i = start; ; i++) {
                int z = sgn * i;
                int y = HILL_TOP - (i - start);
                if (y < 1) break;
                for (int x = -2; x <= 2; x++) {
                    b.fill(x, 1, z, x, y - 1, z, core);
                    b.set(x, y, z, SiteBlocks.stair(SiteBlocks.ishidatamiStairs(), up, false));
                    b.air(x, y + 1, z, x, y + 5, z);
                }
                for (int x : new int[] {-3, 3}) {
                    b.fill(x, 1, z, x, y, z, SiteBlocks.riverStone());
                    b.set(x, y + 1, z, SiteBlocks.riverStoneWall());
                    if (i % 6 == 0) b.set(x, y + 2, z, Detail.stoneLantern());
                }
            }
        }

        // ---- the Sokyoku: a scaffold tower round the hanging halberd
        int y0 = HILL_TOP + 1;
        int sTop = SOKYOKU_TOP;
        BlockState beamX = Detail.strippedPine(Direction.Axis.X);
        BlockState beamZ = Detail.strippedPine(Direction.Axis.Z);
        for (int x : new int[] {-4, 4})
            for (int z : new int[] {-2, 2}) b.pillar(x, z, y0, sTop, Detail.pineLog(Y));
        for (int y = y0 + 5; y < sTop; y += 6) {
            b.fill(-5, y, -2, 5, y, -2, beamX);
            b.fill(-5, y, 2, 5, y, 2, beamX);
            b.fill(-4, y, -1, -4, y, 1, beamZ);
            b.fill(4, y, -1, 4, y, 1, beamZ);
        }
        for (int y = y0; y < sTop - 2; y += 6)
            for (int x : new int[] {-4, 4}) {
                b.set(x, y + 4, -1, SiteBlocks.stair(Detail.pineStairs(), NORTH, true));
                b.set(x, y + 4, 1, SiteBlocks.stair(Detail.pineStairs(), SOUTH, true));
            }
        b.fill(-7, sTop + 1, -2, 7, sTop + 1, 2, beamX);
        b.fill(-6, sTop + 2, -1, 6, sTop + 2, 1, Detail.orangeKawara());
        b.fill(-6, sTop + 3, 0, 6, sTop + 3, 0, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        for (int sgn : new int[] {-1, 1}) {
            b.fill(sgn * 8, sTop + 1, -2, sgn * 8, sTop + 1, 2, SiteBlocks.stair(Detail.pineStairs(), sgn > 0 ? WEST : EAST, true));
            b.set(sgn * 7, sTop + 2, 0, SiteBlocks.stair(Detail.orangeKawaraStairs(), sgn > 0 ? EAST : WEST, false));
        }
        // the halberd: chains from the crown, a gold guard, an iron blade narrowing to the point
        b.fill(-1, sTop - 3, 0, -1, sTop, 0, SiteBlocks.mc("iron_chain"));
        b.fill(1, sTop - 3, 0, 1, sTop, 0, SiteBlocks.mc("iron_chain"));
        b.fill(0, sTop - 6, 0, 0, sTop, 0, Detail.strippedPine(Y));
        b.fill(-2, sTop - 7, 0, 2, sTop - 7, 0, s(Blocks.GOLD_BLOCK));
        b.fill(-1, sTop - 10, 0, 1, sTop - 8, 0, SoulDetail.soulSilver());
        b.fill(0, sTop - 13, 0, 0, sTop - 11, 0, SoulDetail.soulSilver());
        b.set(0, sTop - 14, 0, SiteBlocks.with(SiteBlocks.mc("lightning_rod"), "facing", "down"));
        for (int[] q : new int[][] {{-6, -4}, {6, -4}, {-6, 4}, {6, 4}}) SoulDetail.tallToro(b, q[0], y0, q[1]);

        // the execution pier: a plank walk with rails out east over the cliff on tall posts, the binding post at its end
        int px = SOKYOKU_PIER;
        for (int x = HILL_PLATEAU; x <= px; x++) {
            b.fill(x, HILL_TOP, -1, x, HILL_TOP, 1, Detail.pinePlanks());
            b.set(x, HILL_TOP + 1, -2, Detail.pineFence());
            b.set(x, HILL_TOP + 1, 2, Detail.pineFence());
            if (Math.floorMod(x, 4) == 0)
                for (int z : new int[] {-2, 2}) {
                    int g = hillHeight(b, x, z);
                    b.fill(x, g + 1, z, x, HILL_TOP, z, Detail.pineLog(Y));
                }
        }
        b.fill(px + 1, HILL_TOP, -2, px + 1, HILL_TOP, 2, Detail.pinePlanks());
        b.pillar(px + 1, 0, HILL_TOP + 1, HILL_TOP + 7, Detail.pineLog(Y));
        b.fill(px + 1, HILL_TOP + 6, -2, px + 1, HILL_TOP + 6, 2, beamZ);
        b.set(px, HILL_TOP + 3, 0, SiteBlocks.mc("iron_chain"));
    }

    // ================================================================ the Senzaikyu

    /** Centre of the Senzaikyu (in the grounds frame), half width of its shaft, top of its shaft. */
    static final int SENZAIKYU_X = -47, SENZAIKYU_Z = -80, SENZAIKYU_R = 5, SENZAIKYU_TOP = 46;

    /**
     * The Senzaikyu, the white tower of penitence: a tall white shaft banded and cornered in Sekkiseki on a Sekkiseki
     * plinth, a small orange roof on top, and at the hill's height the cell: a bare Sekkiseki floor, a barred window, a
     * mat, a cup and a lantern. A long, narrow bridge runs from the cell door east to the Sokyoku plateau over the street
     * on white piers. Round its foot a yard of raked gravel. The tower is Sekkiseki on purpose: it seals.
     */
    private static void senzaikyu(Builder b) {
        int r = SENZAIKYU_R;
        int top = SENZAIKYU_TOP;
        int y0 = HILL_TOP;
        BlockState white = SiteBlocks.seireiteiWall();
        BlockState bricks = SoulDetail.sekkisekiBricks();
        Builder t = b.sub(SENZAIKYU_X, 0, SENZAIKYU_Z, Rotation.NONE, 47);
        // the yard: the cell (-47, -94) round the tower, raked gravel and moss
        int dz = -94 - SENZAIKYU_Z;
        t.columns(-CELL, dz - CELL, CELL, dz + CELL, (x, z) -> t.set(x, 0, z,
                pick(t, x, 0, z, 0.7, s(Blocks.GRAVEL), 0.15, s(Blocks.MOSS_BLOCK), SiteBlocks.soulGrass())));
        for (int[] q : new int[][] {{-9, -9}, {9, -9}, {-12, 4}, {12, 4}}) SoulDetail.tallToro(t, q[0], 1, q[1]);
        Detail.blackPine(t, -14, dz - 12, 5, 1);
        Detail.blackPine(t, 14, -22, 6, 3);
        // the shaft
        t.fill(-r - 2, 1, -r - 2, r + 2, 3, r + 2, bricks);
        t.fill(-r, 4, -r, r, top, r, white);
        for (int x : new int[] {-r, r})
            for (int z : new int[] {-r, r}) t.pillar(x, z, 4, top, bricks);
        for (int y = 12; y < top; y += 8) t.walls(-r, y, -r, r, y, r, bricks);
        SoulDetail.orangeRoof(t, -r, -r, r, r, top + 1, 1);
        // the cell at the bridge's height
        t.air(-r + 1, y0 + 1, -r + 1, r - 1, y0 + 7, r - 1);
        t.fill(-r + 1, y0, -r + 1, r - 1, y0, r - 1, bricks);
        t.air(r, y0 + 1, -1, r, y0 + 3, 1);
        t.fill(-1, y0 + 3, r, 1, y0 + 5, r, SoulDetail.sekkisekiBars());
        t.set(-2, y0 + 1, -2, SoulDetail.mat());
        t.set(-1, y0 + 1, -3, SoulDetail.teaCup());
        t.set(-r + 1, y0 + 1, r - 1, SiteBlocks.spiritLantern());
        t.set(0, y0 + 7, 0, SoulDetail.hangingLamp());
        t.fill(-r + 1, y0 + 8, -r + 1, r - 1, y0 + 8, r - 1, white);

        // the bridge, in the grounds frame: deck at the hill's height from the cell door to the plateau
        Builder h = hill(b);
        int x1 = SENZAIKYU_X + r + 1;
        int x2 = -4;
        int bz = SENZAIKYU_Z;
        for (int x = x1; x <= x2; x++) {
            b.fill(x, y0, bz - 1, x, y0, bz + 1, SiteBlocks.seireiteiFloor());
            b.fill(x, y0 - 1, bz - 1, x, y0 - 1, bz + 1, white);
            b.air(x, y0 + 1, bz - 1, x, y0 + 4, bz + 1);
            b.set(x, y0 + 1, bz - 2, SoulDetail.sekkisekiBars());
            b.set(x, y0 + 1, bz + 2, SoulDetail.sekkisekiBars());
            b.set(x, y0, bz - 2, white);
            b.set(x, y0, bz + 2, white);
            if (Math.floorMod(x - x1, 9) == 4) {
                // a white pier down to the ground (or to the hill's slope), a lantern hung under the deck
                int g = Math.max(0, hillHeight(h, x, bz - HILL_Z));
                b.fill(x, g + 1, bz - 1, x, y0 - 2, bz + 1, white);
                b.fill(x, g + 1, bz - 1, x, g + 2, bz + 1, SiteBlocks.riverStone());
                b.set(x, y0 + 2, bz - 2, SoulDetail.lamp());
                b.set(x, y0 + 2, bz + 2, SoulDetail.lamp());
            }
        }
    }

    // ================================================================ barracks

    /**
     * One division's barracks in its own frame (gate at -z): a walled yard with a duel ring (radius 8, centred on the
     * captain's home), a hall in Seireitei style with the division number above its door and two division banners
     * before it, sword stands and a chest inside, the captain (if the division has one) beside the ring and 1-4
     * unseated Soul Reapers. Each division's yard and hall have their own character.
     */
    private static void barracks(Builder b, Div div) {
        int W = YARD;
        int D = YARD;
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState floor = SiteBlocks.ishidatami();
        boolean grand = div == Div.FIRST;
        // the First's hall is floored in black lacquer
        BlockState planks = grand ? SiteBlocks.blackLacquer() : SiteBlocks.rukonPlanks();
        BlockState lantern = div == Div.SECOND ? SiteBlocks.spiritLantern() : SoulDetail.lamp();
        int R = 8;
        int ringZ = -D + 11;
        int hz1 = ringZ + R + 4;
        int hz2 = D - 3;
        int hw = grand ? W - 4 : W - 5;
        int top = grand ? 13 : 12;

        // the yard floor, then the ring marked in it
        b.columns(-W + 1, -D + 1, W - 1, D - 1, (x, z) -> b.set(x, 0, z, yardFloor(b, div, x, z, floor)));
        BlockState ringLine = SiteBlocks.mc(div.colour + "_concrete");
        BlockState ringIn = div == Div.ELEVENTH ? s(Blocks.COARSE_DIRT) : s(Blocks.SMOOTH_SANDSTONE);
        b.columns(-R - 1, ringZ - R - 1, R + 1, ringZ + R + 1, (x, z) -> {
            double d = Math.sqrt(x * x + (z - ringZ) * (z - ringZ));
            if (d <= R + 0.5) b.set(x, 0, z, d >= R - 0.5 ? ringLine : ringIn);
        });

        // the yard wall with its tiled cap, the roofed gate, the division's colour hung either side of it
        SoulDetail.seireiteiWall(b, -W, -D, W, D, YARD_WALL_H, 0);
        if (div == Div.ELEVENTH) {
            // the Eleventh's wall is battered: chunks knocked out, cracked stone patched in
            b.columns(-W - 1, -D - 1, W + 1, D + 1, (x, z) -> {
                if (Math.abs(x) != W && Math.abs(z) != D) return;
                double n = b.noise(x, 3, z);
                if (n < 0.08) b.air(x, 3, z, x, YARD_WALL_H + 3, z);
                else if (n < 0.2) b.set(x, 3, z, SiteBlocks.weatheredPlaster());
            });
        }
        SoulDetail.roofedGate(b, -D, 3, YARD_WALL_H);
        BlockState flag = SiteBlocks.mc(div.colour + "_wool");
        for (int x : new int[] {-6, 6}) b.fill(x, 2, -D - 1, x, YARD_WALL_H - 1, -D - 1, flag);

        // the hall on a pale plinth: engawa, dark posts proud of white walls, shoji, an orange hip roof
        int fy = 2;
        b.fill(-hw - 2, 1, hz1 - 1, hw + 2, fy - 1, hz2 + 2, SiteBlocks.riverStone());
        int ridge = SoulDetail.hall(b, -hw, hz1, hw, hz2, fy, top, 2, 5, planks);
        SoulDetail.shojiBand(b, -hw, hz1, hw, hz2, 5, fy + 2, fy + 4);
        SoulDetail.shojiBand(b, -hw, hz1, hw, hz2, 5, top - 2, top - 2);
        SoulDetail.doorway(b, 0, 1, hz1, fy + 1, fy + 3);
        SoulDetail.steps(b, -3, 3, hz1 - 2, fy, SiteBlocks.ishidatamiStairs(), SiteBlocks.riverStone());
        if (grand) {
            // the First's hall wears gold on its ridge ends and a second, smaller roof over the ridge
            b.fill(-hw + 6, ridge - 1, (hz1 + hz2) / 2 - 1, hw - 6, ridge + 1, (hz1 + hz2) / 2 + 1, wall);
            SoulDetail.orangeRoof(b, -hw + 6, (hz1 + hz2) / 2 - 1, hw - 6, (hz1 + hz2) / 2 + 1, ridge + 2, 1);
            b.set(-hw + 5, ridge + 3, (hz1 + hz2) / 2, s(Blocks.GOLD_BLOCK));
            b.set(hw - 5, ridge + 3, (hz1 + hz2) / 2, s(Blocks.GOLD_BLOCK));
        }
        plaque(b, div.number, hz1, top);
        for (int x : new int[] {-3, 3}) b.set(x, top, hz1 - 1, SoulDetail.hangingLamp());
        // the division's banners either side of the steps, facing the gate
        for (int x : new int[] {-5, 5}) b.set(x, 1, hz1 - 3, SoulDetail.banner(div.number, NORTH));

        // inside: a runner to the dais, the chest, and the division's furnishing along both walls
        int ix = hw - 2;
        int iz2 = hz2 - 2;
        b.fill(-1, fy + 1, hz1 + 2, 1, fy + 1, iz2 - 2, SiteBlocks.mc(div.colour + "_carpet"));
        b.fill(-4, fy + 1, iz2 - 1, 4, fy + 1, iz2, SiteBlocks.slab(Detail.pineSlab(), false));
        b.chest(0, fy + 1, iz2, NORTH, div.table);
        b.fill(-3, fy + 2, iz2, -2, fy + 2, iz2, Detail.tatami());
        b.set(3, fy + 2, iz2, Detail.bonsai());
        for (int sgn : new int[] {-1, 1}) {
            int x = sgn * ix;
            Direction in = sgn < 0 ? EAST : WEST;
            for (int z = hz1 + 3; z <= iz2 - 1; z += 2) {
                switch (div) {
                    case FOURTH -> {
                        // the relief station's sick bay: mats laid out as beds, a kettle by each
                        b.set(x, fy + 1, z, SoulDetail.mat());
                        b.set(x - sgn, fy + 1, z, SoulDetail.mat());
                        if (Math.floorMod(z - hz1, 4) == 3) b.set(x, fy + 1, z + 1, SoulDetail.kettle(in));
                    }
                    case TWELFTH -> {
                        // the research institute's benches: spirit steel under glowing lamps
                        b.set(x, fy + 1, z, SoulDetail.spiritSteel());
                        b.set(x, fy + 2, z, SoulDetail.reishiLamp());
                        b.set(x, fy + 1, z + 1, s(Blocks.BREWING_STAND));
                    }
                    default -> b.set(x, fy + 1, z, Math.floorMod(z - hz1, 4) == 3 ? SiteBlocks.swordRack(in) : SoulDetail.swordStand(in));
                }
            }
            b.fill(x, fy + 3, hz1 + 3, x, fy + 3, iz2 - 1, SiteBlocks.slab(Detail.pineSlab(), true));
            b.set(x, fy + 4, hz1 + 3, lantern);
            b.set(x, fy + 4, iz2 - 1, lantern);
        }
        b.set(-3, fy + 2, iz2 - 1, lantern);
        b.set(3, fy + 2, iz2 - 1, SoulDetail.teapot(NORTH));
        if (grand) {
            // byobu screens at the ends of the dais, the war drums either side of the hall's steps
            for (int x : new int[] {-6, -5, 5, 6}) b.set(x, fy + 1, iz2, SiteBlocks.byobu(NORTH));
            for (int x : new int[] {-8, 8}) b.set(x, 1, hz1 - 3, SiteBlocks.taikoDrum(NORTH));
        }
        for (int x = -hw + 5; x <= hw - 5; x += 5)
            for (int z = hz1 + 4; z <= iz2 - 2; z += 5) b.set(x, top, z, SoulDetail.hangingLamp());

        // light in the yard
        for (int x : new int[] {-W + 2, W - 2}) {
            SoulDetail.tallToro(b, x, 1, -D + 2);
            SoulDetail.tallToro(b, x, 1, hz1 - 2);
        }
        yardCharacter(b, div, W, D, ringZ, R, hz1, lantern);

        // residents: Soul Reapers, and the captain beside the ring with the ring as his home
        int n = div.captain.isEmpty() ? 1 + b.random.nextInt(3) : 2 + b.random.nextInt(3);
        int[][] spots = {{-W + 4, ringZ}, {W - 4, ringZ}, {-6, hz1 - 2}, {6, hz1 - 2}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], Site.SOUL_REAPERS, i < n);
        if (!div.captain.isEmpty()) b.guardHome(R + 2, 1, ringZ, div.captain, true, 0, 1, ringZ, 24);
    }

    private static BlockState yardFloor(Builder b, Div div, int x, int z, BlockState floor) {
        return switch (div) {
            case FIRST -> Math.abs(x) == 2 ? SoulDetail.kerb() : Math.abs(x) < 2 ? Detail.engawa() : floor;
            case SECOND -> pick(b, x, 0, z, 0.55, s(Blocks.POLISHED_BLACKSTONE), 0.3, s(Blocks.DEEPSLATE_TILES), floor);
            case SIXTH -> Math.abs(x) <= 1 ? s(Blocks.SMOOTH_STONE) : floor;
            case TENTH -> Math.abs(x) <= 1 ? s(Blocks.PACKED_ICE) : pick(b, x, 0, z, 0.12, s(Blocks.SNOW_BLOCK), 0, floor, floor);
            case ELEVENTH -> {
                double n = b.noise(x, 0, z);
                yield n < 0.14 ? SiteBlocks.riverStone() : n < 0.26 ? s(Blocks.GRAVEL) : n < 0.34 ? s(Blocks.COBBLESTONE)
                        : n < 0.42 ? s(Blocks.COARSE_DIRT) : n < 0.46 ? SiteBlocks.mc("black_concrete") : floor;
            }
            case SEVENTH -> Math.abs(x) >= 10 ? pick(b, x, 0, z, 0.85, s(Blocks.GRAVEL), 0.1, s(Blocks.MOSS_BLOCK), floor) : floor;
            case THIRD, EIGHTH, THIRTEENTH -> Math.abs(x) >= 10 ? pick(b, x, 0, z, 0.7, SiteBlocks.soulGrass(), 0.1, s(Blocks.MOSS_BLOCK), floor) : floor;
            default -> Math.abs(x) <= 1 ? Detail.engawa() : floor;
        };
    }

    /**
     * What makes each yard its own, in the two side plots beside the ring (|x| 11-17, z -17 to 1): persimmons, a herb
     * garden and a healing spring, koi, a stone garden, a tea pavilion, notice boards, laboratories, Ugendo's pond, and
     * the old ones: cherry trees, ice, scars, bareness, grandeur.
     */
    private static void yardCharacter(Builder b, Div div, int W, int D, int ringZ, int R, int hz1, BlockState lantern) {
        switch (div) {
            case THIRD -> {
                // Ichimaru's persimmons, hung to dry
                for (int sgn : new int[] {-1, 1}) {
                    SoulDetail.persimmonTree(b, sgn * 14, -14, 4);
                    SoulDetail.persimmonTree(b, sgn * 14, -3, 4);
                    SoulDetail.dryingRack(b, sgn > 0 ? 11 : -17, sgn > 0 ? 17 : -11, -9);
                }
            }
            case FOURTH -> {
                // the relief station: herb beds and a white healing spring
                for (int sgn : new int[] {-1, 1}) {
                    for (int x = 12; x <= 16; x++)
                        for (int z = -16; z <= -10; z++) {
                            int wx = sgn * x;
                            boolean edge = x == 12 || x == 16 || z == -16 || z == -10;
                            b.set(wx, 0, z, edge ? Detail.pineLog(x == 12 || x == 16 ? Direction.Axis.Z : Direction.Axis.X)
                                    : SiteBlocks.with(s(Blocks.FARMLAND), "moisture", "7"));
                            if (!edge) b.set(wx, 1, z, SoulDetail.crop("healing_herb_crop", (int) (b.noise(wx, 1, z) * 4)));
                        }
                    b.columns(sgn * 12, -7, sgn * 16, -3, (x, z) -> {
                        boolean rim = Math.abs(x) == 12 || Math.abs(x) == 16 || z == -7 || z == -3;
                        b.set(x, -1, z, SoulDetail.footing());
                        b.set(x, 0, z, rim ? SoulDetail.footing() : SiteBlocks.healingSpring());
                    });
                    b.set(sgn * 14, 1, -2, SoulDetail.kettle(NORTH));
                }
            }
            case FIFTH -> {
                // a quiet koi pond each side, basins and bonsai on plinths
                for (int sgn : new int[] {-1, 1}) {
                    b.columns(sgn * 12, -15, sgn * 16, -6, (x, z) -> {
                        boolean rim = Math.abs(x) == 12 || Math.abs(x) == 16 || z == -15 || z == -6;
                        b.set(x, -2, z, SoulDetail.footing());
                        b.set(x, -1, z, rim ? SoulDetail.footing() : s(Blocks.WATER));
                        b.set(x, 0, z, rim ? s(Blocks.MOSSY_COBBLESTONE) : s(Blocks.WATER));
                        if (!rim && b.chance(x, 1, z, 0.12)) b.set(x, 1, z, s(Blocks.LILY_PAD));
                    });
                    for (int z : new int[] {-13, -9}) b.set(sgn * 11, 1, z, SoulDetail.koiBasin());
                    SoulDetail.shishiOdoshi(b, sgn * 17, -11, sgn > 0 ? WEST : EAST);
                    b.set(sgn * 14, 1, -3, SoulDetail.footing());
                    b.set(sgn * 14, 2, -3, Detail.bonsai());
                }
            }
            case SEVENTH -> {
                // a raked stone garden with rocks and a pine
                for (int[] q : new int[][] {{13, -14}, {15, -8}, {-13, -12}, {-15, -5}}) {
                    b.set(q[0], 1, q[1], s(Blocks.MOSSY_COBBLESTONE));
                    b.set(q[0] + 1, 1, q[1], s(Blocks.COBBLESTONE));
                    b.set(q[0], 2, q[1], s(Blocks.MOSSY_COBBLESTONE));
                }
                SoulDetail.mapleTree(b, 14, -3, 6);
                Detail.blackPine(b, -14, -15, 5, 3);
                b.set(-14, 1, -9, SoulDetail.footing());
                b.set(-14, 2, -9, Detail.bonsai());
            }
            case EIGHTH -> {
                // a tea pavilion with its pot and cups each side, cherry trees, petals
                for (int sgn : new int[] {-1, 1}) {
                    SoulDetail.azumaya(b, sgn * 14, -9, 0);
                    b.set(sgn * 14, 1, -9, SoulDetail.teapot(NORTH));
                    b.set(sgn * 13, 1, -9, SoulDetail.teaCup());
                    b.set(sgn * 15, 1, -9, SoulDetail.teaCup());
                    cherry(b, sgn * 14, -16);
                    cherry(b, sgn * 14, -2);
                }
            }
            case NINTH -> {
                // the notice boards of the Seireitei Communication, a lectern and the press's shelves
                for (int sgn : new int[] {-1, 1}) {
                    int x0 = sgn * 14;
                    b.pillar(x0 - 2, -12, 1, 4, Detail.pineLog(Y));
                    b.pillar(x0 + 2, -12, 1, 4, Detail.pineLog(Y));
                    b.fill(x0 - 1, 2, -12, x0 + 1, 4, -12, SiteBlocks.mc("white_wool"));
                    b.set(x0, 3, -12, SiteBlocks.mc("black_wool"));
                    b.fill(x0 - 2, 5, -12, x0 + 2, 5, -12, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
                    b.set(x0, 1, -9, s(Blocks.LECTERN));
                    b.fill(x0 - 2, 1, -5, x0 + 2, 2, -5, s(Blocks.BOOKSHELF));
                    b.fill(x0 - 2, 3, -5, x0 + 2, 3, -5, SiteBlocks.slab(Detail.pineSlab(), false));
                }
            }
            case TWELFTH -> {
                // the Research and Development Institute: squat white laboratories with glowing tanks
                for (int sgn : new int[] {-1, 1}) {
                    int xa = sgn > 0 ? 11 : -17;
                    int xb = sgn > 0 ? 17 : -11;
                    b.fill(xa, 1, -16, xb, 5, -7, SiteBlocks.seireiteiWall());
                    b.air(xa + 1, 1, -15, xb - 1, 4, -8);
                    for (int x : new int[] {xa, xb})
                        for (int z : new int[] {-16, -7}) b.pillar(x, z, 1, 5, SoulDetail.spiritSteel());
                    b.fill(xa, 5, -16, xb, 5, -7, SoulDetail.soulSilver());
                    b.fill(xa + 1, 6, -15, xb - 1, 6, -8, SoulDetail.footing());
                    for (int z = -14; z <= -9; z += 2) {
                        b.set(xa, 3, z, SoulDetail.reishiCrystal());
                        b.set(xb, 3, z, SoulDetail.reishiCrystal());
                    }
                    int door = sgn > 0 ? xa : xb;
                    b.air(door, 1, -12, door, 2, -11);
                    b.set(sgn * 14, 1, -12, SoulDetail.spiritSteel());
                    b.set(sgn * 14, 2, -12, SoulDetail.reishiLamp());
                    b.set(sgn * 13, 1, -14, s(Blocks.BREWING_STAND));
                    b.set(sgn * 15, 1, -10, s(Blocks.CAULDRON));
                    for (int x : new int[] {xa + 1, xb - 1}) b.set(x, 7, -11, SoulDetail.reishiLamp());
                    // a tank of reishi in front: spirit steel bands round a crystal core
                    b.pillar(sgn * 14, -3, 1, 3, SoulDetail.reishiCrystal());
                    b.set(sgn * 14, 4, -3, SoulDetail.spiritSteel());
                    for (int[] q : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                        b.set(sgn * 14 + q[0], 1, -3 + q[1], SoulDetail.spiritSteel());
                        b.set(sgn * 14 + q[0], 2, -3 + q[1], s(Blocks.IRON_BARS));
                    }
                }
            }
            case THIRTEENTH -> {
                // Ugendo: a pond on the east side with a little house on posts over the water; a pine on the west
                b.columns(10, -17, 17, -2, (x, z) -> {
                    boolean rim = x == 10 || x == 17 || z == -17 || z == -2;
                    b.set(x, -2, z, SoulDetail.footing());
                    b.set(x, -1, z, rim ? SoulDetail.footing() : s(Blocks.WATER));
                    b.set(x, 0, z, rim ? s(Blocks.MOSSY_COBBLESTONE) : s(Blocks.WATER));
                });
                for (int dx : new int[] {-2, 2})
                    for (int dz : new int[] {-2, 2}) b.pillar(14 + dx, -10 + dz, -1, 0, Detail.pineLog(Y));
                SoulDetail.azumaya(b, 14, -10, 1);
                b.set(14, 2, -10, SoulDetail.mat());
                b.set(13, 2, -9, SoulDetail.teaCup());
                for (int z = -1; z >= -6; z--) b.set(11, 1, z, SiteBlocks.slab(Detail.pineSlab(), false));
                b.set(11, 1, -7, Detail.pinePlanks());
                b.set(12, 1, -7, Detail.pinePlanks());
                SoulDetail.cedarTree(b, -14, -12, 15);
                b.set(-14, 1, -4, SoulDetail.koiBasin());
                SoulDetail.shishiOdoshi(b, 9, -9, EAST);
            }
            case SIXTH -> {
                for (int x : new int[] {-W + 5, W - 5})
                    for (int z : new int[] {-D + 5, hz1 - 3}) cherry(b, x, z);
                for (int z : new int[] {ringZ - 4, ringZ + 4}) {
                    SoulDetail.tallToro(b, -R - 3, 1, z);
                    SoulDetail.tallToro(b, R + 3, 1, z);
                }
            }
            case TENTH -> {
                for (int x = -W + 1; x <= W - 1; x++)
                    for (int z = -D + 1; z <= D - 1; z++) {
                        double dr = Math.sqrt(x * x + (z - ringZ) * (z - ringZ));
                        if (dr > R + 1 && Math.abs(x) > 1 && z < hz1 - 2 && b.chance(x, 1, z, 0.15)) b.setIfOpen(x, 1, z, s(Blocks.SNOW));
                    }
                for (int[] q : new int[][] {{-W + 3, -D + 3}, {W - 3, -D + 3}, {-W + 3, hz1 - 4}, {W - 3, hz1 - 4}}) {
                    int h = 3 + (int) (b.noise(q[0], 7, q[1]) * 3);
                    b.pillar(q[0], q[1], 1, h, s(Blocks.PACKED_ICE));
                    b.set(q[0], h + 1, q[1], s(Blocks.BLUE_ICE));
                }
                b.set(-4, 7, -D, SiteBlocks.mc("light_blue_concrete"));
                b.set(4, 7, -D, SiteBlocks.mc("light_blue_concrete"));
            }
            case ELEVENTH -> {
                for (int i = 0; i < 6; i++) {
                    int x = b.random.nextInt(2 * W - 4) - W + 2;
                    int z = b.random.nextInt(2 * D - 4) - D + 2;
                    if (Math.abs(x) <= R + 1 && Math.abs(z - ringZ) <= R + 1) continue;
                    if (z >= hz1 - 2) continue;
                    b.set(x, 1, z, s(Blocks.COBBLESTONE));
                    if (b.chance(x, 2, z, 0.5)) b.set(x, 2, z, SiteBlocks.slab(Blocks.COBBLESTONE_SLAB, false));
                }
                b.dummy(-W + 3, 1, -D + 6, SOUTH);
                b.dummy(W - 3, 1, -D + 8, SOUTH);
            }
            case SECOND -> {
                // spare: a single dark training post and nothing else
                b.pillar(-W + 4, -D + 4, 1, 3, Detail.pineFence());
                b.set(-W + 4, 4, -D + 4, SiteBlocks.mc("black_carpet"));
            }
            case FIRST -> {
                for (int x : new int[] {-6, 6}) {
                    b.set(x, 1, hz1 - 4, s(Blocks.POLISHED_BLACKSTONE));
                    b.set(x, 2, hz1 - 4, s(Blocks.CAMPFIRE));
                }
                for (int x : new int[] {-W + 4, W - 4}) {
                    b.pillar(x, ringZ, 1, 2, SoulDetail.footing());
                    b.set(x, 3, ringZ, s(Blocks.GOLD_BLOCK));
                    b.set(x, 4, ringZ, lantern);
                }
                for (int sgn : new int[] {-1, 1}) {
                    cherry(b, sgn * 14, -15);
                    b.set(sgn * 14, 1, -6, SoulDetail.footing());
                    b.set(sgn * 14, 2, -6, Detail.bonsai());
                }
            }
        }
    }

    private static void cherry(Builder b, int x, int z) {
        b.blob(x, 6, z, 2.6, 1.8, 2.6, SiteBlocks.leaves(Blocks.CHERRY_LEAVES), null, 0.3);
        b.pillar(x, z, 1, 5, log(Blocks.CHERRY_LOG, Y));
        b.setIfOpen(x + 1, 1, z, SiteBlocks.mc("pink_petals"));
    }

    /** 3 x 5 digits, top row first. */
    private static final String[][] DIGITS = {
            {"###", "#.#", "#.#", "#.#", "###"}, {".#.", "##.", ".#.", ".#.", "###"}, {"###", "..#", "###", "#..", "###"},
            {"###", "..#", ".##", "..#", "###"}, {"#.#", "#.#", "###", "..#", "..#"}, {"###", "#..", "###", "..#", "###"},
            {"###", "#..", "###", "#.#", "###"}, {"###", "..#", "..#", "..#", "..#"}, {"###", "#.#", "###", "#.#", "###"},
            {"###", "#.#", "###", "..#", "###"}};

    /**
     * The division number in white on a black board framed in dark wood, set into the hall's front wall (z) over the
     * door, its top row at {@code yTop}. Read from the yard (looking +z), left to right runs towards -x.
     */
    private static void plaque(Builder b, int number, int z, int yTop) {
        String text = Integer.toString(number);
        int w = text.length() * 4 - 1;
        int left = (w + 1) / 2;
        BlockState board = SiteBlocks.mc("black_wool");
        BlockState ink = SiteBlocks.mc("white_wool");
        BlockState frame = Detail.pinePlanks();
        int y0 = yTop - 6;
        b.fill(-left, y0, z, left, yTop, z, frame);
        b.fill(-left + 1, y0 + 1, z, left - 1, yTop - 1, z, board);
        for (int c = 0; c < text.length(); c++) {
            String[] glyph = DIGITS[text.charAt(c) - '0'];
            for (int row = 0; row < 5; row++)
                for (int col = 0; col < 3; col++) {
                    if (glyph[row].charAt(col) != '#') continue;
                    int x = left - 1 - (c * 4 + col);
                    b.set(x, yTop - 1 - row, z, ink);
                }
        }
    }

    // ================================================================ the Central 46

    /**
     * The Central 46 compound in its own frame (gate at -z): a tall white wall with a Sekkiseki dado (the court is
     * sealed), a roofed gate, two kura of the Seijotokyorin, and the Chamber: a great hall on a plinth whose inside is
     * a round amphitheatre of three tiers of seats round a Sekkiseki floor where the accused stands, the archive chests
     * on the top tier at the back.
     */
    private static void central46(Builder c) {
        int W = YARD;
        int h = 7;
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState bricks = SoulDetail.sekkisekiBricks();
        c.columns(-W + 1, -W + 1, W - 1, W - 1, (x, z) -> c.set(x, 0, z, Math.abs(x) <= 2 && z < -7
                ? (Math.abs(x) == 2 ? SoulDetail.kerb() : Detail.engawa()) : floor));
        SoulDetail.seireiteiWall(c, -W, -W, W, W, h, 0);
        c.walls(-W, 2, -W, W, 3, W, bricks);
        SoulDetail.roofedGate(c, -W, 2, h);

        // the Chamber
        int x1 = -14, x2 = 14, z1 = -6, z2 = 16, fy = 2, top = 13;
        c.fill(x1 - 2, 1, z1 - 1, x2 + 2, fy - 1, z2 + 2, SiteBlocks.riverStone());
        SoulDetail.hall(c, x1, z1, x2, z2, fy, top, 2, 4, floor);
        SoulDetail.shojiBand(c, x1, z1, x2, z2, 4, top - 3, top - 2);
        SoulDetail.doorway(c, 0, 1, z1, fy + 1, fy + 3);
        SoulDetail.steps(c, -3, 3, z1 - 2, fy, SiteBlocks.ishidatamiStairs(), SiteBlocks.riverStone());
        plaque(c, 46, z1, top);
        int cz = 6;
        c.columns(x1 + 2, z1 + 2, x2 - 2, z2 - 2, (x, z) -> {
            double d = Math.hypot(x, (z - cz) * 1.2);
            boolean aisle = Math.abs(x) <= 1 && z < cz;
            int tier = aisle || d < 5 ? 0 : d < 7 ? 1 : d < 9 ? 2 : 3;
            for (int y = fy + 1; y <= fy + tier; y++) c.set(x, y, z, floor);
            boolean front = (tier == 1 && d < 5.9) || (tier == 2 && d < 7.9) || (tier == 3 && d < 9.9);
            if (front) c.set(x, fy + tier + 1, z, Detail.zabuton());
        });
        // the floor of the accused: Sekkiseki, ringed in the court's colour
        c.columns(-1, cz - 1, 1, cz + 1, (x, z) -> c.set(x, fy, z, bricks));
        c.chest(-3, fy + 4, z2 - 2, NORTH, "seireitei_archive");
        c.chest(3, fy + 4, z2 - 2, NORTH, "seireitei_archive");
        c.set(0, fy + 4, z2 - 2, SoulDetail.banner(1, NORTH));
        for (int x = -9; x <= 9; x += 6)
            for (int z = z1 + 3; z <= z2 - 3; z += 6) c.set(x, top, z, SoulDetail.hangingLamp());

        // the Seijotokyorin's storehouses, lanterns along the walk, two guards at the gate
        SoulDetail.kura(c.sub(-14, 0, -13, Rotation.NONE, 461), 2, 2, 5);
        SoulDetail.kura(c.sub(14, 0, -13, Rotation.NONE, 462), 2, 2, 5);
        for (int z : new int[] {-16, -11}) {
            SoulDetail.tallToro(c, -4, 1, z);
            SoulDetail.tallToro(c, 4, 1, z);
        }
        c.guard(-4, 1, -W + 2, Site.SOUL_REAPERS);
        c.guard(4, 1, -W + 2, Site.SOUL_REAPERS);
    }

    // ================================================================ the Kuchiki manor

    /**
     * The Kuchiki manor in its own frame (gate at -z): a white wall, a roofed gate, a long hall on a plinth with an
     * engawa, divided by shoji and a fusuma door into a tea room (low table, cushions, teapot and cups, a kettle over a
     * sunken hearth) and a sword room with the Sixth's banner; a pond with an arched bridge and koi basins, cherry
     * trees for Senbonzakura, a kura, stone lanterns.
     */
    private static void kuchikiManor(Builder k) {
        int W = YARD;
        BlockState floor = SiteBlocks.seireiteiFloor();
        k.columns(-W + 1, -W + 1, W - 1, W - 1, (x, z) -> k.set(x, 0, z,
                pick(k, x, 0, z, 0.6, SiteBlocks.soulGrass(), 0.2, s(Blocks.GRAVEL), s(Blocks.MOSS_BLOCK))));
        SoulDetail.seireiteiWall(k, -W, -W, W, W, 5, 0);
        SoulDetail.roofedGate(k, -W, 2, 5);
        k.fill(-1, 0, -W, 1, 0, -8, SiteBlocks.ishidatami());
        k.fill(-5, 0, -9, 1, 0, -8, SiteBlocks.ishidatami());

        // the house
        int x1 = -15, x2 = 5, z1 = -4, z2 = 12, fy = 2, top = 8;
        k.fill(x1 - 2, 1, z1 - 1, x2 + 2, fy - 1, z2 + 2, SiteBlocks.riverStone());
        SoulDetail.hall(k, x1, z1, x2, z2, fy, top, 2, 4, SiteBlocks.blackLacquer());
        SoulDetail.shojiBand(k, x1, z1, x2, z2, 4, fy + 2, fy + 4);
        SoulDetail.doorway(k, -5, 1, z1, fy + 1, fy + 3);
        SoulDetail.steps(k, -6, -4, z1 - 3, fy, SiteBlocks.ishidatamiStairs(), SiteBlocks.riverStone());
        k.fill(x1 + 2, fy + 1, z1 + 2, x2 - 2, fy + 1, z2 - 2, Detail.tatami());
        // the partition: shoji with a fusuma door
        k.fill(-6, fy + 1, z1 + 2, -6, top - 1, z2 - 2, Detail.shoji());
        k.air(-6, fy + 1, 4, -6, fy + 2, 4);
        SoulDetail.door(k, -6, fy + 1, 4, EAST, "bleachmod:fusuma_door", Blocks.BIRCH_DOOR);
        // the tea room
        k.set(-10, fy + 1, 4, Detail.teaTable());
        k.set(-11, fy + 1, 4, Detail.zabuton());
        k.set(-9, fy + 1, 4, Detail.zabuton());
        k.set(-10, fy + 1, 6, SoulDetail.teapot(NORTH));
        k.set(-11, fy + 1, 6, SoulDetail.teaCup());
        k.set(-9, fy + 1, 6, SoulDetail.teaCup());
        k.set(-12, fy, 9, s(Blocks.CAMPFIRE));
        k.set(-12, fy + 1, 9, SoulDetail.kettle(NORTH));
        k.set(x1 + 2, fy + 1, z2 - 2, Detail.bonsai());
        k.set(x1 + 2, fy + 1, 0, SiteBlocks.byobu(EAST));
        k.set(x1 + 2, fy + 1, 1, SiteBlocks.byobu(EAST));
        // the sword room
        k.set(0, fy + 1, z2 - 2, SoulDetail.banner(6, NORTH));
        for (int x : new int[] {-3, 3}) k.set(x, fy + 1, z2 - 2, SoulDetail.swordStand(NORTH));
        k.set(x2 - 2, fy + 1, z1 + 2, Detail.bonsai());
        k.set(x2 - 2, fy + 1, 4, SiteBlocks.byobu(WEST));
        k.set(x2 - 2, fy + 1, 5, SiteBlocks.byobu(WEST));
        for (int x : new int[] {-11, -1})
            for (int z : new int[] {1, 8}) k.set(x, top, z, SoulDetail.hangingLamp());

        // the pond with its arched bridge running north-south, koi basins on the bank
        int px = 11, pz = -10;
        k.columns(px - 7, pz - 6, px + 7, pz + 6, (x, z) -> {
            double d = Math.hypot((x - px) / 6.0, (z - pz) / 4.5);
            if (d <= 1.0) {
                k.set(x, -2, z, SoulDetail.footing());
                k.set(x, -1, z, s(Blocks.WATER));
                k.set(x, 0, z, s(Blocks.WATER));
                if (d < 0.8 && k.chance(x, 1, z, 0.07)) k.set(x, 1, z, s(Blocks.LILY_PAD));
            } else if (d <= 1.2) {
                k.set(x, 0, z, k.chance(x, 0, z, 0.35) ? s(Blocks.MOSSY_COBBLESTONE) : SiteBlocks.riverStone());
            }
        });
        for (int z = pz - 6; z <= pz + 6; z++) {
            int az = Math.abs(z - pz);
            int y = az >= 4 ? 1 : 2;
            boolean half = az == 5 || az == 3;
            k.set(px, y, z, half ? SiteBlocks.slab(Detail.pineSlab(), false) : Detail.pinePlanks());
            k.set(px - 1, y + 1, z, Detail.pineFence());
            k.set(px + 1, y + 1, z, Detail.pineFence());
            if (az == 6) k.set(px, 1, z, SiteBlocks.slab(Detail.pineSlab(), false));
        }
        for (int[] q : new int[][] {{4, -13}, {4, -7}, {18 - 1, -12}}) k.set(q[0], 1, q[1], SoulDetail.koiBasin());
        SoulDetail.shishiOdoshi(k, 17, -8, WEST);

        SoulDetail.kura(k.sub(13, 0, 8, Rotation.NONE, 181), 2, 2, 5);
        cherry(k, 15, -16 + 1);
        cherry(k, -15, -15);
        cherry(k, -10, -12);
        SoulDetail.mapleTree(k, -16, 16, 6);
        SoulDetail.tallToro(k, -3, 1, -15);
        SoulDetail.tallToro(k, 3, 1, -15);
        SoulDetail.tallToro(k, 4, 1, -2);
        SoulDetail.tsukubai(k, -9, -7);
        k.guard(2, 1, -12, Site.SOUL_REAPERS);
    }

    // ================================================================ the Academy annex and the garden

    /** The Shin'o Academy annex in its own frame: a walled court, a classroom and an archive of books with 4-6 chests. */
    private static void academyAnnex(Builder b) {
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState lantern = SoulDetail.lamp();
        int W = 18;
        b.columns(-W + 1, -W + 1, W - 1, W - 1, (x, z) -> b.set(x, 0, z, Math.abs(x) <= 1 ? Detail.engawa()
                : z < -6 && Math.abs(x) > 4 ? pick(b, x, 0, z, 0.85, s(Blocks.GRAVEL), 0, floor, floor) : floor));
        SoulDetail.seireiteiWall(b, -W, -W, W, W, YARD_WALL_H, 0);
        SoulDetail.roofedGate(b, -W, 2, YARD_WALL_H);

        int x1 = -15;
        int x2 = 15;
        int z1 = -4;
        int z2 = 14;
        int fy = 2;
        int top = 9;
        b.fill(x1 - 2, 1, z1 - 1, x2 + 2, fy - 1, z2 + 2, SiteBlocks.riverStone());
        SoulDetail.hall(b, x1, z1, x2, z2, fy, top, 2, 5, planks);
        SoulDetail.shojiBand(b, x1, z1, x2, z2, 5, fy + 2, fy + 4);
        for (int cx0 : new int[] {-8, 8}) {
            SoulDetail.doorway(b, cx0, 1, z1, fy + 1, fy + 3);
            SoulDetail.steps(b, cx0 - 1, cx0 + 1, z1 - 2, fy, SiteBlocks.ishidatamiStairs(), SiteBlocks.riverStone());
            b.set(cx0 - 2, top, z1 - 1, SoulDetail.hangingLamp());
            b.set(cx0 + 2, top, z1 - 1, SoulDetail.hangingLamp());
        }
        // the partition between classroom and archive, with a doorway through it
        b.fill(0, fy + 1, z1 + 2, 0, top, z2 - 2, wall);
        b.pillar(0, z1 + 2, fy + 1, top, SoulDetail.post());
        b.pillar(0, z2 - 2, fy + 1, top, SoulDetail.post());
        b.air(0, fy + 1, 4, 0, fy + 3, 5);

        // the classroom: low desks and cushions in rows, a blackboard, sword stands, two practice dummies
        for (int z = 0; z <= 9; z += 3)
            for (int x = -12; x <= -3; x += 3) {
                b.set(x, fy + 1, z, Detail.teaTable());
                b.set(x, fy + 1, z - 1, Detail.zabuton());
            }
        b.fill(-11, fy + 2, z2 - 1, -4, fy + 4, z2 - 1, SiteBlocks.mc("black_concrete"));
        for (int z = 0; z <= 8; z += 4) b.set(x1 + 2, fy + 1, z, SiteBlocks.swordRack(EAST));
        b.dummy(-13, fy + 1, 11, NORTH);
        b.dummy(-2, fy + 1, 11, NORTH);
        for (int x : new int[] {-12, -4})
            for (int z : new int[] {1, 9}) b.set(x, top, z, SoulDetail.hangingLamp());

        // the archive: rows of shelves with a cross aisle, lanterns on top, lecterns, 4-6 chests along the back
        for (int x : new int[] {3, 6, 9, 12})
            for (int z = -1; z <= 10; z++) {
                if (z == 4 || z == 5) continue;
                for (int y = fy + 1; y <= fy + 3; y++) b.set(x, y, z, b.chance(x, y, z, 0.2) ? s(Blocks.CHISELED_BOOKSHELF) : s(Blocks.BOOKSHELF));
                if (z == 0 || z == 9) b.set(x, fy + 4, z, lantern);
            }
        b.set(2, fy + 1, z1 + 2, s(Blocks.LECTERN));
        b.set(13, fy + 1, z1 + 2, s(Blocks.LECTERN));
        int chests = 4 + b.random.nextInt(3);
        int[] cx = {2, 4, 7, 10, 11, 13};
        for (int i = 0; i < chests; i++) b.chest(cx[i], fy + 1, z2 - 2, NORTH, "seireitei_archive");
        b.set(8, fy + 1, 4, lantern);
        b.set(8, top, 4, SoulDetail.hangingLamp());

        // the court: makiwara, stone lanterns, a pine in each front corner
        for (int x : new int[] {-12, -9, 9, 12}) SoulDetail.makiwara(b, x, -11);
        for (int x : new int[] {-W + 3, W - 3}) SoulDetail.tallToro(b, x, 1, z1 - 3);
        for (int x : new int[] {-3, 3}) SoulDetail.tallToro(b, x, 1, -W + 3);
        Detail.blackPine(b, -W + 3, -W + 4, 5, 1);
        SoulDetail.mapleTree(b, W - 3, -W + 4, 6);
    }

    /**
     * A quiet garden inside a low white wall, in its own frame: a pond with lily pads and an arched pine bridge along x,
     * a paved walk through the side gates over the bridge (the south avenue runs through it), a tea pavilion on the far
     * bank reached by stepping stones, cherry trees, black pines, stone lanterns.
     */
    private static void garden(Builder b) {
        SoulDetail.seireiteiWall(b, -18, -18, 18, 18, 2, 0);
        b.air(-2, 1, -19, 2, 5, -17);
        for (int sgn : new int[] {-1, 1}) b.air(sgn * 18 - 1, 1, -2, sgn * 18 + 1, 5, 2);
        b.columns(-18, -18, 18, 18, (x, z) -> {
            double d = Math.sqrt(x * x + z * z);
            if (d <= 7) {
                b.set(x, -2, z, s(Blocks.STONE));
                b.set(x, -1, z, s(Blocks.WATER));
                b.set(x, 0, z, s(Blocks.WATER));
                if (b.chance(x, 1, z, 0.08) && d < 6) b.set(x, 1, z, s(Blocks.LILY_PAD));
            } else if (d <= 8) {
                b.set(x, 0, z, b.chance(x, 0, z, 0.35) ? s(Blocks.MOSSY_COBBLESTONE) : SiteBlocks.riverStone());
            } else if (d <= 16) {
                b.set(x, 0, z, pick(b, x, 0, z, 0.7, SiteBlocks.soulGrass(), 0.2, s(Blocks.MOSS_BLOCK), s(Blocks.GRAVEL)));
            }
        });
        // the walk from the side gates to the bridge
        for (int sgn : new int[] {-1, 1}) b.fill(sgn * 8, 0, -1, sgn * 18, 0, 1, SiteBlocks.ishidatami());
        for (int x = -7; x <= 7; x++) {
            int ax = Math.abs(x);
            int y = ax >= 5 ? 1 : 2;
            boolean half = ax == 6 || ax == 4;
            BlockState deck = half ? SiteBlocks.slab(Detail.pineSlab(), false) : Detail.pinePlanks();
            b.fill(x, y, -1, x, y, 1, deck);
            b.set(x, y + 1, -2, Detail.pineFence());
            b.set(x, y + 1, 2, Detail.pineFence());
            if (ax == 7) b.fill(x, 1, -1, x, 1, 1, SiteBlocks.slab(Detail.pineSlab(), false));
        }
        for (int[] q : new int[][] {{-12, -12}, {12, -12}, {-12, 12}}) cherry(b, q[0], q[1]);
        Detail.blackPine(b, -15, 5, 5, 1);
        SoulDetail.ginkgoTree(b, 15, -5, 10);
        SoulDetail.shishiOdoshi(b, -6, -5, EAST);
        for (int[] q : new int[][] {{-10, -4}, {10, 4}, {0, -11}}) SoulDetail.tallToro(b, q[0], 1, q[1]);
        SoulDetail.azumaya(b, 12, 12, 0);
        b.set(12, 1, 12, SoulDetail.teapot(NORTH));
        Detail.steppingStones(b, 8, 4, 11, 9, SiteBlocks.ishidatami());
        SoulDetail.tsukubai(b, 9, 14);
        b.set(-5, 1, 9, SoulDetail.koiBasin());
        b.set(5, 1, -9, SoulDetail.koiBasin());
        Detail.garden(b, -18, -18, 18, 18, 0.12, 61, s(Blocks.SHORT_GRASS), s(Blocks.FERN), SiteBlocks.mc("pink_petals"));
    }
}
