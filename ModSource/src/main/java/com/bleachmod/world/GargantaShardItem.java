package com.bleachmod.world;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * Used up to tear a Garganta two blocks ahead for 20 seconds. Never craftable. Refused in a sealed world (an Upgrade
 * Arsenal arc, {@link Travel#sealed}) and where protection refuses the player the blocks.
 */
public class GargantaShardItem extends Item {
    public GargantaShardItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(level instanceof ServerLevel serverLevel) || !(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        if (Travel.sealed(serverLevel)) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.garganta_sealed"));
            return InteractionResult.FAIL;
        }
        Direction facing = player.getDirection();
        BlockPos ahead = player.blockPosition().relative(facing, WorldRules.RIFT_DISTANCE);
        if (!Rifts.openRift(serverLevel, ahead, facing.getClockWise().getAxis(), WorldRules.SHARD_RIFT_TICKS, player)) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.garganta_no_room"));
            return InteractionResult.FAIL;
        }
        ItemStack stack = player.getItemInHand(hand);
        stack.consume(1, player);
        Quests.trigger(serverPlayer, QuestEvent.OPEN_GATE, "garganta", 1);
        return InteractionResult.SUCCESS_SERVER;
    }
}
