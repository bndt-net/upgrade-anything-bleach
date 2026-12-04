package com.bleachmod.combat;

import java.util.function.Consumer;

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
 * A few rusted links of a Chain of Fate (Design/Paths.md, "Standalone: the Encroachment"). Used by a Human with no path
 * it starts the trial: kill a Hollow within 60 seconds and become one ({@link Hollow#startEncroachment}). Never
 * craftable; loot only. While carried it also lets a Human see Hollows ({@code core.SpiritPressure}).
 */
public class BrokenChainItem extends Item {
    public BrokenChainItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        return Hollow.startEncroachment(serverPlayer, player.getItemInHand(hand)) ? InteractionResult.SUCCESS_SERVER : InteractionResult.FAIL;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.broken_chain").withStyle(ChatFormatting.GRAY));
    }
}
