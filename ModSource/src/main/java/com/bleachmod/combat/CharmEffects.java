package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.Holder;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * What the Combat lane's charms do from a charm slot (Design/Expansion.md section 1), through the Systems lane's
 * {@link Charms} hook. Where an item already worked from the inventory or a worn slot it still does. The max Reiatsu
 * parts are read by Progression through {@link FactionGear}. Bone Charm and Reishi Ward are read by the Creature lane;
 * the Soul Chain Link (keep one charm on death) and the Hell Butterfly (+10% spirit XP) are done by the Systems lane.
 */
public final class CharmEffects {
    private static final Identifier SIGIL_SPEED_ID = BleachMod.id("espada_sigil_speed");
    private static final Identifier BADGE_CHARM_ARMOR_ID = BleachMod.id("lieutenants_badge_charm");
    private static final Identifier WEIGHTS_CHARM_DAMAGE_ID = BleachMod.id("reiatsu_weights_charm_damage");
    private static final Identifier WEIGHTS_CHARM_SPEED_ID = BleachMod.id("reiatsu_weights_charm_speed");
    private static final int SECOND = 20;
    /** Game time each player last took damage (Chappy Keychain). */
    private static final Map<UUID, Long> LAST_HIT = new ConcurrentHashMap<>();

    // ------------------------------------------------------------------ which charms are active

    /** The Lieutenant's Badge counts in a charm slot, the off hand or the chest slot. */
    static boolean lieutenantBadge(Player player) {
        Item badge = CombatItems.LIEUTENANTS_BADGE.get();
        return Charms.has(player, badge) || player.getOffhandItem().is(badge) || player.getItemBySlot(EquipmentSlot.CHEST).is(badge);
    }

    static boolean eyepatch(Player player) {
        return Charms.has(player, CombatItems.KENPACHI_EYEPATCH.get());
    }

    static boolean pendant(Player player) {
        return Charms.has(player, CombatItems.SEKKISEKI_PENDANT.get());
    }

    static boolean limiter(Player player) {
        return Charms.has(player, CombatItems.LIMITER_SEAL.get());
    }

    /** Chappy Keychain worn and no damage taken for 8 s. Server side (the last-hit times are kept on the server). */
    static boolean chappyCalm(Player player) {
        if (!Charms.has(player, CombatItems.CHAPPY_KEYCHAIN.get())) {
            return false;
        }
        Long hit = LAST_HIT.get(player.getUUID());
        long now = player.level().getGameTime();
        return hit == null || now < hit || now - hit >= CombatStats.CHAPPY_CALM_TICKS;
    }

    private static boolean sigil(Player player, int number) {
        Item item = CombatItems.espadaSigil(number);
        return item != null && Charms.has(player, item);
    }

    // ------------------------------------------------------------------ every tick (server)

