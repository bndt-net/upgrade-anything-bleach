package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/** A Senkaimon Pillar or Threshold. Removing it closes any open gate it belongs to. */
public class SenkaimonPartBlock extends Block {
    public SenkaimonPartBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected void affectNeighborsAfterRemoval(BlockState state, ServerLevel level, BlockPos pos, boolean movedByPiston) {
        super.affectNeighborsAfterRemoval(state, level, pos, movedByPiston);
        SenkaimonShape.closeAround(level, pos);
    }
}
