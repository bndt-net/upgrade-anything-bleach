package com.bleachmod.combat;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The light frost Hyorinmaru leaves on the ground round a wielder who walks with the sword released: a thin white film
 * that melts away by itself (a scheduled tick from {@link WorldDamage}, saved with the chunk; a random tick as a fallback),
 * drops nothing, and is replaceable like a plant.
 */
public class SpiritFrostBlock extends CarpetBlock {
    public SpiritFrostBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        level.removeBlock(pos, false);
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        level.removeBlock(pos, false);
    }
}
