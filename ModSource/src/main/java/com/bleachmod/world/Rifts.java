package com.bleachmod.world;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Optional;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import net.minecraft.world.phys.Vec3;

/**
 * Open Garganta rifts of one level, saved with the level so a rift closes on time even if its chunk was unloaded:
 * expired rifts snap shut as soon as their chunk is loaded again. A rift is a crack that splits open by itself (the
 * blocks step through their own stages); this class decides where and for how long.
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
        Direction.Axis plane = axis.isHorizontal() ? axis : Direction.Axis.X;
        // A crack first; the blocks part their own teeth from there (GargantaPortalBlock.tick).
        BlockState crack = WorldBlocks.GARGANTA_PORTAL.get().defaultBlockState()
                .setValue(GargantaPortalBlock.AXIS, plane)
                .setValue(GargantaPortalBlock.STAGE, 0)
                .setValue(GargantaPortalBlock.CLOSING, false);
        for (int i = 0; i < WorldRules.RIFT_HEIGHT; i++) {
            BlockPos pos = bottom.get().above(i);
            level.setBlock(pos, crack.setValue(GargantaPortalBlock.PART, GargantaPortalBlock.Part.at(i)), Block.UPDATE_ALL);
            level.scheduleTick(pos, WorldBlocks.GARGANTA_PORTAL.get(), WorldRules.RIFT_CRACK_TICKS);
        }
        Rifts rifts = get(level);
        rifts.rifts.add(new Rift(bottom.get(), level.getGameTime() + Math.max(1, durationTicks)));
        rifts.setDirty();
        // The air cracks like glass.
        level.playSound(null, bottom.get().above(), SoundEvents.GLASS_BREAK, SoundSource.BLOCKS, 0.9f, 0.5f);
        Vfx.play(level, center(bottom.get()), VfxKind.GARGANTA_OPEN, normal(plane), 1f, Vfx.DEFAULT_COLOR);
        return true;
    }

    /** The middle of a rift whose lowest block is {@code bottom}. */
    private static Vec3 center(BlockPos bottom) {
        return new Vec3(bottom.getX() + 0.5, bottom.getY() + WorldRules.RIFT_HEIGHT * 0.5, bottom.getZ() + 0.5);
    }

    /** A direction out of the face of a rift whose plane runs along {@code plane}. */
    private static Vec3 normal(Direction.Axis plane) {
        return plane == Direction.Axis.X ? new Vec3(0, 0, 1) : new Vec3(1, 0, 0);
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

    /**
     * Called from the level tick every {@link WorldRules#RIFT_SWEEP_INTERVAL} ticks. Starts the jaws of expired rifts
     * closing (the blocks then step shut and remove themselves, see {@link GargantaPortalBlock#tick}) and renews the
     * drift of streaks around the rifts that are still open. Rifts in unloaded chunks wait until their chunk is back.
     */
    static void sweep(ServerLevel level) {
        Rifts rifts = get(level);
        if (rifts.rifts.isEmpty()) {
            return;
        }
        long now = level.getGameTime();
        boolean drift = now % WorldRules.RIFT_DRIFT_INTERVAL < WorldRules.RIFT_SWEEP_INTERVAL;
        Block riftBlock = WorldBlocks.GARGANTA_PORTAL.get();
        Iterator<Rift> it = rifts.rifts.iterator();
        while (it.hasNext()) {
            Rift rift = it.next();
            if (!level.isLoaded(rift.bottom())) {
                continue;
            }
            if (now < rift.expiresAt()) {
                BlockState middle = level.getBlockState(rift.bottom().above());
                if (drift && middle.is(riftBlock) && GargantaPortalBlock.swallows(middle)) {
                    Vfx.play(level, center(rift.bottom()), VfxKind.GARGANTA_DRIFT, normal(middle.getValue(GargantaPortalBlock.AXIS)),
                            1f, Vfx.DEFAULT_COLOR);
                }
                continue;
            }
            for (int i = 0; i < WorldRules.RIFT_HEIGHT; i++) {
                BlockPos pos = rift.bottom().above(i);
                BlockState state = level.getBlockState(pos);
                if (state.is(riftBlock) && !state.getValue(GargantaPortalBlock.CLOSING)) {
                    level.setBlock(pos, state.setValue(GargantaPortalBlock.CLOSING, true), Block.UPDATE_CLIENTS);
                    level.scheduleTick(pos, riftBlock, WorldRules.RIFT_PART_TICKS);
                }
            }
            level.playSound(null, rift.bottom().above(), SoundEvents.BEACON_DEACTIVATE, SoundSource.BLOCKS, 0.7f, 0.7f);
            it.remove();
            rifts.setDirty();
        }
    }
}
