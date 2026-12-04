package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A Senkaimon Pillar ({@code senkaimon_frame}): a chamfered lacquered post, narrower than a block. The lowest pillar of
 * a column stands on a stone pad in a black boot ({@code base}); the highest carries a collar and bracket under the
 * lintel ({@code cap}). Both are worked out from the blocks above and below.
 *
 * <p>Pillars placed by world generation skip neighbour updates, so they keep the plain shaft until
 * {@link SenkaimonShape#dress} runs (when the gate is opened or travelled through).
 */
public class SenkaimonPillarBlock extends SenkaimonPartBlock {
    public static final BooleanProperty BASE = BooleanProperty.create("base");
    public static final BooleanProperty CAP = BooleanProperty.create("cap");
    /** 14 pixels across (matches models/block/senkaimon_frame.json). */
    private static final VoxelShape SHAPE = Block.column(14.0, 0.0, 16.0);

    public SenkaimonPillarBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(BASE, false).setValue(CAP, false));
    }

    /** {@code state} with the footing and collar this spot calls for. */
    static BlockState dressed(BlockGetter level, BlockPos pos, BlockState state) {
        return state.setValue(BASE, !SenkaimonShape.isPillar(level.getBlockState(pos.below())))
                .setValue(CAP, !SenkaimonShape.isPillar(level.getBlockState(pos.above())));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return dressed(context.getLevel(), context.getClickedPos(), this.defaultBlockState());
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction directionToNeighbour,
            BlockPos neighbourPos, BlockState neighbourState, RandomSource random) {
        if (directionToNeighbour == Direction.DOWN) {
            return state.setValue(BASE, !SenkaimonShape.isPillar(neighbourState));
        }
        if (directionToNeighbour == Direction.UP) {
            return state.setValue(CAP, !SenkaimonShape.isPillar(neighbourState));
        }
        return state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(BASE, CAP);
    }
}
