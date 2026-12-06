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
 * Soul Society building parts on top of {@link Detail}: the white Seireitei wall on a stone footing with its tiled
 * ridge cap, orange kawara hip roofs, thatch for Rukongai, small roofed gates, storehouses and gardens. Same rules as
 * Detail: local frame of the {@link Builder} (-z the front), random choices only from the position's noise.
 */
final class SoulDetail {
    private SoulDetail() {
    }

    static BlockState s(Block b) {
        return b.defaultBlockState();
    }

    // ================================================================ materials

    /** Thatch: straw-coloured bamboo plank stairs and slabs over a hay ridge. */
    static Block thatchStairs() {
        return Blocks.BAMBOO_STAIRS;
    }

    static Block thatchSlab() {
        return Blocks.BAMBOO_SLAB;
    }

    static BlockState thatch() {
        return s(Blocks.HAY_BLOCK);
    }

    /**
     * The pale stone footing course under a white wall, a hall's sill and plinth. Seireitei floor, not Sekkiseki: any
     * block of the Sekkiseki tag seals a player's spirit power within 4 blocks (SpiritPressure.SEKKISEKI_RANGE) and
     * stops ability projectiles, so Sekkiseki is kept to the places that should seal: the outer wall's core, the
     * Senzaikyu and the Central 46 chamber.
     */
    static BlockState footing() {
        return SiteBlocks.seireiteiFloor();
    }

    /** A street kerb or a paving band (vanilla filler: no Sekkiseki along the streets, see {@link #footing}). */
    static BlockState kerb() {
        return s(Blocks.POLISHED_ANDESITE);
    }

    // ================================================================ the mod's furnishing blocks, by id

    private static BlockState of(String id, Block fallback) {
        return SiteBlocks.of(id, fallback);
    }

    private static BlockState facing(BlockState st, Direction f) {
        return SiteBlocks.with(st, "facing", f.getSerializedName());
    }

    static BlockState lamp() {
        return Detail.paperLantern(false);
    }

    static BlockState hangingLamp() {
        return Detail.paperLantern(true);
    }

    /** A Gotei division banner bearing {@code division}, its cloth facing {@code f} (local). */
    static BlockState banner(int division, Direction f) {
        return facing(SiteBlocks.with(of("bleachmod:division_banner", SiteBlocks.mc("white_wool").getBlock()), "division", Integer.toString(division)), f);
    }

    /** A katana rack on the floor, facing {@code f}. */
    static BlockState swordStand(Direction f) {
        return SiteBlocks.with(facing(of("bleachmod:zanpakuto_stand", Blocks.SPRUCE_FENCE), f), "wall", "false");
    }

    static BlockState mat() {
        return of("bleachmod:meditation_mat", SiteBlocks.mc("white_carpet").getBlock());
    }

    static BlockState teapot(Direction f) {
        return facing(of("bleachmod:teapot", Blocks.FLOWER_POT), f);
    }

    static BlockState teaCup() {
        return of("bleachmod:tea_cup", Blocks.FLOWER_POT);
    }

    static BlockState kettle(Direction f) {
        return facing(of("bleachmod:iron_kettle", Blocks.CAULDRON), f);
    }

    static BlockState koiBasin() {
        return of("bleachmod:koi_pond_basin", Blocks.CAULDRON);
    }

    static BlockState reishiLamp() {
        return of("bleachmod:reishi_lamp", Blocks.SOUL_LANTERN);
    }

    static BlockState reishiCrystal() {
        return of("bleachmod:reishi_crystal_block", SiteBlocks.mc("light_blue_stained_glass").getBlock());
    }

    static BlockState soulSilver() {
        return of("bleachmod:soul_silver_block", Blocks.IRON_BLOCK);
    }

    static BlockState spiritSteel() {
        return of("bleachmod:spirit_steel_block", Blocks.IRON_BLOCK);
    }

    /** Sekkiseki: seals spirit power nearby (see {@link #footing}); only for the outer wall, prisons and the Central 46. */
    static BlockState sekkisekiBricks() {
        return of("bleachmod:sekkiseki_bricks", Blocks.POLISHED_ANDESITE);
    }

    static BlockState sekkisekiBars() {
        return of("bleachmod:sekkiseki_bars", Blocks.IRON_BARS);
    }

