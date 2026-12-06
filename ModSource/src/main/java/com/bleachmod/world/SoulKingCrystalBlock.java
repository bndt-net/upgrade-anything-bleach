package com.bleachmod.world;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The Soul King sealed in crystal, at the heart of the Royal Palace. The block itself draws nothing (its block model has
 * only a particle texture); the figure is the GeckoLib model of its block entity, about 3 blocks wide and 6 high, drawn by
 * {@code client.WorldClient}. It faces the player who places it. Its collision is a 1.5-block column so nobody can walk
 * through its middle or hop up onto it.
 */
public class SoulKingCrystalBlock extends FacingDecorBlock implements EntityBlock {
    private static final VoxelShape COLLISION = Block.column(16.0, 0.0, 24.0);

    public SoulKingCrystalBlock(BlockBehaviour.Properties properties) {
        super(null, false, properties);
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new SoulKingCrystalBlockEntity(pos, state);
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return COLLISION;
    }
}
