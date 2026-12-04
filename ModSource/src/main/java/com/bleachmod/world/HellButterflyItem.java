package com.bleachmod.world;

import org.jspecify.annotations.Nullable;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Used on a Shoji Door or any frame part of a built Senkaimon, it opens the gate: the doors slide apart from the middle
 * onto the light behind them. It is not used up. Never craftable.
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
        if (result.found()) {
            // A whole frame gets its footings and roof ends even if the gate cannot open yet (a found shrine gate was
            // laid down without neighbour updates).
            result.shape().dress(level);
        }
        if (problem != null) {
            tell(player, problem.message());
            return InteractionResult.FAIL;
        }
        SenkaimonShape shape = result.shape();
        shape.open(level);
        // The latch gives; the leaves then make their own sound as they slide (SenkaimonPortalBlock.tick).
        level.playSound(null, clicked, SoundEvents.BAMBOO_WOOD_DOOR_OPEN, SoundSource.BLOCKS, 1f, 0.7f);
        if (level instanceof ServerLevel serverLevel) {
            // The light opens toward whoever used the butterfly.
            Vec3 center = shape.center();
            boolean alongX = shape.axis() == Direction.Axis.X;
            Vec3 toward = player == null ? Vec3.ZERO
                    : alongX ? new Vec3(0, 0, player.getZ() >= center.z ? 1 : -1) : new Vec3(player.getX() >= center.x ? 1 : -1, 0, 0);
            Vfx.play(serverLevel, center, VfxKind.SENKAIMON_OPEN, toward,
                    shape.width() / (float) WorldRules.SENKAIMON_MIN_WIDTH, Vfx.DEFAULT_COLOR);
        }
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