    static BlockState dryingRack(Direction f) {
        return facing(of("bleachmod:drying_rack", Blocks.SPRUCE_FENCE), f);
    }

    static BlockState persimmonLog(Direction.Axis a) {
        return Detail.axis(of("bleachmod:persimmon_log", Blocks.JUNGLE_LOG), a);
    }

    /** Persimmon leaves that never decay, with ripe fruit ({@code fruit} 0-3). */
    static BlockState persimmonLeaves(int fruit) {
        return SiteBlocks.with(SiteBlocks.leaves(of("bleachmod:persimmon_leaves", Blocks.JUNGLE_LEAVES).getBlock()), "fruit",
                Integer.toString(fruit));
    }

    static BlockState persimmonPlanks() {
        return of("bleachmod:persimmon_planks", Blocks.JUNGLE_PLANKS);
    }

    static BlockState pineWood(Direction.Axis a) {
        return Detail.axis(of("bleachmod:pine_wood", Blocks.DARK_OAK_WOOD), a);
    }

    static BlockState pineGate(Direction f) {
        return facing(of("bleachmod:pine_fence_gate", Blocks.DARK_OAK_FENCE_GATE), f);
    }

    /** A crop of the mod by id at {@code age} (clamped by the block's own property; vanilla wheat when missing). */
    static BlockState crop(String id, int age) {
        return SiteBlocks.with(of("bleachmod:" + id, Blocks.WHEAT), "age", Integer.toString(age));
    }

    /**
     * A two-high door (pine door or fusuma) at (x, y..y+1, z) facing {@code f} (local), closed. {@code id} is the
     * mod's door id; {@code fallback} the vanilla door used when it is missing.
     */
    static void door(Builder b, int x, int y, int z, Direction f, String id, Block fallback) {
        BlockState d = SiteBlocks.with(facing(of(id, fallback), f), "open", "false");
        b.set(x, y, z, SiteBlocks.with(d, "half", "lower"));
        b.set(x, y + 1, z, SiteBlocks.with(d, "half", "upper"));
    }

    // ================================================================ roofs

    /** An orange kawara hip roof (Soul Society) over walls x1..x2 / z1..z2, eaves at y; see {@link Detail#hipRoof}. */
    static int orangeRoof(Builder b, int x1, int z1, int x2, int z2, int y, int over) {
        return Detail.hipRoof(b, x1, z1, x2, z2, y, over, Detail.orangeKawaraStairs(), Detail.orangeKawaraSlab(), Detail.orangeKawara(),
                Detail.pineStairs());
    }

    /**
     * Signed distance of the column from the outline of the rectangle x1..x2 / z1..z2 (Chebyshev): 0 on the outline,
     * positive outside, negative inside.
     */
    static int off(int x, int z, int x1, int z1, int x2, int z2) {
        return Math.max(Math.max(x1 - x, x - x2), Math.max(z1 - z, z - z2));
    }

    /** The way a cap stair at this column turns its high side: towards the wall's middle line. */
    static Direction capFacing(int x, int z, int x1, int z1, int x2, int z2, int o) {
        int a = x1 - x, c = x - x2, d = z1 - z, e = z - z2;
        if (o > 0) {
            if (a == o) return EAST;
            if (c == o) return WEST;
            if (d == o) return SOUTH;
            return NORTH;
        }
        if (a == o) return WEST;
        if (c == o) return EAST;
        if (d == o) return NORTH;
        return SOUTH;
    }

    /**
     * The tiled ridge on top of a wall that runs round the rectangle x1..x2 / z1..z2 (its middle line), {@code 2t+1}
     * blocks thick: at y the tiles overhang one block on both faces, each row above steps in one, a slab on the ridge.
     * Pass the same rectangle twice in x or z (x1 == x2) for a straight wall.
     */
    static void wallCap(Builder b, int x1, int z1, int x2, int z2, int y, int t, Block stairs, Block slab, BlockState full) {
        int r = t + 1;
        b.columns(x1 - r, z1 - r, x2 + r, z2 + r, (x, z) -> {
            int o = off(x, z, x1, z1, x2, z2);
            int a = Math.abs(o);
            if (a > r) return;
            Direction f = capFacing(x, z, x1, z1, x2, z2, o);
            for (int k = 0; k <= r; k++) {
                int w = r - k; // half width of this row
                if (a == w && k < r) b.set(x, y + k, z, SiteBlocks.stair(stairs, f, false));
                else if (a < w) b.set(x, y + k, z, full);
                else if (k == r && a == 0) b.set(x, y + k, z, SiteBlocks.slab(slab, false));
            }
        });
    }

