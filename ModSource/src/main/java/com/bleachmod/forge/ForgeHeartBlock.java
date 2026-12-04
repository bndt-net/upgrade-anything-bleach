package com.bleachmod.forge;

import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

/**
 * The Great Forge's controller, sunk in the centre of the floor. {@code kindled} is true while the whole structure
 * ({@link GreatForge}) stands. Used with an empty hand on an incomplete forge it outlines what is missing for 10 s and
 * names the first missing block in chat.
 */
public class ForgeHeartBlock extends Block implements EntityBlock {
    public static final BooleanProperty KINDLED = BooleanProperty.create("kindled");

    public ForgeHeartBlock(Properties properties) {
        super(properties);
        registerDefaultState(this.stateDefinition.any().setValue(KINDLED, false));
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new ForgeHeartBlockEntity(pos, state);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> @Nullable BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide() || type != ForgeBlocks.FORGE_HEART_ENTITY.get()) {
            return null;
        }
        return (BlockEntityTicker<T>) (BlockEntityTicker<ForgeHeartBlockEntity>) ForgeHeartBlockEntity::serverTick;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        List<GreatForge.Fault> faults = GreatForge.faults(level, pos);
        if (faults.isEmpty()) {
            player.sendSystemMessage(Component.translatable("message.bleachmod.forge.kindled").withStyle(ChatFormatting.AQUA));
            Quests.trigger((ServerPlayer) player, QuestEvent.ABILITY, "forge_kindled", 1);
            return InteractionResult.SUCCESS;
        }
        if (level.getBlockEntity(pos) instanceof ForgeHeartBlockEntity heart) {
            heart.showGhost((ServerPlayer) player, faults);
        }
        GreatForge.Fault first = faults.get(0);
        BlockPos at = first.pos();
        player.sendSystemMessage(Component.translatable("message.bleachmod.forge.missing", faults.size(), GreatForge.describe(first),
                at.getX(), at.getY(), at.getZ()).withStyle(ChatFormatting.YELLOW));
        return InteractionResult.SUCCESS;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(KINDLED);
    }
}
