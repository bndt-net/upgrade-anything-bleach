package com.bleachmod.entity;

import java.util.List;

import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The Hooleer's eye set in stone (Design/Expansion.md section 13.1): emits a full redstone signal while any living mob in
 * {@code #bleachmod:hollows} is within {@link EncounterStats#WATCHER_RANGE} blocks. Checked every
 * {@link EncounterStats#WATCHER_INTERVAL} ticks by a self-rescheduling block tick (no block entity).
 */
public class HooleerWatcherBlock extends Block {
    public static final BooleanProperty POWERED = BlockStateProperties.POWERED;

    public HooleerWatcherBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(POWERED, false));
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean movedByPiston) {
        super.onPlace(state, level, pos, oldState, movedByPiston);
        if (!level.isClientSide() && !oldState.is(this)) level.scheduleTick(pos, this, EncounterStats.WATCHER_INTERVAL);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        boolean seen = hollowNear(level, pos);
        if (seen != state.getValue(POWERED)) level.setBlockAndUpdate(pos, state.setValue(POWERED, seen));
        level.scheduleTick(pos, this, EncounterStats.WATCHER_INTERVAL);
    }

    private static boolean hollowNear(ServerLevel level, BlockPos pos) {
        double r = EncounterStats.WATCHER_RANGE;
        List<LivingEntity> found = level.getEntitiesOfClass(LivingEntity.class, new AABB(pos).inflate(r),
                e -> e.isAlive() && e.is(ModKeys.HOLLOWS) && e.distanceToSqr(Vec3.atCenterOf(pos)) <= r * r);
        return !found.isEmpty();
    }

    @Override
    protected boolean isSignalSource(BlockState state) {
        return true;
    }

    @Override
    protected int getSignal(BlockState state, BlockGetter level, BlockPos pos, Direction direction) {
        return state.getValue(POWERED) ? 15 : 0;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(POWERED);
    }
}
