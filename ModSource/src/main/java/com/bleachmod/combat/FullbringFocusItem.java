package com.bleachmod.combat;

import java.util.function.Consumer;

import com.bleachmod.progression.Progression;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * The Fullbringer's soul-bound Focus. Use it with Hollow Fragments or a Vasto Core in the other hand to absorb them
 * (Clad and Completed Fullbring). Kept on death, cannot be thrown or put in containers ({@link PathEvents}).
 */
public class FullbringFocusItem extends Item {
    public FullbringFocusItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        if (player.isShiftKeyDown() && (Progression.get(serverPlayer).isFullbringer() || Unbound.active(serverPlayer))) {
            // Sneak + use: the Focus takes the next Fullbring (Fullbring.retune).
            return Fullbring.retune(serverPlayer) ? InteractionResult.SUCCESS : InteractionResult.FAIL;
        }
        if (!Progression.get(serverPlayer).isFullbringer()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.not_yours"));
            return InteractionResult.FAIL;
        }
        InteractionHand other = hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
        if (!Fullbring.absorb(serverPlayer, player.getItemInHand(other))) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.offer_hint"));
            return InteractionResult.FAIL;
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public boolean canFitInsideContainerItems() {
        return false;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.fullbring_focus").withStyle(ChatFormatting.GRAY));
    }
}
