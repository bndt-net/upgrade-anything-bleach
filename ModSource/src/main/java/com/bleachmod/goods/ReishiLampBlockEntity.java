package com.bleachmod.goods;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Holds no data: it only exists so every loaded Reishi Lamp is known by position. A lamp joins the per-level set when
 * its chunk loads or it is placed ({@link #onLoad}) and leaves it when broken or unloaded, so the spawn check
 * ({@link #nearLamp}) never scans blocks.
 */
public class ReishiLampBlockEntity extends BlockEntity {
    private static final Map<ResourceKey<Level>, Set<Long>> LAMPS = new HashMap<>();

    public ReishiLampBlockEntity(BlockPos pos, BlockState state) {
        super(GoodsBlocks.REISHI_LAMP_ENTITY.get(), pos, state);
    }

    @Override
    public void onLoad() {
        super.onLoad();
        if (this.level != null && !this.level.isClientSide()) {
            LAMPS.computeIfAbsent(this.level.dimension(), k -> new HashSet<>()).add(this.worldPosition.asLong());
        }
    }

    @Override
    public void onChunkUnloaded() {
        super.onChunkUnloaded();
        forget();
    }

    @Override
    public void setRemoved() {
        super.setRemoved();
        forget();
    }

    private void forget() {
        if (this.level != null && !this.level.isClientSide()) {
            Set<Long> set = LAMPS.get(this.level.dimension());
            if (set != null) {
                set.remove(this.worldPosition.asLong());
            }
        }
    }

    /** True if a loaded Reishi Lamp is within {@link GoodsStats#REISHI_LAMP_RANGE} blocks of the position. Server only. */
    public static boolean nearLamp(ResourceKey<Level> dimension, BlockPos pos) {
        Set<Long> set = LAMPS.get(dimension);
        if (set == null || set.isEmpty()) {
            return false;
        }
        double r2 = (double) GoodsStats.REISHI_LAMP_RANGE * GoodsStats.REISHI_LAMP_RANGE;
        for (long packed : set) {
            if (BlockPos.of(packed).distSqr(pos) <= r2) {
                return true;
            }
        }
        return false;
    }

    /** Forgets every lamp (server stopping), so a later world in the same game does not inherit positions. */
    static void clearAll() {
        LAMPS.clear();
    }
}
