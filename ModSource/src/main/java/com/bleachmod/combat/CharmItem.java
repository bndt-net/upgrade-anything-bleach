package com.bleachmod.combat;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;

/**
 * An item that does its work from a charm slot (Design/Expansion.md section 1; effects in {@link CharmEffects}).
 * Its tooltip line is lang key {@code <description id>.charm}, e.g. {@code item.bleachmod.bone_charm.charm}.
 */
public class CharmItem extends Item {
    public CharmItem(Properties properties) {
        super(properties);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable(getDescriptionId() + ".charm").withStyle(ChatFormatting.GRAY));
    }
}