    /**
     * A Seireitei wall round the rectangle (its middle line), {@code 2t+1} thick: a river stone footing course one wider
     * than the wall at y 1, white from y 2 to {@code h}, the orange tile ridge above. Openings are cut afterwards by the
     * caller.
     */
    static void seireiteiWall(Builder b, int x1, int z1, int x2, int z2, int h, int t) {
        BlockState foot = SiteBlocks.riverStone();
        BlockState white = SiteBlocks.seireiteiWall();
        b.columns(x1 - t - 1, z1 - t - 1, x2 + t + 1, z2 + t + 1, (x, z) -> {
            int a = Math.abs(off(x, z, x1, z1, x2, z2));
            if (a > t + 1) return;
            b.set(x, 1, z, foot);
            if (a <= t) b.fill(x, 2, z, x, h, z, white);
        });
        wallCap(b, x1, z1, x2, z2, h + 1, t, Detail.orangeKawaraStairs(), Detail.orangeKawaraSlab(), Detail.orangeKawara());
    }

    /**
     * A small roofed gate (yakuimon) across a wall running along x at z: the opening x -w..w from y 1 to {@code h}
     * (cut, cap and all), vermilion posts either side, a beam over it and a little orange hip roof, a paper lantern hung
     * under the eave on both faces.
     */
    static void roofedGate(Builder b, int z, int w, int h) {
        BlockState post = SiteBlocks.vermilionPillar(Direction.Axis.Y);
        b.air(-w, 1, z - 1, w, h + 3, z + 1);
        for (int x : new int[] {-w - 1, w + 1}) b.pillar(x, z, 1, h + 1, post);
        b.fill(-w - 2, h + 1, z, w + 2, h + 1, z, Detail.strippedPine(Direction.Axis.X));
        orangeRoof(b, -w - 1, z, w + 1, z, h + 2, 1);
        for (int x : new int[] {-w, w}) {
            b.set(x, h, z - 1, Detail.paperLantern(true));
            b.set(x, h, z + 1, Detail.paperLantern(true));
        }
    }

    // ================================================================ halls

    /** The dark post of a Seireitei frame. */
    static BlockState post() {
        return Detail.pineLog(Direction.Axis.Y);
    }

    /**
     * A Seireitei hall over the post rectangle x1..x2 / z1..z2: an engawa veranda one block round the posts at
     * {@code y0} (the floor), {@code floor} inside, post-and-beam walls from y0+1 with white infill set one block in
     * behind the dark posts (every {@code bay}), a grey sill, the beam course at {@code top}, and an orange kawara hip roof
     * whose eaves overhang the posts by {@code over}. The room inside is x1+2..x2-2 / z1+2..z2-2, ceiling at top+1.
     * Openings, windows and furniture are the caller's. Returns the y of the ridge cap.
     */
    static int hall(Builder b, int x1, int z1, int x2, int z2, int y0, int top, int over, int bay, BlockState floor) {
        b.air(x1 - 1, y0 + 1, z1 - 1, x2 + 1, top, z2 + 1);
        b.fill(x1 - 1, y0, z1 - 1, x2 + 1, y0, z2 + 1, Detail.engawa());
        b.fill(x1 + 1, y0, z1 + 1, x2 - 1, y0, z2 - 1, floor);
        Detail.frameWalls(b, x1, z1, x2, z2, y0 + 1, top, post(), SiteBlocks.seireiteiWall(), footing(), bay, true);
        return orangeRoof(b, x1, z1, x2, z2, top + 1, over);
    }

