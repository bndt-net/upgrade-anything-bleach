package com.bleachmod.world;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Optional;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

/**
 * Open Garganta rifts of one level, saved with the level so a rift closes on time even if its chunk was unloaded:
 * expired rifts are removed as soon as their chunk is loaded again.
 *
 * <p>Public API for other lanes: {@link #openRift(ServerLevel, BlockPos, int)}.
 */
public final class Rifts extends SavedData {
    private record Rift(BlockPos bottom, long expiresAt) {
        static final Codec<Rift> CODEC = RecordCodecBuilder.create(i -> i.group(
                BlockPos.CODEC.fieldOf("bottom").forGetter(Rift::bottom),
                Codec.LONG.fieldOf("expires_at").forGetter(Rift::expiresAt)).apply(i, Rift::new));

        boolean contains(BlockPos pos) {
            return pos.getX() == this.bottom.getX() && pos.getZ() == this.bottom.getZ()
                    && pos.getY() >= this.bottom.getY() && pos.getY() < this.bottom.getY() + WorldRules.RIFT_HEIGHT;
        }
    }

    private static final Codec<Rifts> CODEC = Rift.CODEC.listOf().xmap(Rifts::new, rifts -> rifts.rifts);
    private static final SavedDataType<Rifts> TYPE = new SavedDataType<>(BleachMod.id("garganta_rifts"), Rifts::new, CODEC);

    private final List<Rift> rifts;

    private Rifts() {
        this(List.of());
    }

    private Rifts(List<Rift> rifts) {
        this.rifts = new ArrayList<>(rifts);
    }

    static Rifts get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(TYPE);
    }

    /**
     * Opens a Garganta rift near {@code near} for {@code durationTicks} ticks, facing along the X axis.
     * Looks a couple of blocks up and down for 1x3 of open space. Returns false if there was no room.
     * Example (Hollow death rift, see WorldInit): {@code Rifts.openRift(level, hollow.blockPosition(), WorldRules.HOLLOW_RIFT_TICKS)}.
     */
    public static boolean openRift(ServerLevel level, BlockPos near, int durationTicks) {
        return openRift(level, near, Direction.Axis.X, durationTicks);
    }

    /** As {@link #openRift(ServerLevel, BlockPos, int)}, with the axis the rift's plane runs along. */
    public static boolean openRift(ServerLevel level, BlockPos near, Direction.Axis axis, int durationTicks) {
        return openRift(level, near, axis, durationTicks, null);
    }

    /**
     * As above, opened by {@code by} (a player using a Garganta Shard): spots where protection refuses {@code by} a
     * block (NeoForge's place event) count as no room. No rift opens in a sealed world ({@link Travel#sealed}).
     */
    public static boolean openRift(ServerLevel level, BlockPos near, Direction.Axis axis, int durationTicks, @Nullable Entity by) {
        if (Travel.sealed(level)) {
            return false;
        }
        Optional<BlockPos> bottom = findRoom(level, near, by);
        if (bottom.isEmpty()) {
            return false;
        }
        BlockState rift = WorldBlocks.GARGANTA_PORTAL.get().defaultBlockState()
                .setValue(GargantaPortalBlock.AXIS, axis.isHorizontal() ? axis : Direction.Axis.X);
        for (int i = 0; i < WorldRules.RIFT_HEIGHT; i++) {
            level.setBlock(bottom.get().above(i), rift, Block.UPDATE_ALL);
        }
        Rifts rifts = get(level);
        rifts.rifts.add(new Rift(bottom.get(), level.getGameTime() + Math.max(1, durationTicks)));
        rifts.setDirty();
        level.playSound(null, bottom.get().above(), SoundEvents.PORTAL_TRIGGER, SoundSource.BLOCKS, 0.6f, 0.6f);
        return true;
    }

    private static Optional<BlockPos> findRoom(ServerLevel level, BlockPos near, @Nullable Entity by) {
        for (int dy : new int[] {0, 1, -1, 2, -2}) {
            BlockPos bottom = near.above(dy);
            boolean free = true;
            for (int i = 0; i < WorldRules.RIFT_HEIGHT && free; i++) {
                BlockPos pos = bottom.above(i);
                BlockState state = level.getBlockState(pos);
                free = level.isInWorldBounds(pos) && (state.isAir() || state.canBeReplaced()) && state.getFluidState().isEmpty()
                        && Travel.mayPlace(level, pos, by);
            }
            if (free) {
                return Optional.of(bottom);
            }
        }
        return Optional.empty();
    }

    boolean tracks(BlockPos pos) {
        for (Rift rift : this.rifts) {
            if (rift.contains(pos)) {
                return true;
            }
        }
        return false;
    }

    /** Closes expired rifts whose chunk is loaded. Called from the level tick. */
    static void sweep(ServerLevel level) {
        Rifts rifts = get(level);
        if (rifts.rifts.isEmpty()) {
            return;
        }
        long now = level.getGameTime();
        Iterator<Rift> it = rifts.rifts.iterator();
        while (it.hasNext()) {
            Rift rift = it.next();
            if (now < rift.expiresAt() || !level.isLoaded(rift.bottom())) {
                continue;
            }
            for (int i = 0; i < WorldRules.RIFT_HEIGHT; i++) {
                BlockPos pos = rift.bottom().above(i);
                if (level.getBlockState(pos).is(WorldBlocks.GARGANTA_PORTAL.get())) {
                    level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                }
            }
            it.remove();
            rifts.setDirty();
        }
    }
}
