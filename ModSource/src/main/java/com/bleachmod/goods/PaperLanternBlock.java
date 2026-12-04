package com.bleachmod.goods;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A red chochin (models/block/paper_lantern*.json): stands on the ground, or hangs when placed against a ceiling. */
public class PaperLanternBlock extends Block {
    public static final BooleanProperty HANGING = BlockStateProperties.HANGING;
    private static final VoxelShape STANDING = Shapes.or(Block.column(6.0, 0.0, 1.0), Block.column(8.0, 1.0, 12.0),
            Block.column(6.0, 12.0, 13.0));
    private static final VoxelShape HANGING_SHAPE = Shapes.or(Block.column(6.0, 3.0, 4.0), Block.column(8.0, 4.0, 14.0),
            Block.column(6.0, 14.0, 15.0), Block.column(2.0, 15.0, 16.0));

    public PaperLanternBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(HANGING, false));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(HANGING, context.getClickedFace() == Direction.DOWN);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return state.getValue(HANGING) ? HANGING_SHAPE : STANDING;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(HANGING);
    }
}
