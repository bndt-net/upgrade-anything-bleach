package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.Shapes;

/** A taiko on its low stand. Struck with an empty hand it booms: a basedrum note an octave down. */
public class TaikoDrumBlock extends DecorBlock {
    public TaikoDrumBlock(BlockBehaviour.Properties properties) {
        // stand, lower hoop, barrel belly, upper hoop (matches models/block/taiko_drum.json)
        super(Shapes.or(Block.column(14.0, 0.0, 3.0), Block.column(12.0, 3.0, 5.0), Block.column(14.0, 5.0, 13.0),
                Block.column(12.0, 13.0, 15.0)), properties);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hitResult) {
        if (level instanceof ServerLevel server) {
            server.playSound(null, pos, SoundEvents.NOTE_BLOCK_BASEDRUM.value(), SoundSource.RECORDS, SoulSocietyBlocks.TAIKO_VOLUME,
                    SoulSocietyBlocks.TAIKO_PITCH);
            server.sendParticles(ParticleTypes.NOTE, pos.getX() + 0.5, pos.getY() + 1.1, pos.getZ() + 0.5, 0, 0.0, 0.0, 0.0, 1.0);
            server.gameEvent(player, GameEvent.NOTE_BLOCK_PLAY, pos);
        }
        return InteractionResult.SUCCESS;
    }
}