    /**
     * Shoji windows in every bay of the hall walls made by {@link #hall} (panel plane one in from the posts), from y1
     * to y2, leaving a white margin of one block beside each post when the bay is wide enough.
     */
    static void shojiBand(Builder b, int x1, int z1, int x2, int z2, int bay, int y1, int y2) {
        BlockState pane = Detail.shoji();
        int m = bay >= 4 ? 1 : 0;
        for (int x = x1 + 1; x <= x2 - 1; x++) {
            int k = Math.floorMod(x - x1, bay);
            if (k < 1 + m || k > bay - 1 - m || x - x1 < 2 || x2 - x < 2) continue;
            for (int y = y1; y <= y2; y++) {
                b.set(x, y, z1 + 1, pane);
                b.set(x, y, z2 - 1, pane);
            }
        }
        for (int z = z1 + 1; z <= z2 - 1; z++) {
            int k = Math.floorMod(z - z1, bay);
            if (k < 1 + m || k > bay - 1 - m || z - z1 < 2 || z2 - z < 2) continue;
            for (int y = y1; y <= y2; y++) {
                b.set(x1 + 1, y, z, pane);
                b.set(x2 - 1, y, z, pane);
            }
        }
    }

    /** A doorway cx-w..cx+w through a hall wall running along x at post line z (posts and the panel behind them cut). */
    static void doorway(Builder b, int cx, int w, int z, int y1, int y2) {
        b.air(cx - w, y1, z, cx + w, y2, z + 1);
    }

    /** Stone steps (a stair course facing into the building) from the ground at y 1 up to a floor at {@code yFloor}, front at z. */
    static void steps(Builder b, int x1, int x2, int zFront, int yFloor, Block stairs, BlockState under) {
        for (int k = 0; k < yFloor; k++) {
            int z = zFront + k;
            int y = k + 1;
            b.fill(x1, y, z, x2, y, z, SiteBlocks.stair(stairs, SOUTH, false));
            if (y > 1) b.fill(x1, 1, z, x2, y - 1, z, under);
        }
    }

    /** A makiwara: a striking post of fence wrapped in straw on a stone foot. */
    static void makiwara(Builder b, int x, int z) {
        b.set(x, 1, z, footing());
        b.set(x, 2, z, Detail.pineFence());
        b.set(x, 3, z, s(Blocks.HAY_BLOCK));
    }

    /** A rack of practice swords against a wall that runs along x at z: fence uprights, a slab shelf, a lantern on it. */
    static void swordRack(Builder b, int x1, int x2, int y, int z, boolean lanterns) {
        for (int x = x1; x <= x2; x += 2) b.pillar(x, z, y, y + 1, Detail.pineFence());
        b.fill(x1, y + 2, z, x2, y + 2, z, SiteBlocks.slab(Detail.pineSlab(), true));
        if (lanterns) {
            b.set(x1, y + 3, z, lamp());
            b.set(x2, y + 3, z, lamp());
        }
    }

    /** A tall Seireitei stone lantern: a footing block, a wall post, the lantern, a slab cap. */
    static void tallToro(Builder b, int x, int y, int z) {
        b.set(x, y, z, footing());
        b.set(x, y + 1, z, s(Blocks.STONE_BRICK_WALL));
        b.set(x, y + 2, z, Detail.stoneLantern());
    }

    /** A stone water basin (tsukubai): a low stone ring around a little water, a bamboo pipe dripping into it. */
    static void tsukubai(Builder b, int x, int z) {
        b.set(x, 1, z, koiBasin());
        b.set(x + 1, 1, z, s(Blocks.MOSSY_COBBLESTONE));
        b.set(x + 1, 2, z, s(Blocks.BAMBOO_FENCE));
        b.setIfOpen(x - 1, 1, z, s(Blocks.FERN));
    }

    // ================================================================ small buildings

    /**
     * A kura storehouse in its own frame (door at -z): a grey footing, a thick white body, a black band at the foot of
     * the walls, a heavy dark door, a small orange hip roof. Solid inside: nothing spawns in it.
     */
    static void kura(Builder b, int hw, int hd, int h) {
        BlockState white = SiteBlocks.seireiteiWall();
        b.fill(-hw - 1, 0, -hd - 1, hw + 1, 0, hd + 1, SiteBlocks.riverStone());
        b.fill(-hw, 1, -hd, hw, 1, hd, s(Blocks.POLISHED_BLACKSTONE_BRICKS));
        b.fill(-hw, 2, -hd, hw, h, hd, white);
        for (int x : new int[] {-hw, hw})
            for (int z : new int[] {-hd, hd}) b.pillar(x, z, 1, h, Detail.pineLog(Direction.Axis.Y));
        b.fill(-1, 1, -hd, 1, 3, -hd, Detail.pinePlanks());
        b.fill(-1, 4, -hd, 1, 4, -hd, Detail.strippedPine(Direction.Axis.X));
        b.set(0, 2, -hd - 1, s(Blocks.IRON_BARS));
        b.set(0, h - 1, -hd, Detail.shoji());
        orangeRoof(b, -hw, -hd, hw, hd, h + 1, 1);
    }