    static void tick(ServerPlayer player) {
        setModifier(player, Attributes.MOVEMENT_SPEED, SIGIL_SPEED_ID, sigil(player, 6) ? CombatStats.SIGIL_6_SPEED : 0,
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        // The badge's own item modifiers cover the off hand and chest; the charm slot needs one of its own.
        Item badge = CombatItems.LIEUTENANTS_BADGE.get();
        boolean badgeWorn = player.getOffhandItem().is(badge) || player.getItemBySlot(EquipmentSlot.CHEST).is(badge);
        setModifier(player, Attributes.ARMOR, BADGE_CHARM_ARMOR_ID,
                !badgeWorn && Charms.has(player, badge) ? CombatStats.LIEUTENANT_BADGE_ARMOR : 0, AttributeModifier.Operation.ADD_VALUE);
        // Reiatsu Weights in a charm slot (not also on the legs, whose item modifiers already apply).
        Item weights = CombatItems.REIATSU_WEIGHTS.get();
        boolean weightsCharm = !player.getItemBySlot(EquipmentSlot.LEGS).is(weights) && Charms.has(player, weights);
        setModifier(player, Attributes.ATTACK_DAMAGE, WEIGHTS_CHARM_DAMAGE_ID, weightsCharm ? CombatStats.WEIGHTS_DAMAGE : 0,
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        setModifier(player, Attributes.MOVEMENT_SPEED, WEIGHTS_CHARM_SPEED_ID, weightsCharm ? CombatStats.WEIGHTS_SPEED : 0,
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        if (player.tickCount % CombatStats.SIGIL_4_REFRESH == 0 && sigil(player, 4)) {
            player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, CombatStats.SIGIL_4_TICKS, 0, true, false, false), player);
        }
        if (player.tickCount % SECOND == 0) {
            bonusRegen(player);
            maskFragment(player);
        }
    }

    /** Mask Fragment: gives back part of the mask's upkeep each second, so the mask lasts 25% longer. */
    private static void maskFragment(ServerPlayer player) {
        if (!Charms.has(player, CombatItems.MASK_FRAGMENT_CHARM.get())) {
            return;
        }
        SoulData data = Progression.get(player);
        if (!data.masked() || data.reiatsu() <= 0f) {
            return;
        }
        float max = Progression.maxReiatsu(player, data);
        Progression.set(player, data.withReiatsu(Math.min(max, data.reiatsu() + CombatStats.MASK_FRAGMENT_REFUND_PER_SECOND)));
    }

    /**
     * Espada Sigil 1: +1 Reiatsu a second on top of Progression's regeneration (which already applies
     * {@link FactionGear#regenMultiplier}). Nothing while regeneration is stopped (Bankai, the mask, path forms).
     */
    private static void bonusRegen(ServerPlayer player) {
        if (player.isCreative() || !sigil(player, 1)) {
            return;
        }
        SoulData data = Progression.get(player);
        if (!data.isAwakened() || Progression.reiatsuPerSecond(player, data) <= 0f) {
            return;
        }
        float max = Progression.maxReiatsu(player, data);
        if (data.reiatsu() < max) {
            Progression.set(player, data.withReiatsu(Math.min(max, data.reiatsu() + CombatStats.SIGIL_1_REGEN)));
        }
    }

    // ------------------------------------------------------------------ damage

    /**
     * Espada Sigil 5: hits under 3 damage do nothing. Kenpachi's Eyepatch: +25% melee damage. Fang Necklace: +2 against
     * Hollows. Limiter Seal: everything its wearer deals -20%.
     */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim instanceof Player guarded && event.getAmount() < CombatStats.SIGIL_5_MIN_DAMAGE && sigil(guarded, 5)) {
            event.setCanceled(true);
            return;
        }
        if (!Techniques.dealing && event.getSource().getEntity() instanceof Player attacker
                && event.getSource().getDirectEntity() == attacker && attacker != victim && eyepatch(attacker)) {
            event.setAmount(event.getAmount() * CombatStats.EYEPATCH_MELEE_MULTIPLIER);
        }
        if (event.getSource().getEntity() instanceof Player attacker && attacker != victim) {
            if (ModKeys.tierOf(victim) > 0 && Charms.has(attacker, CombatItems.FANG_NECKLACE.get())
                    && fangApplies(attacker, victim, !Techniques.dealing && event.getSource().getDirectEntity() == attacker)) {
                event.setAmount(event.getAmount() + CombatStats.FANG_HOLLOW_DAMAGE);
            }
            if (limiter(attacker)) {
                event.setAmount(event.getAmount() * CombatStats.LIMITER_DAMAGE_MULTIPLIER);
            }
        }
    }

    /** Fang Necklace, techniques and shots: attacker and victim to the game time of the last bonus. */
    private static final Map<Long, Long> FANG_AT = new HashMap<>();

    /** Every sword blow; a technique or shot on one target at most once per {@link CombatStats#FANG_TECHNIQUE_INTERVAL}. */
    private static boolean fangApplies(Player attacker, LivingEntity victim, boolean melee) {
        if (melee) {
            return true;
        }
        long now = attacker.level().getGameTime();
        long key = ((long) attacker.getId() << 32) | (victim.getId() & 0xFFFFFFFFL);
        Long last = FANG_AT.get(key);
        if (last != null && now >= last && now - last < CombatStats.FANG_TECHNIQUE_INTERVAL) {
            return false;
        }
        if (FANG_AT.size() > 512) {
            FANG_AT.clear();
        }
        FANG_AT.put(key, now);
        return true;
    }

    /** Remembers when a player last took damage (Chappy Keychain). Called with damage that went through. */
    static void onHurt(LivingEntity victim) {
        if (victim instanceof ServerPlayer player) {
            LAST_HIT.put(player.getUUID(), player.level().getGameTime());
        }
    }

    // ------------------------------------------------------------------ Hollow kills

    /** Omamori: 10% chance a Hollow's drops come twice. Credit goes to the killer, else the last player who hurt it. */
    static void onDrops(LivingDropsEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim.level().isClientSide() || ModKeys.tierOf(victim) <= 0) {
            return;
        }
        ServerPlayer player = killer(victim, event.getSource());
        if (player == null || !Charms.has(player, CombatItems.OMAMORI.get())
                || victim.getRandom().nextFloat() >= CombatStats.OMAMORI_DOUBLE_DROP_CHANCE) {
            return;
        }
        List<ItemEntity> copies = new ArrayList<>();
        for (ItemEntity drop : event.getDrops()) {
            ItemEntity copy = new ItemEntity(victim.level(), drop.getX(), drop.getY(), drop.getZ(), drop.getItem().copy());
            copy.setDefaultPickUpDelay();
            copies.add(copy);
        }
        event.getDrops().addAll(copies);
    }

    /** Kenpachi's Bells: +15% spirit XP from Hollow kills, paid as an extra award on top of the Hollow's own. */
    static void onDeath(LivingDeathEvent event) {
        LivingEntity victim = event.getEntity();
        int tier = ModKeys.tierOf(victim);
        if (tier <= 0 || victim.level().isClientSide()) {
            return;
        }
        ServerPlayer player = killer(victim, event.getSource());
        if (player != null && Charms.has(player, CombatItems.KENPACHI_BELLS.get())) {
            Progression.awardXp(player, Math.round(Progression.xpForTier(tier) * CombatStats.BELLS_KILL_XP_BONUS));
        }
    }

    private static @Nullable ServerPlayer killer(LivingEntity victim, DamageSource source) {
        return source.getEntity() instanceof ServerPlayer p ? p : victim.getLastHurtByPlayer() instanceof ServerPlayer p ? p : null;
    }

    static void forget(Player player) {
        LAST_HIT.remove(player.getUUID());
    }

    // ------------------------------------------------------------------ helpers

    private static void setModifier(ServerPlayer player, Holder<Attribute> attribute, Identifier id, double amount,
            AttributeModifier.Operation op) {
        AttributeInstance instance = player.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        if (amount != 0) {
            instance.addOrUpdateTransientModifier(new AttributeModifier(id, amount, op));
        } else if (instance.hasModifier(id)) {
            instance.removeModifier(id);
        }
    }

    private CharmEffects() {
    }
}
