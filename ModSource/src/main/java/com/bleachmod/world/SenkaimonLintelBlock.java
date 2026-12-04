package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;

/**
 * The top beam of a Senkaimon: a lacquered beam under a small tiled roof whose ridge runs along the gate. Faces the
 * player who placed it. Where the row ends in open air the roof runs on past the pillar and turns up ({@code left} and
 * {@code right}, as seen from the side the lintel faces). Removing it closes the gate.
 *
 * <p>Lintels placed by world generation skip neighbour updates, so their ends stay plain until
 * {@link SenkaimonShape#dress} runs (when the gate is opened or travelled through).
 */
public class SenkaimonLintelBlock extends HorizontalDirectionalBlock {
    /** The roof runs on past this block toward {@code facing.getClockWise()}. */
    public static final BooleanProperty LEFT = BooleanProperty.create("left");
    /** The roof runs on past this block toward {@code facing.getCounterClockWise()}. */
    public static final BooleanProperty RIGHT = BooleanProperty.create("right");

    public SenkaimonLintelBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(LEFT, false).setValue(RIGHT, false));
    }

    /** Whether a roof end may overhang into {@code pos}: nothing of a gate there and nothing to run into. */
    private static boolean open(BlockGetter level, BlockPos pos, BlockState state) {
        return !SenkaimonShape.isPart(state) && state.getCollisionShape(level, pos).isEmpty();
    }

    /** {@code state} with the roof ends this spot calls for. */
    static BlockState dressed(BlockGetter level, BlockPos pos, BlockState state) {
        Direction facing = state.getValue(FACING);
        BlockPos left = pos.relative(facing.getClockWise());
        BlockPos right = pos.relative(facing.getCounterClockWise());
        return state.setValue(LEFT, open(level, left, level.getBlockState(left)))
                .setValue(RIGHT, open(level, right, level.getBlockState(right)));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = this.defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
        return dressed(context.getLevel(), context.getClickedPos(), state);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction directionToNeighbour,
            BlockPos neighbourPos, BlockState neighbourState, RandomSource random) {
        Direction facing = state.getValue(FACING);
        if (directionToNeighbour == facing.getClockWise()) {
            return state.setValue(LEFT, open(level, neighbourPos, neighbourState));
        }
        if (directionToNeighbour == facing.getCounterClockWise()) {
            return state.setValue(RIGHT, open(level, neighbourPos, neighbourState));
        }
        return state;
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        BlockState turned = super.mirror(state, mirror);
        // Either mirror swaps which end is which, whether or not it also turns the facing.
        return mirror == Mirror.NONE ? turned : turned.setValue(LEFT, state.getValue(RIGHT)).setValue(RIGHT, state.getValue(LEFT));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, LEFT, RIGHT);
    }

    @Override
    protected void affectNeighborsAfterRemoval(BlockState state, ServerLevel level, BlockPos pos, boolean movedByPiston) {
        super.affectNeighborsAfterRemoval(state, level, pos, movedByPiston);
        SenkaimonShape.closeAround(level, pos);
    }
}
