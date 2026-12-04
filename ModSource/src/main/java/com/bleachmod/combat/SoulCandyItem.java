package com.bleachmod.combat;

import java.util.function.Consumer;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/** Gikongan: eat to restore Reiatsu. The 10 s cooldown is the item's use-cooldown component (see {@link CombatItems}). */
public class SoulCandyItem extends Item {
    public SoulCandyItem(Properties properties) {
        super(properties);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (entity instanceof ServerPlayer player) {
            SoulData data = Progression.get(player);
            if (data.isSoulReaper()) {
                float max = Progression.maxReiatsu(player, data);
                Progression.set(player, data.withReiatsu(Math.min(max, data.reiatsu() + CombatStats.SOUL_CANDY_REIATSU)));
            }
        }
        return super.finishUsingItem(stack, level, entity);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.soul_candy", (int) CombatStats.SOUL_CANDY_REIATSU).withStyle(ChatFormatting.GRAY));
    }
}
