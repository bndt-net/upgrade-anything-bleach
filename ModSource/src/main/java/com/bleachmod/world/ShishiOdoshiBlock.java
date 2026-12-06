package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.Shapes;

/**
 * A bamboo deer-scarer over a stone basin. Every {@link SoulSocietyBlocks#CLACK_MIN_TICKS}..{@code CLACK_MAX_TICKS} ticks,
 * while a player is near, its tube tips and strikes the stone: a hollow bamboo clack. The clock is a scheduled tick; a
 * placed block starts it at once, one placed by a structure starts it on its first random tick.
 */
public class ShishiOdoshiBlock extends FacingDecorBlock {
    public ShishiOdoshiBlock(BlockBehaviour.Properties properties) {
        // basin, feed-pipe post, strike stone, rocker tube and its posts, spout (north-facing; matches the model)
        super(Shapes.or(Block.box(1, 0, 3, 8, 3, 11), Block.box(2, 0, 12, 4, 14, 14), Block.box(12, 0, 6, 15, 2, 10),
                Block.box(3, 3, 5, 15, 10, 11), Block.box(2.5, 12, 7, 3.5, 13, 12)), false, properties);
    }

    private static int nextClack(RandomSource random) {
        return SoulSocietyBlocks.CLACK_MIN_TICKS + random.nextInt(SoulSocietyBlocks.CLACK_MAX_TICKS - SoulSocietyBlocks.CLACK_MIN_TICKS + 1);
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean movedByPiston) {
        if (!oldState.is(this)) {
            level.scheduleTick(pos, this, nextClack(level.getRandom()));
        }
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!level.getBlockTicks().hasScheduledTick(pos, this)) {
            level.scheduleTick(pos, this, nextClack(random));
        }
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (level.hasNearbyAlivePlayer(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, SoulSocietyBlocks.CLACK_PLAYER_RANGE)) {
            level.playSound(null, pos, SoundEvents.BAMBOO_WOOD_TRAPDOOR_CLOSE, SoundSource.BLOCKS, 0.9f, 0.75f + random.nextFloat() * 0.1f);
        }
        level.scheduleTick(pos, this, nextClack(random));
    }
}
