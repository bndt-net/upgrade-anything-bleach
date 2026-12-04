package com.bleachmod.combat;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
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
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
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

    /** Urahara's outfit: hat, haori, samue trousers and geta. */
    static boolean wearsUrahara(Player player) {
        return wears(player, CombatItems.URAHARA_HAT.get(), CombatItems.URAHARA_HAORI.get(), CombatItems.URAHARA_SAMUE.get(),
                CombatItems.URAHARA_GETA.get());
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

    // ------------------------------------------------------------------ tooltip (client)

    /**
     * The "Full set: ..." line on every piece of a set with a bonus, its numbers formatted from {@link CombatStats}.
     * Upgrade Arsenal's Grand Compendium reads tooltip lines starting "Full set" for its set bonus page.
     */
    static void onTooltip(ItemTooltipEvent event) {
        ItemStack s = event.getItemStack();
        Component line = null;
        if (s.is(CombatItems.ACADEMY_KOSODE.get()) || s.is(CombatItems.ACADEMY_HAKAMA.get())) {
            line = bonus("academy", percent(CombatStats.ACADEMY_XP_MULTIPLIER), CombatStats.ACADEMY_XP_MAX_LEVEL);
        } else if (anyOf(s, CombatItems.BONE_HELM.get(), CombatItems.BONE_CUIRASS.get(), CombatItems.BONE_GREAVES.get(), CombatItems.BONE_SABATONS.get())) {
            line = bonus("bone", percent(CombatStats.BONE_HOLLOW_DAMAGE_TAKEN));
        } else if (anyOf(s, CombatItems.ONMITSU_HOOD.get(), CombatItems.ONMITSU_GARB.get(), CombatItems.ONMITSU_LEGGINGS.get(), CombatItems.ONMITSU_TABI.get())) {
            line = bonus("onmitsu", percent(CombatStats.ONMITSU_SHUNPO_COST), percent(CombatStats.ONMITSU_FALL_DAMAGE));
        } else if (anyOf(s, CombatItems.KIDO_HOOD.get(), CombatItems.KIDO_ROBE.get(), CombatItems.KIDO_SASH.get())) {
            line = bonus("kido", percent(CombatStats.KIDO_REGEN_MULTIPLIER));
        } else if (anyOf(s, CombatItems.ADJUCHAS_MASK.get(), CombatItems.ADJUCHAS_MANTLE.get(), CombatItems.ADJUCHAS_LEGGINGS.get(), CombatItems.ADJUCHAS_CLAWS.get())) {
            double a = CombatStats.ADJUCHAS_ATTACK;
            line = bonus("adjuchas", a == Math.rint(a) ? String.valueOf((long) a) : String.valueOf(a));
        } else if (anyOf(s, CombatItems.HIERRO_HELM.get(), CombatItems.HIERRO_CUIRASS.get(), CombatItems.HIERRO_GREAVES.get(), CombatItems.HIERRO_SABATONS.get())) {
            line = bonus("hierro", percent(CombatStats.HIERRO_MELEE_DAMAGE_TAKEN));
        } else if (anyOf(s, CombatItems.URAHARA_HAT.get(), CombatItems.URAHARA_HAORI.get(), CombatItems.URAHARA_SAMUE.get(), CombatItems.URAHARA_GETA.get())) {
            line = bonus("urahara", percent(CombatStats.URAHARA_NOTICE_MULTIPLIER));
        }
        if (line != null) {
            event.getToolTip().add(line);
        }
    }

    private static boolean anyOf(ItemStack s, Item... items) {
        for (Item i : items) {
            if (s.is(i)) {
                return true;
            }
        }
        return false;
    }

    /** A multiplier as the percent it adds or takes away: 1.2 and 0.8 are both 20. */
    private static long percent(float multiplier) {
        return Math.round(Math.abs(multiplier - 1f) * 100f);
    }

    private static Component bonus(String set, Object... args) {
        return Component.translatable("tooltip.bleachmod.set_bonus." + set, args).withStyle(ChatFormatting.GOLD);
    }

    private ArmorSets() {
    }
}
