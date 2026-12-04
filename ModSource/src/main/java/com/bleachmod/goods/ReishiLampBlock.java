package com.bleachmod.goods;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A stone-footed lamp around a Reishi Crystal: light 15, and no Hollow spawns within 16 blocks
 * ({@link GoodsEvents#onSpawnPlacement}, positions kept by {@link ReishiLampBlockEntity}).
 */
public class ReishiLampBlock extends Block implements EntityBlock {
    /** Foot, glass body, cap (matches models/block/reishi_lamp.json). */
    private static final VoxelShape SHAPE = Shapes.or(Block.column(10.0, 0.0, 2.0), Block.column(8.0, 2.0, 12.0),
            Block.column(10.0, 12.0, 14.0));

    public ReishiLampBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new ReishiLampBlockEntity(pos, state);
    }
}
