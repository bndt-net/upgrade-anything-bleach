package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;

/**
 * The Gotei 13 banner: the division's numeral in the black rhombus, 1 to 13. Use the placed banner with an empty hand
 * to step the number up (sneak: down), as the small Division Banner does. Broken, it keeps its number (loot copy_state).
 */
public class GoteiFlagBlock extends FlagBlock {
    public static final int DIVISIONS = 13;
    public static final IntegerProperty DIVISION = IntegerProperty.create("division", 1, DIVISIONS);

    public GoteiFlagBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(DIVISION, 1));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!player.getMainHandItem().isEmpty()) {
            return InteractionResult.PASS;
        }
        int n = Math.floorMod(state.getValue(DIVISION) - 1 + (player.isShiftKeyDown() ? -1 : 1), DIVISIONS) + 1;
        if (!level.isClientSide()) {
            level.setBlock(pos, state.setValue(DIVISION, n), Block.UPDATE_ALL);
            level.playSound(null, pos, SoundEvents.WOOL_PLACE, SoundSource.BLOCKS, 0.8f, 1.2f);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.gotei_banner", n));
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(DIVISION);
    }
}
