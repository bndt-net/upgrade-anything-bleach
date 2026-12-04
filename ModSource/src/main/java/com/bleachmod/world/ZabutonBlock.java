package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/** A floor cushion: use it with an empty hand to sit on it ({@link SeatEntity}); sneak to get up. */
public class ZabutonBlock extends DecorBlock {
    public ZabutonBlock(BlockBehaviour.Properties properties) {
        super(Block.column(14.0, 0.0, 3.0), properties);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hitResult) {
        if (player.isShiftKeyDown() || !level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty()) {
            return InteractionResult.PASS;
        }
        if (level instanceof ServerLevel server) {
            return SeatEntity.sit(server, pos, player) ? InteractionResult.SUCCESS_SERVER : InteractionResult.PASS;
        }
        return InteractionResult.SUCCESS;
    }
}
