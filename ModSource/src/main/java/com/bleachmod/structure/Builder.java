package com.bleachmod.structure;

import java.util.List;

import com.bleachmod.BleachMod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.storage.loot.LootTable;

/**
 * Writes one structure in local coordinates: x right, y up from the floor line, -z towards the front. The local frame
 * is turned by the piece's rotation and set on its centre. Every write is clipped to the chunk being generated and the
 * piece's box, so a layout simply describes the whole building and each chunk keeps its own slice. Every random choice
 * comes either from the seeded {@link #random} (same sequence in every chunk) or from {@link #chance} (a hash of the
 * position), so all chunks agree on what the building looks like.
 */
final class Builder {
    private static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;
    static final BlockState AIR = Blocks.AIR.defaultBlockState();

    final WorldGenLevel level;
    final BoundingBox chunk;
    final BoundingBox piece;
    final BlockPos centre;
    final Rotation turn;
    final long seed;
    /** Seeded the same in every chunk: call it in the same order whatever the chunk. */
    final RandomSource random;
    /**
     * The part of the chunk being written that lies in the piece, in local coordinates (inclusive). Area loops are
     * clamped to it, so a layout as wide as a whole city costs each chunk only its own slice. Empty when lx1 > lx2.
     */
    final int lx1, ly1, lz1, lx2, ly2, lz2;
    /** The offline preview's world ({@link StructurePreview}); null in the game, where {@link #level} is used. */
    final Recorder rec;

    /**
     * The world as the offline preview models it: no game, no level. Only {@link StructurePreview} makes one; layouts
     * never see the difference.
     */
    interface Recorder {
        BlockState get(BlockPos p);

        void put(BlockPos p, BlockState s);

        /** World y of the top solid block of the column (what the WORLD_SURFACE_WG heightmap gives, minus one). */
        int surface(int x, int z);

        /** Notes a chest (what = its table), a mob (what = its id) or a dummy at {@code p}. */
        void mark(BlockPos p, String kind, String what);
    }

    Builder(WorldGenLevel level, BoundingBox chunk, BoundingBox piece, BlockPos centre, Rotation turn, long seed) {
        this(level, chunk, piece, centre, turn, seed, null);
    }

    /** A builder writing the whole piece into the offline preview's {@code rec} (one "chunk" as big as the piece). */
    Builder(Recorder rec, BoundingBox piece, BlockPos centre, Rotation turn, long seed) {
        this(null, piece, piece, centre, turn, seed, rec);
    }

    private Builder(WorldGenLevel level, BoundingBox chunk, BoundingBox piece, BlockPos centre, Rotation turn, long seed,
            Recorder rec) {
        this.rec = rec;
        this.level = level;
        this.chunk = chunk;
        this.piece = piece;
        this.centre = centre;
        this.turn = turn;
        this.seed = seed;
        this.random = RandomSource.create(seed);
        int x1 = Math.max(chunk.minX(), piece.minX());
        int x2 = Math.min(chunk.maxX(), piece.maxX());
        int z1 = Math.max(chunk.minZ(), piece.minZ());
        int z2 = Math.min(chunk.maxZ(), piece.maxZ());
        int y1 = Math.max(chunk.minY(), piece.minY());
        int y2 = Math.min(chunk.maxY(), piece.maxY());
        if (x1 > x2 || z1 > z2 || y1 > y2) {
            this.lx1 = this.ly1 = this.lz1 = 1;
            this.lx2 = this.ly2 = this.lz2 = 0;
        } else {
            Rotation back = inverse(turn);
            BlockPos a = new BlockPos(x1 - centre.getX(), y1 - centre.getY(), z1 - centre.getZ()).rotate(back);
            BlockPos c = new BlockPos(x2 - centre.getX(), y2 - centre.getY(), z2 - centre.getZ()).rotate(back);
            this.lx1 = Math.min(a.getX(), c.getX());
            this.lx2 = Math.max(a.getX(), c.getX());
            this.ly1 = Math.min(a.getY(), c.getY());
            this.ly2 = Math.max(a.getY(), c.getY());
            this.lz1 = Math.min(a.getZ(), c.getZ());
            this.lz2 = Math.max(a.getZ(), c.getZ());
        }
    }

    static Rotation inverse(Rotation r) {
        return switch (r) {
            case CLOCKWISE_90 -> Rotation.COUNTERCLOCKWISE_90;
            case COUNTERCLOCKWISE_90 -> Rotation.CLOCKWISE_90;
            default -> r;
        };
    }

