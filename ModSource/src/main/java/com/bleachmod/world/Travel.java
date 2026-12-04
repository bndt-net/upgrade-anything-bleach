package com.bleachmod.world;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.Vec3;

import com.bleachmod.core.ModKeys;

/**
 * Where Senkaimon and Garganta lead and where travellers land. Server side only.
 *
 * <p>Routing: the Overworld leads to the portal's own world; every other world (its own world, the Nether, the End,
 * other mods' worlds) leads back to the Overworld. Arrival is the same X/Z on safe ground.
 */
public final class Travel {
    /** The level a portal of the given kind leads to from {@code current}, or null if it is not loaded. */
    public static @Nullable ServerLevel destination(ServerLevel current, ResourceKey<Level> portalWorld) {
        ResourceKey<Level> target = current.dimension() == Level.OVERWORLD ? portalWorld : Level.OVERWORLD;
        return current.getServer().getLevel(target);
    }

    /** Senkaimon: arrive next to an existing gate, or on safe ground with a fresh return gate built beside you. */
    public static @Nullable TeleportTransition senkaimon(ServerLevel current, Entity entity) {
        ServerLevel target = destination(current, ModKeys.SOUL_SOCIETY);
        if (target == null) {
            return null;
        }
        BlockPos approx = target.getWorldBorder().clampToBounds(entity.getX(), entity.getY(), entity.getZ());
        BlockPos gate = findGate(target, approx);
        BlockPos arrival;
        if (gate != null) {
            arrival = findSafeSpot(target, gate);
        } else {
            arrival = findSafeSpot(target, approx);
            buildGate(target, arrival);
        }
        return transition(target, arrival, entity);
    }

    /** Garganta: arrive on safe ground at the same X/Z. */
    public static @Nullable TeleportTransition garganta(ServerLevel current, Entity entity) {
        ServerLevel target = destination(current, ModKeys.HUECO_MUNDO);
        if (target == null) {
            return null;
        }
        BlockPos approx = target.getWorldBorder().clampToBounds(entity.getX(), entity.getY(), entity.getZ());
        return transition(target, findSafeSpot(target, approx), entity);
    }

    private static TeleportTransition transition(ServerLevel target, BlockPos arrival, Entity entity) {
        return new TeleportTransition(target, Vec3.atBottomCenterOf(arrival), Vec3.ZERO, entity.getYRot(), entity.getXRot(),
                TeleportTransition.PLAY_PORTAL_SOUND.then(e -> e.setPortalCooldown(WorldRules.ARRIVAL_COOLDOWN_TICKS)));
    }

