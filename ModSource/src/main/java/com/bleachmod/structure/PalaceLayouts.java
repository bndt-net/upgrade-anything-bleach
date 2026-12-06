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
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The Soul King Palace (Design/Dimensions.md, "The Royal Palace and the Kakaku Cannon"): seven floating islands over the
 * centre of a 1024-block region. Local y 0 is the landing disc's floor at world Y 261 and local (0, 0) is exactly the
 * World lane's landing point, so arrivals stand on the landing disc at Y 262.
 *
 * <p>In the middle the Soul King's palace: a three-tier white castle on a plinth, its sealed door chained, on the
 * largest island, which rests on a great tapering white pillar that falls away into the clouds; beside it the Mimihagi
 * shrine. Round it, on an ellipse, the five stations of Squad Zero: Kirinden's White Bone Hell spring with a bath house,
 * Gatonden's feast hall with its kitchen and a rice paddy, Hooden's Reforging Pool on a beach of planted swords beside a
 * forge, Senjuden's weaving hall with its dyeing yard, and Ichibe's temple of names at the far end. Bridges join the
 * landing to the palace and the two front stations, the palace to the three nearest stations, and the stations round
 * the ring; each bridge is its own piece, drawn after the islands.</p>
 *
 * <p>Materials (2026-12): Soul King marble for every wall and the white of the floors, Seireitei floor checked into it,
 * soul silver rims and post feet, gold leaf trim on the beams, eaves and ridge ends, Reishi crystal lights in the floors
 * and at the tips of the hanging spires, orange kawara roofs, shoji, black lacquer floors with vermilion pillars inside
 * the castle, byobu screens and incense burners in the rooms, ginkgo trees on the islands, a taiko drum at the landing.
 * No Sekkiseki anywhere a visitor walks.</p>
 *
 * <p>Size (2026-12, owner: the whole palace about 25 blocks bigger each way): x -123..123, z -12..179 (247 x 192),
 * y -60..57. The plan is the old one spread out (x by 1.25, z by 1.3), every island's radius and the castle and its
 * pillar grown by 1.25. That reaches further from the landing than a structure start may (8 chunks), so the start
 * sits {@link Site#PALACE_START_DZ} blocks behind the landing (see {@link SiteStructure}); local (0, 0) is still the
 * landing.</p>
 */
final class PalaceLayouts {
    private PalaceLayouts() {
    }

    /** An island: centre, floor height, radius. */
    private record Disc(int x, int y, int z, int r) {
    }

    private static final Disc LANDING = new Disc(0, 0, 0, 11);
    private static final Disc CENTRAL = new Disc(0, 4, 78, 30);
    private static final Disc KIRINDEN = new Disc(-65, 2, 39, 22);
    private static final Disc GATONDEN = new Disc(65, 2, 39, 22);
    private static final Disc HOODEN = new Disc(-100, 4, 109, 22);
    private static final Disc SENJUDEN = new Disc(100, 4, 109, 22);
    private static final Disc TEMPLE = new Disc(0, 6, 156, 22);

    /** How deep an island's underside hangs per block of radius, and the longest spire under it. */
    private static final double DEPTH_PER_R = 0.55;
    private static final int SPIRE_MAX = 5;
    /** The palace pillar under the central island: its foot (local y), its radius at the top and at the foot. */
    static final int PILLAR_FOOT = -56;
    private static final double PILLAR_R_TOP = 9.5, PILLAR_R_FOOT = 3.0;
    /** The plinth under the castle: half width and height over the island floor. */
    private static final int PLINTH = 19, PLINTH_H = 4;
    /**
     * The castle's three tiers round the central island's centre: half width, floor and beam heights (local y of the
     * site), eave depth. The crowning roof's finial tops out at local y 56 (world Y 317; the build height ends at 319).
     */
    static final int[][] TIERS = {{16, 8, 18, 4}, {11, 22, 31, 4}, {6, 35, 42, 0}};

    static final List<Site.Part> PARTS = List.of(
            new Site.Part(-12, -15, -12, 12, 10, 12), // 0 landing disc
            new Site.Part(-31, -60, 47, 31, 57, 109), // 1 central island: the castle, its pillar, the shrine
            new Site.Part(-88, -20, 16, -42, 24, 62), // 2 Kirinden
            new Site.Part(42, -20, 16, 88, 24, 62), // 3 Gatonden
            new Site.Part(-123, -18, 86, -77, 26, 132), // 4 Hooden
            new Site.Part(77, -18, 86, 123, 26, 132), // 5 Senjuden
            new Site.Part(-23, -16, 133, 23, 34, 179), // 6 Ichibe's temple
            new Site.Part(-3, -4, 0, 3, 7, 78), // 7 bridge landing - palace
            new Site.Part(-68, -4, -3, 3, 5, 42), // 8 bridge landing - Kirinden
            new Site.Part(-3, -4, -3, 68, 5, 42), // 9 bridge landing - Gatonden
            new Site.Part(-68, -2, 36, 3, 7, 81), // 10 bridge palace - Kirinden
            new Site.Part(-3, -2, 36, 68, 7, 81), // 11 bridge palace - Gatonden
            new Site.Part(-3, 0, 75, 3, 9, 159), // 12 bridge palace - temple
            new Site.Part(-103, -2, 36, -62, 7, 112), // 13 bridge Kirinden - Hooden
            new Site.Part(62, -2, 36, 103, 7, 112), // 14 bridge Gatonden - Senjuden
            new Site.Part(-103, 0, 106, 3, 9, 159), // 15 bridge Hooden - temple
            new Site.Part(-3, 0, 106, 103, 9, 159)); // 16 bridge Senjuden - temple

    /**
     * Where the palace's people stand (for the Creature lane's Squad Zero and the Soul King's crystal): the island
     * (its piece index in {@link #PARTS}), the spot in that island's frame (x, z of the island centre, y 0 its floor;
     * the spot is the block the feet stand in), and the way they face. Each keeper has a clear 2 x 2 x 3 spot (x..x+1,
     * z..z+1); the crystal a clear 5 x 5 x 6 room centred on its block under its mount plate, {@link #CRYSTAL_HANG}
     * above it. Built by {@link #people}.
     */
    record Spot(String name, String id, int island, int x, int y, int z, Direction facing) {
        /** The spot in the site's local frame (local (0, 0, 0) is the landing floor). */
        int siteX() {
            return disc(island).x + x;
        }

        int siteY() {
            return disc(island).y + y;
        }

        int siteZ() {
            return disc(island).z + z;
        }
    }

    static final List<Spot> SPOTS = List.of(
            new Spot("Ichibe Hyosube", "bleachmod:ichibe_hyosube", 6, 0, 1, 3, NORTH), // in the hall of names, before the ink pool
            new Spot("Tenjiro Kirinji", "bleachmod:tenjiro_kirinji", 2, 7, 1, 0, WEST), // at the spring's step
            new Spot("Kirio Hikifune", "bleachmod:kirio_hikifune", 3, -7, 1, 0, EAST), // at the head of the feast table
            new Spot("Oetsu Nimaiya", "bleachmod:oetsu_nimaiya", 4, -8, 1, 7, WEST), // at the forge anvil
            new Spot("Senjumaru Shutara", "bleachmod:senjumaru_shutara", 5, 4, 1, -3, WEST), // in the weaving hall
            // the crystal block on the floor of the castle's top tier
            new Spot("Soul King", "bleachmod:soul_king_crystal", 1, 0, TIERS[2][1] + 1 - CENTRAL.y, 0, NORTH));

    /**
     * How far above its block the Soul King's crystal's ceiling sits: the model hangs on wires reaching 6 blocks up,
     * so the mount plate is at y + 6. It is the top tier's beam course (TIERS[2] floor 35, beam 42), whose coffered
     * ceiling {@link #central} draws.
     */
    private static final int CRYSTAL_HANG = 6;

    /** Spawn range of a keeper round its spot. */
    private static final int KEEPER_RANGE = 6;

    private static Disc disc(int part) {
        return switch (part) {
            case 0 -> LANDING;
            case 1 -> CENTRAL;
            case 2 -> KIRINDEN;
            case 3 -> GATONDEN;
            case 4 -> HOODEN;
            case 5 -> SENJUDEN;
            default -> TEMPLE;
        };
    }

    /**
     * Clears each spot of this island and places its keeper ({@link Builder#keeper}, nothing while the entity id is not
     * registered) or the Soul King's crystal (nothing while the block is not registered). Called last in an island's
     * layout so nothing is built over a spot.
     */
    private static void people(Builder b, int island) {
        for (Spot s : SPOTS) {
            if (s.island != island) continue;
            Builder e = on(b, disc(island), 70 + island);
            if (s.id.endsWith("_crystal")) {
                // the crystal hangs on four wires from the ceiling 6 above its block: a clear 5 x 5 x 6 room under a
                // soul silver mount plate with a gold leaf boss, where the wire ends meet
                e.air(s.x - 2, s.y, s.z - 2, s.x + 2, s.y + CRYSTAL_HANG - 1, s.z + 2);
                e.fill(s.x - 1, s.y + CRYSTAL_HANG, s.z - 1, s.x + 1, s.y + CRYSTAL_HANG, s.z + 1, SoulDetail.soulSilver());
                e.set(s.x, s.y + CRYSTAL_HANG, s.z, SiteBlocks.goldLeafTrim());
                BlockState crystal = SiteBlocks.ofOrNull(s.id);
                if (crystal != null) e.set(s.x, s.y, s.z, SiteBlocks.with(crystal, "facing", s.facing.getSerializedName()));
            } else {
                e.air(s.x, s.y, s.z, s.x + 1, s.y + 2, s.z + 1);
                e.keeper(s.x, s.y, s.z, s.id, s.facing, KEEPER_RANGE);
            }
        }
    }

    /** The bridges of parts 7.. in order: from, to. */
    private static final Disc[][] BRIDGES = {{LANDING, CENTRAL}, {LANDING, KIRINDEN}, {LANDING, GATONDEN}, {CENTRAL, KIRINDEN},
            {CENTRAL, GATONDEN}, {CENTRAL, TEMPLE}, {KIRINDEN, HOODEN}, {GATONDEN, SENJUDEN}, {HOODEN, TEMPLE}, {SENJUDEN, TEMPLE}};

    static void build(Builder b, int part) {
        switch (part) {
            case 0 -> landing(b);
            case 1 -> central(b);
            case 2 -> kirinden(b);
            case 3 -> gatonden(b);
            case 4 -> hooden(b);
            case 5 -> senjuden(b);
            case 6 -> temple(b);
            default -> {
                int i = part - 7;
                if (i >= 0 && i < BRIDGES.length) bridge(b, BRIDGES[i][0], BRIDGES[i][1], i);
            }
        }
        if (part <= 6) people(b, part);
    }

    /** The islands a disc has bridges to (its rim pillars keep clear of those mouths). */
    private static Disc[] links(Disc d) {
        return java.util.Arrays.stream(BRIDGES).filter(p -> p[0] == d || p[1] == d).map(p -> p[0] == d ? p[1] : p[0]).toArray(Disc[]::new);
    }

    /** A frame on the island's floor: (0, 0, 0) is its centre's floor block. */
    private static Builder on(Builder b, Disc d, long salt) {
        return b.sub(d.x, d.y, d.z, Rotation.NONE, salt);
    }

    // ---------------------------------------------------------------- shared shapes

    /**
     * A floating island: a floor of Seireitei floor and wall laid in a check, with a soul silver rim, a white band
     * inside it, a ring of white at half radius and a Reishi crystal light every four blocks; a white course under it,
     * then a rough underside of calcite, diorite and stone tapering to a soul silver drop, white spires tipped with
     * Reishi crystal hanging from it and puffs of cloud under the rim.
     */
    private static void disc(Builder b, Disc d) {
        BlockState floor = SiteBlocks.seireiteiFloor();
        BlockState white = SiteBlocks.soulKingMarble();
        BlockState silver = SoulDetail.soulSilver();
        BlockState light = SoulDetail.reishiCrystal();
        BlockState cloud = SiteBlocks.mc("white_wool");
        b.columns(d.x - d.r, d.z - d.r, d.x + d.r, d.z + d.r, (x, z) -> {
            double dist = Math.sqrt((x - d.x) * (x - d.x) + (z - d.z) * (z - d.z));
            if (dist > d.r + 0.4) return;
            int rx = x - d.x;
            int rz = z - d.z;
            BlockState top;
            if (dist > d.r - 0.6) top = silver;
            else if (dist > d.r - 1.6) top = white;
            else if (Math.floorMod(rx, 4) == 2 && Math.floorMod(rz, 4) == 2) top = light;
            else if (Math.abs(dist - d.r * 0.5) < 0.5) top = white;
            else top = (Math.floorMod(rx + rz, 2) == 0) ? floor : white;
            b.set(x, d.y, z, top);
            int depth = 1 + (int) Math.round(Math.sqrt(Math.max(0, d.r * d.r - dist * dist)) * DEPTH_PER_R + (b.noise(x, 500, z) - 0.5) * 2);
            depth = Math.max(1, depth);
            for (int k = 1; k <= depth; k++) {
                BlockState st;
                if (k == depth && dist < 1.5) st = silver;
                else if (k <= 1) st = white;
                else {
                    double n = b.noise(x, d.y - k, z);
                    st = n < 0.3 ? s(Blocks.CALCITE) : n < 0.4 ? s(Blocks.DIORITE) : n < 0.45 ? s(Blocks.STONE) : n < 0.47 ? silver : white;
                }
                b.set(x, d.y - k, z, st);
            }
            // white spires hanging under the island, a Reishi crystal at each tip
            if (dist < d.r - 2 && dist > 1.5 && b.chance(x, 501, z, 0.06)) {
                int len = 1 + (int) (b.noise(x, 502, z) * SPIRE_MAX);
                for (int k = 1; k <= len; k++) b.set(x, d.y - depth - k, z, k == len ? light : s(Blocks.CALCITE));
            }
            // cloud clinging under the rim
            if (dist > d.r - 3.5 && b.noise(x, 503, z) < 0.45) {
                int cy = d.y - 2 - (int) (b.noise(x, 504, z) * 3);
                b.setIfOpen(x, cy, z, cloud);
                if (b.chance(x, 505, z, 0.5)) b.setIfOpen(x, cy - 1, z, cloud);
            }
            for (int y = d.y + 1; y <= d.y + 3; y++) b.set(x, y, z, Builder.AIR);
            if (dist <= 0.5) b.set(x, d.y - depth - 1, z, Detail.paperLantern(true));
        });
    }

    /**
     * White pillars with soul silver caps and Spirit Lanterns round the edge of an island, leaving the mouths of its
     * bridges clear.
     */
    private static void rimPillars(Builder b, Disc d, int count) {
        Disc[] to = links(d);
        for (int i = 0; i < count; i++) {
            double a = (i + 0.5) * Math.PI * 2 / count;
            boolean mouth = false;
            for (Disc o : to) {
                double la = Math.atan2(o.x - d.x, o.z - d.z);
                double diff = Math.abs(Math.atan2(Math.sin(a - la), Math.cos(a - la)));
                if (diff < 0.4) mouth = true;
            }
            if (mouth) continue;
            int x = d.x + (int) Math.round(Math.sin(a) * (d.r - 1.5));
            int z = d.z + (int) Math.round(Math.cos(a) * (d.r - 1.5));
            b.set(x, d.y + 1, z, SoulDetail.soulSilver());
            b.pillar(x, z, d.y + 2, d.y + 3, log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y));
            b.set(x, d.y + 4, z, SoulDetail.soulSilver());
            b.set(x, d.y + 5, z, SiteBlocks.spiritLantern());
        }
    }

    /**
     * A bridge between two islands, five wide, its walking surface rising at most half a block per block (slabs between
     * full blocks), soul silver rails at the sides with a Spirit Lantern every few steps, a white course under the deck
     * and paper lanterns hung beneath it. Drawn only outside both islands.
     */
    private static void bridge(Builder b, Disc from, Disc to, int salt) {
        double dx = to.x - from.x;
        double dz = to.z - from.z;
        double len = Math.sqrt(dx * dx + dz * dz);
        double sa = from.y + 1;
        double sb = to.y + 1;
        int steps = (int) Math.ceil(len * 3);
        boolean alongX = Math.abs(dx / len) > Math.abs(dz / len);
        BlockState deck = SiteBlocks.seireiteiFloor();
        BlockState rail = SoulDetail.soulSilver();
        BlockState slab = SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false);
        BlockState under = SiteBlocks.soulKingMarble();
        for (int i = 0; i <= steps; i++) {
            double t = i / (double) steps;
            double px = from.x + dx * t;
            double pz = from.z + dz * t;
            double d1 = t * len;
            double d2 = (1 - t) * len;
            if (d1 < from.r - 0.5 || d2 < to.r - 0.5) continue;
            // surface height, rounded to half blocks, measured along the part outside the islands
            double span = len - from.r - to.r;
            double f = span <= 0 ? 0 : Math.clamp((d1 - from.r) / span, 0.0, 1.0);
            double surf = Math.round((sa + (sb - sa) * f) * 2) / 2.0;
            int cx = (int) Math.round(px);
            int cz = (int) Math.round(pz);
            boolean post = Math.floorMod(i, 21) == 10;
            for (int w = -2; w <= 2; w++) {
                int x = alongX ? cx : cx + w;
                int z = alongX ? cz + w : cz;
                boolean edge = Math.abs(w) == 2;
                int y = (int) Math.floor(surf - 0.5);
                if (surf == Math.floor(surf)) {
                    b.set(x, (int) surf - 1, z, edge ? rail : deck);
                    if (edge) b.set(x, (int) surf, z, post ? SiteBlocks.spiritLantern() : slab);
                } else {
                    b.set(x, y, z, edge ? rail : slab);
                    if (edge) b.set(x, y + 1, z, post ? SiteBlocks.spiritLantern() : slab);
                }
                b.set(x, y - 1, z, under);
                if (edge && Math.floorMod(i + salt, 18) == 9) b.set(x, y - 2, z, Detail.paperLantern(true));
            }
        }
    }

    /**
     * A palace roof over the post rectangle x1..x2 / z1..z2 with its eaves at y: orange kawara with white rafter ends,
     * its ridge ends crowned with gold. Returns the ridge cap's y.
     */
    private static int palaceRoof(Builder b, int x1, int z1, int x2, int z2, int y, int over) {
        int ridge = Detail.hipRoof(b, x1, z1, x2, z2, y, over, Detail.orangeKawaraStairs(), Detail.orangeKawaraSlab(),
                Detail.orangeKawara(), Blocks.QUARTZ_STAIRS);
        int ax = x1 - over, bx = x2 + over, az = z1 - over, bz = z2 + over;
        int k = Math.min(bx - ax, bz - az) / 2;
        boolean alongX = (bx - ax) >= (bz - az);
        BlockState gold = SiteBlocks.goldLeafTrim();
        if (alongX) {
            b.set(ax + k, ridge, (az + bz) / 2, gold);
            b.set(bx - k, ridge, (az + bz) / 2, gold);
        } else {
            b.set((ax + bx) / 2, ridge, az + k, gold);
            b.set((ax + bx) / 2, ridge, bz - k, gold);
        }
        return ridge;
    }

    /**
     * Posts at the corners and every {@code bay} along the outline: soul silver foot, white pillar, and at {@code top}
     * the beam course of gold leaf trim.
     */
    private static void posts(Builder b, int x1, int z1, int x2, int z2, int y0, int top, int bay) {
        BlockState pillar = log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y);
        BlockState gold = SiteBlocks.goldLeafTrim();
        for (int x = x1; x <= x2; x++)
            for (int z = z1; z <= z2; z++) {
                boolean edgeX = x == x1 || x == x2;
                boolean edgeZ = z == z1 || z == z2;
                if (!edgeX && !edgeZ) continue;
                boolean postHere = (edgeX && edgeZ) || (edgeZ && Math.floorMod(x - x1, bay) == 0) || (edgeX && Math.floorMod(z - z1, bay) == 0);
                if (postHere) {
                    b.set(x, y0 + 1, z, SoulDetail.soulSilver());
                    b.pillar(x, z, y0 + 2, top - 1, pillar);
                }
                b.set(x, top, z, gold);
            }
    }

    /** A band of shoji in every bay of the outline between y1 and y2 (posts left alone). */
    private static void shoji(Builder b, int x1, int z1, int x2, int z2, int bay, int y1, int y2) {
        for (int x = x1 + 1; x < x2; x++) {
            if (Math.floorMod(x - x1, bay) == 0) continue;
            for (int z : new int[] {z1, z2}) b.fill(x, y1, z, x, y2, z, Detail.shoji());
        }
        for (int z = z1 + 1; z < z2; z++) {
            if (Math.floorMod(z - z1, bay) == 0) continue;
            for (int x : new int[] {x1, x2}) b.fill(x, y1, z, x, y2, z, Detail.shoji());
        }
    }

    /**
     * A white palace hall: posts at the corners and every {@code bay}, a soul silver beam course at {@code top}, white
     * Seireitei walls between the posts with a band of shoji high in every bay (or open when {@code open}), and an orange
     * palace roof overhanging by 2. Floor at y0 is left as it is. Returns the ridge cap's y.
     */
    private static int palaceHall(Builder b, int x1, int z1, int x2, int z2, int y0, int top, int bay, boolean open) {
        if (!open) {
            b.walls(x1, y0 + 1, z1, x2, top - 1, z2, SiteBlocks.soulKingMarble());
            shoji(b, x1, z1, x2, z2, bay, top - 3, top - 2);
        }
        posts(b, x1, z1, x2, z2, y0, top, bay);
        return palaceRoof(b, x1, z1, x2, z2, top + 1, 2);
    }

    /**
     * One tier of a castle: an engawa floor at y0, white walls from y0 + 1 up to the eaves with shoji high in each bay,
     * posts and a soul silver beam at {@code top}, then a skirt roof of orange kawara stepping in from {@code over} blocks
     * out to the wall line, closed by a tiled deck that is the next tier's floor. Hollow inside, lit by Reishi lamps:
     * a black lacquer floor inside a vermilion border, a vermilion pillar in each inner corner.
     */
    private static void tier(Builder b, int x1, int z1, int x2, int z2, int y0, int top, int over, int bay) {
        int roofY = top + over;
        b.fill(x1, y0, z1, x2, y0, z2, SiteBlocks.vermilionPlanks());
        b.fill(x1 + 2, y0, z1 + 2, x2 - 2, y0, z2 - 2, SiteBlocks.blackLacquer());
        b.air(x1 + 1, y0 + 1, z1 + 1, x2 - 1, roofY - 1, z2 - 1);
        b.walls(x1, y0 + 1, z1, x2, roofY - 1, z2, SiteBlocks.soulKingMarble());
        for (int[] c : new int[][] {{x1 + 2, z1 + 2}, {x2 - 2, z1 + 2}, {x1 + 2, z2 - 2}, {x2 - 2, z2 - 2}})
            b.pillar(c[0], c[1], y0 + 1, roofY - 1, SiteBlocks.vermilionPillar(Direction.Axis.Y));
        shoji(b, x1, z1, x2, z2, bay, top - 3, top - 2);
        posts(b, x1, z1, x2, z2, y0, top, bay);
        Block tiles = Detail.orangeKawaraStairs();
        for (int k = over; k >= 1; k--) {
            int y = top + 1 + over - k;
            int ax = x1 - k, bx = x2 + k, az = z1 - k, bz = z2 + k;
            for (int x = ax; x <= bx; x++) {
                b.set(x, y, az, x == ax || x == bx ? Detail.orangeKawara() : SiteBlocks.stair(tiles, SOUTH, false));
                b.set(x, y, bz, x == ax || x == bx ? Detail.orangeKawara() : SiteBlocks.stair(tiles, NORTH, false));
            }
            for (int z = az + 1; z < bz; z++) {
                b.set(ax, y, z, SiteBlocks.stair(tiles, EAST, false));
                b.set(bx, y, z, SiteBlocks.stair(tiles, WEST, false));
            }
            if (k == over) {
                // a gold leaf fascia under the lowest eave
                for (int x = ax; x <= bx; x++) {
                    b.set(x, y - 1, az, SiteBlocks.goldLeafTrim());
                    b.set(x, y - 1, bz, SiteBlocks.goldLeafTrim());
                }
                for (int z = az + 1; z < bz; z++) {
                    b.set(ax, y - 1, z, SiteBlocks.goldLeafTrim());
                    b.set(bx, y - 1, z, SiteBlocks.goldLeafTrim());
                }
                // the corners of the lowest eave kicked up, gold leaf under them
                for (int[] c : new int[][] {{ax, az}, {bx, az}, {ax, bz}, {bx, bz}}) {
                    b.set(c[0], y + 1, c[1], SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
                    b.set(c[0], y - 1, c[1], SiteBlocks.goldLeafTrim());
                }
            }
        }
        if (over > 0) b.fill(x1, roofY, z1, x2, roofY, z2, Detail.orangeKawara());
        // Reishi lamps hung inside so nothing spawns in the dark rooms
        for (int x = x1 + 3; x <= x2 - 3; x += 6)
            for (int z = z1 + 3; z <= z2 - 3; z += 6) b.set(x, y0 + 1, z, SoulDetail.reishiLamp());
    }

    // ---------------------------------------------------------------- the landing

    /** The landing disc: floor at local y 0 (world Y 261) with the landing point at its centre kept clear. */
    private static void landing(Builder b) {
        disc(b, LANDING);
        rimPillars(b, LANDING, 6);
        b.set(0, 0, 0, SoulDetail.soulSilver());
        b.air(0, 1, 0, 0, 3, 0);
        // a vermilion-and-gold gate where the bridge to the palace leaves the landing, so arrivals see the way
        int gz = LANDING.r - 2;
        for (int x : new int[] {-3, 3}) {
            b.set(x, 1, gz, SoulDetail.soulSilver());
            b.pillar(x, gz, 2, 6, SiteBlocks.vermilionPillar(Direction.Axis.Y));
        }
        b.fill(-4, 6, gz, 4, 6, gz, SiteBlocks.goldLeafTrim());
        b.fill(-5, 7, gz, 5, 7, gz, SiteBlocks.vermilionPlanks());
        b.set(-6, 7, gz, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, EAST, true));
        b.set(6, 7, gz, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, WEST, true));
        b.fill(-5, 8, gz, 5, 8, gz, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        b.set(0, 5, gz, Detail.paperLantern(true));
        // the taiko drum that greets arrivals, on a marble step beside the gate
        b.set(-6, 1, gz - 2, SiteBlocks.soulKingMarble());
        b.set(-6, 2, gz - 2, SiteBlocks.taikoDrum(EAST));
        b.set(6, 1, gz - 2, SiteBlocks.incenseBurner(WEST));
    }

    // ---------------------------------------------------------------- the Soul King's palace

    /**
     * The central island: the palace on its plinth (three tiers under skirt roofs and a gold-ridged hip roof, a Reishi
     * crystal finial), its chained door facing the landing, a processional way between stone lanterns, the Mimihagi
     * shrine with its chest on the west side, bonsai and koi basins; under the island the great pillar.
     */
    private static void central(Builder b) {
        Disc d = CENTRAL;
        disc(b, d);
        rimPillars(b, d, 10);
        pillar(b, d);
        Builder e = on(b, d, 61);
        BlockState white = SiteBlocks.soulKingMarble();
        BlockState floor = SiteBlocks.seireiteiFloor();

        // the plinth, four high, soul silver along its top edge, steps on the landing side
        int p = PLINTH;
        int ph = PLINTH_H;
        e.fill(-p, 1, -p, p, ph - 1, p, white);
        e.fill(-p, ph, -p, p, ph, p, floor);
        e.walls(-p, ph, -p, p, ph, p, SoulDetail.soulSilver());
        for (int k = 0; k < ph; k++) {
            e.fill(-3, 1 + k, -p - ph + k, 3, 1 + k, -p - ph + k, SiteBlocks.stair(Blocks.QUARTZ_STAIRS, SOUTH, false));
            if (k > 0) e.fill(-3, 1, -p - ph + k, 3, k, -p - ph + k, white);
        }
        e.fill(-3, ph, -p, 3, ph, -p, floor);

        // the three tiers and the crowning roof
        for (int[] t : TIERS) {
            int h = t[0];
            if (t[3] > 0) tier(e, -h, -h, h, h, t[1] - d.y, t[2] - d.y, t[3], 4);
            else {
                tier(e, -h, -h, h, h, t[1] - d.y, t[2] - d.y, 0, 4);
                int ridge = palaceRoof(e, -h, -h, h, h, t[2] - d.y + 1, 2);
                e.set(0, ridge + 1, 0, SoulDetail.soulSilver());
                e.pillar(0, 0, ridge + 2, ridge + 3, SoulDetail.reishiCrystal());
                e.set(0, ridge + 4, 0, SiteBlocks.goldLeafTrim());
            }
        }
        // the top tier's sanctum: incense burners either side of the Soul King's crystal, byobu screens behind it
        int sy = TIERS[2][1] - d.y + 1;
        for (int x : new int[] {-4, 4}) e.set(x, sy, 0, SiteBlocks.incenseBurner(NORTH));
        for (int x = -3; x <= 3; x++) e.set(x, sy, 4, SiteBlocks.byobu(NORTH));
        // its coffered ceiling at the beam course, the crystal's hang above its block: white marble coffers between
        // gold leaf beams, a gold cornice round the walls; the 3 x 3 coffer over the crystal is its mount (see people)
        int cy = TIERS[2][2] - d.y;
        int ch = TIERS[2][0] - 1;
        for (int x = -ch; x <= ch; x++)
            for (int z = -ch; z <= ch; z++) {
                boolean beam = Math.abs(x) == 2 || Math.abs(z) == 2 || Math.abs(x) == ch || Math.abs(z) == ch;
                e.set(x, cy, z, beam ? SiteBlocks.goldLeafTrim() : white);
            }
        // the great hall of the lowest tier: byobu screens down both sides behind the door, incense before them
        int hy = TIERS[0][1] - d.y + 1;
        for (int z = -10; z <= 10; z += 2) {
            if (Math.abs(z) <= 2) continue;
            e.set(-12, hy, z, SiteBlocks.byobu(EAST));
            e.set(12, hy, z, SiteBlocks.byobu(WEST));
        }
        for (int x : new int[] {-6, 6}) e.set(x, hy, -10, SiteBlocks.incenseBurner(SOUTH));

        // the palace door: a soul silver frame, the leaves of spirit steel, chains across and down, a Reishi seal
        int fy = ph;
        int wz = -TIERS[0][0];
        e.fill(-4, fy + 1, wz, 4, fy + 10, wz, SoulDetail.soulSilver());
        e.fill(-3, fy + 1, wz, 3, fy + 9, wz, SoulDetail.spiritSteel());
        e.fill(-3, fy + 5, wz - 1, 3, fy + 5, wz - 1, SiteBlocks.with(SiteBlocks.mc("iron_chain"), "axis", "x"));
        e.fill(0, fy + 1, wz - 1, 0, fy + 9, wz - 1, SiteBlocks.mc("iron_chain"));
        e.set(0, fy + 5, wz - 1, SoulDetail.reishiCrystal());
        e.fill(-4, fy + 11, wz - 1, 4, fy + 11, wz - 1, SiteBlocks.stair(Detail.orangeKawaraStairs(), SOUTH, false));
        e.fill(-4, fy + 10, wz - 1, 4, fy + 10, wz - 1, SiteBlocks.goldLeafTrim());
        for (int x : new int[] {-6, 6}) {
            e.set(x, fy + 1, wz - 2, SoulDetail.soulSilver());
            e.set(x, fy + 2, wz - 2, SiteBlocks.riverStoneWall());
            e.set(x, fy + 3, wz - 2, Detail.stoneLantern());
        }

        // the processional way from the landing bridge to the steps, stone lanterns either side
        for (int z = -d.r + 1; z <= -p - ph - 1; z++) {
            e.fill(-2, 0, z, 2, 0, z, floor);
            e.set(-3, 0, z, SoulDetail.soulSilver());
            e.set(3, 0, z, SoulDetail.soulSilver());
        }
        for (int z : new int[] {-28, -25}) {
            for (int x : new int[] {-5, 5}) SoulDetail.tallToro(e, x, 1, z);
        }
        // a path round the plinth and on to the temple bridge
        for (int z = p + 1; z <= d.r - 1; z++) e.fill(-1, 0, z, 1, 0, z, floor);

        // the Mimihagi shrine: a white hokora with soul silver trim and its chest of books, offerings, two bonsai
        int sx = -24;
        int sz = 3;
        e.fill(sx - 1, 1, sz, sx + 1, 1, sz + 1, white);
        e.set(sx, 2, sz + 1, SoulDetail.soulSilver());
        e.set(sx, 2, sz, SiteBlocks.shutter(Detail.pineTrapdoor(), NORTH));
        e.fill(sx - 1, 3, sz - 1, sx + 1, 3, sz - 1, SiteBlocks.stair(Detail.orangeKawaraStairs(), SOUTH, false));
        e.fill(sx - 1, 3, sz + 2, sx + 1, 3, sz + 2, SiteBlocks.stair(Detail.orangeKawaraStairs(), NORTH, false));
        e.fill(sx - 1, 3, sz, sx + 1, 3, sz + 1, Detail.orangeKawara());
        e.fill(sx - 1, 4, sz, sx + 1, 4, sz + 1, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        e.set(sx, 5, sz, SiteBlocks.goldLeafTrim());
        e.chest(sx, 1, sz - 1, NORTH, "royal_palace_shrine");
        e.set(sx - 2, 1, sz - 1, SoulDetail.teaCup());
        e.set(sx + 2, 1, sz - 1, SiteBlocks.incenseBurner(NORTH));
        e.set(sx - 2, 1, sz + 2, Detail.bonsai());
        e.set(sx + 2, 1, sz + 2, Detail.bonsai());
        SoulDetail.tallToro(e, sx - 2, 1, sz - 3);
        SoulDetail.tallToro(e, sx + 2, 1, sz - 3);

        // gardens in the four quarters round the plinth: koi basins, bonsai on white stands
        for (int[] q : new int[][] {{22, 8}, {22, -8}, {-22, 12}, {8, 23}, {-8, 23}}) {
            e.set(q[0], 1, q[1], SoulDetail.koiBasin());
            e.set(q[0] + 1, 1, q[1], white);
            e.set(q[0] + 1, 2, q[1], Detail.bonsai());
        }
        // ginkgo trees round the castle
        SoulDetail.ginkgoTree(e, 24, 0, 11);
        SoulDetail.ginkgoTree(e, -23, -11, 10);
        SoulDetail.ginkgoTree(e, 14, 23, 12);
        SoulDetail.ginkgoTree(e, -14, 23, 11);
        SoulDetail.ginkgoTree(e, 12, -24, 10);
        SoulDetail.ginkgoTree(e, -12, -24, 10);
    }

    /**
     * The great pillar the palace island rests on: a round white shaft tapering from the underside of the island to a
     * Reishi crystal point far below, soul silver bands every eight blocks and white ribs down its sides.
     */
    private static void pillar(Builder b, Disc d) {
        int top = d.y - 2;
        int foot = PILLAR_FOOT;
        BlockState white = SiteBlocks.soulKingMarble();
        BlockState rib = log(Blocks.QUARTZ_PILLAR, Direction.Axis.Y);
        BlockState silver = SoulDetail.soulSilver();
        int m = (int) Math.ceil(PILLAR_R_TOP);
        b.columns(d.x - m, d.z - m, d.x + m, d.z + m, (x, z) -> {
            double dist = Math.hypot(x - d.x, z - d.z);
            boolean ribCol = (x == d.x || z == d.z);
            for (int y = foot; y <= top; y++) {
                double t = (top - y) / (double) (top - foot);
                double r = PILLAR_R_TOP + (PILLAR_R_FOOT - PILLAR_R_TOP) * t;
                if (dist > r) continue;
                BlockState st = Math.floorMod(y, 8) == 0 ? silver : (ribCol && dist > r - 1) ? rib
                        : b.chance(x, y, z, 0.12) ? s(Blocks.CALCITE) : white;
                b.set(x, y, z, st);
            }
        });
        b.pillar(d.x, d.z, foot - 3, foot - 1, SoulDetail.reishiCrystal());
        for (int[] q : new int[][] {{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) b.set(d.x + q[0], foot - 1, d.z + q[1], SoulDetail.reishiCrystal());
    }

    // ---------------------------------------------------------------- the five stations

    /**
     * Kirinden: the White Bone Hell spring in a bone-white basin under an open roof, rocks heaped on its far side,
     * steam rising from vents; a small bath house with tatami and a tea set between the two bridges.
     */
    private static void kirinden(Builder b) {
        Disc d = KIRINDEN;
        disc(b, d);
        rimPillars(b, d, 8);
        Builder e = on(b, d, 62);
        BlockState spring = SiteBlocks.healingSpring();
        e.columns(-7, -7, 7, 7, (x, z) -> {
            double r = Math.sqrt(x * x + z * z);
            if (r <= 5.0) {
                e.set(x, -1, z, s(Blocks.BONE_BLOCK));
                e.set(x, 0, z, spring);
            } else if (r <= 6.2) {
                boolean step = Math.abs(z) <= 1 && x > 0; // a way in from the bath house side
                e.set(x, 0, z, s(Blocks.BONE_BLOCK));
                e.set(x, 1, z, step ? Builder.AIR : SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
            }
        });
        // rocks heaped on the far side of the spring
        int[][] rocks = {{-8, -3, 2}, {-7, 3, 1}, {-3, -8, 1}, {-4, 7, 2}, {-10, 1, 1}};
        for (int[] q : rocks) {
            int rx = q[0];
            int rz = q[1];
            e.columns(rx - 2, rz - 2, rx + 2, rz + 2, (x, z) -> {
                double r = Math.hypot(x - rx, z - rz) + e.noise(x, 520, z) * 0.8;
                int h = r < 1.2 ? q[2] + 1 : r < 2.2 ? q[2] : 0;
                for (int k = 1; k <= h; k++) e.set(x, k, z, e.chance(x, k, z, 0.4) ? s(Blocks.ANDESITE) : s(Blocks.STONE));
                if (h > 0 && e.chance(x, 521, z, 0.4)) e.setIfOpen(x, h + 1, z, SiteBlocks.mc("moss_carpet"));
            });
        }
        // the open bath roof on its posts at the spring's edge
        palaceHall(e, -4, -4, 4, 4, 0, 6, 8, true);
        e.set(0, 6, 0, Detail.paperLantern(true));
        // steam vents: campfires sunk in the floor behind iron grilles
        for (int[] q : new int[][] {{-9, -5}, {0, -9}, {0, 9}, {-7, 7}, {-7, -7}}) {
            e.set(q[0], -1, q[1], s(Blocks.HAY_BLOCK));
            e.set(q[0], 0, q[1], s(Blocks.CAMPFIRE));
            e.set(q[0], 1, q[1], s(Blocks.IRON_BARS));
        }
        // the bath house: white walls and shoji, tatami, cushions, a tea set and a kettle on a brazier
        palaceHall(e, 9, -4, 14, 4, 0, 5, 4, false);
        e.air(10, 1, -3, 13, 4, 3);
        e.fill(10, 0, -3, 13, 0, 3, Detail.engawa());
        e.fill(11, 1, -3, 13, 1, 3, Detail.tatami());
        e.air(9, 1, -1, 9, 3, 1);
        e.set(12, 1, 0, Detail.teaTable());
        e.set(12, 2, 0, SoulDetail.teapot(WEST));
        e.set(12, 1, -1, Detail.zabuton());
        e.set(12, 1, 1, Detail.zabuton());
        e.set(13, 0, -3, s(Blocks.CAMPFIRE));
        e.set(13, 1, -3, SoulDetail.kettle(WEST));
        e.set(10, 1, 3, SoulDetail.teaCup());
        e.set(11, 4, 0, SoulDetail.hangingLamp());
        e.set(13, 1, 1, SiteBlocks.byobu(WEST));
        e.set(13, 1, 2, SiteBlocks.byobu(WEST));
        // koi basins and stone lanterns by the water, a shishi-odoshi tipping into the spring
        e.set(7, 1, -5, SoulDetail.koiBasin());
        e.set(7, 1, 5, SoulDetail.koiBasin());
        SoulDetail.tallToro(e, 7, 1, -3);
        SoulDetail.tallToro(e, 7, 1, 3);
        SoulDetail.shishiOdoshi(e, 5, -5, WEST);
        Detail.blackPine(e, -12, -6, 5, 1);
        SoulDetail.ginkgoTree(e, -5, 14, 10);
    }

    /**
     * Gatonden: Hikifune's long feast table in an open hall under a two-tier roof, the feast chest at its head; beside
     * it an open kitchen with kettles on braziers, a smoker and drying racks, and a small rice paddy and a persimmon tree.
     */
    private static void gatonden(Builder b) {
        Disc d = GATONDEN;
        disc(b, d);
        rimPillars(b, d, 8);
        Builder e = on(b, d, 63);
        int ridge = palaceHall(e, -8, -6, 8, 6, 0, 6, 4, true);
        // the upper tier: a short white clerestory on the ridge and a small roof over it
        e.fill(-3, ridge - 1, -1, 3, ridge, 1, SiteBlocks.soulKingMarble());
        palaceRoof(e, -3, -1, 3, 1, ridge + 1, 1);
        // a byobu screen behind the head of the table
        for (int z = -1; z <= 1; z++) e.set(-8, 1, z, SiteBlocks.byobu(EAST));
        // the table: pine boards on trestles, cushions both sides, the feast laid on it
        e.fill(-5, 1, -3, 5, 1, 3, Detail.tatami());
        e.fill(-5, 1, -1, 4, 1, 1, SiteBlocks.slab(Detail.pineSlab(), true));
        for (int x = -5; x <= 4; x += 2) {
            e.set(x, 1, -2, Detail.zabuton());
            e.set(x, 1, 2, Detail.zabuton());
        }
        for (int x = -4; x <= 3; x += 3) e.set(x, 2, 0, s(Blocks.CAKE));
        for (int x = -5; x <= 4; x += 3) {
            e.set(x, 2, -1, SoulDetail.teaCup());
            e.set(x + 1, 2, 1, SoulDetail.teaCup());
        }
        e.set(-2, 2, 1, SoulDetail.teapot(NORTH));
        e.set(2, 2, -1, SoulDetail.teapot(SOUTH));
        e.set(-1, 2, -1, s(Blocks.MELON));
        e.set(1, 2, 1, SiteBlocks.mc("pumpkin"));
        e.chest(6, 1, 0, WEST, "royal_palace_gatonden");
        e.set(6, 1, -1, s(Blocks.BARREL));
        e.set(6, 1, 1, s(Blocks.BARREL));
        for (int x = -4; x <= 4; x += 4) e.set(x, 6, 0, Detail.paperLantern(true));
        // the kitchen: an open hall beside the feast hall
        palaceHall(e, 11, -5, 15, 5, 0, 5, 5, true);
        e.fill(12, 0, -4, 14, 0, 4, SoulDetail.footing());
        for (int z : new int[] {-3, 0, 3}) {
            e.set(14, 0, z, s(Blocks.CAMPFIRE));
            e.set(14, 1, z, SoulDetail.kettle(WEST));
        }
        e.set(14, 1, -4, s(Blocks.SMOKER));
        e.set(14, 1, 4, s(Blocks.FURNACE));
        e.set(14, 1, -2, SiteBlocks.with(SiteBlocks.mc("water_cauldron"), "level", "3"));
        e.set(12, 1, -4, SoulDetail.dryingRack(EAST));
        e.set(12, 1, 4, SoulDetail.dryingRack(EAST));
        e.set(14, 1, 2, s(Blocks.BARREL));
        e.set(13, 4, 0, SoulDetail.hangingLamp());
        // the rice paddy south of the hall: a water channel, farmland, ripe rice, a pine log edge
        for (int x = -7; x <= 1; x++)
            for (int z = 9; z <= 13; z++) {
                boolean edge = x == -7 || x == 1 || z == 9 || z == 13;
                if (edge) {
                    e.set(x, 0, z, Detail.pineLog(x == -7 || x == 1 ? Direction.Axis.Z : Direction.Axis.X));
                } else if (x == -3) {
                    e.set(x, 0, z, s(Blocks.WATER));
                } else {
                    e.set(x, 0, z, SiteBlocks.with(s(Blocks.FARMLAND), "moisture", "7"));
                    e.set(x, 1, z, SoulDetail.crop("rice_crop", 7));
                }
            }
        SoulDetail.persimmonTree(e, -5, -12, 4);
        SoulDetail.tallToro(e, -10, 1, 0);
        SoulDetail.tallToro(e, 10, 1, -8);
        SoulDetail.ginkgoTree(e, -14, -7, 10);
    }

    /**
     * Hooden: Nimaiya's Reforging Pool under a pavilion on a beach of planted swords, a forge of forge bricks with its
     * bellows, anvil, quench trough and chimney, and a rack of Zanpakuto stands with the chest of Asauchi.
     */
    private static void hooden(Builder b) {
        Disc d = HOODEN;
        disc(b, d);
        rimPillars(b, d, 8);
        Builder e = on(b, d, 64);
        // the beach: sand over the floor on the far side, swords planted in it
        e.columns(-d.r + 2, -d.r + 2, d.r - 2, d.r - 2, (x, z) -> {
            double r = Math.hypot(x, z);
            boolean forge = x <= -5 && z >= 3;
            boolean beach = r > 5.5 && r < d.r - 1.8 && x + z * 0.3 < -1 && !forge;
            if (!beach) return;
            e.set(x, 0, z, e.chance(x, 530, z, 0.15) ? s(Blocks.SMOOTH_SANDSTONE) : s(Blocks.SAND));
            if (e.chance(x, 531, z, 0.22)) {
                e.set(x, 1, z, s(Blocks.IRON_BARS));
                e.set(x, 2, z, SiteBlocks.mc("black_carpet"));
            }
        });
        palaceHall(e, -4, -4, 4, 4, 0, 5, 8, true);
        e.set(0, 5, 0, Detail.paperLantern(true));
        e.set(0, 1, 0, SiteBlocks.reforgingPool());
        for (int[] q : new int[][] {{-1, 0}, {1, 0}, {0, -1}, {0, 1}}) e.set(q[0], 1, q[1], SiteBlocks.slab(Blocks.SMOOTH_QUARTZ_SLAB, false));
        // the forge: three walls of forge brick, open to the east, under an orange roof; a tall chimney
        BlockState brick = SiteBlocks.of("bleachmod:forge_brick", Blocks.BRICKS);
        e.fill(-12, 0, 4, -6, 0, 10, brick);
        e.fill(-12, 1, 4, -12, 3, 10, brick);
        e.fill(-12, 1, 4, -6, 3, 4, brick);
        e.fill(-12, 1, 10, -6, 3, 10, brick);
        e.air(-11, 1, 5, -6, 4, 9);
        for (int[] c : new int[][] {{-6, 4}, {-6, 10}}) e.pillar(c[0], c[1], 1, 4, Detail.pineLog(Direction.Axis.Y));
        SoulDetail.orangeRoof(e, -12, 4, -6, 10, 5, 1);
        e.set(-11, 1, 7, s(Blocks.BLAST_FURNACE));
        e.set(-11, 1, 8, SiteBlocks.mc("lava_cauldron"));
        e.set(-11, 1, 6, Detail.facing("bleachmod:bellows", Blocks.BARREL, EAST));
        e.set(-9, 1, 7, Detail.facing("bleachmod:forge_anvil", Blocks.ANVIL, EAST));
        e.set(-9, 1, 9, Detail.facing("bleachmod:quench_trough", Blocks.CAULDRON, EAST));
        e.set(-8, 1, 5, s(Blocks.GRINDSTONE));
        e.set(-10, 1, 9, s(Blocks.SMITHING_TABLE));
        e.pillar(-12, 7, 4, 11, brick);
        e.set(-12, 12, 7, s(Blocks.CAMPFIRE));
        e.set(-8, 4, 7, SoulDetail.hangingLamp());
        // the rack of Zanpakuto stands and its chest
        for (int x = 4; x <= 8; x++) e.set(x, 1, 6, SoulDetail.swordStand(NORTH));
        e.fill(4, 0, 4, 8, 0, 7, Detail.engawa());
        e.chest(6, 1, 4, NORTH, "royal_palace_hooden");
        e.set(4, 1, 4, SoulDetail.mat());
        e.set(8, 1, 4, SoulDetail.mat());
        SoulDetail.tallToro(e, 3, 1, -7);
        SoulDetail.tallToro(e, 9, 1, 1);
        SoulDetail.ginkgoTree(e, 12, -10, 10);
    }

    /**
     * Senjuden: Shutara's weaving hall, white walls and shoji under a palace roof: looms on tatami, bolts of cloth, the
     * chest of robes and two practice dummies; outside a dyeing yard of drying racks and vats and a tea pavilion.
     */
    private static void senjuden(Builder b) {
        Disc d = SENJUDEN;
        disc(b, d);
        rimPillars(b, d, 8);
        Builder e = on(b, d, 65);
        palaceHall(e, -8, -7, 8, 7, 0, 7, 4, false);
        e.fill(-7, 1, -6, 7, 6, 6, Builder.AIR);
        e.fill(-7, 1, -6, 7, 1, 6, Detail.tatami());
        // doors on the front and the west side (towards the bridges)
        e.air(-1, 1, -7, 1, 3, -7);
        e.air(-8, 1, 1, -8, 3, 2);
        for (int x = -3; x <= 3; x += 2) {
            e.set(x, 1, 3, SiteBlocks.with(s(Blocks.LOOM), "facing", "north"));
            e.set(x, 1, 2, Detail.zabuton());
        }
        String[] cloth = {"white_wool", "black_wool", "white_wool", "yellow_wool", "purple_wool"};
        for (int i = 0; i < cloth.length; i++) {
            e.set(-7, 1, -4 + 2 * i, SiteBlocks.mc(cloth[i]));
            if (i % 2 == 0) e.set(-7, 2, -4 + 2 * i, SiteBlocks.mc(cloth[i]));
        }
        e.chest(0, 1, 5, NORTH, "royal_palace_senjuden");
        e.set(6, 1, -1, s(Blocks.CHISELED_BOOKSHELF));
        e.set(7, 1, -1, SoulDetail.soulSilver());
        e.set(7, 2, -1, Detail.paperLantern(false));
        e.set(0, 0, 0, SiteBlocks.goldLeafTrim());
        e.set(-7, 1, 5, SiteBlocks.byobu(NORTH));
        e.set(-6, 1, 5, SiteBlocks.byobu(NORTH));
        e.dummy(-2, 1, -4, SOUTH);
        e.dummy(2, 1, -4, SOUTH);
        for (int x = -4; x <= 4; x += 4)
            for (int z = -3; z <= 3; z += 6) e.set(x, 7, z, Detail.paperLantern(true));
        e.set(5, 1, 5, s(Blocks.BARREL));
        e.set(-5, 1, 5, SiteBlocks.mc("cyan_wool"));
        // the dyeing yard on the far side: racks of cloth, vats of dye, a tea pavilion
        SoulDetail.dryingRack(e, 10, 14, -6);
        SoulDetail.dryingRack(e, 10, 14, -2);
        for (int[] v : new int[][] {{11, 3}, {13, 3}}) e.set(v[0], 1, v[1], SiteBlocks.with(SiteBlocks.mc("water_cauldron"), "level", "3"));
        SoulDetail.azumaya(e, 11, 7, 0);
        e.set(11, 1, 7, Detail.teaTable());
        e.set(11, 2, 7, SoulDetail.teapot(NORTH));
        SoulDetail.tallToro(e, 10, 1, 1);
        SoulDetail.ginkgoTree(e, -14, -10, 10);
    }

    /**
     * Ichibe's temple at the far end of the ring: a two-tier white hall with a crowning roof, a gate of white posts on
     * the palace bridge side, and inside the hall of names: a pool of black ink, a great brush, lecterns and shelves of
     * books, candles and a bell; black pines and stone lanterns in the court.
     */
    private static void temple(Builder b) {
        Disc d = TEMPLE;
        disc(b, d);
        rimPillars(b, d, 8);
        Builder e = on(b, d, 66);
        // the hall: a lower tier with a skirt roof, an upper tier and the crowning roof
        tier(e, -8, -1, 8, 11, 0, 7, 2, 4);
        tier(e, -5, 2, 5, 8, 9, 14, 0, 5);
        int ridge = palaceRoof(e, -5, 2, 5, 8, 15, 2);
        e.set(0, ridge + 1, 5, SiteBlocks.goldLeafTrim());
        // the door towards the palace
        e.air(-1, 1, -1, 1, 4, -1);
        e.set(-3, 1, -3, s(Blocks.BELL));
        e.fill(-2, 0, -4, 2, 0, -2, SiteBlocks.seireiteiFloor());
        // inside: the ink pool, the great brush, lecterns, shelves of books, candles
        e.fill(-2, 0, 6, 2, 0, 8, SiteBlocks.mc("black_concrete"));
        e.fill(-3, 0, 5, 3, 0, 5, SoulDetail.soulSilver());
        e.pillar(0, 7, 1, 4, Detail.strippedPine(Direction.Axis.Y));
        e.set(0, 1, 7, SiteBlocks.mc("black_wool"));
        e.fill(-7, 1, 9, 7, 2, 10, s(Blocks.BOOKSHELF));
        for (int x : new int[] {-5, 5}) {
            e.set(x, 1, 3, SiteBlocks.with(s(Blocks.LECTERN), "facing", "north"));
            e.set(x, 1, 6, SoulDetail.mat());
        }
        for (int x : new int[] {-5, -3, 3, 5}) e.set(x, 1, 1, s(Blocks.CANDLE));
        for (int x : new int[] {-3, 3}) e.set(x, 1, 8, SiteBlocks.incenseBurner(NORTH));
        // the gate of vermilion posts on the palace bridge side
        int gz = -12;
        for (int x : new int[] {-3, 3}) {
            e.set(x, 1, gz, SoulDetail.soulSilver());
            e.pillar(x, gz, 2, 6, SiteBlocks.vermilionPillar(Direction.Axis.Y));
        }
        e.fill(-4, 6, gz, 4, 6, gz, SiteBlocks.goldLeafTrim());
        e.fill(-5, 7, gz, 5, 7, gz, SiteBlocks.slab(Detail.orangeKawaraSlab(), false));
        e.set(0, 5, gz, Detail.paperLantern(true));
        for (int z = gz; z <= -2; z++) e.fill(-1, 0, z, 1, 0, z, SiteBlocks.seireiteiFloor());
        // the court
        for (int x : new int[] {-4, 4}) {
            SoulDetail.tallToro(e, x, 1, -8);
            SoulDetail.tallToro(e, x, 1, -4);
        }
        Detail.blackPine(e, -12, 4, 6, 1);
        Detail.blackPine(e, 12, 4, 5, 3);
        e.set(-10, 1, -6, SoulDetail.koiBasin());
        e.set(10, 1, -6, SoulDetail.koiBasin());
        e.set(0, 1, 14, Detail.bonsai());
    }
}
