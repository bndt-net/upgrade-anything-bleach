package com.bleachmod.forge;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;

/**
 * A finished fitting: temper plate, tsuba, hilt wrap or menuki. Use it on a Forge Anvil with the sword in the off hand to
 * fit it ({@link Forging#fit}); the anvil block routes the use.
 */
public class FittingItem extends Item {
    public enum Kind {
        TEMPER_PLATE, TSUBA, WRAP, MENUKI
    }

    private final Kind kind;
    private final int tier;

    public FittingItem(Properties properties, Kind kind, int tier) {
        super(properties);
        this.kind = kind;
        this.tier = tier;
    }

    public Kind kind() {
        return this.kind;
    }

    public int tier() {
        return this.tier;
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, TooltipDisplay display, Consumer<Component> builder,
            TooltipFlag flag) {
        if (this.kind == Kind.TSUBA) {
            int shape = Math.floorMod(stack.getOrDefault(ForgeComponents.TSUBA_SHAPE.get(), 0), ForgeStats.TSUBA_KEYS.length);
            builder.accept(Component.translatable("tooltip.bleachmod.forge.shape",
                    Component.translatable("tsuba.bleachmod." + ForgeStats.TSUBA_KEYS[shape])).withStyle(ChatFormatting.GRAY));
            builder.accept(Component.translatable("tooltip.bleachmod.forge.tsuba." + ForgeStats.TSUBA_KEYS[shape]).withStyle(ChatFormatting.BLUE));
        }
        if (this.kind == Kind.TEMPER_PLATE) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.plate", this.tier).withStyle(ChatFormatting.BLUE));
            if (stack.getOrDefault(ForgeComponents.FLAWLESS.get(), false)) {
                builder.accept(Component.translatable("tooltip.bleachmod.forge.flawless").withStyle(ChatFormatting.LIGHT_PURPLE));
            }
        }
        if (this.kind == Kind.WRAP) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.wrap").withStyle(ChatFormatting.BLUE));
        }
        if (this.kind == Kind.MENUKI) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.menuki").withStyle(ChatFormatting.BLUE));
        }
        builder.accept(Component.translatable("tooltip.bleachmod.forge.fit_hint").withStyle(ChatFormatting.DARK_GRAY));
    }
}