    /**
     * The nearest spot where an entity can stand (solid block below, two free blocks), searching the surface of each
     * column in rings around {@code near}. If nothing is found a small platform is built at the surface.
     */
    public static BlockPos findSafeSpot(ServerLevel level, BlockPos near) {
        for (int r = 0; r <= WorldRules.SAFE_SEARCH_RADIUS; r++) {
            for (int dx = -r; dx <= r; dx++) {
                for (int dz = -r; dz <= r; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != r) {
                        continue;
                    }
                    BlockPos spot = columnSpot(level, near.getX() + dx, near.getZ() + dz);
                    if (spot != null) {
                        return spot;
                    }
                }
            }
        }
        return buildPlatform(level, near);
    }

    /** The surface spot of one column, searching upward from the heightmap. */
    private static @Nullable BlockPos columnSpot(ServerLevel level, int x, int z) {
        level.getChunk(SectionPos.blockToSectionCoord(x), SectionPos.blockToSectionCoord(z));
        int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        int maxY = level.getMinY() + level.getLogicalHeight() - 2;
        for (int y = Math.max(top, level.getMinY() + 1); y <= Math.min(top + 8, maxY); y++) {
            BlockPos pos = new BlockPos(x, y, z);
            if (isSafe(level, pos)) {
                return pos;
            }
        }
        return null;
    }

    static boolean isSafe(ServerLevel level, BlockPos feet) {
        BlockState below = level.getBlockState(feet.below());
        return below.isFaceSturdy(level, feet.below(), Direction.UP)
                && below.getFluidState().isEmpty()
                && !below.is(Blocks.MAGMA_BLOCK)
                && isFree(level, feet) && isFree(level, feet.above());
    }

    private static boolean isFree(ServerLevel level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        return state.getCollisionShape(level, pos).isEmpty() && state.getFluidState().isEmpty()
                && !state.is(WorldBlocks.SENKAIMON_PORTAL.get()) && !state.is(WorldBlocks.GARGANTA_PORTAL.get())
                && !state.is(Blocks.FIRE) && !state.is(Blocks.SOUL_FIRE);
    }

    /** Last resort: a 3x3 floor at the surface with room to stand. */
    private static BlockPos buildPlatform(ServerLevel level, BlockPos near) {
        level.getChunk(SectionPos.blockToSectionCoord(near.getX()), SectionPos.blockToSectionCoord(near.getZ()));
        int surface = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, near.getX(), near.getZ());
        int y = Math.clamp(Math.max(surface, level.getSeaLevel() + 1), level.getMinY() + 1, level.getMinY() + level.getLogicalHeight() - 3);
        BlockPos feet = new BlockPos(near.getX(), y, near.getZ());
        BlockState floor = platformBlock(level);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                level.setBlock(feet.offset(dx, -1, dz), floor, Block.UPDATE_ALL);
                level.setBlock(feet.offset(dx, 0, dz), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                level.setBlock(feet.offset(dx, 1, dz), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            }
        }
        return feet;
    }

    private static BlockState platformBlock(ServerLevel level) {
        if (level.dimension() == ModKeys.HUECO_MUNDO) {
            return WorldBlocks.HUECO_ROCK.get().defaultBlockState();
        }
        if (level.dimension() == ModKeys.SOUL_SOCIETY) {
            return WorldBlocks.SEIREITEI_FLOOR.get().defaultBlockState();
        }
        return Blocks.COBBLESTONE.defaultBlockState();
    }

    /** A Senkaimon portal block near {@code approx} (around the surface), or null. */
    private static @Nullable BlockPos findGate(ServerLevel level, BlockPos approx) {
        level.getChunk(SectionPos.blockToSectionCoord(approx.getX()), SectionPos.blockToSectionCoord(approx.getZ()));
        int surface = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, approx.getX(), approx.getZ());
        int r = WorldRules.GATE_SEARCH_RADIUS;
        int minY = Math.max(level.getMinY(), surface - r);
        int maxY = Math.min(level.getMinY() + level.getHeight() - 1, surface + r);
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        BlockPos best = null;
        double bestDist = Double.MAX_VALUE;
        for (int dx = -r; dx <= r; dx++) {
            for (int dz = -r; dz <= r; dz++) {
                int x = approx.getX() + dx;
                int z = approx.getZ() + dz;
                level.getChunk(SectionPos.blockToSectionCoord(x), SectionPos.blockToSectionCoord(z));
                for (int y = minY; y <= maxY; y++) {
                    if (level.getBlockState(cursor.set(x, y, z)).is(WorldBlocks.SENKAIMON_PORTAL.get())) {
                        double dist = cursor.distSqr(approx.atY(surface));
                        if (dist < bestDist) {
                            bestDist = dist;
                            best = cursor.immutable();
                        }
                    }
                }
            }
        }
        if (best == null) {
            return null;
        }
        // Step out in front of the gate so the traveller does not land inside it.
        BlockState portal = level.getBlockState(best);
        Direction.Axis axis = portal.getValue(SenkaimonPortalBlock.AXIS);
        BlockPos.MutableBlockPos down = best.mutable();
        while (level.getBlockState(down.below()).is(WorldBlocks.SENKAIMON_PORTAL.get())) {
            down.move(Direction.DOWN);
        }
        return down.relative(axis == Direction.Axis.X ? Direction.SOUTH : Direction.EAST, 2).immutable();
    }

    /**
     * Builds a complete, lit return gate (inside 2 wide x 3 tall) two blocks north of {@code feet}, facing the traveller:
     * Threshold row, Pillars, Lintel row, two Spirit Lanterns in front of the Pillars. Clears the step between.
     */
    private static void buildGate(ServerLevel level, BlockPos feet) {
        BlockState pillar = WorldBlocks.SENKAIMON_FRAME.get().defaultBlockState();
        BlockState threshold = WorldBlocks.SENKAIMON_THRESHOLD.get().defaultBlockState();
        BlockState lintel = WorldBlocks.SENKAIMON_LINTEL.get().defaultBlockState().setValue(SenkaimonLintelBlock.FACING, Direction.SOUTH);
        BlockState lantern = WorldBlocks.SPIRIT_LANTERN.get().defaultBlockState();
        BlockState portal = WorldBlocks.SENKAIMON_PORTAL.get().defaultBlockState().setValue(SenkaimonPortalBlock.AXIS, Direction.Axis.X);
        BlockPos origin = feet.north(2);
        // Frame first (portal blocks check the frame when their neighbours change).
        for (int dx = -2; dx <= 1; dx++) {
            level.setBlock(origin.offset(dx, -1, 0), threshold, Block.UPDATE_ALL);
            level.setBlock(origin.offset(dx, 3, 0), lintel, Block.UPDATE_ALL);
        }
        for (int dy = 0; dy <= 2; dy++) {
            level.setBlock(origin.offset(-2, dy, 0), pillar, Block.UPDATE_ALL);
            level.setBlock(origin.offset(1, dy, 0), pillar, Block.UPDATE_ALL);
        }
        // Lanterns in front of each pillar, on solid ground.
        for (int dx : new int[] {-2, 1}) {
            BlockPos spot = origin.offset(dx, 0, 1);
            if (!level.getBlockState(spot.below()).isFaceSturdy(level, spot.below(), Direction.UP)) {
                level.setBlock(spot.below(), platformBlock(level), Block.UPDATE_ALL);
            }
            level.setBlock(spot, lantern, Block.UPDATE_ALL);
            level.setBlock(spot.above(), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
        }
        for (int dx = -1; dx <= 0; dx++) {
            for (int dy = 0; dy <= 2; dy++) {
                level.setBlock(origin.offset(dx, dy, 0), portal, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                level.setBlock(feet.offset(dx, dy, -1), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            }
        }
    }

    private Travel() {
    }
}
