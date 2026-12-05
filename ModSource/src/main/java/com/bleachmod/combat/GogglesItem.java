package com.bleachmod.combat;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;

/**
 * The Reiatsu Goggles ({@link CombatItems#REIATSU_GOGGLES}): worn on the head and drawn as a GeckoLib model
 * ({@link GeoArmor}); the work is done by {@link Goggles} while they are worn. Tooltip lang keys
 * {@code item.bleachmod.reiatsu_goggles.tooltip.1..3}.
 */
public class GogglesItem extends GeoArmorItem {
    private static final int TOOLTIP_LINES = 3;

    public GogglesItem(Properties properties) {
        super(properties);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        for (int i = 1; i <= TOOLTIP_LINES; i++) {
            builder.accept(Component.translatable(getDescriptionId() + ".tooltip." + i).withStyle(ChatFormatting.GRAY));
        }
    }
}