    /**
     * A builder for a district with its own local frame: its origin at local (dx, dy, dz) of this one, turned by
     * {@code rot} (its -z front then points where {@code rot} sends it), written into the same chunk and piece. Its
     * {@link #random} is seeded from this site's seed and {@code salt}, so every chunk sees the same district.
     */
    Builder sub(int dx, int dy, int dz, Rotation rot, long salt) {
        return new Builder(level, chunk, piece, world(dx, dy, dz), turn.getRotated(rot), seed ^ (salt * 0x9E3779B97F4A7C15L + 0x632BE59BD9B4E019L), rec);
    }

    /** Is any of the local box (x1..x2, z1..z2) inside the slice being written? */
    boolean touches(int x1, int z1, int x2, int z2) {
        return Math.max(x1, x2) >= lx1 && Math.min(x1, x2) <= lx2 && Math.max(z1, z2) >= lz1 && Math.min(z1, z2) <= lz2;
    }

    interface ColumnOp {
        void at(int x, int z);
    }

    /** Runs {@code op} for each column of the local box that is in the slice being written. */
    void columns(int x1, int z1, int x2, int z2, ColumnOp op) {
        int ax = Math.max(Math.min(x1, x2), lx1);
        int bx = Math.min(Math.max(x1, x2), lx2);
        int az = Math.max(Math.min(z1, z2), lz1);
        int bz = Math.min(Math.max(z1, z2), lz2);
        for (int x = ax; x <= bx; x++)
            for (int z = az; z <= bz; z++) op.at(x, z);
    }

    // ---------------------------------------------------------------- coordinates

    BlockPos world(int x, int y, int z) {
        return centre.offset(new BlockPos(x, y, z).rotate(turn));
    }

    /** A direction given in the local frame, as it points in the world. */
    Direction dir(Direction local) {
        return turn.rotate(local);
    }

    boolean inChunk(int x, int y, int z) {
        BlockPos p = world(x, y, z);
        return chunk.isInside(p) && piece.isInside(p);
    }

    /** Is the column of this local x/z in the chunk being written? Ground may only be read there. */
    boolean columnHere(int x, int z) {
        BlockPos p = world(x, 0, z);
        return p.getX() >= chunk.minX() && p.getX() <= chunk.maxX() && p.getZ() >= chunk.minZ() && p.getZ() <= chunk.maxZ();
    }

