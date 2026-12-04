package com.bleachmod.structure;

import static com.bleachmod.structure.OverworldLayouts.line;
import static com.bleachmod.structure.OverworldLayouts.log;
import static com.bleachmod.structure.OverworldLayouts.pick;
import static com.bleachmod.structure.OverworldLayouts.s;
import static com.bleachmod.structure.OverworldLayouts.toro;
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
 * Soul Society landmarks of Design/Structures.md: the Rukongai village, the walled court of Seireitei (built as several
 * district pieces, see {@link #SEIREITEI_PARTS}) and the Shiba House with its cannon. Local frames as in {@link Layouts};
 * districts are built through {@link Builder#sub} frames whose -z front faces their street.
 */
final class SoulSocietyLayouts {
    private SoulSocietyLayouts() {
    }

    private static final Direction.Axis Y = Direction.Axis.Y;

    // ================================================================ Rukongai village

    /** House slots round the well: x, z and the turn that points the house's door at the well. */
    private static final int[][] SLOTS = {{0, -15, 2}, {15, 0, 3}, {0, 15, 0}, {-15, 0, 1}, {-12, -12, 2}, {12, -12, 2},
            {12, 12, 0}, {-12, 12, 0}};
    private static final Rotation[] TURNS = {Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180, Rotation.COUNTERCLOCKWISE_90};

    /**
     * A poor Rukongai hamlet: 4-8 small plank huts with thatched roofs round a roofed well, dirt paths to each door,
     * paper lanterns on posts, two crop plots; a few Plus souls live here. A chest in every second house.
     */
    static void rukongaiVillage(Builder b) {
        b.clearAbove(-26, -26, 26, 26, 1);
        b.foundation(-26, -26, 26, 26, -1, 8, s(Blocks.DIRT));
        BlockState grass = SiteBlocks.soulGrass();
        BlockState dirt = SiteBlocks.soulDirt();
        b.columns(-26, -26, 26, 26, (x, z) -> b.set(x, 0, z, pick(b, x, 0, z, 0.15, dirt, 0.1, s(Blocks.COARSE_DIRT), grass)));

        // which houses stand, in a shuffled order every chunk agrees on
        int n = 4 + b.random.nextInt(5);
        int[] order = {0, 1, 2, 3, 4, 5, 6, 7};
        for (int i = order.length - 1; i > 0; i--) {
            int j = b.random.nextInt(i + 1);
            int t = order[i];
            order[i] = order[j];
            order[j] = t;
        }
        // paths first, so the houses stand on them
        BlockState path = s(Blocks.DIRT_PATH);
        for (int k = 0; k < n; k++) {
            int[] sl = SLOTS[order[k]];
            line(b, 0, 0, sl[0] * 0.8, sl[1] * 0.8, 0, path);
        }
        line(b, 0, -3, 0, -26, 0, path);

        // the well: a stone shaft of water, a low wall round it, four posts and a little plank roof
        b.fill(-1, -5, -1, 1, -1, 1, s(Blocks.COBBLESTONE));
        b.fill(0, -4, 0, 0, 0, 0, s(Blocks.WATER));
        for (int x = -1; x <= 1; x++)
            for (int z = -1; z <= 1; z++) {
                if (x == 0 && z == 0) continue;
                b.set(x, 0, z, s(Blocks.COBBLESTONE));
                b.set(x, 1, z, b.chance(x, 1, z, 0.4) ? s(Blocks.MOSSY_COBBLESTONE_WALL) : s(Blocks.COBBLESTONE_WALL));
            }
        for (int x : new int[] {-1, 1})
            for (int z : new int[] {-1, 1}) b.pillar(x, z, 2, 3, s(Blocks.SPRUCE_FENCE));
        b.fill(-2, 4, -2, 2, 4, 2, SiteBlocks.slab(Blocks.SPRUCE_SLAB, false));
        b.set(0, 4, 0, s(Blocks.SPRUCE_PLANKS));
        b.set(0, 3, 0, SiteBlocks.lantern(Blocks.LANTERN, true));

        // the houses
        for (int k = 0; k < n; k++) {
            int[] sl = SLOTS[order[k]];
            hut(b.sub(sl[0], 0, sl[1], TURNS[sl[2]], 100 + order[k]), k % 2 == 0);
        }

        // the merchant's stall by the main path, its counter facing the path (draws nothing from b.random)
        stall(b.sub(5, 0, -8, Rotation.COUNTERCLOCKWISE_90, 300));

        // two crop plots
        cropPlot(b, 21, 10);
        cropPlot(b, -21, -10);

        // paper lanterns on posts round the square
        for (int[] p : new int[][] {{-5, -5}, {5, -5}, {5, 5}, {-5, 5}}) lanternPost(b, p[0], p[1]);

        // 2-5 Plus souls
        int souls = 2 + b.random.nextInt(4);
        int[][] spots = {{3, -3}, {-4, 2}, {6, 6}, {-7, -6}, {2, 8}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], Site.PLUS, i < souls);
    }

    /**
     * A Rukongai market stall in its own frame, counter at the front (-z): plank floor, a counter of barrels and slabs,
     * four posts under a cloth awning that overhangs the front, a hanging lantern, a back wall of goods; the merchant
     * stands behind the counter.
     */
    private static void stall(Builder b) {
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.STRIPPED_SPRUCE_LOG, Y);
        b.clearAbove(-3, -3, 3, 3, 1);
        b.foundation(-2, -1, 2, 2, 0, 6, s(Blocks.DIRT));
        b.fill(-2, 0, -1, 2, 0, 2, planks);
        b.air(-2, 1, -1, 2, 3, 2);
        // the counter
        b.fill(-1, 1, -1, 1, 1, -1, SiteBlocks.slab(Blocks.SPRUCE_SLAB, true));
        b.set(-2, 1, -1, s(Blocks.BARREL));
        b.set(2, 1, -1, s(Blocks.BARREL));
        b.set(-1, 2, -1, SiteBlocks.mc("flower_pot"));
        b.set(1, 2, -1, SiteBlocks.lantern(Blocks.LANTERN, false));
        // posts, back wall of shelves, the awning
        for (int x : new int[] {-2, 2}) {
            b.pillar(x, -1, 2, 3, s(Blocks.SPRUCE_FENCE));
            b.pillar(x, 2, 1, 3, post);
        }
        b.fill(-1, 1, 2, 1, 1, 2, s(Blocks.BARREL));
        b.fill(-1, 2, 2, 1, 2, 2, s(Blocks.CHISELED_BOOKSHELF));
        b.fill(-1, 3, 2, 1, 3, 2, planks);
        b.fill(-2, 4, -2, 2, 4, 2, SiteBlocks.mc("red_wool"));
        b.fill(-2, 4, -2, 2, 4, -2, SiteBlocks.mc("white_wool"));
        b.set(0, 3, -1, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.resident(0, 1, 1, Site.RUKONGAI_MERCHANT, NORTH, 2);
    }

    /** A hut in its own frame: plank walls, log corners, a thatch (hay) roof, door at -z; maybe the village chest. */
    private static void hut(Builder b, boolean chest) {
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.STRIPPED_OAK_LOG, Y);
        boolean wide = b.random.nextBoolean();
        int hw = wide ? 4 : 3;
        b.fill(-hw, 0, -2, hw, 0, 3, planks);
        for (int x = -hw; x <= hw; x++)
            for (int z = -2; z <= 3; z++) {
                if (Math.abs(x) != hw && z != -2 && z != 3) continue;
                for (int y = 1; y <= 3; y++) {
                    double n = b.noise(x, y, z);
                    b.set(x, y, z, n < 0.06 ? Builder.AIR : n < 0.2 ? s(Blocks.SPRUCE_PLANKS) : planks);
                }
            }
        for (int x : new int[] {-hw, hw})
            for (int z : new int[] {-2, 3}) b.pillar(x, z, 1, 3, post);
        b.air(0, 1, -2, 0, 2, -2);
        b.set(-hw, 2, 0, s(Blocks.SPRUCE_FENCE));
        b.set(hw, 2, 1, s(Blocks.SPRUCE_FENCE));
        b.set(-2, 2, -2, SiteBlocks.shutter(Blocks.SPRUCE_TRAPDOOR, NORTH));
        b.air(-hw + 1, 1, -1, hw - 1, 7, 2);
        b.steppedRoof(-hw, -2, hw, 3, 3, 1, s(Blocks.HAY_BLOCK), planks);
        // inside: a straw mat, a barrel with a lantern, a basin, the chest
        b.fill(-hw + 1, 1, 2, -hw + 2, 1, 2, SiteBlocks.mc("white_carpet"));
        b.set(hw - 1, 1, 2, s(Blocks.BARREL));
        b.set(hw - 1, 2, 2, SiteBlocks.lantern(Blocks.LANTERN, false));
        b.set(hw - 1, 1, -1, s(Blocks.CAULDRON));
        if (chest) b.chest(0, 1, 2, NORTH, "rukongai_village");
        else b.set(0, 1, 2, s(Blocks.CRAFTING_TABLE));
        // firewood by the door
        b.set(-hw - 1, 1, -1, log(Blocks.OAK_LOG, Direction.Axis.Z));
    }

    /** A small field: farmland round a water channel, wheat, carrots or potatoes at random ripeness. */
    private static void cropPlot(Builder b, int cx, int cz) {
        String[] crops = {"wheat", "carrots", "potatoes", "beetroots"};
        String crop = crops[b.random.nextInt(crops.length)];
        BlockState plant = SiteBlocks.mc(crop);
        for (int x = cx - 3; x <= cx + 3; x++)
            for (int z = cz - 3; z <= cz + 3; z++) {
                boolean edge = Math.abs(x - cx) == 3 || Math.abs(z - cz) == 3;
                if (edge) {
                    b.set(x, 0, z, log(Blocks.OAK_LOG, Math.abs(x - cx) == 3 ? Direction.Axis.Z : Direction.Axis.X));
                    b.set(x, 1, z, Builder.AIR);
                } else if (x == cx) {
                    b.set(x, 0, z, s(Blocks.WATER));
                    b.set(x, 1, z, Builder.AIR);
                } else {
                    b.set(x, 0, z, SiteBlocks.with(s(Blocks.FARMLAND), "moisture", "7"));
                    int age = (int) (b.noise(x, 1, z) * 8);
                    b.set(x, 1, z, SiteBlocks.with(plant, "age", Integer.toString(crop.equals("beetroots") ? age / 2 : age)));
                }
            }
    }

    /** A fence post with an arm and a paper lantern hanging from it. */
    private static void lanternPost(Builder b, int x, int z) {
        b.pillar(x, z, 1, 3, s(Blocks.SPRUCE_FENCE));
        b.set(x, 4, z, s(Blocks.SPRUCE_FENCE));
        b.set(x + 1, 4, z, s(Blocks.SPRUCE_FENCE));
        b.set(x + 1, 3, z, SiteBlocks.lantern(Blocks.LANTERN, true));
    }

    // ================================================================ Seireitei

    /** The districts of Seireitei, one piece each. Order matters: the grounds are laid before the buildings. */
    static final List<Site.Part> SEIREITEI_PARTS = List.of(
            new Site.Part(-81, -26, -81, 81, 60, 81), // 0 grounds: terrain, paving, streets, outer wall, White Road Gate
            new Site.Part(-30, -2, -30, 30, 50, 30), // 1 Sokyoku Hill
            new Site.Part(27, -4, -21, 73, 32, 21), // 2 First Division, at the hill's foot
            new Site.Part(-75, -4, -75, -33, 30, -33), // 3 Second Division
            new Site.Part(33, -4, -75, 75, 30, -33), // 4 Sixth Division
            new Site.Part(-75, -4, 33, -33, 30, 75), // 5 Tenth Division
            new Site.Part(33, -4, 33, 75, 30, 75), // 6 Eleventh Division
            new Site.Part(-20, -4, -77, 20, 30, -38), // 7 Shin'o Academy annex
            new Site.Part(-20, -4, 38, 20, 30, 77)); // 8 garden

    /** A Gotei division: its number, its captain and the loot table of its hall chest. */
    enum Div {
        FIRST(1, "bleachmod:captain_yamamoto", "seireitei_first_division", "red"),
        SECOND(2, "bleachmod:captain_soi_fon", "seireitei_barracks", "black"),
        SIXTH(6, "bleachmod:captain_byakuya", "seireitei_barracks", "pink"),
        TENTH(10, "bleachmod:captain_hitsugaya", "seireitei_barracks", "light_blue"),
        ELEVENTH(11, "bleachmod:captain_kenpachi", "seireitei_barracks", "brown");

        final int number;
        final List<String> captain;
        final String table;
        final String colour;

        Div(int number, String captain, String table, String colour) {
            this.number = number;
            this.captain = List.of(captain);
            this.table = table;
            this.colour = colour;
        }
    }

    static void seireitei(Builder b, int part) {
        switch (part) {
            case 0 -> grounds(b);
            case 1 -> sokyokuHill(b);
            case 2 -> barracks(b.sub(50, 0, 0, Rotation.COUNTERCLOCKWISE_90, 1), Div.FIRST, 20, 22);
            case 3 -> barracks(b.sub(-54, 0, -54, Rotation.CLOCKWISE_180, 2), Div.SECOND, 20, 20);
            case 4 -> barracks(b.sub(54, 0, -54, Rotation.CLOCKWISE_180, 6), Div.SIXTH, 20, 20);
            case 5 -> barracks(b.sub(-54, 0, 54, Rotation.NONE, 10), Div.TENTH, 20, 20);
            case 6 -> barracks(b.sub(54, 0, 54, Rotation.NONE, 11), Div.ELEVENTH, 20, 20);
            case 7 -> academyAnnex(b.sub(0, 0, -58, Rotation.CLOCKWISE_180, 7));
            case 8 -> garden(b.sub(0, 0, 58, Rotation.NONE, 8));
            default -> {
            }
        }
    }

    /** Terrain, paving and streets, the 12-high outer wall with its Sekkiseki core, the White Road Gate and Jidanbo. */
    private static void grounds(Builder b) {
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState kerb = SiteBlocks.sekkiseki();
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState roof = SiteBlocks.seireiteiRoof();

        b.clearAbove(-81, -81, 81, 81, 1);
        b.foundation(-81, -81, 81, 81, -1, 24, s(Blocks.STONE));
        b.columns(-80, -80, 80, 80, (x, z) -> {
            int ax = Math.abs(x);
            int az = Math.abs(z);
            double d = Math.sqrt(x * x + z * z);
            boolean avenueKerb = (az == 5 && ax >= 27) || (ax == 5 && az >= 27);
            boolean ringKerb = d >= 28.0 && d < 29.0 && ax > 5 && az > 5;
            b.set(x, 0, z, avenueKerb || ringKerb ? kerb : floor);
        });

        // the outer wall: white faces, a Sekkiseki core, a tiled top
        int[][] strips = {{-80, -80, 80, -78}, {-80, 78, 80, 80}, {-80, -77, -78, 77}, {78, -77, 80, 77}};
        for (int[] st : strips) {
            b.fill(st[0], 1, st[1], st[2], 11, st[3], wall);
            b.fill(st[0], 12, st[1], st[2], 12, st[3], roof);
        }
        b.walls(-79, 1, -79, 79, 11, 79, kerb);

        // the White Road Gate on the west side, open, under a tiled roof
        b.air(-80, 1, -4, -78, 9, 4);
        BlockState post = log(Blocks.DARK_OAK_LOG, Y);
        for (int z : new int[] {-5, 5}) b.fill(-81, 1, z, -77, 10, z, post);
        b.fill(-81, 10, -4, -77, 10, 4, log(Blocks.STRIPPED_DARK_OAK_LOG, Direction.Axis.Z));
        b.fill(-81, 13, -7, -77, 13, 7, roof);
        b.fill(-81, 14, -5, -77, 14, 5, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));
        for (int z : new int[] {-3, 3}) {
            b.set(-81, 9, z, SiteBlocks.lantern(Blocks.LANTERN, true));
            b.set(-77, 9, z, SiteBlocks.lantern(Blocks.LANTERN, true));
        }
        b.guard(-79, 1, 0, Site.JIDANBO);

        // stone lanterns along the avenues and round the hill
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);
        for (int x = -72; x <= -32; x += 10) {
            toro(b, x, 1, -6, lantern);
            toro(b, x, 1, 6, lantern);
        }
        for (int z : new int[] {-32, 32}) {
            toro(b, -6, 1, z, lantern);
            toro(b, 6, 1, z, lantern);
        }
        for (int[] p : new int[][] {{-21, -21}, {21, -21}, {21, 21}, {-21, 21}}) toro(b, p[0], 1, p[1], lantern);
        // and in the alley inside the wall
        for (int k = -70; k <= 70; k += 20) {
            toro(b, k, 1, -76, lantern);
            toro(b, k, 1, 76, lantern);
            toro(b, 76, 1, k, lantern);
            if (Math.abs(k) > 8) toro(b, -76, 1, k, lantern);
        }
    }

    /** Sokyoku Hill: six stepped tiers with Sekkiseki retaining walls, stairs east and west, the execution stand on top. */
    private static void sokyokuHill(Builder b) {
        BlockState core = SiteBlocks.sekkiseki();
        BlockState earth = SiteBlocks.soulDirt();
        BlockState grass = SiteBlocks.soulGrass();
        BlockState floor = SiteBlocks.seireiteiFloor();
        b.columns(-21, -21, 21, 21, (x, z) -> {
            double d = Math.sqrt(x * x + z * z);
            int tiers = 0;
            for (int k = 0; k < 6; k++) if (20 - 3 * k >= d) tiers = k + 1;
            if (tiers == 0) return;
            int top = 4 * tiers;
            boolean edge = d > 20 - 3 * (tiers - 1) - 1.0;
            for (int y = 1; y < top; y++) b.set(x, y, z, edge ? core : earth);
            b.set(x, top, z, edge ? core : top == 24 ? floor : grass);
        });
        // the stairs: straight flights east and west from the summit down to the ring road
        for (int sgn : new int[] {1, -1}) {
            Direction up = sgn > 0 ? WEST : EAST;
            for (int i = 6; i <= 28; i++) {
                int x = sgn * i;
                int y = 24 - (i - 5);
                for (int z = -2; z <= 2; z++) {
                    b.fill(x, 1, z, x, y - 1, z, core);
                    b.set(x, y, z, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, up, false));
                    b.air(x, y + 1, z, x, y + 4, z);
                }
                for (int z : new int[] {-3, 3}) {
                    b.fill(x, 1, z, x, y, z, core);
                    b.set(x, y + 1, z, s(Blocks.STONE_BRICK_WALL));
                }
            }
        }
        // lanterns on the tiers
        for (int k = 0; k < 5; k++) {
            double r = 20 - 3 * k - 1.5;
            int y = 4 * (k + 1) + 1;
            for (int[] q : new int[][] {{1, 1}, {1, -1}, {-1, 1}, {-1, -1}}) {
                int x = (int) Math.round(q[0] * r * 0.7071);
                int z = (int) Math.round(q[1] * r * 0.7071);
                b.set(x, y, z, SiteBlocks.lantern(Blocks.LANTERN, false));
            }
        }

        // the execution stand: two great posts, two beams, the halberd hanging between them
        BlockState post = log(Blocks.DARK_OAK_LOG, Y);
        b.pillar(-4, 0, 25, 40, post);
        b.pillar(4, 0, 25, 40, post);
        for (int x : new int[] {-4, 4}) {
            b.set(x, 25, -1, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, SOUTH, false));
            b.set(x, 25, 1, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, NORTH, false));
        }
        b.fill(-6, 41, 0, 6, 41, 0, log(Blocks.STRIPPED_DARK_OAK_LOG, Direction.Axis.X));
        b.set(-7, 41, 0, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, EAST, true));
        b.set(7, 41, 0, SiteBlocks.stair(Blocks.DARK_OAK_STAIRS, WEST, true));
        b.fill(-4, 38, 0, 4, 38, 0, log(Blocks.STRIPPED_DARK_OAK_LOG, Direction.Axis.X));
        b.fill(0, 35, 0, 0, 37, 0, SiteBlocks.mc("iron_chain"));
        b.fill(0, 32, 0, 0, 34, 0, s(Blocks.IRON_BLOCK));
        b.set(-1, 34, 0, s(Blocks.GOLD_BLOCK));
        b.set(1, 34, 0, s(Blocks.GOLD_BLOCK));
        b.set(0, 31, 0, SiteBlocks.with(SiteBlocks.mc("lightning_rod"), "facing", "down"));
        for (int[] q : new int[][] {{-3, -3}, {3, -3}, {-3, 3}, {3, 3}}) toro(b, q[0], 25, q[1], SiteBlocks.lantern(Blocks.LANTERN, false));
    }

    /**
     * One division's barracks in its own frame (gate at -z): a walled yard with a duel ring (radius 8, centred on the
     * captain's home), a hall in Seireitei style with the division number above its door, a chest inside, the captain
     * beside the ring and 2-4 unseated Soul Reapers. Each division's yard has its own character.
     */
    private static void barracks(Builder b, Div div, int W, int D) {
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState roof = SiteBlocks.seireiteiRoof();
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.DARK_OAK_LOG, Y);
        BlockState beamX = log(Blocks.STRIPPED_DARK_OAK_LOG, Direction.Axis.X);
        BlockState beamZ = log(Blocks.STRIPPED_DARK_OAK_LOG, Direction.Axis.Z);
        BlockState lantern = SiteBlocks.lantern(div == Div.SECOND ? Blocks.SOUL_LANTERN : Blocks.LANTERN, false);
        boolean grand = div == Div.FIRST;
        int R = 8;
        int ringZ = -D + 11;
        int hz1 = ringZ + R + 4;
        int hz2 = D - 2;
        int hw = grand ? W - 3 : W - 5;
        int top = grand ? 12 : 11;

        // the yard floor, then the ring marked in it
        b.columns(-W + 1, -D + 1, W - 1, D - 1, (x, z) -> b.set(x, 0, z, yardFloor(b, div, x, z, floor)));
        BlockState ringLine = SiteBlocks.mc(div.colour + "_concrete");
        BlockState ringIn = div == Div.ELEVENTH ? s(Blocks.COARSE_DIRT) : s(Blocks.SMOOTH_SANDSTONE);
        b.columns(-R - 1, ringZ - R - 1, R + 1, ringZ + R + 1, (x, z) -> {
            double d = Math.sqrt(x * x + (z - ringZ) * (z - ringZ));
            if (d <= R + 0.5) b.set(x, 0, z, d >= R - 0.5 ? ringLine : ringIn);
        });

        // the yard wall with its tiled cap, the gate
        b.walls(-W, 1, -D, W, 4, D, wall);
        b.walls(-W, 5, -D, W, 5, D, roof);
        if (div == Div.ELEVENTH) {
            for (int x = -W; x <= W; x++)
                for (int z = -D; z <= D; z++) {
                    if (Math.abs(x) != W && Math.abs(z) != D) continue;
                    double n = b.noise(x, 3, z);
                    if (n < 0.08) b.air(x, 2, z, x, 5, z);
                    else if (n < 0.2) b.set(x, 4, z, s(Blocks.CRACKED_STONE_BRICKS));
                }
        }
        b.air(-3, 1, -D, 3, 5, -D);
        for (int x : new int[] {-4, 4}) b.pillar(x, -D, 1, 6, post);
        b.fill(-5, 6, -D, 5, 6, -D, beamX);
        b.fill(-5, 7, -D - 1, 5, 7, -D + 1, roof);
        b.set(-3, 6, -D - 1, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(3, 6, -D - 1, SiteBlocks.lantern(Blocks.LANTERN, true));

        // the hall on its plinth
        b.fill(-hw - 1, 1, hz1 - 1, hw + 1, 1, hz2 + 1, floor);
        b.fill(-3, 1, hz1 - 2, 3, 1, hz1 - 2, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));
        b.walls(-hw, 2, hz1, hw, top, hz2, wall);
        for (int x = -hw; x <= hw; x++) {
            if (Math.floorMod(x + hw, 5) != 0 && x != hw) continue;
            b.pillar(x, hz1, 2, top, post);
            b.pillar(x, hz2, 2, top, post);
        }
        for (int z = hz1; z <= hz2; z += 4) {
            b.pillar(-hw, z, 2, top, post);
            b.pillar(hw, z, 2, top, post);
        }
        b.fill(-hw, top, hz1, hw, top, hz1, beamX);
        b.fill(-hw, top, hz2, hw, top, hz2, beamX);
        b.fill(-hw, top, hz1, -hw, top, hz2, beamZ);
        b.fill(hw, top, hz1, hw, top, hz2, beamZ);
        for (int x = -hw + 1; x < hw; x++) {
            int m = Math.floorMod(x + hw, 5);
            if (Math.abs(x) >= 6 && (m == 2 || m == 3)) {
                b.fill(x, 5, hz1, x, 6, hz1, s(Blocks.DARK_OAK_FENCE));
                b.fill(x, 5, hz2, x, 6, hz2, s(Blocks.DARK_OAK_FENCE));
            }
        }
        b.air(-2, 2, hz1, 2, 4, hz1);
        b.air(-hw + 1, 2, hz1 + 1, hw - 1, top + 14, hz2 - 1);
        b.fill(-hw + 1, 1, hz1 + 1, hw - 1, 1, hz2 - 1, planks);
        b.steppedRoof(-hw, hz1, hw, hz2, top, 1, roof, wall);
        int a = hz1 - 1;
        int bb = hz2 + 1;
        int imax = (bb - a) / 2;
        int yr = top + imax;
        b.fill(-hw - 1, yr + 1, a + imax, hw + 1, yr + 1, bb - imax, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));
        if (grand) {
            b.set(-hw - 1, yr + 2, a + imax, s(Blocks.GOLD_BLOCK));
            b.set(hw + 1, yr + 2, a + imax, s(Blocks.GOLD_BLOCK));
        }
        plaque(b, div.number, hz1, top);

        // inside: a runner to the dais, weapon racks, lanterns, the chest
        b.fill(-1, 2, hz1 + 1, 1, 2, hz2 - 3, SiteBlocks.mc(div.colour + "_carpet"));
        b.fill(-4, 2, hz2 - 2, 4, 2, hz2 - 1, SiteBlocks.slab(Blocks.SPRUCE_SLAB, false));
        b.chest(0, 2, hz2 - 1, NORTH, div.table);
        for (int x : new int[] {-hw + 1, hw - 1}) {
            for (int z = hz1 + 2; z <= hz2 - 2; z += 2) b.pillar(x, z, 2, 3, s(Blocks.DARK_OAK_FENCE));
            b.fill(x, 4, hz1 + 2, x, 4, hz2 - 2, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, true));
            b.set(x, 5, hz1 + 2, lantern);
            b.set(x, 5, hz2 - 2, lantern);
        }
        b.set(-3, 3, hz2 - 1, lantern);
        b.set(3, 3, hz2 - 1, lantern);

        // light in the yard
        for (int x : new int[] {-W + 2, W - 2}) {
            toro(b, x, 1, -D + 2, lantern);
            toro(b, x, 1, hz1 - 2, lantern);
        }
        yardCharacter(b, div, W, D, ringZ, R, hz1, lantern);

        // residents: 2-4 Soul Reapers, the captain beside the ring with the ring as his home
        int n = 2 + b.random.nextInt(3);
        int[][] spots = {{-W + 4, ringZ}, {W - 4, ringZ}, {-6, hz1 - 2}, {6, hz1 - 2}};
        for (int i = 0; i < spots.length; i++) b.guard(spots[i][0], 1, spots[i][1], Site.SOUL_REAPERS, i < n);
        b.guardHome(R + 2, 1, ringZ, div.captain, true, 0, 1, ringZ, 24);
    }

    private static BlockState yardFloor(Builder b, Div div, int x, int z, BlockState floor) {
        return switch (div) {
            case FIRST -> Math.abs(x) <= 2 ? SiteBlocks.sekkiseki() : floor;
            case SECOND -> pick(b, x, 0, z, 0.55, s(Blocks.POLISHED_BLACKSTONE), 0.3, s(Blocks.DEEPSLATE_TILES), floor);
            case SIXTH -> Math.abs(x) <= 1 ? s(Blocks.SMOOTH_STONE) : floor;
            case TENTH -> Math.abs(x) <= 1 ? s(Blocks.PACKED_ICE) : pick(b, x, 0, z, 0.12, s(Blocks.SNOW_BLOCK), 0, floor, floor);
            case ELEVENTH -> {
                double n = b.noise(x, 0, z);
                yield n < 0.14 ? s(Blocks.COBBLESTONE) : n < 0.26 ? s(Blocks.GRAVEL) : n < 0.34 ? s(Blocks.CRACKED_STONE_BRICKS)
                        : n < 0.42 ? s(Blocks.COARSE_DIRT) : n < 0.46 ? SiteBlocks.mc("black_concrete") : floor;
            }
        };
    }

    /** What makes each yard its own: cherry trees, ice, scars, bareness, grandeur. */
    private static void yardCharacter(Builder b, Div div, int W, int D, int ringZ, int R, int hz1, BlockState lantern) {
        switch (div) {
            case SIXTH -> {
                for (int x : new int[] {-W + 5, W - 5})
                    for (int z : new int[] {-D + 5, hz1 - 3}) cherry(b, x, z);
                for (int z : new int[] {ringZ - 4, ringZ + 4}) {
                    toro(b, -R - 3, 1, z, lantern);
                    toro(b, R + 3, 1, z, lantern);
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
                b.pillar(-W + 4, -D + 4, 1, 3, s(Blocks.DARK_OAK_FENCE));
                b.set(-W + 4, 4, -D + 4, SiteBlocks.mc("black_carpet"));
            }
            case FIRST -> {
                for (int x : new int[] {-6, 6}) {
                    b.set(x, 1, hz1 - 3, s(Blocks.POLISHED_BLACKSTONE));
                    b.set(x, 2, hz1 - 3, s(Blocks.CAMPFIRE));
                }
                for (int x : new int[] {-W + 4, W - 4}) {
                    b.pillar(x, ringZ, 1, 2, s(Blocks.CHISELED_STONE_BRICKS));
                    b.set(x, 3, ringZ, s(Blocks.GOLD_BLOCK));
                    b.set(x, 4, ringZ, lantern);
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
        int left = (w + 1) / 2; // x of the board's left edge as seen from the yard
        BlockState board = SiteBlocks.mc("black_wool");
        BlockState ink = SiteBlocks.mc("white_wool");
        BlockState frame = s(Blocks.DARK_OAK_PLANKS);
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

    /** The Shin'o Academy annex in its own frame: a walled court, a classroom and an archive of books with 4-6 chests. */
    private static void academyAnnex(Builder b) {
        BlockState wall = SiteBlocks.seireiteiWall();
        BlockState roof = SiteBlocks.seireiteiRoof();
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.DARK_OAK_LOG, Y);
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);
        int W = 18;
        b.columns(-W + 1, -W + 1, W - 1, W - 1, (x, z) -> b.set(x, 0, z, Math.abs(x) <= 1 ? s(Blocks.SMOOTH_STONE) : floor));
        b.walls(-W, 1, -W, W, 3, W, wall);
        b.walls(-W, 4, -W, W, 4, W, roof);
        b.air(-2, 1, -W, 2, 4, -W);
        b.pillar(-3, -W, 1, 5, post);
        b.pillar(3, -W, 1, 5, post);
        b.fill(-4, 6, -W, 4, 6, -W, roof);

        int x1 = -15;
        int x2 = 15;
        int z1 = -4;
        int z2 = 14;
        int top = 7;
        b.fill(x1 - 1, 1, z1 - 1, x2 + 1, 1, z2 + 1, floor);
        b.walls(x1, 2, z1, x2, top, z2, wall);
        for (int x = x1; x <= x2; x += 5) {
            b.pillar(x, z1, 2, top, post);
            b.pillar(x, z2, 2, top, post);
        }
        b.air(-9, 2, z1, -7, 4, z1);
        b.air(7, 2, z1, 9, 4, z1);
        b.fill(-9, 1, z1 - 2, -7, 1, z1 - 2, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));
        b.fill(7, 1, z1 - 2, 9, 1, z1 - 2, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));
        for (int x : new int[] {-13, -12, -3, -2, 2, 3, 12, 13}) b.fill(x, 4, z1, x, 5, z1, s(Blocks.DARK_OAK_FENCE));
        b.air(x1 + 1, 2, z1 + 1, x2 - 1, top + 12, z2 - 1);
        b.fill(x1 + 1, 1, z1 + 1, x2 - 1, 1, z2 - 1, planks);
        b.fill(0, 2, z1 + 1, 0, top, z2 - 1, wall);
        b.air(0, 2, 4, 0, 4, 5);
        b.steppedRoof(x1, z1, x2, z2, top, 1, roof, wall);

        // the classroom: low desks and cushions in rows, a blackboard, two practice dummies
        for (int z = 0; z <= 9; z += 3)
            for (int x = -12; x <= -3; x += 3) {
                b.set(x, 2, z, SiteBlocks.slab(Blocks.SPRUCE_SLAB, false));
                b.set(x, 2, z - 1, SiteBlocks.mc("red_carpet"));
            }
        b.fill(-11, 3, z2, -4, 5, z2, SiteBlocks.mc("black_concrete"));
        b.dummy(-13, 2, 11, NORTH);
        b.dummy(-2, 2, 11, NORTH);
        b.set(-14, 2, z1 + 1, lantern);
        b.set(-1, 2, z1 + 1, lantern);

        // the archive: rows of shelves with a cross aisle, lanterns on top, lecterns, 4-6 chests along the back
        for (int x : new int[] {3, 6, 9, 12})
            for (int z = -1; z <= 10; z++) {
                if (z == 4 || z == 5) continue;
                for (int y = 2; y <= 4; y++) b.set(x, y, z, b.chance(x, y, z, 0.2) ? s(Blocks.CHISELED_BOOKSHELF) : s(Blocks.BOOKSHELF));
                if (z == 0 || z == 9) b.set(x, 5, z, lantern);
            }
        b.set(2, 2, z1 + 1, s(Blocks.LECTERN));
        b.set(14, 2, z1 + 1, s(Blocks.LECTERN));
        int chests = 4 + b.random.nextInt(3);
        int[] cx = {2, 4, 7, 10, 13, 14};
        for (int i = 0; i < chests; i++) b.chest(cx[i], 2, z2 - 1, NORTH, "seireitei_archive");
        b.set(8, 2, 4, lantern);

        // the court: training posts and lanterns
        for (int x : new int[] {-12, -8, 8, 12}) b.pillar(x, -10, 1, 2, s(Blocks.OAK_FENCE));
        for (int x : new int[] {-W + 2, W - 2}) {
            toro(b, x, 1, -W + 2, lantern);
            toro(b, x, 1, z1 - 3, lantern);
        }
    }

    /** A quiet garden south of the hill: a pond with a little bridge, cherry trees, stone lanterns. */
    private static void garden(Builder b) {
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);
        b.columns(-18, -18, 18, 18, (x, z) -> {
            double d = Math.sqrt(x * x + z * z);
            if (d <= 7) {
                b.set(x, -2, z, s(Blocks.STONE));
                b.set(x, -1, z, s(Blocks.WATER));
                b.set(x, 0, z, s(Blocks.WATER));
                if (b.chance(x, 1, z, 0.08) && d < 6) b.set(x, 1, z, s(Blocks.LILY_PAD));
            } else if (d <= 8) {
                b.set(x, 0, z, s(Blocks.MOSSY_COBBLESTONE));
            } else if (d <= 16) {
                b.set(x, 0, z, pick(b, x, 0, z, 0.7, SiteBlocks.soulGrass(), 0.2, s(Blocks.MOSS_BLOCK), s(Blocks.GRAVEL)));
            }
        });
        // an arched bridge across the pond: half a block up at a time
        for (int x = -7; x <= 7; x++) {
            int ax = Math.abs(x);
            int y = ax >= 5 ? 1 : 2;
            boolean half = ax == 6 || ax == 4;
            BlockState deck = half ? SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false) : s(Blocks.DARK_OAK_PLANKS);
            b.fill(x, y, -1, x, y, 1, deck);
            b.set(x, y + 1, -2, s(Blocks.DARK_OAK_FENCE));
            b.set(x, y + 1, 2, s(Blocks.DARK_OAK_FENCE));
            if (ax == 7) b.fill(x, 1, -1, x, 1, 1, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));
        }
        for (int[] q : new int[][] {{-12, -12}, {12, -12}, {-12, 12}, {12, 12}}) cherry(b, q[0], q[1]);
        for (int[] q : new int[][] {{-10, 0}, {10, 0}, {0, -11}, {0, 11}}) toro(b, q[0], 1, q[1], lantern);
    }

    // ================================================================ Shiba House

    /**
     * Kukaku Shiba's house: a low, wide house; two giant stone arms rising from the ground either side holding a banner
     * between their fists on a pole; behind it the tall barrel of the cannon. Under the barrel, reached by a stair from
     * the house, the cellar firing chamber with the Kakaku Cannon in its floor and open air above it up the barrel.
     */
    static void shibaHouse(Builder b) {
        BlockState stone = s(Blocks.STONE_BRICKS);
        BlockState planks = SiteBlocks.rukonPlanks();
        BlockState post = log(Blocks.DARK_OAK_LOG, Y);
        BlockState lantern = SiteBlocks.lantern(Blocks.LANTERN, false);

        b.clearAbove(-18, -8, 18, 18, 1);
        b.foundation(-18, -8, 18, 18, -1, 12, s(Blocks.STONE));
        b.columns(-18, -8, 18, 18, (x, z) -> b.set(x, 0, z, Math.abs(x) <= 1 && z < -5 ? s(Blocks.DIRT_PATH)
                : pick(b, x, 0, z, 0.12, SiteBlocks.soulDirt(), 0.05, s(Blocks.COARSE_DIRT), SiteBlocks.soulGrass())));

        // ---- the cellar, dug first: walls of stone brick, a dark floor, the stair down from the house
        int f = -8;
        b.fill(-7, f - 1, 5, 7, 0, 18, stone);
        b.air(-6, f + 1, 7, 6, -1, 17);
        b.fill(-6, f, 7, 6, f, 17, s(Blocks.POLISHED_ANDESITE));
        b.fill(3, f, -2, 6, -1, 6, stone);
        for (int k = 0; k < 7; k++) {
            int z = -1 + k;
            int y = -1 - k;
            for (int x = 4; x <= 5; x++) {
                b.set(x, y, z, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, NORTH, false));
                b.air(x, y + 1, z, x, y + 3, z);
            }
        }
        b.fill(4, f, 6, 5, f, 6, s(Blocks.POLISHED_ANDESITE));
        b.air(4, f + 1, 6, 5, f + 3, 6);
        // the cannon in the floor under the barrel's axis, a ring of chiseled stone round it
        int bz = 12;
        for (int x = -1; x <= 1; x++)
            for (int z = bz - 1; z <= bz + 1; z++) b.set(x, f, z, s(Blocks.CHISELED_STONE_BRICKS));
        b.set(0, f, bz, SiteBlocks.kakakuCannon());
        // the cellar's things: the chest, fireworks crates, lanterns
        b.chest(-5, f + 1, 16, EAST, "shiba_house");
        b.fill(-6, f + 1, 8, -6, f + 2, 10, SiteBlocks.mc("red_wool"));
        b.set(-5, f + 1, 8, SiteBlocks.mc("white_wool"));
        b.set(6, f + 1, 16, s(Blocks.BARREL));
        b.set(6, f + 1, 15, s(Blocks.BARREL));
        for (int[] q : new int[][] {{-4, 9}, {4, 15}, {-4, 15}}) b.set(q[0], -1, q[1], SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(3, f + 1, 8, lantern);

        // ---- the barrel: a wide round chimney of dark brick with iron bands, hollow, open from the cellar to the sky
        double outer = 3.6;
        double inner = 2.3;
        int barrelTop = 30;
        b.columns(-5, bz - 5, 5, bz + 5, (x, z) -> {
            double d = Math.sqrt(x * x + (z - bz) * (z - bz));
            if (d <= inner) {
                b.air(x, f + 1, z, x, barrelTop + 2, z);
            } else if (d <= outer) {
                for (int y = 0; y <= barrelTop; y++)
                    b.set(x, y, z, y % 6 == 5 ? s(Blocks.IRON_BLOCK) : s(Blocks.POLISHED_BLACKSTONE_BRICKS));
                b.set(x, barrelTop + 1, z, SiteBlocks.slab(Blocks.POLISHED_BLACKSTONE_BRICK_SLAB, false));
            } else if (d <= outer + 1.2) {
                b.fill(x, 1, z, x, 3, z, stone);
            }
        });

        // ---- the house: low and wide, dark posts, plank walls, a tiled roof
        int hx = 10;
        b.fill(-hx, 0, -5, hx, 0, 5, planks);
        b.walls(-hx, 1, -5, hx, 4, 5, planks);
        for (int x = -hx; x <= hx; x += 5) {
            b.pillar(x, -5, 1, 4, post);
            b.pillar(x, 5, 1, 4, post);
        }
        b.air(-1, 1, -5, 1, 3, -5);
        for (int x : new int[] {-7, -6, 6, 7}) b.set(x, 2, -5, SiteBlocks.shutter(Blocks.SPRUCE_TRAPDOOR, NORTH));
        b.air(-hx + 1, 1, -4, hx - 1, 10, 4);
        b.gableRoof(-hx, -5, hx, 5, 4, 1, Blocks.DEEPSLATE_TILE_STAIRS, s(Blocks.DEEPSLATE_TILES), planks);
        b.set(-3, 3, -6, SiteBlocks.lantern(Blocks.LANTERN, true));
        b.set(3, 3, -6, SiteBlocks.lantern(Blocks.LANTERN, true));
        // inside: mats, a low table, crates of fireworks, the stairwell with its rail
        b.fill(-8, 1, -3, -2, 1, 3, SiteBlocks.mc("yellow_carpet"));
        b.set(-5, 1, 0, SiteBlocks.slab(Blocks.DARK_OAK_SLAB, false));
        b.fill(7, 1, 3, 9, 1, 4, SiteBlocks.mc("red_wool"));
        b.set(8, 2, 4, SiteBlocks.mc("white_wool"));
        b.fill(3, 1, -2, 3, 1, 2, s(Blocks.DARK_OAK_FENCE));
        b.fill(6, 1, -2, 6, 1, 2, s(Blocks.DARK_OAK_FENCE));
        b.set(-8, 1, 3, lantern);
        b.set(0, 1, 3, s(Blocks.BARREL));
        b.set(0, 2, 3, lantern);
        b.air(4, 0, -1, 5, 0, 1); // the stairwell through the house floor

        // ---- the two stone arms and the banner between their fists
        for (int sgn : new int[] {-1, 1}) arm(b, sgn * 15, sgn);
        b.fill(-14, 18, 0, 14, 18, 0, log(Blocks.STRIPPED_DARK_OAK_LOG, Direction.Axis.X));
        BlockState cloth = SiteBlocks.mc("white_wool");
        BlockState border = SiteBlocks.mc("red_wool");
        BlockState ink = SiteBlocks.mc("black_wool");
        for (int x = -12; x <= 12; x++)
            for (int y = 10; y <= 17; y++) b.set(x, y, 0, y == 10 || Math.abs(x) == 12 ? border : cloth);
        // four brush-stroke glyphs
        for (int g = 0; g < 4; g++) {
            int gx = -10 + g * 6;
            for (int dx = 0; dx < 3; dx++)
                for (int y = 12; y <= 16; y++) {
                    boolean stroke = dx == 1 || y == 12 || y == 14 || b.noise(gx + dx, y, 70 + g) < 0.35;
                    if (stroke) b.set(gx + dx, y, 0, ink);
                }
        }
    }

    /** A giant stone arm rising from a mound, bandaged at the wrist, its fist clenched round the banner pole. */
    private static void arm(Builder b, int x0, int sgn) {
        BlockState rock = s(Blocks.STONE);
        // the mound it rises from
        b.columns(x0 - 4, -4, x0 + 4, 4, (x, z) -> {
            double d = Math.sqrt((x - x0) * (x - x0) + z * z);
            if (d <= 4.2) b.fill(x, 1, z, x, d <= 2.5 ? 2 : 1, z, pick(b, x, 1, z, 0.3, s(Blocks.COBBLESTONE), 0, rock, rock));
        });
        // the forearm
        for (int x = x0 - 1; x <= x0 + 1; x++)
            for (int z = -1; z <= 1; z++)
                for (int y = 1; y <= 14; y++)
                    b.set(x, y, z, (y == 12 || y == 13) && (x != x0 || z != 0) ? SiteBlocks.mc("white_wool")
                            : pick(b, x, y, z, 0.25, s(Blocks.STONE_BRICKS), 0.1, s(Blocks.MOSSY_STONE_BRICKS), s(Blocks.SMOOTH_STONE)));
        // the fist, with knuckles at the front and a thumb on the inside
        b.fill(x0 - 2, 15, -2, x0 + 2, 19, 2, s(Blocks.SMOOTH_STONE));
        b.fill(x0 - 2, 18, -3, x0 + 2, 18, -3, SiteBlocks.stair(Blocks.STONE_BRICK_STAIRS, SOUTH, false));
        b.fill(x0 - 2, 16, -3, x0 + 2, 17, -3, s(Blocks.STONE_BRICKS));
        b.fill(x0 - sgn * 3, 16, -1, x0 - sgn * 3, 17, 0, s(Blocks.SMOOTH_STONE));
    }
}