    /** A tiny open pavilion (azumaya): four posts, a bench, a pyramid roof, a hanging lantern. Centre at (cx, cz). */
    static void azumaya(Builder b, int cx, int cz, int y0) {
        BlockState post = Detail.pineLog(Direction.Axis.Y);
        b.fill(cx - 2, y0, cz - 2, cx + 2, y0, cz + 2, Detail.engawa());
        for (int dx : new int[] {-2, 2})
            for (int dz : new int[] {-2, 2}) b.pillar(cx + dx, cz + dz, y0 + 1, y0 + 3, post);
        b.fill(cx - 1, y0 + 1, cz + 1, cx + 1, y0 + 1, cz + 1, SiteBlocks.stair(Detail.pineStairs(), SOUTH, false));
        orangeRoof(b, cx - 2, cz - 2, cx + 2, cz + 2, y0 + 4, 1);
        b.set(cx, y0 + 3, cz, Detail.paperLantern(true));
    }

    /**
     * A drying frame: two posts and a rail of fence in its own line along x from x1 to x2 at z, cloth or straw hung
     * under the rail where the noise says so.
     */
    static void dryingRack(Builder b, int x1, int x2, int z) {
        BlockState fence = Detail.pineFence();
        b.pillar(x1, z, 1, 3, fence);
        b.pillar(x2, z, 1, 3, fence);
        b.fill(x1, 3, z, x2, 3, z, fence);
        b.set(x1, 4, z, lamp());
        String[] hung = {"white_wool", "light_blue_wool", "brown_wool", "hay_block"};
        for (int x = x1 + 1; x < x2; x++) {
            // the mod's drying racks stand under the rail; cloth or straw hangs from it where there is none
            if (b.chance(x, 5, z, 0.5)) {
                b.set(x, 1, z, dryingRack(SOUTH));
                continue;
            }
            if (!b.chance(x, 3, z, 0.7)) continue;
            String id = hung[(int) (b.noise(x, 4, z) * hung.length)];
            b.set(x, 2, z, SiteBlocks.mc(id));
        }
    }

    // ================================================================ Seireitei streets

    /**
     * A small Seireitei town house (machiya) in its own frame, front at -z: posts and white walls on a pale sill, shoji,
     * an orange hip roof; a shop front (open counter with a tea set and a hanging lantern) or a closed front with a
     * pine door. Inside tatami, a low table and cushions, a paper lantern. Posts x -hw..hw, z -d..d.
     */
    static void machiya(Builder b, int hw, int d, boolean shop) {
        int top = 5;
        hall(b, -hw, -d, hw, d, 1, top, 1, 2, Detail.engawa());
        shojiBand(b, -hw, -d, hw, d, 2, 3, 3);
        b.fill(-hw + 2, 2, -d + 2, hw - 2, 2, d - 2, Detail.tatami());
        b.set(0, 2, 1, Detail.teaTable());
        b.set(-1, 2, 1, Detail.zabuton());
        b.set(1, 2, 1, Detail.zabuton());
        b.set(0, top, 0, hangingLamp());
        if (shop) {
            // the front opens on a counter of pine slabs: a teapot and cups for sale, a lantern hung over it
            b.air(-hw + 1, 2, -d, hw - 1, 4, -d + 1);
            b.fill(-hw + 1, 2, -d + 1, hw - 1, 2, -d + 1, SiteBlocks.slab(Detail.pineSlab(), true));
            b.set(-hw + 1, 3, -d + 1, teapot(NORTH));
            b.set(hw - 1, 3, -d + 1, teaCup());
            b.set(0, 4, -d, hangingLamp());
            b.fill(-hw + 1, 4, -d - 1, hw - 1, 4, -d - 1, SiteBlocks.mc("red_wool")); // the noren
        } else {
            b.air(0, 2, -d, 0, 3, -d + 1);
            door(b, 0, 2, -d + 1, NORTH, "bleachmod:pine_door", Blocks.DARK_OAK_DOOR);
            b.set(-hw + 1, 4, -d - 1, hangingLamp());
        }
    }

