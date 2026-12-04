package com.bleachmod.combat;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * Seele Schneider: a thin blue blade. Swung by a Quincy, each hit steals Reiatsu from the target into the wielder
 * (a player target loses it; any other target simply yields it). Held in the off hand, Kojaku fires it as a piercing
 * arrow that drops where it lands. One goes into each batch of Sprenger Ginto ({@link GintoSpell}).
 */
public class SeeleSchneiderItem extends Item {
    public SeeleSchneiderItem(Properties properties) {
        super(properties);
    }

    @Override
    public void postHurtEnemy(ItemStack stack, LivingEntity mob, LivingEntity attacker) {
        super.postHurtEnemy(stack, mob, attacker);
        if (!(attacker instanceof ServerPlayer player) || !Progression.get(player).isQuincy()) {
            return;
        }
        float stolen = PathStats.SEELE_SCHNEIDER_STEAL;
        if (mob instanceof ServerPlayer victim && Progression.get(victim).isAwakened()) {
            SoulData theirs = Progression.get(victim);
            stolen = Math.min(stolen, theirs.reiatsu());
            Progression.set(victim, theirs.withReiatsu(theirs.reiatsu() - stolen));
        }
        SoulData mine = Progression.get(player);
        Progression.set(player, mine.withReiatsu(Math.min(FactionGear.maxReiatsu(player), mine.reiatsu() + stolen)));
    }
}
