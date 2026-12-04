package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemInstance;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemStackTemplate;

/**
 * Seele Schneider: a thin blue blade. Swung by a Quincy, each hit steals Reiatsu from the target into the wielder
 * (a player target loses it; any other target simply yields it). Held in the off hand, Kojaku fires it as a piercing
 * arrow that drops where it lands. Each batch of Sprenger Ginto ({@link GintoSpell}) wears it (the blades are set
 * down and taken back up) instead of using it up.
 */
public class SeeleSchneiderItem extends Item {
    public SeeleSchneiderItem(Properties properties) {
        super(properties);
    }

    /**
     * Crafted into Sprenger Ginto, the blade is not used up: it comes back in the grid (player or Crafter) worn by
     * {@link PathStats#SPRENGER_BLADE_WEAR}, and breaks on the batch that would use up its last durability.
     */
    @Override
    public @Nullable ItemStackTemplate getCraftingRemainder(ItemInstance instance) {
        ItemStack blade = instance instanceof ItemStack stack ? stack.copyWithCount(1)
                : instance instanceof ItemStackTemplate template ? template.create().copyWithCount(1) : ItemStack.EMPTY;
        if (blade.isEmpty() || !blade.isDamageableItem()) {
            return blade.isEmpty() ? null : ItemStackTemplate.fromNonEmptyStack(blade);
        }
        int damage = blade.getDamageValue() + PathStats.SPRENGER_BLADE_WEAR;
        if (damage >= blade.getMaxDamage()) {
            return null;
        }
        blade.setDamageValue(damage);
        return ItemStackTemplate.fromNonEmptyStack(blade);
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
