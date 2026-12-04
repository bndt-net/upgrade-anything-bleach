package com.bleachmod.goods;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.sounds.AmbientLeavesBlockSoundPlayer;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Persimmon leaves (Design/Expansion.md section 11). Ordinary leaves (decay, shears, sapling drops) with a fruit stage
 * that advances on random ticks: 0 bare, 1 blossom, 2 green fruit, 3 ripe orange (the fruit are part of the model). A right click on
 * ripe leaves picks 1-2 {@code persimmon} and sends them back to bare.
 */
public class PersimmonLeavesBlock extends LeavesBlock {
    public static final IntegerProperty FRUIT = IntegerProperty.create("fruit", 0, 3);
    public static final int RIPE = 3;

    public PersimmonLeavesBlock(Properties properties) {
        super(AmbientLeavesBlockSoundPlayer.noAmbientSound(), properties);
        registerDefaultState(defaultBlockState().setValue(FRUIT, 0));
    }

    /** Ticks while it can still fruit, as well as when it should decay. */
    @Override
    protected boolean isRandomlyTicking(BlockState state) {
        return super.isRandomlyTicking(state) || state.getValue(FRUIT) < RIPE;
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (decaying(state)) {
            super.randomTick(state, level, pos, random);
            return;
        }
        int fruit = state.getValue(FRUIT);
        if (fruit < RIPE && level.getRawBrightness(pos, 0) >= 9 && random.nextInt(GoodsStats.PERSIMMON_FRUIT_ONE_IN) == 0) {
            level.setBlock(pos, state.setValue(FRUIT, fruit + 1), Block.UPDATE_CLIENTS);
        }
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (state.getValue(FRUIT) < RIPE) {
            return super.useWithoutItem(state, level, pos, player, hit);
        }
        if (level instanceof ServerLevel server) {
            int count = GoodsStats.PERSIMMON_HARVEST_MIN
                    + server.getRandom().nextInt(GoodsStats.PERSIMMON_HARVEST_MAX - GoodsStats.PERSIMMON_HARVEST_MIN + 1);
            Block.popResource(server, pos, new ItemStack(GoodsItems.PERSIMMON.get(), count));
            server.playSound(null, pos, SoundEvents.SWEET_BERRY_BUSH_PICK_BERRIES, SoundSource.BLOCKS, 1f, 0.9f + server.getRandom().nextFloat() * 0.2f);
            BlockState bare = state.setValue(FRUIT, 0);
            server.setBlock(pos, bare, Block.UPDATE_CLIENTS);
            server.gameEvent(GameEvent.BLOCK_CHANGE, pos, GameEvent.Context.of(player, bare));
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(FRUIT);
    }
}
