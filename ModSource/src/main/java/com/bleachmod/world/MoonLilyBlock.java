package com.bleachmod.world;

import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.VegetationBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Moon Lily (Design/Expansion.md 21.1): grows only on Hueco Sand under open sky, and only in Hueco Mundo. Three stages
 * (age 0 bulb, 1 bud, 2 bloom), grown by random ticks under the fixed moon. Placing it anywhere else fails, and it
 * pops off if the sand is covered or removed. The bulb (its own item) is what it drops; a bloom drops more.
 */
public class MoonLilyBlock extends VegetationBlock {
    public static final IntegerProperty AGE = BlockStateProperties.AGE_2;
    public static final int MAX_AGE = 2;
    private static final VoxelShape[] SHAPES = {Block.column(6.0, 0.0, 6.0), Block.column(10.0, 0.0, 10.0), Block.column(12.0, 0.0, 14.0)};

    public MoonLilyBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(AGE, 0));
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES[state.getValue(AGE)];
    }

    @Override
    protected boolean mayPlaceOn(BlockState state, BlockGetter level, BlockPos pos) {
        return state.is(WorldBlocks.HUECO_SAND.get());
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        ResourceKey<Level> dimension = level instanceof Level l ? l.dimension()
                : level instanceof WorldGenLevel g ? g.getLevel().dimension() : null;
        if (dimension != ModKeys.HUECO_MUNDO || !this.mayPlaceOn(level.getBlockState(pos.below()), level, pos.below())) {
            return false;
        }
        // During world generation the sky light is not lit yet; the feature places it on the surface heightmap instead.
        return !(level instanceof Level) || level.canSeeSky(pos);
    }

    @Override
    protected boolean isRandomlyTicking(BlockState state) {
        return state.getValue(AGE) < MAX_AGE;
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        int age = state.getValue(AGE);
        if (age < MAX_AGE && random.nextInt(WorldRules.MOON_LILY_GROW_ONE_IN) == 0) {
            BlockState grown = state.setValue(AGE, age + 1);
            level.setBlock(pos, grown, Block.UPDATE_CLIENTS);
            level.gameEvent(GameEvent.BLOCK_CHANGE, pos, GameEvent.Context.of(grown));
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AGE);
    }
}
