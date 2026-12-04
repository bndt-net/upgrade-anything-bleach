package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.damagesource.DamageContainer;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * The passives of released forms, applied only while that form is held in the main hand and removed cleanly
 * otherwise: move speed, reach, Senkei, ice wings, extra drain, burn and chill on hit, Zanjitsu Gokui, Homonka,
 * and the Chikasumi no Tate projectile guard.
 */
final class FormEffects {
    /** Same id as before spirits existed, so old saves drop the old modifier cleanly. */
    private static final Identifier SWIFT_ID = BleachMod.id("bankai_speed");
    private static final Identifier REACH_ID = BleachMod.id("zanpakuto_reach");
    private static final Identifier SENKEI_DAMAGE_ID = BleachMod.id("senkei_damage");
    private static final Identifier SENKEI_SPEED_ID = BleachMod.id("senkei_speed");
    private static final int ICE_WINGS_REFRESH = 5;
    private static final int ICE_WINGS_TICKS = 15;
    private static final int HOMONKA_COLOR = 0xFFD23A;

    private record MarkKey(UUID target, UUID owner) {
    }

    private static final Map<UUID, Long> SENKEI = new HashMap<>();
    private static final Map<UUID, Long> SHIELD = new HashMap<>();
    private static final Map<MarkKey, Long> MARKS = new HashMap<>();
    private static final int MARK_MEMORY = 512;

    /** The released form the player holds and has active, or null (sealed, not held, or someone else's sword). */
    static ZanpakutoSpirit.@Nullable Form activeForm(Player player) {
        int form = ZanpakutoItem.formOf(player.getMainHandItem());
        if (form <= ZanpakutoItem.SEALED || form != Progression.get(player).release() || !Imprint.mayUse(player.getMainHandItem(), player)) {
            return null;
        }
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(player.getMainHandItem());
        return spirit == null ? null : spirit.form(form);
    }

    static boolean has(Player player, ZanpakutoSpirit.Trait trait) {
        ZanpakutoSpirit.Form form = activeForm(player);
        return form != null && form.has(trait);
    }

    // ------------------------------------------------------------------ every tick

