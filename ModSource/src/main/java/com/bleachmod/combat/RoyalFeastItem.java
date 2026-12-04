package com.bleachmod.combat;

import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Royal Feast from the Gatonden feast table: eating it gives the Royal Feast effect (+50 max Reiatsu, 30 minutes). */
public class RoyalFeastItem extends Item {
    public RoyalFeastItem(Properties properties) {
        super(properties);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (!level.isClientSide()) {
            entity.addEffect(new MobEffectInstance(CombatEffects.ROYAL_FEAST, PathStats.ROYAL_FEAST_TICKS), entity);
        }
        return super.finishUsingItem(stack, level, entity);
    }
}
