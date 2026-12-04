package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;

/**
 * A dead quartz tree's trunk. Using a glass bottle on an untapped trunk block fills it with Quartz Sap and marks the
 * block {@code tapped}; a tapped block slowly refills on random ticks (Design/Expansion.md 21.1). The blockstate file
 * keys only on {@code axis}, so both tapped states share the model.
 */
public class QuartzLogBlock extends RotatedPillarBlock {
    public static final BooleanProperty TAPPED = BooleanProperty.create("tapped");

    public QuartzLogBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.defaultBlockState().setValue(TAPPED, false));
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!stack.is(Items.GLASS_BOTTLE) || state.getValue(TAPPED)) {
            return super.useItemOn(stack, state, level, pos, player, hand, hit);
        }
        if (level instanceof ServerLevel) {
            player.setItemInHand(hand, ItemUtils.createFilledResult(stack, player, new ItemStack(HuecoResources.QUARTZ_SAP.get())));
            level.setBlock(pos, state.setValue(TAPPED, true), Block.UPDATE_CLIENTS);
            level.playSound(null, pos, SoundEvents.BOTTLE_FILL, SoundSource.BLOCKS, 1f, 0.8f);
            level.gameEvent(player, GameEvent.FLUID_PICKUP, pos);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected boolean isRandomlyTicking(BlockState state) {
        return state.getValue(TAPPED);
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (state.getValue(TAPPED) && random.nextInt(WorldRules.QUARTZ_SAP_REGROW_ONE_IN) == 0) {
            level.setBlock(pos, state.setValue(TAPPED, false), Block.UPDATE_CLIENTS);
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(TAPPED);
    }
}
