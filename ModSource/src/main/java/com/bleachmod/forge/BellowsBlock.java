package com.bleachmod.forge;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;

/** Bellows: used with an empty hand, they raise a lit Soul Forge within reach to white heat for 15 s. */
public class BellowsBlock extends Block {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;

    public BellowsBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        int r = ForgeStats.BELLOWS_REACH;
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-r, -1, -r), pos.offset(r, 1, r))) {
            BlockState other = level.getBlockState(p);
            if (other.is(ForgeBlocks.SOUL_FORGE.get()) && other.getValue(SoulForgeBlock.LIT)
                    && level.getBlockEntity(p) instanceof SoulForgeBlockEntity forge) {
                forge.setWhiteUntil(level.getGameTime() + ForgeStats.WHITE_HEAT_TICKS);
                level.playSound(null, pos, SoundEvents.PUFFER_FISH_BLOW_UP, SoundSource.BLOCKS, 0.8f, 0.6f);
                level.playSound(null, p, SoundEvents.BLAZE_SHOOT, SoundSource.BLOCKS, 0.6f, 0.7f);
                ((ServerLevel) level).sendParticles(ParticleTypes.END_ROD, p.getX() + 0.5, p.getY() + 0.7, p.getZ() + 0.5, 12, 0.2, 0.2, 0.2, 0.03);
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.white_heat"));
                return InteractionResult.SUCCESS;
            }
        }
        player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.bellows_no_forge"));
        return InteractionResult.FAIL;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return state.rotate(mirror.getRotation(state.getValue(FACING)));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }
}
