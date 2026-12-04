package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.core.ModKeys;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/** Bone craft rules (Design/Expansion.md section 17): the Hueco Mundo mining bonus and the Bone Knife's extra fragments. */
final class BoneCraft {
    static boolean boneTool(ItemStack stack) {
        return stack.is(CombatItems.BONE_PICKAXE.get()) || stack.is(CombatItems.BONE_AXE.get()) || stack.is(CombatItems.BONE_SHOVEL.get());
    }

    /** Bone tools mine 25% faster in Hueco Mundo. */
    static void onBreakSpeed(PlayerEvent.BreakSpeed event) {
        Player player = event.getEntity();
        if (player.level().dimension() == ModKeys.HUECO_MUNDO && boneTool(player.getMainHandItem())) {
            event.setNewSpeed(event.getNewSpeed() * CombatStats.BONE_HUECO_MINING_MULTIPLIER);
        }
    }

    /** A Hollow killed with the Bone Knife in hand drops 20% more Hollow Fragments (fractions rolled). */
    static void onDrops(LivingDropsEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim.level().isClientSide() || ModKeys.tierOf(victim) <= 0
                || !(event.getSource().getEntity() instanceof ServerPlayer player) || !player.getMainHandItem().is(CombatItems.BONE_KNIFE.get())) {
            return;
        }
        List<ItemEntity> extra = new ArrayList<>();
        for (ItemEntity drop : event.getDrops()) {
            ItemStack stack = drop.getItem();
            if (!stack.is(CombatItems.HOLLOW_FRAGMENT.get())) {
                continue;
            }
            float bonus = stack.getCount() * CombatStats.BONE_KNIFE_FRAGMENT_BONUS;
            int more = (int) bonus + (victim.getRandom().nextFloat() < bonus - (int) bonus ? 1 : 0);
            if (more > 0) {
                ItemEntity copy = new ItemEntity(victim.level(), drop.getX(), drop.getY(), drop.getZ(), stack.copyWithCount(more));
                copy.setDefaultPickUpDelay();
                extra.add(copy);
            }
        }
        event.getDrops().addAll(extra);
    }

    private BoneCraft() {
    }
}
