package com.bleachmod.goods;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;

/**
 * Urahara's soul-pushing glove: hit a Plus soul with it to send it on without a sword, at half the Konso XP and no
 * Imprint. The hit is handled in {@link GoodsEvents#onAttack}.
 */
public class SoulGloveItem extends Item {
    public SoulGloveItem(Properties properties) {
        super(properties);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.soul_glove").withStyle(ChatFormatting.GRAY));
    }
}