    /** Local y of the top solid (non-air) block of the column, from the generation heightmap. */
    int surface(int x, int z) {
        BlockPos p = world(x, 0, z);
        if (rec != null) return rec.surface(p.getX(), p.getZ()) - centre.getY();
        return level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, p.getX(), p.getZ()) - 1 - centre.getY();
    }

    /** A number in [0, 1) fixed by the position and the seed, whatever chunk asks. */
    double noise(int x, int y, int z) {
        long h = hash(x, y, z) ^ seed * 0x9E3779B97F4A7C15L;
        h ^= h >>> 29;
        h *= 0xBF58476D1CE4E5B9L;
        h ^= h >>> 32;
        return (h >>> 11) * 0x1.0p-53;
    }

    private static long hash(int x, int y, int z) {
        return x * 3129871L ^ z * 116129781L ^ y * 0x5DEECE66DL;
    }

    boolean chance(int x, int y, int z, double p) {
        return noise(x, y, z) < p;
    }

    // ---------------------------------------------------------------- single blocks

    BlockState get(int x, int y, int z) {
        if (rec != null) return rec.get(world(x, y, z));
        return level.getBlockState(world(x, y, z));
    }

    /** Is the block here air, liquid or something a block may replace (grass, snow)? Only valid inside the chunk. */
    boolean open(int x, int y, int z) {
        BlockState s = get(x, y, z);
        return s.isAir() || !s.getFluidState().isEmpty() || s.canBeReplaced();
    }

    /** Places a block given in the local frame (its facing is turned with the building). */
    boolean set(int x, int y, int z, BlockState local) {
        BlockPos p = world(x, y, z);
        if (!chunk.isInside(p) || !piece.isInside(p)) return false;
        if (rec != null) {
            rec.put(p, local.rotate(turn));
            return true;
        }
        if (p.getY() <= level.getMinY() || p.getY() >= level.getMaxY()) return false;
        BlockState old = level.getBlockState(p);
        if (old.is(Blocks.BEDROCK) || old.is(BlockTags.FEATURES_CANNOT_REPLACE)) return false;
        BlockState s = local.rotate(level, p, turn);
        if (old == s) return true;
        boolean done = level.setBlock(p, s, FLAGS);
        Block b = s.getBlock();
        if (done && (b instanceof CrossCollisionBlock || b instanceof WallBlock || b instanceof StairBlock)) {
            // Only worldgen chunks take post-processing marks; a loaded LevelChunk just logs a warning per block
            // (game tests and the /test gallery build on loaded chunks and join these blocks themselves).
            net.minecraft.world.level.chunk.ChunkAccess chunk = level.getChunk(p);
            if (!(chunk instanceof net.minecraft.world.level.chunk.LevelChunk)) {
                chunk.markPosForPostProcessing(p);
            }
        }
        return done;
    }

    /** Places only where the spot is open (air, liquid or replaceable plants). */
    void setIfOpen(int x, int y, int z, BlockState s) {
        if (inChunk(x, y, z) && open(x, y, z)) set(x, y, z, s);
    }

    /** Places only where the spot is solid ground (not air, not liquid). */
    void setIfSolid(int x, int y, int z, BlockState s) {
        if (inChunk(x, y, z) && !open(x, y, z)) set(x, y, z, s);
    }

    // ---------------------------------------------------------------- boxes

    void fill(int x1, int y1, int z1, int x2, int y2, int z2, BlockState s) {
        int ya = Math.max(Math.min(y1, y2), ly1);
        int yb = Math.min(Math.max(y1, y2), ly2);
        if (ya > yb) return;
        columns(x1, z1, x2, z2, (x, z) -> {
            for (int y = ya; y <= yb; y++) set(x, y, z, s);
        });
    }

    void air(int x1, int y1, int z1, int x2, int y2, int z2) {
        fill(x1, y1, z1, x2, y2, z2, AIR);
    }

    /** The four upright faces of the box only. */
    void walls(int x1, int y1, int z1, int x2, int y2, int z2, BlockState s) {
        fill(x1, y1, z1, x2, y2, z1, s);
        fill(x1, y1, z2, x2, y2, z2, s);
        fill(x1, y1, z1, x1, y2, z2, s);
        fill(x2, y1, z1, x2, y2, z2, s);
    }

    /** A closed shell of {@code shell} with {@code inside} (usually air) within. */
    void hollow(int x1, int y1, int z1, int x2, int y2, int z2, BlockState shell, BlockState inside) {
        fill(x1, y1, z1, x2, y2, z2, shell);
        fill(x1 + 1, y1 + 1, z1 + 1, x2 - 1, y2 - 1, z2 - 1, inside);
    }

    void pillar(int x, int z, int y1, int y2, BlockState s) {
        fill(x, y1, z, x, y2, z, s);
    }

    // ---------------------------------------------------------------- terrain

    /** Fills open space under the footprint, from {@code yTop} down to solid ground (at most {@code depth} blocks). */
    void foundation(int x1, int z1, int x2, int z2, int yTop, int depth, BlockState s) {
        columns(x1, z1, x2, z2, (x, z) -> {
            for (int y = yTop; y > yTop - depth; y--) {
                if (!inChunk(x, y, z)) break;
                if (!open(x, y, z)) break;
                set(x, y, z, s);
            }
        });
    }

    /** Clears everything from {@code yFrom} up to the ground surface of each column (trees, hill tops). */
    void clearAbove(int x1, int z1, int x2, int z2, int yFrom) {
        columns(x1, z1, x2, z2, (x, z) -> {
            int top = Math.min(surface(x, z), ly2);
            for (int y = Math.max(yFrom, ly1); y <= top; y++) set(x, y, z, AIR);
        });
    }

    // ---------------------------------------------------------------- shapes

    /**
     * A gabled roof with its ridge along x over walls x1..x2, z1..z2 whose top row is {@code top}. Stairs run down both
     * slopes; the row of stairs straight above each long wall sits on its top, and the eaves hang {@code over} blocks
     * past the walls. The two gable ends are closed with {@code gable}.
     */
    void gableRoof(int x1, int z1, int x2, int z2, int top, int over, Block stairs, BlockState ridge, BlockState gable) {
        int y = top + 1 - over;
        int a = z1 - over;
        int b = z2 + over;
        for (int i = 0; a + i <= b - i; i++) {
            int za = a + i;
            int zb = b - i;
            int yy = y + i;
            if (za == zb) {
                fill(x1 - over, yy, za, x2 + over, yy, za, ridge);
            } else if (zb - za == 1) {
                fill(x1 - over, yy, za, x2 + over, yy, zb, ridge);
            } else {
                fill(x1 - over, yy, za, x2 + over, yy, za, SiteBlocks.stair(stairs, Direction.SOUTH, false));
                fill(x1 - over, yy, zb, x2 + over, yy, zb, SiteBlocks.stair(stairs, Direction.NORTH, false));
                if (yy <= top) continue; // still below the wall tops: nothing to close
                int ga = Math.max(za + 1, z1);
                int gb = Math.min(zb - 1, z2);
                if (ga <= gb) {
                    fill(x1, yy, ga, x1, yy, gb, gable);
                    fill(x2, yy, ga, x2, yy, gb, gable);
                }
            }
        }
    }

    /** As {@link #gableRoof} for a roof block that has no stairs: two rows per step so the slope has no gaps. */
    void steppedRoof(int x1, int z1, int x2, int z2, int top, int over, BlockState roof, BlockState gable) {
        int y = top + 1 - over;
        int a = z1 - over;
        int b = z2 + over;
        for (int i = 0; a + i <= b - i; i++) {
            int za = a + i;
            int zb = b - i;
            int yy = y + i;
            fill(x1 - over, yy, za, x2 + over, yy, Math.min(za + 1, zb), roof);
            fill(x1 - over, yy, Math.max(zb - 1, za), x2 + over, yy, zb, roof);
            int ga = Math.max(za + 2, z1);
            int gb = Math.min(zb - 2, z2);
            if (yy > top && ga <= gb) {
                fill(x1, yy, ga, x1, yy, gb, gable);
                fill(x2, yy, ga, x2, yy, gb, gable);
            }
        }
    }

    /**
     * An ellipsoid centred on (cx, cy, cz). With {@code shell} non-null, a one block skin is laid only where the world is
     * open (so a carved room never opens into water or another cave); then the inside is set to {@code inside}.
     * {@code jag} roughens the surface by up to that fraction of the radius.
     */
    void blob(int cx, int cy, int cz, double rx, double ry, double rz, BlockState inside, BlockState shell, double jag) {
        int ex = (int) Math.ceil(rx) + 1;
        int ey = (int) Math.ceil(ry) + 1;
        int ez = (int) Math.ceil(rz) + 1;
        for (int x = Math.max(cx - ex, lx1); x <= Math.min(cx + ex, lx2); x++)
            for (int z = Math.max(cz - ez, lz1); z <= Math.min(cz + ez, lz2); z++) {
                if (!columnHere(x, z)) continue;
                for (int y = cy - ey; y <= cy + ey; y++) {
                    double dx = (x - cx) / rx;
                    double dy = (y - cy) / ry;
                    double dz = (z - cz) / rz;
                    double d = Math.sqrt(dx * dx + dy * dy + dz * dz) - jag * noise(x, y, z);
                    if (d <= 1.0) {
                        set(x, y, z, inside);
                    } else if (shell != null && d <= 1.0 + 1.6 / Math.min(rx, Math.min(ry, rz)) && inChunk(x, y, z) && open(x, y, z)) {
                        set(x, y, z, shell);
                    }
                }
            }
    }

    // ---------------------------------------------------------------- contents

    static ResourceKey<LootTable> table(String path) {
        return ResourceKey.create(Registries.LOOT_TABLE, BleachMod.id("chests/" + path));
    }

    /** A chest facing {@code facing} (local) filled from {@code chests/<table>} with a seed fixed by the structure. */
    void chest(int x, int y, int z, Direction facing, String table) {
        if (!inChunk(x, y, z)) return;
        if (!set(x, y, z, Blocks.CHEST.defaultBlockState().setValue(ChestBlock.FACING, facing))) return;
        if (rec != null) {
            rec.mark(world(x, y, z), "chest", table);
            return;
        }
        if (level.getBlockEntity(world(x, y, z)) instanceof RandomizableContainerBlockEntity c) {
            c.setLootTable(table(table), seed ^ hash(x, y, z));
        }
    }

    /**
     * One guard, spawned once when this chunk is generated: one of {@code ids} picked with {@link #random}, made
     * persistent so it never despawns. Ids that are not registered are skipped silently. Always call it in the same
     * order so every chunk draws the same numbers.
     */
    void guard(int x, int y, int z, List<String> ids) {
        guard(x, y, z, ids, true);
    }

    /** As {@link #guard}, but spawns only when {@code present}; the numbers are drawn either way. */
    void guard(int x, int y, int z, List<String> ids, boolean present) {
        String id = ids.get(random.nextInt(ids.size()));
        float yaw = random.nextFloat() * 360.0F;
        if (present && inChunk(x, y, z)) spawn(world(x, y, z), id, yaw);
    }

    /**
     * As {@link #guard}, and the mob's home is set to local (hx, hy, hz) with {@code radius}: a captain's duel ring
     * is centred on his home.
     */
    void guardHome(int x, int y, int z, List<String> ids, boolean present, int hx, int hy, int hz, int radius) {
        String id = ids.get(random.nextInt(ids.size()));
        float yaw = random.nextFloat() * 360.0F;
        if (!present || !inChunk(x, y, z)) return;
        Entity e = spawn(world(x, y, z), id, yaw);
        if (e instanceof Mob m) m.setHomeTo(world(hx, hy, hz), radius);
    }

    /** Is it night in the world right now (for residents that only show up after dark)? */
    boolean night() {
        if (rec != null) return false;
        return level.getLevel().isDarkOutside();
    }

    /** As {@link #guard}, standing on the ground of the column (for uneven ground such as dunes). */
    void guardOnGround(int x, int z, List<String> ids) {
        String id = ids.get(random.nextInt(ids.size()));
        float yaw = random.nextFloat() * 360.0F;
        if (!columnHere(x, z)) return;
        int y = surface(x, z) + 1;
        if (inChunk(x, y, z)) spawn(world(x, y, z), id, yaw);
    }

    /**
     * A resident who must never die or wander off (a shopkeeper): spawned once when this chunk is generated, facing
     * {@code facing} (local), persistent, permanently invulnerable, kept within {@code radius} of the spot. Skipped
     * silently when {@code id} is not registered. Draws nothing from {@link #random}.
     */
    void resident(int x, int y, int z, String id, Direction facing, int radius) {
        if (!inChunk(x, y, z)) return;
        float yaw = dir(facing).toYRot();
        Entity e = spawn(world(x, y, z), id, yaw);
        if (e == null) return;
        e.setPermanentlyInvulnerable(true);
        e.setYHeadRot(yaw);
        if (e instanceof Mob m) m.setHomeTo(world(x, y, z), radius);
    }

    /**
     * A named keeper of a place (the Squad Zero officers at the Royal Palace): spawned once when this chunk is generated,
     * facing {@code facing} (local), persistent, kept within {@code radius} of the spot. Unlike {@link #resident} it is
     * left as vulnerable as its own entity class makes it. Skipped silently while {@code id} is not registered; draws
     * nothing from {@link #random}.
     */
    void keeper(int x, int y, int z, String id, Direction facing, int radius) {
        if (!inChunk(x, y, z)) return;
        float yaw = dir(facing).toYRot();
        Entity e = spawn(world(x, y, z), id, yaw);
        if (e == null) return;
        e.setYHeadRot(yaw);
        if (e instanceof Mob m) m.setHomeTo(world(x, y, z), radius);
    }

    private Entity spawn(BlockPos p, String id, float yaw) {
        if (rec != null) {
            rec.mark(p, "mob", id);
            return null;
        }
        Identifier key = Identifier.tryParse(id);
        // ENTITY_TYPE is a defaulted registry (a missing id gives the pig), so ask first.
        if (key == null || !BuiltInRegistries.ENTITY_TYPE.containsKey(key)) return null;
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getValue(key);
        Entity e = type.create(level.getLevel(), EntitySpawnReason.STRUCTURE);
        if (e == null) return null;
        e.snapTo(p.getX() + 0.5, p.getY(), p.getZ() + 0.5, yaw, 0.0F);
        if (e instanceof Mob m) {
            m.setPersistenceRequired();
            m.finalizeSpawn(level, level.getCurrentDifficultyAt(p), EntitySpawnReason.STRUCTURE, null);
        }
        level.addFreshEntityWithPassengers(e);
        return e;
    }

    /** A bare armour stand (a practice dummy) looking towards {@code facing} (local). */
    void dummy(int x, int y, int z, Direction facing) {
        if (!inChunk(x, y, z)) return;
        if (rec != null) {
            rec.mark(world(x, y, z), "mob", "minecraft:armor_stand");
            return;
        }
        ArmorStand stand = EntityTypes.ARMOR_STAND.create(level.getLevel(), EntitySpawnReason.STRUCTURE);
        if (stand == null) return;
        BlockPos p = world(x, y, z);
        stand.snapTo(p.getX() + 0.5, p.getY(), p.getZ() + 0.5, dir(facing).toYRot(), 0.0F);
        level.addFreshEntity(stand);
    }
}
