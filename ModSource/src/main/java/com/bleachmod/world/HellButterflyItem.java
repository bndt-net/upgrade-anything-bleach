package com.bleachmod.world;

import org.jspecify.annotations.Nullable;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Used on a Shoji Door or any frame part of a built Senkaimon, it opens the gate. It is not used up. Never craftable.
 * If the gate is not ready, the player is told the first thing it is missing.
 */
public class HellButterflyItem extends Item {
    public HellButterflyItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos clicked = context.getClickedPos();
        BlockState state = level.getBlockState(clicked);
        if (!SenkaimonShape.isDoor(state) && !SenkaimonShape.isPart(state) && !SenkaimonShape.isPortal(state)) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        ServerPlayer player = context.getPlayer() instanceof ServerPlayer p ? p : null;

        BlockPos door = findDoor(level, clicked, state);
        if (door == null) {
            boolean open = SenkaimonShape.isPortal(state) || touchesPortal(level, clicked);
            tell(player, open ? Component.translatable("message.bleachmod.senkaimon_already_open")
                    : SenkaimonShape.Problem.DOORS.message());
            return InteractionResult.FAIL;
        }
        Direction.Axis doorAxis = level.getBlockState(door).getValue(ShojiDoorBlock.AXIS);
        SenkaimonShape.Result result = SenkaimonShape.findEither(level, door, doorAxis);
        SenkaimonShape.Problem problem = result.found() ? result.shape().checkReady(level) : result.problem();
        if (problem != null) {
            tell(player, problem.message());
            return InteractionResult.FAIL;
        }
        result.shape().open(level);
        level.playSound(null, clicked, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 1f, 0.8f);
        level.playSound(null, clicked, SoundEvents.BAMBOO_WOOD_DOOR_OPEN, SoundSource.BLOCKS, 1f, 0.7f);
        if (player != null) {
            Quests.trigger(player, QuestEvent.OPEN_GATE, "senkaimon", 1);
        }
        return InteractionResult.SUCCESS_SERVER;
    }

    /** The clicked door, or a door next to the clicked frame part. */
    private static @Nullable BlockPos findDoor(Level level, BlockPos clicked, BlockState state) {
        if (SenkaimonShape.isDoor(state)) {
            return clicked;
        }
        if (!SenkaimonShape.isPart(state)) {
            return null;
        }
        for (Direction dir : Direction.values()) {
            BlockPos next = clicked.relative(dir);
            if (SenkaimonShape.isDoor(level.getBlockState(next))) {
                return next;
            }
        }
        return null;
    }

    private static boolean touchesPortal(Level level, BlockPos pos) {
        for (Direction dir : Direction.values()) {
            if (SenkaimonShape.isPortal(level.getBlockState(pos.relative(dir)))) {
                return true;
            }
        }
        return false;
    }

    private static void tell(@Nullable ServerPlayer player, Component message) {
        if (player != null) {
            player.sendOverlayMessage(message);
        }
    }
}
