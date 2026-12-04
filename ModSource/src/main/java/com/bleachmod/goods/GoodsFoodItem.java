package com.bleachmod.goods;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * A food that restores a little Reiatsu as well as hunger (Design/Expansion.md section 8). Hunger, saturation and any
 * vanilla effect come from the item's food and consumable components; this adds the Reiatsu (capped at the maximum)
 * and, for Amanatto, a few seconds of extra Reiatsu regeneration ({@link GoodsEvents#startRegen}).
 */
public class GoodsFoodItem extends Item {
    /** Something a food does besides Reiatsu and vanilla effects (Design/Expansion.md section 11). */
    public enum After {
        NONE, MISO_SOUP, TAKUAN
    }

    private final float reiatsu;
    private final int regenSeconds;
    private final After after;

    public GoodsFoodItem(Properties properties, float reiatsu, int regenSeconds) {
        this(properties, reiatsu, regenSeconds, After.NONE);
    }

    public GoodsFoodItem(Properties properties, float reiatsu, int regenSeconds, After after) {
        super(properties);
        this.reiatsu = reiatsu;
        this.regenSeconds = regenSeconds;
        this.after = after;
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (entity instanceof ServerPlayer player) {
            if (this.reiatsu > 0) {
                GoodsEvents.addReiatsu(player, this.reiatsu);
            }
            if (this.regenSeconds > 0) {
                GoodsEvents.startRegen(player, this.regenSeconds);
            }
            switch (this.after) {
                case MISO_SOUP -> GoodsEvents.startMiso(player);
                case TAKUAN -> GoodsEvents.startTakuan(player);
                case NONE -> {
                }
            }
        }
        return super.finishUsingItem(stack, level, entity);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        if (this.reiatsu > 0) {
            builder.accept(Component.translatable("tooltip.bleachmod.food_reiatsu", (int) this.reiatsu).withStyle(ChatFormatting.AQUA));
        }
        if (this.regenSeconds > 0) {
            builder.accept(Component.translatable("tooltip.bleachmod.food_regen", (int) GoodsStats.AMANATTO_REGEN_PER_SECOND, this.regenSeconds)
                    .withStyle(ChatFormatting.AQUA));
        }
        switch (this.after) {
            case MISO_SOUP -> builder.accept(Component.translatable("tooltip.bleachmod.miso_soup",
                    Math.round(GoodsStats.MISO_REIATSU_REGEN_BONUS * 100), GoodsStats.MISO_SECONDS).withStyle(ChatFormatting.AQUA));
            case TAKUAN -> builder.accept(Component.translatable("tooltip.bleachmod.takuan", GoodsStats.TAKUAN_SECONDS)
                    .withStyle(ChatFormatting.AQUA));
            case NONE -> {
            }
        }
    }
}
