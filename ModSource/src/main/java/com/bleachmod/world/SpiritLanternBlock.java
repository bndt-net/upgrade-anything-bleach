package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A standing paper lantern. A Senkaimon needs two of them nearby before it can be lit. */
public class SpiritLanternBlock extends Block {
    /** Wooden foot, paper body, wooden cap (matches models/block/spirit_lantern.json). */
    private static final VoxelShape SHAPE = Shapes.or(
            Block.column(6.0, 0.0, 2.0),
            Block.column(8.0, 2.0, 13.0),
            Block.column(6.0, 13.0, 15.0));

    public SpiritLanternBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return false;
    }
}
