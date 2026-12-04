package com.bleachmod.world;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.core.particles.DustColorTransitionOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.util.BlockSnapshot;
import net.neoforged.neoforge.event.EventHooks;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;

/**
 * Where Senkaimon and Garganta lead and where travellers land. Server side only.
 *
 * <p>Routing: the Overworld leads to the portal's own world; every other world (its own world, the Nether, the End,
 * other mods' worlds) leads back to the Overworld. Arrival is the same X/Z on safe ground.
 */
public final class Travel {
    /**
     * Upgrade Arsenal's instanced arc dimension (by id, so no pack class is imported). Gates never lead out of it: leaving
     * an arc is the arc's own business.
     */
    public static final String ARCS_DIMENSION = "upgradearsenal:arcs";
    /** Las Noches, looked up by its data id (no structure-lane class is imported). */
    private static final ResourceKey<Structure> LAS_NOCHES = ResourceKey.create(Registries.STRUCTURE, BleachMod.id("las_noches"));

    /** True in a world no gate may lead out of (Upgrade Arsenal arcs). */
    public static boolean sealed(Level level) {
        return ARCS_DIMENSION.equals(level.dimension().identifier().toString());
    }

    /**
     * The level a portal of the given kind leads to from {@code current}, or null if it is not loaded or {@code current}
     * is sealed ({@link #sealed}).
     */
    public static @Nullable ServerLevel destination(ServerLevel current, ResourceKey<Level> portalWorld) {
        if (sealed(current)) {
            return null;
        }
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
            arrival = findSafeSpot(target, gate, entity);
        } else {
            arrival = findSafeSpot(target, approx, entity);
            buildGate(target, arrival, entity);
        }
        return transition(target, arrival, entity, SENKAIMON_ARRIVAL);
    }

    /** Motes of the gate's light, thrown where a traveller leaves and arrives. */
    private static final DustColorTransitionOptions GATE_MOTE = new DustColorTransitionOptions(0xFFFFFF, 0xFFD877, 1.1f);

    /**
     * What stepping out of a Senkaimon is like: the paper doors slide shut behind the traveller and the light rings off,
     * in place of the Nether portal's roar. Also used by the Dangai, which is entered and left through the same gates.
     */
    static final TeleportTransition.PostTeleportTransition SENKAIMON_ARRIVAL = entity -> {
        if (entity.level() instanceof ServerLevel level) {
            level.playSound(null, entity.blockPosition(), SoundEvents.BAMBOO_WOOD_DOOR_CLOSE, SoundSource.PLAYERS, 0.8f, 0.8f);
            level.playSound(null, entity.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.PLAYERS, 1f, 1.1f);
            level.sendParticles(GATE_MOTE, entity.getX(), entity.getY() + entity.getBbHeight() * 0.5, entity.getZ(), 24, 0.35, 0.6, 0.35, 0.02);
        }
    };

    /** A traveller is taken by the light of the gate they stand in: heard and seen by those left behind. */
    static void senkaimonDeparture(ServerLevel level, Entity entity) {
        level.playSound(null, entity.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, 1f, 1.4f);
        level.sendParticles(GATE_MOTE, entity.getX(), entity.getY() + entity.getBbHeight() * 0.5, entity.getZ(), 24, 0.35, 0.6, 0.35, 0.02);
    }

    /**
     * Garganta: arrive on safe ground at the same X/Z, but never inside or right beside Las Noches (one sits at Hueco
     * Mundo's 0,0): an arrival within {@link WorldRules#FORTRESS_ARRIVAL_MARGIN} of its footprint is moved straight out
     * past that margin.
     */
    public static @Nullable TeleportTransition garganta(ServerLevel current, Entity entity) {
        ServerLevel target = destination(current, ModKeys.HUECO_MUNDO);
        if (target == null) {
            return null;
        }
        BlockPos approx = target.getWorldBorder().clampToBounds(entity.getX(), entity.getY(), entity.getZ());
        approx = clearOfFortress(target, approx);
        return transition(target, findSafeSpot(target, approx, entity), entity, GARGANTA_ARRIVAL);
    }

    /** Flecks of the rift's rim, thrown where the Garganta takes a traveller and where it lets them out. */
    private static final DustColorTransitionOptions RIFT_FLECK = new DustColorTransitionOptions(0x2FD6C8, 0x7A3BD1, 1.0f);

    /**
     * What coming out of a Garganta is like: the dark lets go with a hollow drop and a breath of escaping souls, in place
     * of the Nether portal's roar. There is no rift on this side; the traveller is simply put down.
     */
    static final TeleportTransition.PostTeleportTransition GARGANTA_ARRIVAL = entity -> {
        if (entity.level() instanceof ServerLevel level) {
            level.playSound(null, entity.blockPosition(), SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(), SoundSource.PLAYERS, 0.8f, 0.5f);
            level.playSound(null, entity.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), SoundSource.PLAYERS, 1f, 0.7f);
            level.sendParticles(ParticleTypes.SQUID_INK, entity.getX(), entity.getY() + entity.getBbHeight() * 0.5, entity.getZ(), 14, 0.3, 0.5, 0.3, 0.02);
            level.sendParticles(RIFT_FLECK, entity.getX(), entity.getY() + entity.getBbHeight() * 0.5, entity.getZ(), 16, 0.4, 0.6, 0.4, 0.02);
        }
    };

    /** The rift closes its teeth on a traveller: heard and seen by those left behind. */
    static void gargantaDeparture(ServerLevel level, Entity entity) {
        level.playSound(null, entity.blockPosition(), SoundEvents.PHANTOM_BITE, SoundSource.PLAYERS, 0.9f, 0.6f);
        level.sendParticles(ParticleTypes.SQUID_INK, entity.getX(), entity.getY() + entity.getBbHeight() * 0.5, entity.getZ(), 14, 0.3, 0.5, 0.3, 0.02);
    }

    /** {@code pos}, moved out of every Las Noches footprint (plus margin) it falls in. Unchanged if there is none. */
    private static BlockPos clearOfFortress(ServerLevel level, BlockPos pos) {
        Structure fortress = level.registryAccess().lookupOrThrow(Registries.STRUCTURE).getValue(LAS_NOCHES);
        if (fortress == null) {
            return pos;
        }
        int margin = WorldRules.FORTRESS_ARRIVAL_MARGIN;
        int reach = SectionPos.blockToSectionCoord(margin) + 1;
        for (int pass = 0; pass < 4; pass++) {
            BoundingBox hit = null;
            int cx = SectionPos.blockToSectionCoord(pos.getX());
            int cz = SectionPos.blockToSectionCoord(pos.getZ());
            search:
            for (int dx = -reach; dx <= reach; dx++) {
                for (int dz = -reach; dz <= reach; dz++) {
                    for (StructureStart start : level.structureManager().startsForStructure(cx + dx, cz + dz, fortress)) {
                        BoundingBox box = start.getBoundingBox().inflatedBy(margin, 0, margin);
                        if (pos.getX() >= box.minX() && pos.getX() <= box.maxX() && pos.getZ() >= box.minZ() && pos.getZ() <= box.maxZ()) {
                            hit = box;
                            break search;
                        }
                    }
                }
            }
            if (hit == null) {
                return pos;
            }
            // Leave by the nearest side.
            int west = pos.getX() - hit.minX() + 1;
            int east = hit.maxX() - pos.getX() + 1;
            int north = pos.getZ() - hit.minZ() + 1;
            int south = hit.maxZ() - pos.getZ() + 1;
            int best = Math.min(Math.min(west, east), Math.min(north, south));
            BlockPos moved = best == west ? pos.offset(-west, 0, 0) : best == east ? pos.offset(east, 0, 0)
                    : best == north ? pos.offset(0, 0, -north) : pos.offset(0, 0, south);
            pos = level.getWorldBorder().clampToBounds(moved.getX(), moved.getY(), moved.getZ());
        }
        return pos;
    }

    private static TeleportTransition transition(ServerLevel target, BlockPos arrival, Entity entity,
            TeleportTransition.PostTeleportTransition onArrival) {
        return new TeleportTransition(target, Vec3.atBottomCenterOf(arrival), Vec3.ZERO, entity.getYRot(), entity.getXRot(),
                onArrival.then(e -> e.setPortalCooldown(WorldRules.ARRIVAL_COOLDOWN_TICKS)));
    }

    /**
     * The nearest spot where an entity can stand (solid block below, two free blocks), searching the surface of each
     * column in rings around {@code near}. If nothing is found a small platform is built at the surface.
     */
    public static BlockPos findSafeSpot(ServerLevel level, BlockPos near) {
        return findSafeSpot(level, near, null);
    }

    /** As {@link #findSafeSpot(ServerLevel, BlockPos)}; a platform skips blocks protection refuses to {@code by}. */
    public static BlockPos findSafeSpot(ServerLevel level, BlockPos near, @Nullable Entity by) {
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
        return buildPlatform(level, near, by);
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

    /** Last resort: a 3x3 floor at the surface with room to stand (blocks protection refuses are left as they are). */
    private static BlockPos buildPlatform(ServerLevel level, BlockPos near, @Nullable Entity by) {
        level.getChunk(SectionPos.blockToSectionCoord(near.getX()), SectionPos.blockToSectionCoord(near.getZ()));
        int surface = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, near.getX(), near.getZ());
        int y = Math.clamp(Math.max(surface, level.getSeaLevel() + 1), level.getMinY() + 1, level.getMinY() + level.getLogicalHeight() - 3);
        BlockPos feet = new BlockPos(near.getX(), y, near.getZ());
        BlockState floor = platformBlock(level);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                for (int dy = -1; dy <= 1; dy++) {
                    BlockPos pos = feet.offset(dx, dy, dz);
                    if (mayPlace(level, pos, by)) {
                        level.setBlock(pos, dy < 0 ? floor : Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                    }
                }
            }
        }
        return feet;
    }

    /**
     * Whether protection lets {@code by} change the block at {@code pos}: fires NeoForge's normal place event (claims
     * and arenas listen to it) and refuses unbreakable blocks. True with no entity, as before.
     */
    static boolean mayPlace(ServerLevel level, BlockPos pos, @Nullable Entity by) {
        if (level.getBlockState(pos).getDestroySpeed(level, pos) < 0) {
            return false;
        }
        return by == null || !EventHooks.onBlockPlace(by, BlockSnapshot.create(level.dimension(), level, pos), Direction.UP);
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
    private static void buildGate(ServerLevel level, BlockPos feet, @Nullable Entity by) {
        // Protection: build all of it or none of it (the traveller still arrives, just without a return gate).
        BlockPos corner = feet.north(2);
        for (BlockPos pos : BlockPos.betweenClosed(corner.offset(-2, -1, 0), feet.offset(1, 3, -1))) {
            if (!mayPlace(level, pos, by)) {
                return;
            }
        }
        BlockState pillar = WorldBlocks.SENKAIMON_FRAME.get().defaultBlockState();
        BlockState threshold = WorldBlocks.SENKAIMON_THRESHOLD.get().defaultBlockState();
        BlockState lintel = WorldBlocks.SENKAIMON_LINTEL.get().defaultBlockState().setValue(SenkaimonLintelBlock.FACING, Direction.SOUTH);
        BlockState lantern = WorldBlocks.SPIRIT_LANTERN.get().defaultBlockState();
        BlockPos origin = feet.north(2);
        // Frame first (gate cells check the frame when their neighbours change).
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
                level.setBlock(origin.offset(dx, dy, 0), Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                level.setBlock(feet.offset(dx, dy, -1), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            }
        }
        // The frame now measures as a gate: open it with the doors already aside, and give the parts their looks.
        SenkaimonShape.Result built = SenkaimonShape.find(level, origin, Direction.Axis.X);
        if (built.found()) {
            built.shape().openNow(level);
        }
    }

    private Travel() {
    }
}