    /**
     * A canal along z from z1 to z2 at x (inclusive, 2 wide: x and x+1), 2 deep with pale stone banks and a floor of
     * stone; an arched pine footbridge crosses it at each z in {@code bridges}.
     */
    static void canal(Builder b, int x, int z1, int z2, int[] bridges) {
        b.fill(x - 1, -3, z1, x + 2, -3, z2, kerb());
        b.fill(x - 1, -2, z1, x - 1, 0, z2, SiteBlocks.riverStone());
        b.fill(x + 2, -2, z1, x + 2, 0, z2, SiteBlocks.riverStone());
        b.fill(x, -2, z1, x + 1, -1, z2, s(Blocks.WATER));
        b.air(x, 0, z1, x + 1, 2, z2);
        for (int bz : bridges) {
            // deck: slabs on the banks, planks over the water on an arch of upside-down stairs, rails along both sides
            b.fill(x - 1, 1, bz - 2, x + 2, 1, bz + 2, SiteBlocks.slab(Detail.pineSlab(), false));
            b.fill(x, 1, bz - 2, x + 1, 1, bz + 2, Detail.pinePlanks());
            b.fill(x, 0, bz - 2, x + 1, 0, bz + 2, SiteBlocks.stair(Detail.pineStairs(), WEST, true));
            for (int z : new int[] {bz - 2, bz + 2}) b.fill(x, 2, z, x + 1, 2, z, Detail.pineFence());
        }
    }

    /** A persimmon tree: a short trunk, a round crown of fruiting leaves, a few fallen fruit-coloured petals. */
    static void persimmonTree(Builder b, int x, int z, int h) {
        BlockState log = persimmonLog(Direction.Axis.Y);
        for (int y = 1; y <= h; y++) b.set(x, y, z, log);
        b.set(x + 1, h, z, persimmonLog(Direction.Axis.X));
        b.set(x - 1, h - 1, z, persimmonLog(Direction.Axis.X));
        b.blob(x, h + 2, z, 2.6, 1.9, 2.6, persimmonLeaves(3), null, 0.3);
        b.blob(x + 1, h + 1, z + 1, 1.6, 1.2, 1.6, persimmonLeaves(2), null, 0.3);
    }

    // ================================================================ the 2026-12 trees (hand-shaped, leaves persistent)

    /** Leaves into the box around (cx, cy, cz) wherever {@code inside} says, never into walls or roofs. */
    private interface Shape {
        boolean at(int dx, int dy, int dz);
    }

    private static void crown(Builder b, int cx, int cy, int cz, int rx, int ry, BlockState leaves, Shape inside) {
        for (int x = cx - rx; x <= cx + rx; x++)
            for (int z = cz - rx; z <= cz + rx; z++) {
                if (!b.touches(x, z, x, z)) continue;
                for (int y = cy - ry; y <= cy + ry; y++)
                    if (inside.at(x - cx, y - cy, z - cz)) Detail.leaf(b, x, y, z, leaves);
            }
    }

    /**
     * A sugi (Japanese cedar): a straight trunk of {@code h} blocks (12-20) from the ground at (x, z) and a tall narrow
     * cone of needles from a third of the way up to a spike over the top, in shaggy tiers.
     */
    static void cedarTree(Builder b, int x, int z, int h) {
        BlockState log = SiteBlocks.cedarLog(Direction.Axis.Y);
        BlockState leaves = SiteBlocks.cedarLeaves();
        int base = Math.max(3, h / 3);
        int top = h + 2;
        double rMax = 2.2 + h * 0.07;
        crown(b, x, (base + top) / 2, z, (int) Math.ceil(rMax) + 1, (top - base) / 2 + 1, leaves, (dx, dy, dz) -> {
            int y = (base + top) / 2 + dy;
            if (y < base || y > top) return false;
            double t = (top - y) / (double) (top - base);
            double r = 0.6 + rMax * t + (Math.floorMod(y, 3) == 0 ? 0.6 : 0.0);
            return Math.hypot(dx, dz) + b.noise(x + dx, y, z + dz) * 0.5 <= r;
        });
        for (int y = 1; y <= h; y++) b.set(x, y, z, log);
    }