    static void tick(ServerPlayer player) {
        ZanpakutoSpirit.Form form = activeForm(player);
        long now = player.level().getGameTime();
        setModifier(player, Attributes.MOVEMENT_SPEED, SWIFT_ID,
                form != null && form.has(ZanpakutoSpirit.Trait.SWIFT) ? CombatStats.BANKAI_MOVE_SPEED_BONUS : 0,
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        setModifier(player, Attributes.ENTITY_INTERACTION_RANGE, REACH_ID, form != null ? form.reach() : 0,
                AttributeModifier.Operation.ADD_VALUE);

        Long senkeiEnd = SENKEI.get(player.getUUID());
        boolean senkei = form != null && form.sneak() == Technique.SENKEI && senkeiEnd != null && now < senkeiEnd;
        if (senkeiEnd != null && now >= senkeiEnd) {
            SENKEI.remove(player.getUUID());
        }
        setModifier(player, Attributes.ATTACK_DAMAGE, SENKEI_DAMAGE_ID, senkei ? CombatStats.SENKEI_DAMAGE : 0, AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.ATTACK_SPEED, SENKEI_SPEED_ID, senkei ? CombatStats.SENKEI_SPEED : 0, AttributeModifier.Operation.ADD_VALUE);
        if (senkei && player.tickCount % 4 == 0) {
            player.level().sendParticles(ParticleTypes.CHERRY_LEAVES, player.getX(), player.getY() + 1, player.getZ(), 3, 0.6, 0.8, 0.6, 0.02);
        }

        if (form == null) {
            return;
        }
        if (form.has(ZanpakutoSpirit.Trait.ICE_WINGS)) {
            player.resetFallDistance();
            if (player.tickCount % ICE_WINGS_REFRESH == 0) {
                // Short and refreshed: it runs out by itself within a second of putting the sword away.
                player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, ICE_WINGS_TICKS, 0, true, false, false), player);
                Vec3 back = player.getLookAngle().multiply(1, 0, 1).normalize().scale(-0.5);
                player.level().sendParticles(ParticleTypes.SNOWFLAKE, player.getX() + back.x, player.getY() + 1.4, player.getZ() + back.z,
                        4, 0.6, 0.3, 0.6, 0.0);
            }
        }
        if (form.has(ZanpakutoSpirit.Trait.EXTRA_DRAIN) && player.tickCount % 20 == 0 && !player.isCreative()) {
            SoulData data = Progression.get(player);
            Progression.set(player, data.withReiatsu(Math.max(0f, data.reiatsu() - CombatStats.ZANKA_EXTRA_DRAIN)));
        }
    }

    private static void setModifier(ServerPlayer player, Holder<Attribute> attribute, Identifier id, double amount, AttributeModifier.Operation op) {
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

    // ------------------------------------------------------------------ timed buffs

    static void startSenkei(ServerPlayer player) {
        SENKEI.put(player.getUUID(), player.level().getGameTime() + CombatStats.SENKEI_TICKS);
    }

    static void startShield(ServerPlayer player) {
        SHIELD.put(player.getUUID(), player.level().getGameTime() + CombatStats.CHIKASUMI_PROJECTILE_IMMUNITY_TICKS);
    }

    // ------------------------------------------------------------------ hits

    /** After a successful melee hit with a released sword (from {@link ZanpakutoItem#postHurtEnemy}). */
    static void onMeleeHit(ServerPlayer player, LivingEntity target) {
        ZanpakutoSpirit.Form form = activeForm(player);
        if (form == null || !target.isAlive()) {
            return;
        }
        if (form.has(ZanpakutoSpirit.Trait.BURN_ON_HIT)) {
            target.igniteForSeconds(CombatStats.SHIKAI_BURN_SECONDS);
        }
        if (form.has(ZanpakutoSpirit.Trait.CHILL_ON_HIT)) {
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.CHILL_TICKS, CombatStats.CHILL_AMPLIFIER), player);
        }
    }

    /**
     * Homonka: an unmarked target is marked for {@link CombatStats#HOMONKA_TICKS}; a marked one takes 2.5x and loses
     * the mark. Returns the damage to deal.
     */
    static float homonka(ServerPlayer player, LivingEntity target, float amount) {
        ServerLevel level = player.level();
        long now = level.getGameTime();
        MarkKey key = new MarkKey(target.getUUID(), player.getUUID());
        Long until = MARKS.remove(key);
        if (until != null && now < until) {
            level.sendParticles(ParticleTypes.ENCHANTED_HIT, target.getX(), target.getY(0.5), target.getZ(), 25, 0.3, 0.5, 0.3, 0.3);
            level.sendParticles(new DustParticleOptions(HOMONKA_COLOR, 1.5f), target.getX(), target.getY(0.5), target.getZ(), 20, 0.3, 0.5, 0.3, 0.0);
            level.playSound(null, target.blockPosition(), SoundEvents.BEE_STING, player.getSoundSource(), 1f, 0.5f);
            return amount * CombatStats.HOMONKA_MULTIPLIER;
        }
        if (MARKS.size() > MARK_MEMORY) {
            for (Iterator<Map.Entry<MarkKey, Long>> it = MARKS.entrySet().iterator(); it.hasNext(); ) {
                if (it.next().getValue() <= now) {
                    it.remove();
                }
            }
        }
        MARKS.put(key, now + CombatStats.HOMONKA_TICKS);
        level.sendParticles(new DustParticleOptions(HOMONKA_COLOR, 1f), target.getX(), target.getY(0.6), target.getZ(), 12, 0.2, 0.2, 0.2, 0.0);
        level.sendParticles(new DustParticleOptions(0x111111, 1f), target.getX(), target.getY(0.6), target.getZ(), 8, 0.2, 0.2, 0.2, 0.0);
        return amount;
    }

    /** Homonka on melee, Zanjitsu Gokui, Chikasumi no Tate's projectile guard, petals ignoring armour. */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        DamageSource source = event.getSource();
        LivingEntity victim = event.getEntity();
        if (Techniques.halfArmor) {
            event.getContainer().addModifier(DamageContainer.Reduction.ARMOR,
                    (container, reduction) -> reduction * (1f - CombatStats.PETAL_ARMOR_IGNORED));
        }
        if (victim instanceof ServerPlayer guarded) {
            Long shield = SHIELD.get(guarded.getUUID());
            if (shield != null && guarded.level().getGameTime() < shield && source.is(DamageTypeTags.IS_PROJECTILE)) {
                event.setCanceled(true);
                return;
            }
            if (source.getEntity() instanceof LivingEntity attacker && source.getDirectEntity() == attacker && attacker != guarded
                    && has(guarded, ZanpakutoSpirit.Trait.ZANJITSU_GOKUI)) {
                attacker.igniteForSeconds(CombatStats.ZANJITSU_BURN_SECONDS);
            }
        }
        if (!Techniques.dealing && source.getEntity() instanceof ServerPlayer player && source.getDirectEntity() == player
                && victim != player && has(player, ZanpakutoSpirit.Trait.HOMONKA)) {
            event.setAmount(homonka(player, victim, event.getAmount()));
        }
    }

    static void forget(Player player) {
        SENKEI.remove(player.getUUID());
        SHIELD.remove(player.getUUID());
    }

    private FormEffects() {
    }
}
