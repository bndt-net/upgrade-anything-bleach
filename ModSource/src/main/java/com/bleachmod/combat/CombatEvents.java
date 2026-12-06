package com.bleachmod.combat;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** Game-event side of combat: forms following {@code release}, form passives, the mask damage bonus, Imprint gains. */
final class CombatEvents {
    /** How often (ticks) swords that are not held are put back to their sealed form. */
    private static final int SWEEP_INTERVAL = 10;

    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        SoulData data = Progression.get(player);
        // A released form only lives in the hand: putting the sword away seals it. Other paths use release for their
        // own forms (Vollständig, Clad and Completed Fullbring), which have no sword.
        if (data.isSoulReaper() && data.release() != ZanpakutoItem.SEALED && ZanpakutoItem.formOf(player.getMainHandItem()) < 0) {
            data = data.withRelease(ZanpakutoItem.SEALED);
            Progression.set(player, data);
        }
        // Creative lends every sword (Unbound): out of Creative, a form or mask the player has not earned drops here.
        Unbound.settle(player);
        data = Progression.get(player);
        if (data.masked() && !Abilities.carriesMask(player)) {
            data = data.withMasked(false);
            Progression.set(player, data);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.mask_off"));
        }
        matchHeldSword(player);
        if (player.tickCount % SWEEP_INTERVAL == 0) {
            sealLooseSwords(player);
        }
        FormEffects.tick(player);
        Binding.tick(player);
        Artifacts.tentoken(player);
        OneSword.tick(player);
        CharmEffects.tick(player);
        MaskMastery.tick(player);
        Abilities.groundCheck(player);
        ArmorSets.tick(player);
        HollowSense.tick(player);
        if (player.tickCount % CombatStats.CARRY_INTERVAL_TICKS == 0) {
            int slot = Imprint.findOwned(player, true);
            if (slot >= 0) {
                Imprint.addToSlot(player, slot, CombatStats.IMPRINT_CARRY);
            }
        }
    }

    /** Makes the sword in the main hand show the form the player's {@code release} says. */
    static void matchHeldSword(ServerPlayer player) {
        ItemStack held = player.getMainHandItem();
        int form = ZanpakutoItem.formOf(held);
        // A sword in other hands never releases (Design/Paths.md: Zanpakuto do nothing for non-Soul Reapers), except a
        // release borrowed in Creative (Unbound keeps it, and drops it out of Creative).
        int release = Unbound.release(player);
        if (form < 0) {
            return;
        }
        Item wanted = formItem(held, release);
        if (!held.is(wanted)) {
            Inventory inventory = player.getInventory();
            inventory.setItem(inventory.getSelectedSlot(), held.transmuteCopy(wanted));
        }
    }

    /** Any released sword that is not in the main hand goes back to sealed. */
    private static void sealLooseSwords(ServerPlayer player) {
        Inventory inventory = player.getInventory();
        int selected = inventory.getSelectedSlot();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (slot != selected && ZanpakutoItem.formOf(stack) > ZanpakutoItem.SEALED) {
                inventory.setItem(slot, stack.transmuteCopy(formItem(stack, ZanpakutoItem.SEALED)));
            }
        }
    }

    /** The item a grown sword stack should be in the given form, by its spirit. */
    static Item formItem(ItemStack sword, int form) {
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(sword);
        return CombatItems.sword(spirit != null ? spirit : ZanpakutoSpirit.ZANGETSU, form);
    }

    /** Asauchi kills: +3 for a hostile mob, more for a Hollow by class. Melee only, owner only. */
    static void onDeath(LivingDeathEvent event) {
        DamageSource source = event.getSource();
        if (!(source.getEntity() instanceof ServerPlayer player) || source.getDirectEntity() != player) {
            return;
        }
        ItemStack held = player.getMainHandItem();
        if (!held.is(CombatItems.ASAUCHI.get()) || !Imprint.isOwner(held, player)) {
            return;
        }
        LivingEntity victim = event.getEntity();
        int tier = ModKeys.tierOf(victim);
        int amount = tier > 0 ? CombatStats.IMPRINT_HOLLOW_KILL[tier] : victim instanceof Enemy ? CombatStats.IMPRINT_KILL : 0;
        if (amount > 0) {
            SoulAffinity.onKill(player, held);
        }
        Imprint.addToStack(player, held, amount);
    }

    /**
     * Hollow Mask: +50% damage dealt by a masked player, only with a Zanpakuto, one of the sword techniques or a Cero
     * (Balance.md finding 18). Then the charm and armour-set damage rules.
     */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        Artifacts.onIncomingDamage(event);
        if (event.isCanceled()) {
            return;
        }
        FormEffects.onIncomingDamage(event);
        if (event.isCanceled()) {
            return;
        }
        DamageSource source = event.getSource();
        if (source.getEntity() instanceof Player player && maskApplies(player, source)) {
            // The server's balance factors for sword blows and techniques (core/Balance, 1.0 unless a pack sets them).
            boolean technique = Techniques.dealing || source.getDirectEntity() instanceof BleachProjectile;
            float factor = com.bleachmod.core.Balance.playerDamage(technique, event.getEntity() instanceof Player);
            if (technique) {
                // Skill tree (Hado doctrine). Sword blows are not touched here: SkillEffects adds the Zanjutsu nodes itself.
                factor *= com.bleachmod.skill.Skills.bonus(player, com.bleachmod.skill.SkillStat.TECHNIQUE_DAMAGE);
                // Technique power grows with the spirit level, as the pack's does (CombatStats.techniquePower); the
                // Quincy's drawn arrows are its basic attack, like a sword blow, and are left out.
                if (!(source.getDirectEntity() instanceof BleachProjectile shot && shot.basic())) {
                    factor *= CombatStats.techniquePower(Progression.get(player).level());
                }
            }
            if (Progression.get(player).masked()) {
                factor *= CombatStats.MASK_DAMAGE_MULTIPLIER;
            }
            if (factor != 1f) {
                event.setAmount(event.getAmount() * factor);
            }
        }
        CharmEffects.onIncomingDamage(event);
        if (!event.isCanceled()) {
            ArmorSets.onIncomingDamage(event);
        }
        if (!event.isCanceled() && !event.getEntity().level().isClientSide()) {
            Binding.onDamaged(event.getEntity(), event.getAmount());
            CharmEffects.onHurt(event.getEntity());
        }
    }

    private static boolean maskApplies(Player player, DamageSource source) {
        if (Techniques.dealing) {
            return true;
        }
        if (source.getDirectEntity() instanceof BleachProjectile) {
            return true;
        }
        return source.getDirectEntity() == player && player.getMainHandItem().is(ModKeys.ZANPAKUTO);
    }

    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        Abilities.forget(event.getEntity());
        Jinzen.forget(event.getEntity());
        FormEffects.forget(event.getEntity());
        SoulAffinity.forget(event.getEntity());
        Imprint.forget(event.getEntity());
        HollowSense.forget(event.getEntity());
        Surrender.forget(event.getEntity());
        Surrender.forgetPlayer(event.getEntity().getUUID());
        OneSword.forget(event.getEntity());
        MaskMastery.forget(event.getEntity());
        ArmorSets.forget(event.getEntity());
        Binding.forget(event.getEntity());
        Artifacts.forget(event.getEntity());
        CharmEffects.forget(event.getEntity());
        GintoSpell.forget(event.getEntity().getUUID());
    }

    private CombatEvents() {
    }
}