    /** A momiji (Japanese maple): a short trunk of {@code h} - 4 blocks (h 6-8) forking into a low, wide red dome. */
    static void mapleTree(Builder b, int x, int z, int h) {
        BlockState log = SiteBlocks.mapleLog(Direction.Axis.Y);
        BlockState leaves = SiteBlocks.mapleLeaves();
        int t = Math.max(2, h - 4);
        double rx = 3.2 + (h - 6) * 0.3;
        int cy = t + 2;
        crown(b, x, cy, z, (int) Math.ceil(rx) + 1, 3, leaves, (dx, dy, dz) -> {
            double d = Math.sqrt(dx * dx / (rx * rx) + dy * dy / 4.0 + dz * dz / (rx * rx));
            return dy >= -1 && d + b.noise(x + dx, cy + dy, z + dz) * 0.3 <= 1.0;
        });
        for (int y = 1; y <= t + 1; y++) b.set(x, y, z, log);
        b.set(x + 1, t, z, Detail.axis(log, Direction.Axis.X));
        b.set(x - 1, t + 1, z, Detail.axis(log, Direction.Axis.X));
        b.set(x, t + 1, z + 1, Detail.axis(log, Direction.Axis.Z));
    }

    /** A ginkgo: a straight maple-wood trunk of {@code h} - 2 blocks (h 9-13) under an upright golden oval. */
    static void ginkgoTree(Builder b, int x, int z, int h) {
        BlockState log = SiteBlocks.mapleLog(Direction.Axis.Y);
        BlockState leaves = SiteBlocks.ginkgoLeaves();
        double ry = h * 0.36;
        double rx = 2.1 + h * 0.06;
        int cy = h - (int) Math.round(ry) + 1;
        crown(b, x, cy, z, (int) Math.ceil(rx) + 1, (int) Math.ceil(ry) + 1, leaves, (dx, dy, dz) -> {
            double d = Math.sqrt(dx * dx / (rx * rx) + dy * dy / (ry * ry) + dz * dz / (rx * rx));
            return d + b.noise(x + dx, cy + dy, z + dz) * 0.25 <= 1.0;
        });
        for (int y = 1; y <= h - 2; y++) b.set(x, y, z, log);
        b.set(x + 1, h / 2 + 1, z, Detail.axis(log, Direction.Axis.X));
        b.set(x, h / 2 + 2, z - 1, Detail.axis(log, Direction.Axis.Z));
    }

    /** A shishi-odoshi by a pond: the bamboo deer-scarer on a stone at (x, z), its spout towards {@code f}. */
    static void shishiOdoshi(Builder b, int x, int z, Direction f) {
        b.set(x, 1, z, SiteBlocks.shishiOdoshi(f));
        b.setIfOpen(x - f.getStepX(), 1, z - f.getStepZ(), SiteBlocks.riverStone());
    }

    /** A wooden bucket well: a stone kerb, water, two posts with a beam and a pulley, a little thatch roof. */
    static void well(Builder b) {
        b.fill(-1, -5, -1, 1, -1, 1, SiteBlocks.riverStone());
        b.fill(0, -4, 0, 0, 0, 0, s(Blocks.WATER));
        for (int x = -1; x <= 1; x++)
            for (int z = -1; z <= 1; z++) {
                if (x == 0 && z == 0) continue;
                b.set(x, 0, z, SiteBlocks.riverStone());
                b.set(x, 1, z, b.chance(x, 1, z, 0.3) ? s(Blocks.MOSSY_COBBLESTONE_WALL) : SiteBlocks.riverStoneWall());
            }
        BlockState post = Detail.strippedPine(Direction.Axis.Y);
        b.pillar(-2, 0, 1, 3, post);
        b.pillar(2, 0, 1, 3, post);
        b.fill(-2, 4, 0, 2, 4, 0, Detail.strippedPine(Direction.Axis.X));
        b.set(0, 3, 0, SiteBlocks.mc("iron_chain"));
        b.set(0, 2, 0, hangingLamp());
        OverworldLayouts.gableMini(b, -3, 3, -1, 1, 4, thatchStairs(), thatch(), thatchSlab());
        b.set(1, 1, -2, s(Blocks.BARREL));
    }
}
