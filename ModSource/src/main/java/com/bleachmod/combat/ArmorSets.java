package com.bleachmod.combat;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;

import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;

/**
 * Set bonuses of the armour sets (Hierro: section 21.1) (Design/Expansion.md section 6). A bonus needs every piece of the set worn.
 * Academy Uniform (XP) and Kido Corps (regeneration) are read through {@link FactionGear}.
 */
final class ArmorSets {
    private static final Identifier ADJUCHAS_ATTACK_ID = BleachMod.id("adjuchas_hide_attack");
    /** Players this class made silent (Onmitsukido), so it never clears silence set by something else. */
    private static final Set<UUID> SILENCED = new HashSet<>();

    // ------------------------------------------------------------------ is the set worn

    private static boolean wears(Player player, Item head, Item chest, Item legs, Item feet) {
        return (head == null || player.getItemBySlot(EquipmentSlot.HEAD).is(head))
                && (chest == null || player.getItemBySlot(EquipmentSlot.CHEST).is(chest))
                && (legs == null || player.getItemBySlot(EquipmentSlot.LEGS).is(legs))
                && (feet == null || player.getItemBySlot(EquipmentSlot.FEET).is(feet));
    }

    static boolean wearsAcademy(Player player) {
        return wears(player, null, CombatItems.ACADEMY_KOSODE.get(), CombatItems.ACADEMY_HAKAMA.get(), null);
    }

    static boolean wearsBone(Player player) {
        return wears(player, CombatItems.BONE_HELM.get(), CombatItems.BONE_CUIRASS.get(), CombatItems.BONE_GREAVES.get(),
                CombatItems.BONE_SABATONS.get());
    }

    static boolean wearsOnmitsu(Player player) {
        return wears(player, CombatItems.ONMITSU_HOOD.get(), CombatItems.ONMITSU_GARB.get(), CombatItems.ONMITSU_LEGGINGS.get(),
                CombatItems.ONMITSU_TABI.get());
    }

    static boolean wearsKido(Player player) {
        return wears(player, CombatItems.KIDO_HOOD.get(), CombatItems.KIDO_ROBE.get(), CombatItems.KIDO_SASH.get(), null);
    }

    static boolean wearsAdjuchas(Player player) {
        return wears(player, CombatItems.ADJUCHAS_MASK.get(), CombatItems.ADJUCHAS_MANTLE.get(), CombatItems.ADJUCHAS_LEGGINGS.get(),
                CombatItems.ADJUCHAS_CLAWS.get());
    }

    static boolean wearsHierro(Player player) {
        return wears(player, CombatItems.HIERRO_HELM.get(), CombatItems.HIERRO_CUIRASS.get(), CombatItems.HIERRO_GREAVES.get(),
                CombatItems.HIERRO_SABATONS.get());
    }

    /** Onmitsukido: Shunpo costs 25% less. */
    static float shunpoCostMultiplier(Player player) {
        return wearsOnmitsu(player) ? CombatStats.ONMITSU_SHUNPO_COST : 1f;
    }

    // ------------------------------------------------------------------ every tick (server)

    static void tick(ServerPlayer player) {
        AttributeInstance attack = player.getAttribute(Attributes.ATTACK_DAMAGE);
        if (attack != null) {
            if (wearsAdjuchas(player)) {
                attack.addOrUpdateTransientModifier(new AttributeModifier(ADJUCHAS_ATTACK_ID, CombatStats.ADJUCHAS_ATTACK,
                        AttributeModifier.Operation.ADD_VALUE));
            } else if (attack.hasModifier(ADJUCHAS_ATTACK_ID)) {
                attack.removeModifier(ADJUCHAS_ATTACK_ID);
            }
        }
        // Onmitsukido: no footstep sounds. A silent entity plays no sounds of its own, steps included.
        boolean stealth = wearsOnmitsu(player);
        if (stealth && !player.isSilent()) {
            player.setSilent(true);
            SILENCED.add(player.getUUID());
        } else if (!stealth && SILENCED.remove(player.getUUID())) {
            player.setSilent(false);
        }
    }

    static void forget(Player player) {
        if (SILENCED.remove(player.getUUID())) {
            player.setSilent(false);
        }
    }

    // ------------------------------------------------------------------ events

    /** Hollow Bone: Hollows deal 15% less damage. Hierro: 15% of melee damage is ignored. */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof Player victim)) {
            return;
        }
        DamageSource source = event.getSource();
        if (wearsBone(victim) && (isHollow(source.getEntity()) || isHollow(source.getDirectEntity()))) {
            event.setAmount(event.getAmount() * CombatStats.BONE_HOLLOW_DAMAGE_TAKEN);
        }
        if (isMelee(source) && wearsHierro(victim)) {
            event.setAmount(event.getAmount() * CombatStats.HIERRO_MELEE_DAMAGE_TAKEN);
        }
    }

    /** A blow struck in person: a living attacker that is also the direct source (no arrow, Cero or explosion). */
    private static boolean isMelee(DamageSource source) {
        return source.getEntity() instanceof LivingEntity && source.isDirect() && !source.is(DamageTypeTags.IS_PROJECTILE)
                && !source.is(DamageTypeTags.IS_EXPLOSION);
    }

    private static boolean isHollow(Entity entity) {
        return entity != null && entity.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS);
    }

    /** Onmitsukido: fall damage halved. */
    static void onFall(LivingFallEvent event) {
        if (event.getEntity() instanceof Player player && !player.level().isClientSide() && wearsOnmitsu(player)) {
            event.setDamageMultiplier(event.getDamageMultiplier() * CombatStats.ONMITSU_FALL_DAMAGE);
        }
    }

    /**
     * Adjuchas Hide: immune to the Slowness of spiritual pressure. Pressure's Slowness is the only ambient Slowness the
     * mod applies (SpiritPressure.applyEffects); freezes and techniques are not ambient, so they still land.
     */
    static void onEffectApplicable(MobEffectEvent.Applicable event) {
        MobEffectInstance effect = event.getEffectInstance();
        if (effect != null && effect.is(MobEffects.SLOWNESS) && effect.isAmbient() && event.getEntity() instanceof Player player
                && wearsAdjuchas(player)) {
            event.setResult(MobEffectEvent.Applicable.Result.DO_NOT_APPLY);
        }
    }

    private ArmorSets() {
    }
}
